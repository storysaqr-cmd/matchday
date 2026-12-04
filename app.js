let DATA = {matches: []};

const esc = s => (s == null ? "" : String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])));

function formChips(f){
  if(!f) return "";
  return f.split(",").filter(Boolean).map(c=>{
    const col = c==="W" ? "#22c55e" : c==="D" ? "#64748b" : "#ef4444";
    const t = c==="W" ? "ف" : c==="D" ? "ت" : "خ";
    return `<span style="display:inline-block;width:18px;height:18px;line-height:18px;border-radius:5px;background:${col}22;color:${col};font-size:11px;text-align:center;margin-left:3px">${t}</span>`;
  }).join("");
}

const FLAG = {PL:'\u{1F3F4}\u{E0067}\u{E0062}\u{E0065}\u{E006E}\u{E0067}\u{E007F}', ELC:'\u{1F3F4}\u{E0067}\u{E0062}\u{E0065}\u{E006E}\u{E0067}\u{E007F}',
  CL:'\u{1F1EA}\u{1F1FA}', BL1:'\u{1F1E9}\u{1F1EA}', SA:'\u{1F1EE}\u{1F1F9}', PD:'\u{1F1EA}\u{1F1F8}',
  FL1:'\u{1F1EB}\u{1F1F7}', DED:'\u{1F1F3}\u{1F1F1}', PPL:'\u{1F1F5}\u{1F1F9}', BSA:'\u{1F1E7}\u{1F1F7}',
  WC:'\u{1F30D}', EC:'\u{1F1EA}\u{1F1FA}'};

const AR_D=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
const AR_M=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
function arDate(day){ const [y,mo,d]=day.split('-').map(Number); const w=new Date(Date.UTC(y,mo-1,d)).getUTCDay(); return AR_D[w]+' '+d+' '+AR_M[mo-1]; }
function card(m){
  const mid = m.score ? `<div class="mid score" dir="ltr">${m.score[0]} - ${m.score[1]}</div>`
    : (m.pending ? `<div class="mid">بانتظار التأكيد</div>`
    : `<div class="mid ${m.status==='IN_PLAY'?'live':''}">${m.status==='IN_PLAY'?'مباشر':esc(m.cairo)}</div>`);
  const p0 = m.pre && m.pre.pred;
  const upcoming = m.status === 'SCHEDULED' || m.status === 'TIMED';
  let hint = '';
  if(p0) hint = `<div class="hint">تقدير: ${p0.pH}% · تعادل ${p0.pD}% · ${p0.pA}%</div>`;
  else if(upcoming && !m.pending && !m.basic) hint = `<div class="hint">التوقعات تنزل قبل الماتش بـ6 ساعات</div>`;
  const md = `<div class="comp"><span>${m.matchday?'جولة '+m.matchday+' · ':''}${arDate(m.day)}</span><span>${m.status==='IN_PLAY'?'<span class="live">مباشر</span>':''}</span></div>`;
  return `<button class="card" onclick="openDetail(${m.id})">
    ${md}
    <div class="teams">
      <div class="team">${m.homeCrest?`<img src="${esc(m.homeCrest)}" alt="">`:''}<span>${esc(m.home)}</span></div>
      ${mid}
      <div class="team away">${m.awayCrest?`<img src="${esc(m.awayCrest)}" alt="">`:''}<span>${esc(m.away)}</span></div>
    </div>
    ${hint}
  </button>`;
}

const COUNTRY = {
  PL:'إنجلترا', ELC:'إنجلترا', SA:'إيطاليا', PD:'إسبانيا', BL1:'ألمانيا', FL1:'فرنسا',
  DED:'هولندا', PPL:'البرتغال', BSA:'البرازيل', CL:'أوروبا', EC:'أوروبا', WC:'العالم',
  EGY:'مصر', EGC:'مصر', CAFCL:'أفريقيا', CAFCC:'أفريقيا', AFCON:'أفريقيا',
  KSA:'السعودية', KSC:'السعودية', MAR:'المغرب', TUN:'تونس', ALG:'الجزائر', QAT:'قطر'
};
const COUNTRY_FLAG = {'إنجلترا':FLAG.PL,'إيطاليا':FLAG.SA,'إسبانيا':FLAG.PD,'ألمانيا':FLAG.BL1,'فرنسا':FLAG.FL1,
  'هولندا':FLAG.DED,'البرتغال':FLAG.PPL,'البرازيل':FLAG.BSA,'أوروبا':FLAG.CL,'العالم':FLAG.WC,
  'مصر':'\u{1F1EA}\u{1F1EC}','السعودية':'\u{1F1F8}\u{1F1E6}','المغرب':'\u{1F1F2}\u{1F1E6}','تونس':'\u{1F1F9}\u{1F1F3}','الجزائر':'\u{1F1E9}\u{1F1FF}','قطر':'\u{1F1F6}\u{1F1E6}','أفريقيا':'\u{1F30D}'};
