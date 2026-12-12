/* حسام بيومي YES */
(() => {
'use strict';
const API = '/api/grade';
const MAX_PHOTOS = 3;
const ORD = ['','الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة','السابعة','الثامنة'];
const ORDM = ['','الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن'];
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
const $root = document.getElementById('root');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
};
let CAT = null, BYID = {}, installEvt = null;
const isTeacher = () => { try { return !!localStorage.getItem('hb-admin'); } catch { return false; } };
const user = () => { const u = store.get('hb-user', null); return u && u.name ? u : null; };
function sid() {
  let id = store.get('hb-sid');
  if (!id) { id = (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2, 12)).toLowerCase(); store.set('hb-sid', id); }
  return id;
}
function track(type, extra) {
  const u = user(); if (!u) return Promise.resolve();
  return fetch('/api/track', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ type, id: sid(), name: u.name, grade: u.grade, ...(extra || {}) }) }).catch(() => {});
}
let photos = [];            // data URLs for the current question
let current = null;         // current question id

window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEvt = e; });
if ('serviceWorker' in navigator) window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));

function toast(msg) {
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg;
  document.body.appendChild(t); setTimeout(() => t.remove(), 2400);
}
function sheet(html) {
  const s = document.createElement('div'); s.className = 'sheet';
  s.innerHTML = `<div>${html}</div>`;
  s.addEventListener('click', e => { if (e.target === s || e.target.closest('[data-close]')) s.remove(); });
  document.body.appendChild(s); return s;
}
function zoom(src) {
  const z = document.createElement('div'); z.className = 'zoom';
  z.innerHTML = `<button class="iconbtn x" aria-label="إغلاق">✕</button><img src="${src}" alt="">`;
  z.addEventListener('click', e => { if (e.target.closest('.x') || e.target === z) z.remove(); });
  document.body.appendChild(z);
}
const results = () => store.get('hb-results', {});
function badge(r) {
  if (!r) return '';
  const p = r.max ? r.score / r.max : 0;
  const cls = p >= .85 ? 'b-ok' : p >= .5 ? 'b-mid' : 'b-bad';
  return `<span class="badge ${cls}">${AR(fmt(r.score))} / ${AR(fmt(r.max))}</span>`;
}
const fmt = n => (Math.round(n * 2) / 2).toString();
const setTitle = t => document.title = t ? `${t} · تطبيق YES` : 'تطبيق YES · أ. حسام بيومي';

function bar(title, sub, back) {
  return `<header class="bar">
    ${back ? `<a class="iconbtn" href="${back}" aria-label="رجوع">→</a>` : ''}
    <div class="t"><b>${esc(title)}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</div>
    <a class="iconbtn" href="#/stage/${curStage()}" aria-label="الرئيسية">⌂</a>
  </header>`;
}

// show the "tap to enlarge" hint only on images that were shrunk to fit the screen
function markBig(root) {
  root.querySelectorAll('.paper img').forEach(im => {
    const chk = () => { const p = im.parentElement; if (im.naturalWidth && im.clientWidth < Math.min(im.naturalWidth, p.clientWidth) - 24) p.classList.add('big'); };
    im.complete ? chk() : im.addEventListener('load', chk, { once: true });
  });
}

/* ---------------- screens ---------------- */
const APP = 'تطبيق YES · أ. حسام بيومي';
const HAND = `<svg class="hand3d" viewBox="0 0 140 160" aria-hidden="true"> <defs> <linearGradient id="gl" x1="0" y1="0" x2="1" y2="1"> <stop offset="0" stop-color="#e4f7b8"/><stop offset=".45" stop-color="#9fd651"/><stop offset="1" stop-color="#4f8f1f"/> </linearGradient> <linearGradient id="gf" x1="0" y1="0" x2="1" y2="0"> <stop offset="0" stop-color="#d8f3a0"/><stop offset=".55" stop-color="#97d04a"/><stop offset="1" stop-color="#5b9a26"/> </linearGradient> <linearGradient id="cuff" x1="0" y1="0" x2="0" y2="1"> <stop offset="0" stop-color="#ffe27a"/><stop offset=".5" stop-color="#f2b31b"/><stop offset="1" stop-color="#b97d00"/> </linearGradient> <radialGradient id="glow" cx=".5" cy=".5" r=".5"> <stop offset="0" stop-color="#fff6c8" stop-opacity=".9"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/> </radialGradient> <filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#0b3d23" flood-opacity=".35"/></filter> </defs> <circle cx="70" cy="74" r="66" fill="url(#glow)"/> <g filter="url(#sh)" stroke="#0f4f30" stroke-width="3.2" stroke-linejoin="round"> <g transform="rotate(-16 50 92)"> <rect x="38" y="14" width="25" height="86" rx="12.5" fill="url(#gf)"/> <path d="M44 24 q4 -6 10 -2" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="3" stroke-linecap="round"/> <path d="M41 62 h19" stroke="#2e6d17" stroke-opacity=".35" stroke-width="2" fill="none"/> </g> <g transform="rotate(12 82 92)"> <rect x="70" y="8" width="25" height="92" rx="12.5" fill="url(#gf)"/> <path d="M76 18 q4 -6 10 -2" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="3" stroke-linecap="round"/> <path d="M73 58 h19" stroke="#2e6d17" stroke-opacity=".35" stroke-width="2" fill="none"/> </g> <rect x="30" y="72" width="82" height="62" rx="28" fill="url(#gl)"/> <rect x="80" y="76" width="34" height="22" rx="11" fill="url(#gf)"/> <rect x="84" y="96" width="30" height="20" rx="10" fill="url(#gf)"/> <path d="M30 104 C 34 88, 66 84, 84 92 C 92 96, 90 108, 80 108 C 64 108, 48 112, 40 120 Z" fill="url(#gf)"/> <path d="M44 98 q16 -8 32 -4" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-linecap="round"/> <rect x="34" y="126" width="74" height="24" rx="9" fill="url(#cuff)"/> <path d="M38 134 h66" stroke="#fff4c2" stroke-width="3" stroke-linecap="round" fill="none"/> </g> <g fill="#ffd35a" stroke="#b97d00" stroke-width="1.2"> <path class="sp s1" d="M18 30 l3 8 8 3 -8 3 -3 8 -3 -8 -8 -3 8 -3z"/> <path class="sp s2" d="M120 24 l2.4 6 6 2.4 -6 2.4 -2.4 6 -2.4 -6 -6 -2.4 6 -2.4z"/> <path class="sp s3" d="M124 92 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z"/> </g> </svg>`;
const YES3D = `<svg class="yes3d" viewBox="0 0 160 84" aria-label="YES" direction="ltr"><defs><linearGradient id="yf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3a8"/><stop offset=".5" stop-color="#ffd23f"/><stop offset="1" stop-color="#f29a00"/></linearGradient></defs><g transform="rotate(-7 80 46)" direction="ltr" text-anchor="start" font-family="Changa,sans-serif" font-weight="800" font-size="60"><g fill="#0b3d23"><text x="10" y="66" transform="translate(6 7)">YES</text><text x="10" y="66" transform="translate(5 6)">YES</text><text x="10" y="66" transform="translate(4 5)">YES</text></g><g fill="#1c6b40"><text x="10" y="66" transform="translate(3 4)">YES</text><text x="10" y="66" transform="translate(2 3)">YES</text><text x="10" y="66" transform="translate(1 1.5)">YES</text></g><text x="10" y="66" fill="url(#yf)" stroke="#fff" stroke-width="2.5" paint-order="stroke">YES</text></g></svg>`;
const TG = 'https://t.me/hossambayoumi199';
const TG_MID = 'https://t.me/hossamb1974';
const tgOf = st => st === 'mid' ? TG_MID : TG;
const YT = 'https://youtube.com/channel/UCHs62lUTmt395pqfF-LHzcw';
const ICON_TG = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#229ED9"/><path fill="#fff" d="M5.4 11.8l11.3-4.4c.5-.2 1 .1.8.9l-1.9 9c-.1.6-.5.8-1 .5l-2.9-2.1-1.4 1.3c-.2.2-.3.3-.6.3l.2-3 5.4-4.9c.2-.2 0-.3-.3-.1l-6.7 4.2-2.9-.9c-.6-.2-.6-.6.1-.9z"/></svg>';
const ICON_YT = '<svg viewBox="0 0 24 24"><rect x="1" y="4.5" width="22" height="15" rx="4.5" fill="#FF0000"/><path fill="#fff" d="M10 8.7v6.6l5.6-3.3z"/></svg>';

