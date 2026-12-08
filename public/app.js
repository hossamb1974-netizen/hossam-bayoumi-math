/* نماذج الاختبارات المحلولة — أ. حسام بيومي */
(() => {
'use strict';
const API = '/api/grade';
const MAX_PHOTOS = 3;
const ORD = ['','الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن'];
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
const $root = document.getElementById('root');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
};
let CAT = null, BYID = {}, installEvt = null;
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
const setTitle = t => document.title = t ? `${t} · أ. حسام بيومي` : 'نماذج الاختبارات المحلولة · أ. حسام بيومي';

function bar(title, sub, back) {
  return `<header class="bar">
    ${back ? `<a class="iconbtn" href="${back}" aria-label="رجوع">→</a>` : ''}
    <div class="t"><b>${esc(title)}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</div>
    <a class="iconbtn" href="#/home" aria-label="الرئيسية">⌂</a>
  </header>`;
}

/* ---------------- screens ---------------- */
function landing() {
  setTitle('');
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  $root.innerHTML = `<div class="landing">
    <div class="land-top"><span class="pill">الفصل الدراسي الأول</span><span class="pill">${AR(CAT.year)}</span></div>
    <div class="land-body">
      <h1 class="land-title">نماذج الاختبارات</h1>
      <div class="land-sub">محلولة ومصححة لحظياً</div>
      <div class="photo"><img src="img/teacher.jpg" alt="أ. حسام بيومي"></div>
      <div class="author">إعداد: أ. حسام بيومي</div>
      <div class="quote">"لا تبحث عن الحل الأسرع … بل عن الفهم الذي لا يُنسى"</div>
      <div class="how"><ol>
        <li>امسح كود الـ QR الموجود بجانب السؤال.</li>
        <li>حل السؤال في ورقتك بخطوات كاملة.</li>
        <li>صوّر حلك وارفعه، وخذ درجتك فوراً مع الإجابة النموذجية.</li>
      </ol></div>
      <div class="land-actions">
        <a class="btn btn-navy" href="#/home">ابدأ ▶</a>
        ${standalone ? '' : `<button class="btn btn-gold" id="install">⬇ تنزيل البرنامج على الموبايل</button>`}
        <button class="btn btn-ghost" id="share">مشاركة التطبيق</button>
      </div>
    </div>
    <div class="foot">جميع الحقوق محفوظة · أ. حسام بيومي</div>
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
}
async function share() {
  const url = location.origin + location.pathname;
  try { if (navigator.share) return await navigator.share({ title: 'نماذج الاختبارات · أ. حسام بيومي', url }); } catch { return; }
  try { await navigator.clipboard.writeText(url); toast('تم نسخ الرابط'); } catch { toast(url); }
}

function home() {
  setTitle('الصفوف');
  const R = results();
  $root.innerHTML = bar('نماذج الاختبارات المحلولة', 'إعداد: أ. حسام بيومي', '#/') + `<main>
    <div class="h2">اختر الصف</div>
    <div class="grid">${CAT.sets.map(s => {
      const done = s.units.filter(u => R[u.id]).length;
      const short = s.grade.replace('الصف ', '').split(' ')[0];
      return `<a class="card" href="#/s/${s.key}">
        <div class="ic">${esc({العاشر:'١٠',الحادي:'١١',الثاني:'١٢'}[short] || '؟')}</div>
        <div class="tx"><b>${esc(s.subject)} · ${esc(s.grade)}</b>
          <small>${AR(new Set(s.units.map(u => u.model)).size)} نماذج · ${AR(s.units.length)} سؤال${done ? ` · حللت ${AR(done)}` : ''}</small>
          <div class="prog"><i style="width:${(done / s.units.length * 100).toFixed(1)}%"></i></div></div>
        <span class="chev">‹</span></a>`; }).join('')}
    </div></main>`;
}

function setView(key) {
  const s = CAT.sets.find(x => x.key === key); if (!s) return home();
  setTitle(s.grade);
  const R = results();
  const models = [...new Set(s.units.map(u => u.model))];
  $root.innerHTML = bar(`${s.subject} · ${s.grade}`, 'اختر النموذج', '#/home') + `<main>
    <div class="h2">النماذج</div>
    <div class="grid models">${models.map(m => {
      const us = s.units.filter(u => u.model === m), done = us.filter(u => R[u.id]).length;
      return `<a class="card model" href="#/s/${key}/m/${m}"><div class="ic">${AR(m)}</div>
        <b style="color:var(--navy)">النموذج ${ORD[m]}</b><small style="color:var(--muted)">${AR(us.length)} سؤال${done ? ` · ✓ ${AR(done)}` : ''}</small>
        <div class="prog" style="width:80%"><i style="width:${(done / us.length * 100).toFixed(1)}%"></i></div></a>`; }).join('')}
    </div></main>`;
}

function modelView(key, m) {
  const s = CAT.sets.find(x => x.key === key); if (!s) return home();
  m = +m; setTitle(`النموذج ${ORD[m]}`);
  const R = results();
  const us = s.units.filter(u => u.model === m);
  $root.innerHTML = bar(`النموذج ${ORD[m]}`, `${s.subject} · ${s.grade}`, `#/s/${key}`) + `<main>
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
  $root.innerHTML = bar(u.title, `${s.grade} · النموذج ${ORD[u.model]}`, `#/s/${s.key}/m/${u.model}`) + `<main>
    <div class="qhead"><span class="tag">${esc(u.title)}</span>
      ${u.marks ? `<span class="mk">الدرجة الكاملة: ${AR(u.marks)}</span>` : ''}${R ? badge(R) : ''}</div>
    <div class="paper"><img class="zoomable" src="${u.q}" alt="${esc(u.title)}" width="${u.qw}" height="${u.qh}" style="max-width:${Math.round(u.qw / 1.5)}px"></div>

    <div class="step"><span class="n">١</span><div><b>حل السؤال في ورقتك</b><p>اكتب خطوات الحل كاملة وبخط واضح.</p></div></div>
    <div class="step"><span class="n">٢</span><div><b>صوّر حلك وارفعه</b><p>صورة واضحة من فوق، في إضاءة جيدة (حتى ${AR(MAX_PHOTOS)} صور).</p></div></div>
    <div class="uploader">
      <div class="thumbs" id="thumbs"></div>
      <div class="uprow" id="uprow">
        <label class="btn btn-navy">📷 الكاميرا<input type="file" accept="image/*" capture="environment" hidden id="cam"></label>
        <label class="btn btn-ghost">🖼 من الصور<input type="file" accept="image/*" multiple hidden id="gal"></label>
      </div>
      <button class="btn btn-gold" id="grade" style="width:100%;margin-top:10px" disabled>✔ صحّح حلّي</button>
    </div>
    <div id="out"></div>
    <button class="peek" id="peek">عرض الإجابة النموذجية بدون تصحيح</button>
  </main>
  <nav class="navq">
    ${next ? `<a class="btn btn-navy" href="#/q/${next.id}">السؤال التالي ←</a>` : `<a class="btn btn-navy" href="#/s/${s.key}/m/${u.model}">قائمة الأسئلة</a>`}
    ${prev ? `<a class="btn btn-ghost" href="#/q/${prev.id}">→ السابق</a>` : ''}
  </nav>`;
  $root.querySelector('.paper img').onclick = e => zoom(e.target.src);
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
  scrollTo(0, 0);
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
  const M = 1600, k = Math.min(1, M / Math.max(bmp.width, bmp.height));
  const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  return c.toDataURL('image/jpeg', 0.82);
}

async function grade(u) {
  const out = document.getElementById('out'), btn = document.getElementById('grade');
  btn.disabled = true;
  out.innerHTML = `<div class="result loading"><div class="spin"></div>جاري تصحيح حلك… ممكن ياخد نص دقيقة</div>`;
  out.scrollIntoView({ behavior: 'smooth', block: 'center' });
  try {
    const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), 120000);
    const r = await fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: ctl.signal,
      body: JSON.stringify({ id: u.id, images: photos.map(p => p.split(',')[1]) }) });
    clearTimeout(to);
    const j = await r.json().catch(() => ({}));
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
    ${u.a.map((a, k) => { const [w, h] = (u.as || [])[k] || [0, 0]; return `<div class="paper" style="margin-bottom:10px"><img class="zoomable" src="${a}" alt="الإجابة النموذجية" loading="lazy"${w ? ` width="${w}" height="${h}" style="max-width:${Math.round(w / 1.5)}px"` : ''}></div>`; }).join('')}`;
  box.querySelectorAll('img').forEach(im => im.onclick = () => zoom(im.src));
  const pk = document.getElementById('peek'); if (pk) pk.remove();
  if (peek) box.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ---------------- router ---------------- */
function route() {
  const h = location.hash.replace(/^#\/?/, '');
  const p = h.split('/');
  if (!h) return store.get('hb-started') ? home() : landing();
  store.set('hb-started', true);
  if (p[0] === 'home') return home();
  if (p[0] === 's' && p[2] === 'm') return modelView(p[1], p[3]);
  if (p[0] === 's') return setView(p[1]);
  if (p[0] === 'q') return question(decodeURIComponent(p[1] || ''));
  home();
}

(async function init() {
  $root.innerHTML = `<div class="loading" style="min-height:100dvh;justify-content:center"><div class="spin"></div></div>`;
  try { CAT = await (await fetch('data/catalog.json')).json(); }
  catch { $root.innerHTML = `<main><div class="err">تعذّر تحميل البيانات. تأكد من الإنترنت ثم أعد فتح البرنامج.</div></main>`; return; }
  CAT.sets.forEach(s => s.units.forEach(u => { u.set = s; BYID[u.id] = u; }));
  // QR links look like  https://site/?q=g10-m1-02
  const q = (new URLSearchParams(location.search).get('q') || '').toLowerCase();
  if (q) { history.replaceState(null, '', location.pathname + '#/q/' + encodeURIComponent(q)); }
  else if (!location.hash && store.get('hb-started')) { /* returning user lands on home */ }
  addEventListener('hashchange', route);
  route();
})();
})();