const COUNTRY_ORDER = ['مصر','أفريقيا','السعودية','المغرب','تونس','الجزائر','قطر','إنجلترا','إسبانيا','إيطاليا','ألمانيا','فرنسا','البرتغال','هولندا','البرازيل','أوروبا','العالم'];
let VIEW = {country:null, comp:null};

function byCountry(){
  const out = {};
  DATA.matches.forEach(m => {
    const cn = COUNTRY[m.comp] || 'أخرى';
    const c = out[cn] = out[cn] || {name: cn, comps: {}, n: 0};
    const k = c.comps[m.comp] = c.comps[m.comp] || {code: m.comp, name: m.compAr, emblem: m.compEmblem, list: []};
    k.list.push(m); c.n++;
  });
  Object.values(out).forEach(c => Object.values(c.comps).forEach(k => k.list.sort((a,b)=> a.utc<b.utc?-1:1)));
  return out;
}
function setView(country, comp){ VIEW = {country, comp}; render(); window.scrollTo(0,0); }
function crumb(title, backFn){
  return `<div class="crumb"><button class="back" onclick="${backFn}">‹ رجوع</button><b>${title}</b></div>`;
}
function matchesHtml(list){
  const days = {};
  list.forEach(m => { (days[m.day] = days[m.day] || {label: m.dateLabel, list: []}).list.push(m); });
  return Object.keys(days).sort().map(k => `<div class="day">${arDate(k)}${days[k].label?' · '+esc(days[k].label):''}</div>` + days[k].list.map(card).join('')).join('');
}
function render(){
  const list = document.getElementById('list');
  document.getElementById('stamp').innerHTML = DATA.updated ? 'آخر تحديث ' + DATA.updated : '';
  if(!DATA.matches.length){ list.innerHTML = '<div class="empty">مفيش ماتشات في المدى ده.</div>'; return; }
  const all = byCountry();
  const names = COUNTRY_ORDER.filter(n => all[n]).concat(Object.keys(all).filter(n => !COUNTRY_ORDER.includes(n)));
  let html = '';
  if(!VIEW.country || !all[VIEW.country]){
    html = '<div class="day">اختار الدولة</div>' + names.map(n => {
      const c = all[n], t = Object.keys(c.comps).length;
      return `<button class="row" onclick="setView('${n}',null)"><span class="flag">${COUNTRY_FLAG[n]||''}</span><b>${esc(n)}</b><span class="cnt">${t>1?t+' بطولات · ':''}${c.n} ماتش</span><i>›</i></button>`;
    }).join('');
  } else {
    const c = all[VIEW.country], comps = Object.values(c.comps);
    if(VIEW.comp && c.comps[VIEW.comp]){
      const k = c.comps[VIEW.comp];
      const back = comps.length > 1 ? `setView('${VIEW.country}',null)` : 'setView(null,null)';
      html = crumb(`${COUNTRY_FLAG[VIEW.country]||''} ${esc(VIEW.country)} · ${esc(k.name)}`, back) + matchesHtml(k.list);
    } else if(comps.length === 1){
      const k = comps[0];
      html = crumb(`${COUNTRY_FLAG[VIEW.country]||''} ${esc(VIEW.country)} · ${esc(k.name)}`, 'setView(null,null)') + matchesHtml(k.list);
    } else {
      html = crumb(`${COUNTRY_FLAG[VIEW.country]||''} ${esc(VIEW.country)}`, 'setView(null,null)') + '<div class="day">اختار البطولة</div>' +
        comps.map(k => `<button class="row" onclick="setView('${VIEW.country}','${k.code}')">${k.emblem?`<img src="${esc(k.emblem)}" alt="">`:''}<b>${esc(k.name)}</b><span class="cnt">${k.list.length} ماتش</span><i>›</i></button>`).join('');
    }
  }
  list.innerHTML = html;
}

function bar(label, pct, col){
  return `<div class="pb"><span>${label}</span>
    <div class="pbar"><i style="width:${pct}%;background:${col}"></i></div>
    <b>${pct}%</b></div>`;
}