function landing() {
  setTitle('');
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  $root.innerHTML = `<div class="cover fit">
    <div class="blob"></div><div class="arc a1"></div><div class="arc a2"></div><div class="cube"></div>
    <div class="cv-in">
      <div class="cv-top"><span class="cv-pill">الفصل الدراسي الأول</span><span class="cv-pill">${esc(CAT.year.split('-').reverse().join('/'))}</span></div>
      <h1 class="sr">تطبيق YES — أ. حسام بيومي</h1>
      <div class="logo"><img src="img/logo.png" alt="تطبيق YES — أ. حسام بيومي"></div>
      <div class="cv-sub">اختبارات · مراجعات · تصحيح · دعم فوري</div>
      <div class="cv-stages">🎓 المرحلة الثانوية · 📘 المرحلة المتوسطة</div>
      <div class="cv-quote">"لا تبحث عن الحل الأسرع … بل عن الفهم الذي لا يُنسى"</div>
      <div class="cv-foot">
        <div class="cv-side">
          <div class="cv-social"><a class="tgl" href="${TG}" target="_blank" rel="noopener" aria-label="تيليجرام المرحلة الثانوية">${ICON_TG}<span>ثانوي</span></a><a class="tgl mid" href="${TG_MID}" target="_blank" rel="noopener" aria-label="تيليجرام المرحلة المتوسطة">${ICON_TG}<span>متوسط</span></a><a href="${YT}" target="_blank" rel="noopener" aria-label="يوتيوب">${ICON_YT}</a></div>
          <div class="cv-author">إعداد: <b>أ. حسام بيومي</b></div>
        </div>
        <div class="cv-photo"><img src="img/teacher.jpg" alt="أ. حسام بيومي"></div>
      </div>
      <div class="cv-actions">
        <a class="btn btn-navy" href="#/welcome">ابدأ ▶</a>
        <div class="cv-row">
          ${standalone ? '' : `<button class="btn btn-gold" id="install">⬇ تنزيل البرنامج</button>`}
          <button class="btn btn-ghost" id="share">مشاركة ⤴</button>
        </div>
      </div>
    </div>
  </div>`;
  const ib = document.getElementById('install');
  if (ib) ib.onclick = async () => {
    if (installEvt) { installEvt.prompt(); await installEvt.userChoice; installEvt = null; return; }
    const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    sheet(`<h3>تنزيل البرنامج</h3>
      ${ios ? `<p>من متصفح <b>Safari</b>: اضغط زر المشاركة <b>⬆︎</b> أسفل الشاشة، ثم اختر <b>«إضافة إلى الشاشة الرئيسية»</b>.</p>`
            : `<p>من قائمة المتصفح <b>⋮</b> اختر <b>«تثبيت التطبيق»</b> أو <b>«إضافة إلى الشاشة الرئيسية»</b>.</p>`}
      <p>بعدها افتح البرنامج من أيقونته مثل أي تطبيق.</p>
      <button class="btn btn-navy" data-close style="width:100%">تمام</button>`);
  };
  document.getElementById('share').onclick = share;
  // hidden teacher entry: tap the teacher's photo 5 times quickly
  let taps = 0, tt;
  const ph = $root.querySelector('.cv-photo');
  if (ph) ph.onclick = () => { taps++; clearTimeout(tt); tt = setTimeout(() => taps = 0, 1500); if (taps >= 5) { taps = 0; location.href = 'admin.html'; } };
}
async function share() {
  const url = location.origin + location.pathname;
  try { if (navigator.share) return await navigator.share({ title: 'تطبيق YES · أ. حسام بيومي', text: 'اختبارات · مراجعات · تصحيح · دعم فوري', url }); } catch { return; }
  try { await navigator.clipboard.writeText(url); toast('تم نسخ الرابط'); } catch { toast(url); }
}

