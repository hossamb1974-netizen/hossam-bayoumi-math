// Teacher dashboard data. Protected by the ADMIN_PASSWORD environment variable.
import { allStudents, today } from '../lib/students.mjs';
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });

export default async (req) => {
  const pass = process.env.ADMIN_PASSWORD;
  if (!pass) return json({ error: 'لم يتم ضبط كلمة سر المدرس (ADMIN_PASSWORD) في Netlify.' }, 500);
  if (req.headers.get('x-admin-key') !== pass) { await new Promise(r => setTimeout(r, 800)); return json({ error: 'كلمة السر غير صحيحة' }, 401); }
  const list = await allStudents();
  const d = today();
  const week = new Date(Date.now() + 3 * 3600e3 - 6 * 864e5).toISOString().slice(0, 10);
  const students = list.map(s => ({
    name: s.name || '', email: s.email, grade: s.grade || '', created: s.created, lastSeen: s.lastSeen,
    visits: s.visits || 0, gradings: s.gradings || 0, activeDays: (s.days || []).length,
    avg: (s.history || []).length ? Math.round(s.history.reduce((a, h) => a + (h.max ? h.score / h.max : 0), 0) / s.history.length * 100) : null
  })).sort((a, b) => String(b.lastSeen).localeCompare(String(a.lastSeen)));
  const perDay = {};
  for (const s of list) for (const x of s.days || []) perDay[x] = (perDay[x] || 0) + 1;
  return json({
    totals: {
      students: list.length,
      today: list.filter(s => (s.days || []).includes(d)).length,
      week: list.filter(s => (s.days || []).some(x => x >= week)).length,
      gradings: list.reduce((a, s) => a + (s.gradings || 0), 0),
      visits: list.reduce((a, s) => a + (s.visits || 0), 0)
    },
    perDay: Object.entries(perDay).sort().slice(-30),
    students
  });
};
export const config = { path: '/api/admin' };
