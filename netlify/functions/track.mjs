// Records student registration and app visits.
import { upsertStudent, cleanId, validId } from '../lib/students.mjs';
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  let b; try { b = await req.json(); } catch { return json({ error: 'bad request' }, 400); }
  const id = cleanId(b.id);
  if (!validId(id)) return json({ error: 'bad id' }, 400);
  const name = String(b.name || '').trim();
  if (b.type === 'register' && !name) return json({ error: 'اكتب اسمك' }, 400);
  try {
    const r = await upsertStudent(id, { name, grade: b.grade }, b.type === 'register' ? 'register' : 'visit');
    return json({ ok: true, name: r.name, grade: r.grade });
  } catch (e) { console.error('track failed', e); return json({ ok: false }, 500); }
};
export const config = { path: '/api/track' };