function openDetail(id){
  const m = DATA.matches.find(x => x.id === id);
  if(!m) return;
  document.getElementById('dtitle').textContent = m.home + ' × ' + m.away;
  const pre = m.pre || {}, t = pre.table || {}, f = pre.form || {}, r = pre.rest || {}, w = pre.weather || {}, p = pre.pred;
  const big = `<div class="big">
      <div class="line"><span>${esc(m.compAr)}${m.matchday?' · جولة '+m.matchday:''}</span><span>${esc(m.dateLabel)} · ${esc(m.cairo)}</span></div>
      <div class="names">
        <div><div class="n">${esc(m.home)}</div></div>
        <div class="s" dir="ltr">${m.score ? m.score[0]+' - '+m.score[1] : '×'}</div>
        <div><div class="n">${esc(m.away)}</div></div>
      </div>
    </div>`;

  let pred = '';
  const upcoming = m.status === 'SCHEDULED' || m.status === 'TIMED';
  if(!p && upcoming && !m.pending && !m.basic){
    pred = `<div class="sec"><h3>التوقعات</h3>
      <p>التوقعات تنزل قبل الماتش بـ6 ساعات${pre.predAtCairo?'، يعني الساعة '+esc(pre.predAtCairo):''}.</p>
      <div class="note">ساعتها بتتحسب من الترتيب والفورمة والراحة والجو، وبتتحدث كل ما البيانات تتغير.</div>
    </div>`;
  }
  if(p){
    pred = `<div class="sec"><h3>تقدير من الأرقام</h3>
      <div class="two">
        <div class="mini"><div class="t">أهداف متوقعة (تقدير)</div><div class="v" dir="ltr">${p.xgHome} - ${p.xgAway}</div>
          <div class="f">${esc(m.home)} ${p.xgHome} · ${esc(m.away)} ${p.xgAway}</div></div>
        <div class="mini"><div class="t">الرميات الركنية</div><div class="v">غير متوفر</div>
          <div class="f">مش موجودة في البيانات المجانية</div></div>
      </div>
      <div class="probs">
        ${bar('فوز ' + esc(m.home), p.pH, '#22c55e')}
        ${bar('تعادل', p.pD, '#64748b')}
        ${bar('فوز ' + esc(m.away), p.pA, '#38bdf8')}
      </div>
      <div class="note">الحساب من الأهداف المسجلة والمستقبلة في الدوري، والفورمة، والراحة، والجو. تقدير تقريبي، ومش نصيحة للمراهنة.</div>
    </div>`;
  }

  let table = '';
  if(t.home && t.away){
    table = `<div class="sec"><h3>الترتيب</h3><div class="two">
      <div class="mini"><div class="t">${esc(m.home)}</div><div class="v">${t.home.pos} · ${t.home.pts} نقطة</div>
        <div class="f">${t.home.p} ماتش · ${t.home.gf}-${t.home.ga}</div></div>
      <div class="mini"><div class="t">${esc(m.away)}</div><div class="v">${t.away.pos} · ${t.away.pts} نقطة</div>
        <div class="f">${t.away.p} ماتش · ${t.away.gf}-${t.away.ga}</div></div>
    </div></div>`;
  }
  let form = '';
  if(f.home || f.away){
    form = `<div class="sec"><h3>آخر 5 ماتشات</h3>
      <p style="margin-bottom:8px">${esc(m.home)} &nbsp;${formChips(f.home)}</p>
      <p>${esc(m.away)} &nbsp;${formChips(f.away)}</p></div>`;
  }
  let conds = '';
  const bits = [];
  if(r.home != null && r.away != null) bits.push(`الراحة: ${esc(m.home)} ${r.home} يوم · ${esc(m.away)} ${r.away} يوم`);
  if(w.desc) bits.push(`الجو: ${w.temp}° · ${esc(w.desc)}`);
  if(bits.length) conds = `<div class="sec"><h3>ظروف الماتش</h3><p>${bits.join('\n')}</p></div>`;

  const body = (m.text || '').replace(/^القراءة:\s*/, '');
  const text = body ? `<div class="sec"><h3>القراءة</h3><p>${esc(body)}</p></div>` : '';
  const note = m.basic ? `<div class="note">البطولة دي بياناتها (المواعيد والنتايج) من مصدر مجاني تاني، فمفيش ترتيب ولا فورمة ولا توقعات ليها. النتيجة بتتحدث كل ساعة تقريبًا وممكن تتأخر عن البث.</div>` : `<div class="note">الغيابات والإصابات: غير متوفرة من مصدر مجاني موثوق، فمش مكتوبة هنا. الأرقام كلها من بيانات الماتش والدوري.</div>`;

  document.getElementById('dbody').innerHTML = big + pred + table + form + conds + text + note;
  document.getElementById('detail').classList.add('open');
  document.getElementById('detail').scrollTop = 0;
}
function closeDetail(){ document.getElementById('detail').classList.remove('open'); }

let deferredPrompt = null;
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault(); deferredPrompt = e;
  const b = document.getElementById('install'); if(b) b.hidden = false;
});
window.addEventListener('appinstalled', () => {
  const b = document.getElementById('install'); if(b) b.hidden = true;
});
document.getElementById('install').addEventListener('click', async () => {
  if(!deferredPrompt) return;
  deferredPrompt.prompt();
  try { await deferredPrompt.userChoice; } catch(e){}
  deferredPrompt = null;
  document.getElementById('install').hidden = true;
});

if('serviceWorker' in navigator){
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(()=>{}));
}

fetch('data.json?t=' + Date.now()).then(r => r.json()).then(d => { DATA = d; render(); })
  .catch(e => { document.getElementById('list').innerHTML = '<div class="empty">مش قادر أحمّل البيانات. جرّب تحديث الصفحة.</div>'; });