const TABNAME = { g10: 'العاشر', g10p: '١٠ مسارات', g11s: '١١ علمي', g11a: '١١ أدبي', g12s: '١٢ علمي', g12a: '١٢ أدبي', m9: 'التاسع', m8: 'الثامن', m7: 'السابع · حسب البنود', m7x: 'السابع · اختبارات كاملة', m6: 'السادس' };
const ALL_SECTIONS = {
  exams: { id: 'exams', name: 'الاختبارات', route: 'home', icon: '📝' },
  review: { id: 'review', name: 'المراجعة النهائية', route: 'review', icon: '📚' },
  past: { id: 'past', name: 'الاختبارات السابقة', route: 'past', icon: '🗂️' },
  lessons: { id: 'lessons', name: 'الشروحات', route: 'lessons', icon: '🎬' } };
const STAGES = {
  sec: { id: 'sec', name: 'المرحلة الثانوية', short: 'الثانوي', icon: '🎓', grades: 'العاشر · الحادي عشر · الثاني عشر',
         sections: ['exams', 'review', 'past', 'lessons'] },
  mid: { id: 'mid', name: 'المرحلة المتوسطة', short: 'المتوسط', icon: '📘', grades: 'السادس · السابع · الثامن · التاسع',
         sections: ['exams', 'review', 'past', 'lessons'], names: { exams: 'نماذج الاختبارات التجريبية', past: 'اختبارات السنة السابقة' } } };
const MID_GRADES = ['السادس', 'السابع', 'الثامن', 'التاسع'];
const GRADES = ['العاشر', 'الحادي عشر علمي', 'الحادي عشر أدبي', 'الثاني عشر علمي', 'الثاني عشر أدبي', ...MID_GRADES];
const stageOf = set => set.stage || 'sec';
const curStage = () => { const st = store.get('hb-stage'); if (STAGES[st]) return st; const u = user(); return u && MID_GRADES.includes(u.grade) ? 'mid' : 'sec'; };
const sectionsOf = st => STAGES[st].sections.map(id => ({ ...ALL_SECTIONS[id], name: (STAGES[st].names || {})[id] || ALL_SECTIONS[id].name }));
const SECTIONS = Object.values(ALL_SECTIONS);

function stages() {
  setTitle('اختر المرحلة');
  const u = user() || {}, first = (u.name || '').split(' ')[0];
  $root.innerHTML = `<div class="cover"><div class="blob"></div><div class="arc a1"></div><div class="cube"></div>
    <div class="cv-in stg">
      <div class="logo" style="height:min(26dvh,220px)"><img src="img/logo.png" alt="تطبيق YES" style="height:100%;width:auto;max-width:100%;object-fit:contain"></div>
      <div class="wel-hi" style="text-align:center;font-size:30px">${first ? `اختر مرحلتك يا ${esc(first)}` : 'اختر مرحلتك الدراسية'}</div>
      <div class="stg-list">${Object.values(STAGES).map(st => {
        const n = CAT.sets.filter(x => stageOf(x) === st.id).reduce((a, x) => a + x.units.length, 0);
        return `<a class="stg-card" href="#/stage/${st.id}"><span class="stg-ic">${st.icon}</span><span class="stg-tx"><b>${st.name}</b><small>${st.grades}</small>
          <em>${n ? `${AR(n)} سؤال` : 'قريباً'}</em></span><span class="stg-go">‹</span></a>`; }).join('')}</div>
      <div class="tgq-h">${ICON_TG} قنوات التيليجرام <small>اضغط على الكود أو امسحه</small></div>
      <div class="tgq">${Object.values(STAGES).map(st => `<a class="tgq-c ${st.id}" href="${tgOf(st.id)}" target="_blank" rel="noopener">
        <span class="tgq-t">${st.icon} ${st.name}</span><img src="img/tg-${st.id}.png" alt="QR تيليجرام ${st.name}" loading="lazy">
        <span class="tgq-u" dir="ltr">@${tgOf(st.id).split('/').pop().toUpperCase()}</span></a>`).join('')}</div>
    </div></div>`;
}


function welcome() {
  setTitle('أهلاً بك');
  const u = user(), first = u ? u.name.split(' ')[0] : '';
  $root.innerHTML = `<div class="cover"><div class="blob"></div><div class="arc a1"></div><div class="cube"></div>
    <a class="skip" href="#/stages">تخطي ←</a>
    <div class="cv-in wel">
      <div class="wel-head">
        <div class="cv-photo" style="width:96px;height:122px"><img src="img/teacher.jpg" alt="أ. حسام بيومي"></div>
        <div><div class="wel-hi">${first ? `أهلاً بك يا ${esc(first)}` : 'أهلاً بك'} 👋</div><div class="wel-sub">في تطبيق YES مع أ. حسام بيومي</div></div>
      </div>
      <p class="wel-msg">عزيزي الطالب، صممت لك هذا البرنامج ليكون معك خطوة بخطوة في مذاكرتك، تحل وتصحح لنفسك وتعرف مستواك أولاً بأول.</p>
      <div class="wel-steps">
        <div><span>١</span><p><b>اختر السؤال</b>من المرحلة والقسم والصف، أو امسح كود الـ QR الموجود بجانب السؤال في المذكرة.</p></div>
        <div><span>٢</span><p><b>حلّ في ورقتك</b>اكتب خطوات الحل كاملة وبخط واضح.</p></div>
        <div><span>٣</span><p><b>صوّر حلك وارفعه</b>وخذ درجتك فوراً مع تصحيح كل خطوة والإجابة النموذجية.</p></div>
        <div><span>٤</span><p><b>الأسئلة الموضوعية</b>اضغط على اختيارك مباشرة لتعرف إن كان صحيحاً ولماذا.</p></div>
      </div>
      <div class="wel-wish">أتمنى لكم جميعاً النجاح والتوفيق، وأن تستفيدوا من البرنامج أقصى استفادة 🌟
        <div class="wel-sign">أ. حسام بيومي</div></div>
      <div class="wel-go"><a class="btn btn-navy" href="#/stages">يلا نبدأ ▶</a></div>
    </div></div>`;
}

