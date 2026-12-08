// Student records kept in Netlify Blobs (store "students"), one record per e-mail.
import { getStore } from '@netlify/blobs';

const store = () => getStore({ name: 'students', consistency: 'strong' });
export const today = () => new Date(Date.now() + 3 * 3600e3).toISOString().slice(0, 10); // Kuwait date
export const cleanId = e => String(e || '').trim().toLowerCase();
export const validId = e => /^[a-z0-9-]{8,64}$/.test(e);
const keyOf = id => 'id-' + id;

export async function getStudent(id) {
  return await store().get(keyOf(id), { type: 'json' });
}

export async function upsertStudent(id, patch = {}, ev = 'visit') {
  const s = store();
  const now = new Date().toISOString(), d = today();
  const r = (await s.get(keyOf(id), { type: 'json' })) || { id, created: now, visits: 0, gradings: 0, days: [], history: [] };
  if (patch.name) r.name = String(patch.name).slice(0, 80);
  if (patch.grade) r.grade = String(patch.grade).slice(0, 20);
  r.lastSeen = now;
  if (!r.days.includes(d)) { r.days.push(d); r.days = r.days.slice(-90); }
  if (ev === 'visit') r.visits = (r.visits || 0) + 1;
  if (ev === 'grade' && patch.result) {
    r.gradings = (r.gradings || 0) + 1;
    r.history = [...(r.history || []), { ...patch.result, t: now }].slice(-200);
  }
  await s.setJSON(keyOf(id), r);
  return r;
}

export async function allStudents() {
  const s = store();
  const { blobs } = await s.list();
  const out = await Promise.all(blobs.map(b => s.get(b.key, { type: 'json' }).catch(() => null)));
  return out.filter(Boolean);
}
