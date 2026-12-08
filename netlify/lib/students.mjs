// Student records kept in Netlify Blobs (store "students"), one record per e-mail.
import { getStore } from '@netlify/blobs';

const store = () => getStore({ name: 'students', consistency: 'strong' });
export const today = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10); // Kuwait date
export const cleanEmail = e => String(e || '').trim().toLowerCase();
export const validEmail = e => /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,24}$/.test(e);
const keyOf = email => encodeURIComponent(email);

export async function getStudent(email) {
  return await store().get(keyOf(email), { type: 'json' });
}

export async function upsertStudent(email, patch = {}, ev = 'visit') {
  const s = store();
  const now = new Date().toISOString(), d = today();
  const r = (await s.get(keyOf(email), { type: 'json' })) || { email, created: now, visits: 0, gradings: 0, days: [], history: [] };
  if (patch.name) r.name = String(patch.name).slice(0, 80);
  if (patch.grade) r.grade = String(patch.grade).slice(0, 20);
  r.lastSeen = now;
  if (!r.days.includes(d)) { r.days.push(d); r.days = r.days.slice(-90); }
  if (ev === 'visit') r.visits = (r.visits || 0) + 1;
  if (ev === 'grade' && patch.result) {
    r.gradings = (r.gradings || 0) + 1;
    r.history = [...(r.history || []), { ...patch.result, t: now }].slice(-200);
  }
  await s.setJSON(keyOf(email), r);
  return r;
}

export async function allStudents() {
  const s = store();
  const { blobs } = await s.list();
  const out = await Promise.all(blobs.map(b => s.get(b.key, { type: 'json' }).catch(() => null)));
  return out.filter(Boolean);
}