function register(next) {
  setTitle('تسجيل الدخول');
  const u = user() || {};
  $root.innerHTML = `<div class="cover"><div class="blob"></div><div class="arc a1"></div>
    <div class="cv-in" style="justify-content:center">
      <div class="cv-photo" style="width:110px;height:140px"><img src="img/teacher.jpg" alt=""></div>
      <h2 class="cv-bar" style="margin-top:16px">${u.name ? 'تعديل بياناتك' : 'أهلاً بك'}</h2>
      <form class="reg" id="reg" novalidate>
        <label>اسمك<input name="name" autocomplete="given-name" required value="${esc(u.name || '')}" placeholder="اكتب اسمك"></label>
        <label>الصف<select name="grade" required><option value="">اختر صفك</option><optgroup label="المرحلة الثانوية">${GRADES.filter(g => !MID_GRADES.includes(g)).map(g => `<option${u.grade === g ? ' selected' : ''}>${g}</option>`).join('')}</optgroup><optgroup label="المرحلة المتوسطة">${MID_GRADES.map(g => `<option${u.grade === g ? ' selected' : ''}>${g}</option>`).join('')}</optgroup></select></label>
        <div class="err hidden" id="regerr"></div>
        <button class="btn btn-navy" type="submit" id="regbtn">دخول ▶</button>
        <p class="regnote">بياناتك تظهر لأستاذك فقط لمتابعة مستواك.</p>
      </form>
    </div></div>`;
  document.getElementById('reg').onsubmit = async e => {
    e.preventDefault();
    const f = new FormData(e.target), name = f.get('name').trim().slice(0, 60), grade = f.get('grade');
    const err = document.getElementById('regerr'), btn = document.getElementById('regbtn');
    const fail = m => { err.textContent = m; err.classList.remove('hidden'); };
    if (!name) return fail('اكتب اسمك.');
    if (!grade) return fail('اختر صفك.');
    store.set('hb-user', { name, grade });
    track('register');
    const key = { 'العاشر': 'g10', 'الحادي عشر علمي': 'g11s', 'الحادي عشر أدبي': 'g11a', 'الثاني عشر علمي': 'g12s', 'الثاني عشر أدبي': 'g12a' }[grade];
    if (key && !store.get('hb-tab')) store.set('hb-tab', key);
    store.set('hb-stage', MID_GRADES.includes(grade) ? 'mid' : 'sec');
    const target = next && !/^#\/?(register)?$/.test(next) ? next : '#/stage/' + curStage();
    store.set('hb-next', null);
    if (location.hash === target) route(); else location.hash = target;
  };
}

// ---- navigation: stage -> grade -> file (set) -> model -> question ----
const GRADE_LIST = {
  sec: [ { id: 'g12s', name: 'الثاني عشر علمي', n: '١٢', tag: 'علمي' }, { id: 'g12a', name: 'الثاني عشر أدبي', n: '١٢', tag: 'أدبي' },
         { id: 'g11s', name: 'الحادي عشر علمي', n: '١١', tag: 'علمي' }, { id: 'g11a', name: 'الحادي عشر أدبي', n: '١١', tag: 'أدبي' },
         { id: 'g10', name: 'العاشر', n: '١٠', tag: '' }, { id: 'g10p', name: 'العاشر مسارات', n: '١٠', tag: 'مسارات' } ],
  mid: [ { id: 'm6', name: 'السادس', n: '٦', tag: '' }, { id: 'm7', name: 'السابع', n: '٧', tag: '' },
         { id: 'm8', name: 'الثامن', n: '٨', tag: '' }, { id: 'm9', name: 'التاسع', n: '٩', tag: '' } ] };
const GRADE_BY_ID = Object.fromEntries(Object.entries(GRADE_LIST).flatMap(([st, gs]) => gs.map(g => [g.id, { ...g, stage: st }])));
const USER_GRADE = { 'العاشر': 'g10', 'الحادي عشر علمي': 'g11s', 'الحادي عشر أدبي': 'g11a', 'الثاني عشر علمي': 'g12s', 'الثاني عشر أدبي': 'g12a',
  'السادس': 'm6', 'السابع': 'm7', 'الثامن': 'm8', 'التاسع': 'm9' };
