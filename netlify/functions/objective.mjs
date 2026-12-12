// Objective items (true/false & multiple choice): answer key + short explanation.
// The key is produced once per question by Claude from the teacher's model answer, then cached in Netlify Blobs.
//   GET  /api/objective?id=g10-m1-11      -> { items: [{ n, kind, options, answer, why }] }
//   POST /api/objective { id, sid, score, max }  -> records the student's result
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { getStore } from '@netlify/blobs';
import { upsertStudent, cleanId, validId } from '../lib/students.mjs';

const MODEL = process.env.CLAUDE_MODEL || 'claude-sonnet-5-5';
const VERSION = 'v1';
const json = (o, s = 200, cache = 'no-store') => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': cache } });

let catalog = null;
async function loadFile(rel, origin) {
  for (const r of [process.cwd(), process.env.LAMBDA_TASK_ROOT, path.resolve(process.cwd(), '..')].filter(Boolean)) {
    try { return await readFile(path.join(r, 'public', rel)); } catch {}
  }
  const res = await fetch(new URL(rel, origin + '/'));
  if (!res.ok) throw new Error('missing ' + rel);
  return Buffer.from(await res.arrayBuffer());
}
async function getUnit(id, origin) {
  if (!catalog) catalog = JSON.parse((await loadFile('data/catalog.json', origin)).toString('utf8'));
  for (const s of catalog.sets) for (const u of s.units) if (u.id === id) return { ...u, subject: s.subject, grade: s.grade };
  return null;
}

const TOOL = {
  name: 'answer_key',
  description: 'Report the answer key of every objective item shown in the question image.',
  input_schema: {
    type: 'object',
    properties: {
      items: {
        type: 'array', minItems: 1, maxItems: 20,
        items: {
          type: 'object',
          properties: {
            n: { type: 'integer', description: 'Item number as printed (1, 2, ...).' },
            kind: { type: 'string', enum: ['tf', 'mc'], description: 'tf = true/false item, mc = multiple choice.' },
            options: { type: 'array', items: { type: 'string' }, description: 'For mc: the option labels exactly as printed, in order (e.g. ["a","b","c","d"] or ["أ","ب","ج","د"]). For tf: ["صحيحة","خاطئة"].' },
            answer: { type: 'string', description: 'The correct label, one of options.' },
            why: { type: 'string', description: 'One or two short sentences in simple Arabic explaining why this answer is correct (show the key calculation or rule).' }
          },
          required: ['n', 'kind', 'options', 'answer', 'why']
        }
      }
    },
    required: ['items']
  }
};

async function generate(u, origin) {
  const q = (await loadFile(u.q, origin)).toString('base64');
  const as = await Promise.all(u.a.map(async p => (await loadFile(p, origin)).toString('base64')));
  const img = d => ({ type: 'image', source: { type: 'base64', media_type: 'image/webp', data: d } });
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
    body: JSON.stringify({
      model: MODEL, max_tokens: 4000,
      system: `You prepare an answer key for objective exam items (${u.subject} — ${u.grade}) for Kuwaiti secondary students.
You receive the QUESTION image (no answers) and the MODEL ANSWER image(s) where the teacher marked the correct choice for every item (a filled/coloured circle or box, a tick, or a written answer).
For EVERY item in the question image report: its printed number, whether it is true/false (tf) or multiple choice (mc), the option labels exactly as printed, the correct label taken from the model answer, and a short explanation in simple Modern Standard Arabic of why it is correct.
For true/false items use options ["صحيحة","خاطئة"] (the first printed circle means the statement is true, the second means false).
Trust the teacher's model answer for which option is correct. Write math inline in plain text. You MUST respond by calling the answer_key tool exactly once.`,
      tools: [TOOL], tool_choice: { type: 'auto' },
      messages: [{ role: 'user', content: [{ type: 'text', text: 'QUESTION:' }, img(q), { type: 'text', text: 'MODEL ANSWER:' }, ...as.map(img)] }]
    }),
    signal: AbortSignal.timeout(55000)
  });
  if (!r.ok) throw new Error('anthropic ' + r.status + ' ' + (await r.text()).slice(0, 300));
  const data = await r.json();
  const tu = (data.content || []).find(c => c.type === 'tool_use');
  let out = tu && tu.input;
  if (!out) { const m = (data.content || []).filter(c => c.type === 'text').map(c => c.text).join('').match(/\{[\s\S]*\}/); out = m && JSON.parse(m[0]); }
  if (!out || !Array.isArray(out.items) || !out.items.length) throw new Error('no items');
  const items = out.items.map(it => {
    const kind = it.kind === 'mc' ? 'mc' : 'tf';
    const options = kind === 'tf' ? ['صحيحة', 'خاطئة'] : (Array.isArray(it.options) && it.options.length >= 2 ? it.options.slice(0, 6).map(String) : ['a', 'b', 'c', 'd']);
    let answer = String(it.answer || '');
    if (kind === 'tf' && !options.includes(answer)) answer = /خط|false|×|2|②/i.test(answer) ? 'خاطئة' : 'صحيحة';
    return { n: Number(it.n) || 0, kind, options, answer, why: String(it.why || '').slice(0, 500) };
  }).sort((a, b) => a.n - b.n);
  return { items, model: MODEL, t: new Date().toISOString() };
}

export default async (req) => {
  const url = new URL(req.url), origin = url.origin;
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'bad request' }, 400); }
    const sid = cleanId(b.sid);
    if (validId(sid) && typeof b.id === 'string') {
      const max = Math.max(1, Math.min(20, Number(b.max) || 1)), score = Math.max(0, Math.min(max, Number(b.score) || 0));
      try { await upsertStudent(sid, { result: { id: b.id, score, max, kind: 'objective' } }, 'grade'); } catch (e) { console.error(e); }
    }
    return json({ ok: true });
  }
  const id = url.searchParams.get('id') || '';
  const u = await getUnit(id, origin).catch(() => null);
  if (!u) return json({ error: 'السؤال غير موجود.' }, 404);
  const store = getStore({ name: 'objective-keys', consistency: 'strong' });
  const key = `${VERSION}/${id}${u.kv ? '@' + u.kv : ''}`;
  const cached = await store.get(key, { type: 'json' }).catch(() => null);
  if (cached) return json(cached, 200, 'public, max-age=300');
  if (!process.env.ANTHROPIC_API_KEY) return json({ error: 'الخدمة غير مفعّلة.' }, 500);
  try {
    const out = await generate(u, origin);
    await store.setJSON(key, out);
    return json(out, 200, 'public, max-age=300');
  } catch (e) {
    console.error('objective key failed', id, e.message);
    return json({ error: 'تعذّر تجهيز الإجابات الآن، حاول مرة أخرى.' }, 502);
  }
};
export const config = { path: '/api/objective' };
