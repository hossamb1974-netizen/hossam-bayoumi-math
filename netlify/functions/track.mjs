// Records student registration and app visits.
import { upsertStudent, cleanEmail, validEmail } from '../lib/students.mjs';
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
  let b; try { b = await req.json(); } catch { return json({ error: 'bad request' }, 400); }
  const email = cleanEmail(b.email);
  if (!validEmail(email)) return json({ error: 'الإيميل غير صحيح' }, 400);
  const name = String(b.name || '').trim();
  if (b.type === 'register' && name.length < 3) return json({ error: 'اكتب اسمك كاملاً' }, 400);
  try {
    const r = await upsertStudent(email, { name, grade: b.grade }, b.type === 'register' ? 'register' : 'visit');
    return json({ ok: true, name: r.name, grade: r.grade });
  } catch (e) { console.error('track failed', e); return json({ ok: false }, 500); }
};
export const config = { path: '/api/track' };