const gradeOf = set => set.key.replace(/^[rp]/, '').replace(/x$/, '');
const SET_LABEL = { pm7: 'الاختبارات السابقة حسب البنود', pm7x: 'الاختبارات السابقة كاملة' };
const setLabel = s => SET_LABEL[s.key] || sectionsOf(stageOf(s)).find(x => x.id === (s.section || 'exams')).name;
const setIcon = s => (ALL_SECTIONS[s.section || 'exams'] || ALL_SECTIONS.exams).icon;
const setsOfGrade = gid => CAT.sets.filter(s => gradeOf(s) === gid);
function topbar() {
  const u = user() || {}, first = (u.name || '').split(' ')[0];
  return `<header class="bar">
      <a class="iconbtn" href="#/" aria-label="صفحة الغلاف">☰</a>
      <div class="t"><b>${first ? `أهلاً، ${esc(first)}` : APP}</b><small>تطبيق YES · الفصل الدراسي الأول</small></div>
      ${isTeacher() ? '<a class="iconbtn" href="admin.html" aria-label="الإحصائيات" title="الإحصائيات">📊</a>' : ''}
      <button class="iconbtn" id="sh" aria-label="مشاركة">⤴</button>
    </header>`;
}
function crumbs(items) {   // [{t, h}] last one is current
  return `<nav class="crumbs">${items.map((x, i) => i < items.length - 1 ? `<a href="${x.h}">${esc(x.t)}</a><span>‹</span>` : `<b>${esc(x.t)}</b>`).join('')}</nav>`;
}
// grades of a stage
function gradesPage(stage) {
  if (!STAGES[stage]) stage = curStage();
  store.set('hb-stage', stage);
  const STG = STAGES[stage], R = results(), mine = USER_GRADE[(user() || {}).grade];
  setTitle(STG.name);
  $root.innerHTML = topbar() + `<main>
    <div class="hero"><img src="img/teacher.jpg" alt=""><div style="flex:1"><b>أ. حسام بيومي</b><small>${STG.icon} ${STG.name}</small></div>
      <div class="hero-act"><a class="mini" href="#/stages">تغيير المرحلة</a><a class="mini" href="#/register">بياناتي</a></div></div>
    <div class="h2">اختر صفك</div>
    <div class="glist">${GRADE_LIST[stage].map(g => {
      const ss = setsOfGrade(g.id), nq = ss.reduce((a, x) => a + x.units.length, 0);
      const done = ss.reduce((a, x) => a + x.units.filter(u => R[u.id]).length, 0);
      return `<a class="gcard${g.id === mine ? ' mine' : ''}${ss.length ? '' : ' empty'}" href="#/g/${g.id}">
        <span class="gnum">${g.n}${g.tag ? `<i>${g.tag}</i>` : ''}</span>
        <span class="gtx"><b>الصف ${g.name}</b><small>${ss.length ? `${AR(ss.length)} ${ss.length > 2 ? 'ملفات' : ss.length === 2 ? 'ملفين' : 'ملف'} · ${AR(nq)} سؤال${done ? ` · ✓ ${AR(done)}` : ''}` : 'قريباً بإذن الله'}</small></span>
        ${g.id === mine ? '<span class="gmine">صفّك</span>' : ''}<span class="chev">‹</span></a>`; }).join('')}</div>
    <a class="card lesson" href="${tgOf(stage)}" target="_blank" rel="noopener"><div class="ic">${ICON_TG}</div><div class="tx"><b>قناة التيليجرام · ${STG.short}</b><small>تابع الجديد أول بأول</small></div><span class="chev">‹</span></a>
  </main>`;
  document.getElementById('sh').onclick = share;
}
// files (sets) of a grade
function gradePage(gid) {
  const g = GRADE_BY_ID[gid]; if (!g) return gradesPage(curStage());
  store.set('hb-stage', g.stage);
  const STG = STAGES[g.stage], R = results(), ss = setsOfGrade(gid);
  setTitle('الصف ' + g.name);
  const cards = [];
  STG.sections.forEach(secId => {
    const sec = sectionsOf(g.stage).find(x => x.id === secId);
    if (secId === 'lessons') { cards.push(`<a class="fcard lessons" href="${YT}" target="_blank" rel="noopener"><span class="fic">${sec.icon}</span><span class="ftx"><b>${sec.name}</b><small>على قناة اليوتيوب</small></span><span class="chev">‹</span></a>`); return; }
    const mine = ss.filter(s => (s.section || 'exams') === secId);
    if (!mine.length) { cards.push(`<div class="fcard soonc"><span class="fic">${sec.icon}</span><span class="ftx"><b>${sec.name}</b><small>قريباً بإذن الله ⏳</small></span></div>`); return; }
    mine.forEach(s => {
      const d = s.units.filter(u => R[u.id]).length, nm = new Set(s.units.map(u => u.model)).size;
      cards.push(`<a class="fcard ${secId}" href="#/s/${s.key}"><span class="fic">${setIcon(s)}</span>
        <span class="ftx"><b>${esc(setLabel(s))}</b><small>${esc(s.subject)} · ${AR(nm)} ${s.section === 'review' || s.mlabels ? (nm > 2 ? 'وحدات' : 'وحدة') : (nm > 2 ? 'اختبارات' : 'اختبار')} · ${AR(s.units.length)} سؤال</small>
        <span class="prog"><i style="width:${(d / s.units.length * 100).toFixed(1)}%"></i></span>${d ? `<em>حللت ${AR(d)} من ${AR(s.units.length)}</em>` : ''}</span><span class="chev">‹</span></a>`);
    });
  });
  $root.innerHTML = bar('الصف ' + g.name, STG.name, `#/stage/${g.stage}`) + `<main>
    ${crumbs([{ t: STG.name, h: `#/stage/${g.stage}` }, { t: 'الصف ' + g.name }])}
    <div class="gbanner"><span class="gnum big">${g.n}${g.tag ? `<i>${g.tag}</i>` : ''}</span><div><b>الصف ${g.name}</b><small>اختر الملف اللي عاوز تذاكره</small></div></div>
    <div class="flist">${cards.join('')}</div></main>`;
}
// one file: its exams / units
function home(key) {
  const s = CAT.sets.find(x => x.key === key);
  if (!s) return gradesPage(curStage());
  const g = GRADE_BY_ID[gradeOf(s)] || { name: s.grade, stage: stageOf(s) }, STG = STAGES[stageOf(s)];
  store.set('hb-stage', stageOf(s));
  const section = s.section || 'exams', R = results();
  setTitle(setLabel(s));
  const models = [...new Set(s.units.map(x => x.model))];
  const done = s.units.filter(x => R[x.id]).length;
  const unitWord = section === 'review' ? 'الوحدة' : 'النموذج';
  $root.innerHTML = bar(setLabel(s), 'الصف ' + g.name, `#/g/${gradeOf(s)}`) + `<main>
    ${crumbs([{ t: STG.name, h: `#/stage/${stageOf(s)}` }, { t: 'الصف ' + g.name, h: `#/g/${gradeOf(s)}` }, { t: setLabel(s) }])}
    <div class="gradehead"><b>${esc(s.subject)} · ${esc(s.grade)}</b><small>${AR(s.units.length)} سؤال${done ? ` · حللت ${AR(done)}` : ''}</small></div>
    <div class="grid models">${models.map(m => {
      const us = s.units.filter(x => x.model === m), d = us.filter(x => R[x.id]).length;
      return `<a class="card model" href="#/s/${key}/m/${m}"><div class="ic">${AR(m)}</div>
        ${s.mlabels ? `<b style="color:var(--navy)">${esc(s.mlabels[m] || '')}</b>${s.models && s.models[m] ? `<small class="uname">${esc(s.models[m])}</small>` : ''}`
          : section === 'past' ? `<b style="color:var(--navy)">${esc((s.models && s.models[m] || '').replace('اختبار ', ''))}</b><small class="uname">اختبار الفترة الأولى</small>`
          : `<b style="color:var(--navy)">${unitWord} ${(section === 'review' ? ORD : ORDM)[m] || AR(m)}</b>${s.models && s.models[m] ? `<small class="uname">${esc(s.models[m])}</small>` : ''}`}<small style="color:var(--muted)">${AR(us.length)} سؤال${d ? ` · ✓ ${AR(d)}` : ''}</small>
        <div class="prog" style="width:80%"><i style="width:${(d / us.length * 100).toFixed(1)}%"></i></div></a>`; }).join('')}
    </div></main>`;
}

function modelView(key, m) {
  const s = CAT.sets.find(x => x.key === key); if (!s) return home();
  m = +m; setTitle(s.models && s.models[m] ? s.models[m] : `النموذج ${ORDM[m]}`);
  const R = results();
  const us = s.units.filter(u => u.model === m);
  $root.innerHTML = bar(s.models && s.models[m] ? s.models[m] : `النموذج ${ORDM[m]}`, `${s.subject} · ${s.grade}${s.section === 'review' ? ' · المراجعة' : s.section === 'past' ? ' · الاختبارات السابقة' : ''}`, `#/s/${key}`) + `<main>
    <div class="h2">الأسئلة</div>
    <div class="grid">${us.map((u, i) => `<a class="card qitem" href="#/q/${u.id}">
      <div class="num">${AR(i + 1)}</div>
      <div class="tx"><b style="font-size:17px">${esc(u.title)}</b>
        <small>${u.marks ? `<span class="mk">${AR(u.marks)} ${u.marks > 2 && u.marks < 11 ? 'درجات' : 'درجة'}</span>` : '<span class="mk">بنود موضوعية</span>'}</small></div>
      ${badge(R[u.id])}<span class="chev">‹</span></a>`).join('')}
    </div></main>`;
}

function question(id) {
  const u = BYID[id]; if (!u) { toast('السؤال غير موجود'); return home(); }
  if (current !== id) { photos = []; current = id; }
  const s = u.set, list = s.units.filter(x => x.model === u.model), i = list.indexOf(u);
  const prev = list[i - 1], next = list[i + 1];
  setTitle(u.title);
  const R = results()[id];
  $root.innerHTML = bar(u.title, `${s.grade} · ${s.section !== 'exams' && s.section ? (s.models && s.models[u.model] || '') : 'النموذج ' + ORDM[u.model]}`, `#/s/${s.key}/m/${u.model}`) + `<main>
    <div class="qhead"><span class="tag">${esc(u.title)}</span>
      ${u.marks ? `<span class="mk">الدرجة الكاملة: ${AR(u.marks)}</span>` : ''}${R ? badge(R) : ''}</div>
    <div class="paper"><img class="zoomable" src="${u.q}" alt="${esc(u.title)}" width="${u.qw}" height="${u.qh}"><span class="zhint">🔍 اضغط للتكبير</span></div>

    ${u.obj ? `<section class="objbox"><div class="h2" style="margin:0 0 6px">اختر الإجابة</div>
      <p class="objhint">اضغط على اختيارك وستعرف فوراً إن كان صحيحاً ولماذا.</p><div id="objitems"><div class="loading"><div class="spin"></div>جاري التجهيز…</div></div></section>
      <div class="or"><span>أو حل في ورقتك وصوّر الحل</span></div>` : ''}
    <div class="step"><span class="n">١</span><div><b>حل السؤال في ورقتك</b><p>اكتب خطوات الحل كاملة وبخط واضح.</p></div></div>
    <div class="step"><span class="n">٢</span><div><b>صوّر حلك وارفعه</b><p>صورة واضحة من فوق، في إضاءة جيدة (حتى ${AR(MAX_PHOTOS)} صور).</p></div></div>
    <div class="uploader">
      <div class="thumbs" id="thumbs"></div>
      <div class="uprow" id="uprow">
        <label class="btn btn-navy">📷 الكاميرا<input type="file" accept="image/*" capture="environment" hidden id="cam"></label>
        <label class="btn btn-ghost">🖼 من الصور<input type="file" accept="image/*" multiple hidden id="gal"></label>
      </div>
      <button class="btn btn-gold" id="grade" style="width:100%;margin-top:10px" disabled>✔ صحّح حلّي</button>
      <div class="quota" id="quota"></div>
    </div>
    <div id="out"></div>
    <button class="peek" id="peek">عرض الإجابة النموذجية بدون تصحيح</button>
  </main>
  <nav class="navq">
    ${next ? `<a class="btn btn-navy" href="#/q/${next.id}">السؤال التالي ←</a>` : `<a class="btn btn-navy" href="#/s/${s.key}/m/${u.model}">قائمة الأسئلة</a>`}
    ${prev ? `<a class="btn btn-ghost" href="#/q/${prev.id}">→ السابق</a>` : ''}
  </nav>`;
  $root.querySelector('.paper img').onclick = e => zoom(e.target.src);
  markBig($root);
  const onFiles = async e => {
    const files = [...e.target.files].slice(0, MAX_PHOTOS - photos.length); e.target.value = '';
    for (const f of files) { try { photos.push(await compress(f)); } catch { toast('تعذّر قراءة الصورة'); } }
    drawThumbs();
  };
  document.getElementById('cam').onchange = onFiles;
  document.getElementById('gal').onchange = onFiles;
  document.getElementById('grade').onclick = () => grade(u);
  document.getElementById('peek').onclick = () => {
    const sh = sheet(`<h3>متأكد؟</h3><p>الأفضل تحل السؤال الأول وترفع حلك عشان تعرف درجتك. تحب تشوف الإجابة النموذجية دلوقتي؟</p>
      <div class="uprow"><button class="btn btn-gold" id="yes">اعرض الإجابة</button><button class="btn btn-ghost" data-close>هحل الأول</button></div>`);
    sh.querySelector('#yes').onclick = () => { sh.remove(); showModel(u, true); };
  };
  drawThumbs();
  if (u.obj) loadObjective(u);
  showQuota();
  scrollTo(0, 0);
}

let QUOTA = null;
function drawQuota() {
  const q = document.getElementById('quota'); if (!q || !QUOTA) return;
  q.innerHTML = QUOTA.left > 0 ? `متبقي لك اليوم: <b>${AR(QUOTA.left)}</b> من ${AR(QUOTA.limit)} تصحيحات بالكاميرا`
    : `خلصت تصحيحات النهارده (${AR(QUOTA.limit)}). تقدر تصحح تاني بكرة، وتقدر دلوقتي تشوف الإجابة النموذجية.`;
  q.classList.toggle('out', QUOTA.left <= 0);
}
async function showQuota() {
  if (!QUOTA) { try { const j = await (await fetch('/api/grade?sid=' + encodeURIComponent(sid()))).json(); if (j && j.limit) QUOTA = j; } catch { return; } }
  drawQuota();
}
const objCache = {};
async function loadObjective(u) {
  const box = document.getElementById('objitems'); if (!box) return;
  let k = objCache[u.id];
  if (!k) {
    try {
      const r = await fetch('/api/objective?id=' + encodeURIComponent(u.id));
      k = await r.json();
      if (!r.ok || k.error) throw new Error(k.error || 'err');
      objCache[u.id] = k;
    } catch (e) {
      if (current !== u.id) return;
      box.innerHTML = `<div class="err">تعذّر تجهيز الاختيارات${navigator.onLine === false ? ' (أنت غير متصل بالإنترنت)' : ''}. <button class="btn btn-ghost" id="objretry" style="display:inline-flex;padding:4px 12px;font-size:15px">حاول مرة أخرى</button></div>`;
      document.getElementById('objretry').onclick = () => { box.innerHTML = '<div class="loading"><div class="spin"></div>جاري التجهيز…</div>'; loadObjective(u); };
      return;
    }
  }
  if (current !== u.id) return;
  const many = k.items.length > 1, picked = {};
  box.innerHTML = k.items.map((it, i) => `<div class="oitem" data-i="${i}">
      ${many ? `<span class="onum">${AR(it.n || i + 1)}</span>` : ''}
      <div class="opts ${it.kind}">${it.options.map(o => `<button class="opt" data-o="${esc(o)}">${it.kind === 'tf' ? (o === 'صحيحة' ? '✓ صحيحة' : '✗ خاطئة') : esc(o)}</button>`).join('')}</div>
      <div class="why hidden"></div></div>`).join('') + `<div class="osum hidden" id="osum"></div>`;
  box.querySelectorAll('.oitem').forEach(el => el.querySelectorAll('.opt').forEach(b => b.onclick = () => {
    const i = +el.dataset.i, it = k.items[i]; if (picked[i] != null) return;
    const ok = b.dataset.o === it.answer; picked[i] = ok;
    el.querySelectorAll('.opt').forEach(x => { x.disabled = true; if (x.dataset.o === it.answer) x.classList.add('right'); });
    if (!ok) b.classList.add('wrong');
    const w = el.querySelector('.why'); w.classList.remove('hidden');
    w.innerHTML = `<b class="${ok ? 'tok' : 'tno'}">${ok ? 'إجابة صحيحة ✔' : 'إجابة خاطئة ✘'}</b>${ok ? '' : ` — الصحيح: <b>${esc(it.answer)}</b>`}${it.why ? `<div>${esc(it.why)}</div>` : ''}`;
    if (Object.keys(picked).length === k.items.length) {
      const score = Object.values(picked).filter(Boolean).length, max = k.items.length;
      const all = results(); all[u.id] = { score, max, t: Date.now() }; store.set('hb-results', all);
      fetch('/api/objective', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: u.id, sid: sid(), score, max }) }).catch(() => {});
      if (many) { const sm = document.getElementById('osum'); sm.classList.remove('hidden'); sm.innerHTML = `نتيجتك: <b>${AR(score)} من ${AR(max)}</b>`; }
    }
  }));
}

function drawThumbs() {
  const th = document.getElementById('thumbs'); if (!th) return;
  th.innerHTML = photos.map((p, k) => `<div class="thumb"><img src="${p}" alt=""><button data-k="${k}" aria-label="حذف">✕</button></div>`).join('');
  th.style.display = photos.length ? '' : 'none';
  th.querySelectorAll('button').forEach(b => b.onclick = () => { photos.splice(+b.dataset.k, 1); drawThumbs(); });
  th.querySelectorAll('img').forEach(im => im.onclick = () => zoom(im.src));
  document.getElementById('uprow').style.display = photos.length >= MAX_PHOTOS ? 'none' : '';
  document.getElementById('grade').disabled = !photos.length;
}

async function compress(file) {
  let bmp;
  try { bmp = await createImageBitmap(file, { imageOrientation: 'from-image' }); }
  catch { bmp = await new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = URL.createObjectURL(file); }); }
  const M = 1280, k = Math.min(1, M / Math.max(bmp.width, bmp.height));
  const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  return c.toDataURL('image/jpeg', 0.75);
}

async function grade(u) {
  const out = document.getElementById('out'), btn = document.getElementById('grade');
  btn.disabled = true;
  out.innerHTML = `<div class="result loading"><div class="spin"></div>جاري تصحيح حلك… ممكن ياخد نص دقيقة</div>`;
  out.scrollIntoView({ behavior: 'smooth', block: 'center' });
  try {
    const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), 120000);
    const r = await fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: ctl.signal,
      body: JSON.stringify({ id: u.id, sid: sid(), images: photos.map(p => p.split(',')[1]) }) });
    clearTimeout(to);
    const j = await r.json().catch(() => ({}));
    if (j.left != null) { QUOTA = { left: j.left, limit: j.limit }; drawQuota(); }
    if (!r.ok || j.error) throw new Error(j.error || 'تعذّر التصحيح الآن، حاول مرة أخرى.');
    const all = results(); all[u.id] = { score: j.score, max: j.max, t: Date.now() }; store.set('hb-results', all);
    out.innerHTML = renderResult(j);
    showModel(u);
    out.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) {
    const msg = e.name === 'AbortError' ? 'التصحيح أخذ وقت أطول من المعتاد. تأكد من الإنترنت وحاول مرة أخرى.'
      : (navigator.onLine === false ? 'أنت غير متصل بالإنترنت. التصحيح يحتاج إنترنت.' : e.message);
    out.innerHTML = `<div class="err">⚠️ ${esc(msg)}</div>`;
  } finally { btn.disabled = !photos.length; }
}

function renderResult(j) {
  const p = j.max ? Math.round(j.score / j.max * 100) : 0;
  const V = { correct: ['إجابة صحيحة ✔', 'var(--green)'], partial: ['إجابة صحيحة جزئياً', 'var(--amber)'],
              wrong: ['إجابة غير صحيحة ✘', 'var(--red)'], unreadable: ['الصورة غير واضحة', 'var(--muted)'],
              off_topic: ['الحل لا يخص هذا السؤال', 'var(--muted)'] }[j.verdict] || ['النتيجة', 'var(--navy)'];
  const ringC = p >= 85 ? 'var(--green)' : p >= 50 ? 'var(--amber)' : 'var(--red)';
  return `<section class="result">
    <div class="score">
      <div class="ring" style="--p:${p};--c:${ringC}"><div><div><span class="big">${AR(fmt(j.score))}</span><div class="of">من ${AR(fmt(j.max))}</div></div></div></div>
      <div><div class="verdict" style="color:${V[1]}">${V[0]}</div><div class="pct">نسبتك من الدرجة الكاملة: <b>${AR(p)}٪</b></div></div>
    </div>
    ${j.summary ? `<p class="summary">${esc(j.summary)}</p>` : ''}
    ${(j.steps || []).length ? `<ul class="fb">${j.steps.map(s => `<li class="${s.ok ? 'ok' : 'no'}"><span class="s">${s.ok ? '✓' : '✗'}</span>
        <span>${esc(s.text)}</span>${s.points != null ? `<span class="pts">${AR(fmt(s.points))}</span>` : ''}</li>`).join('')}</ul>` : ''}
    ${j.tip ? `<div class="tip"><b>نصيحة:</b> ${esc(j.tip)}</div>` : ''}
  </section>`;
}

function showModel(u, peek) {
  let box = document.getElementById('model');
  if (!box) { box = document.createElement('section'); box.id = 'model'; box.className = 'model-ans'; document.getElementById('out').after(box); }
  box.innerHTML = `<div class="h2">الإجابة النموذجية${u.marks ? ` (${AR(u.marks)} ${u.marks > 2 && u.marks < 11 ? 'درجات' : 'درجة'})` : ''}</div>
    ${u.a.map((a, k) => { const [w, h] = (u.as || [])[k] || [0, 0]; return `<div class="paper" style="margin-bottom:10px"><img class="zoomable" src="${a}" alt="الإجابة النموذجية" loading="lazy"${w ? ` width="${w}" height="${h}"` : ''}><span class="zhint">🔍 اضغط للتكبير</span></div>`; }).join('')}`;
  box.querySelectorAll('img').forEach(im => im.onclick = () => zoom(im.src));
  markBig(box);
  const pk = document.getElementById('peek'); if (pk) pk.remove();
  if (peek) box.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ---------------- router ---------------- */
function route() {
  const h = location.hash.replace(/^#\/?/, '');
  const p = h.split('/');
  if (!h) return landing();
  if (p[0] === 'register') return register(store.get('hb-next'));
  if (p[0] === 'welcome') return welcome();
  if (!user()) { store.set('hb-next', location.hash); return register(location.hash); }
  store.set('hb-next', null);
  if (p[0] === 'stages') return stages();
  if (p[0] === 'stage') return gradesPage(p[1]);
  if (p[0] === 'g') return gradePage(p[1]);
  if (['home', 'review', 'past', 'lessons'].includes(p[0])) return p[1] && CAT.sets.find(x => x.key === p[1]) ? home(p[1]) : gradesPage(curStage());   // old links
  if (p[0] === 's' && p[2] === 'm') return modelView(p[1], p[3]);
  if (p[0] === 's') return home(p[1]);
  if (p[0] === 'q') return question(decodeURIComponent(p[1] || ''));
  gradesPage(curStage());
}

(async function init() {
  const t0 = Date.now();
  const hideSplash = () => { const sp = document.getElementById('splash'); if (!sp) return; setTimeout(() => { sp.style.opacity = '0'; setTimeout(() => sp.remove(), 500); }, Math.max(0, 1300 - (Date.now() - t0))); };
  $root.innerHTML = `<div class="loading" style="min-height:100dvh;justify-content:center"><div class="spin"></div></div>`;
  try { CAT = await (await fetch('data/catalog.json')).json(); }
  catch { $root.innerHTML = `<main><div class="err">تعذّر تحميل البيانات. تأكد من الإنترنت ثم أعد فتح البرنامج.</div></main>`; hideSplash(); return; }
  CAT.sets.forEach(s => s.units.forEach(u => { u.set = s; BYID[u.id] = u; }));
  // QR links look like  https://site/?q=g10-m1-02
  const q = (new URLSearchParams(location.search).get('q') || '').toLowerCase();
  if (q) { history.replaceState(null, '', location.pathname + '#/q/' + encodeURIComponent(q)); }
  else if (!location.hash && store.get('hb-started')) { /* returning user lands on home */ }
  if (user()) track('visit');
  addEventListener('hashchange', route);
  route();
  hideSplash();
})();
})();
