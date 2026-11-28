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

function card(m){
  const mid = m.score ? `<div class="mid score" dir="ltr">${m.score[0]} - ${m.score[1]}</div>`
    : `<div class="mid ${m.status==='IN_PLAY'?'live':''}">${m.status==='IN_PLAY'?'مباشر':esc(m.cairo)}</div>`;
  return `<button class="card" onclick="openDetail(${m.id})">
    <div class="comp"><b>${esc(m.compAr)}</b><span>${esc(m.dateLabel)}${m.matchday?' · جولة '+m.matchday:''}</span></div>
    <div class="teams">
      <div class="team">${m.homeCrest?`<img src="${esc(m.homeCrest)}" alt="">`:''}<span>${esc(m.home)}</span></div>
      ${mid}
      <div class="team away">${m.awayCrest?`<img src="${esc(m.awayCrest)}" alt="">`:''}<span>${esc(m.away)}</span></div>
    </div>
  </button>`;
}

function render(){
  const list = document.getElementById('list');
  document.getElementById('stamp').innerHTML = DATA.updated ? 'آخر تحديث <span dir="ltr">' + DATA.updated + '</span>' : '';
  if(!DATA.matches.length){ list.innerHTML = '<div class="empty">مفيش ماتشات في المدى ده.</div>'; return; }
  const groups = {};
  DATA.matches.forEach(m => { (groups[m.dateLabel] = groups[m.dateLabel] || []).push(m); });
  let html = '';
  Object.keys(groups).forEach(k => {
    html += `<div class="day">${esc(k)}</div>` + groups[k].map(card).join('');
  });
  list.innerHTML = html;
}

function openDetail(id){
  const m = DATA.matches.find(x => x.id === id);
  if(!m) return;
  document.getElementById('dtitle').textContent = m.home + ' × ' + m.away;
  const pre = m.pre || {}, t = pre.table || {}, f = pre.form || {}, r = pre.rest || {}, w = pre.weather || {};
  const big = `<div class="big">
      <div class="line"><span>${esc(m.compAr)}${m.matchday?' · جولة '+m.matchday:''}</span><span>${esc(m.dateLabel)} · ${esc(m.cairo)}</span></div>
      <div class="names">
        <div><div class="n">${esc(m.home)}</div></div>
        <div class="s" dir="ltr">${m.score ? m.score[0]+' - '+m.score[1] : 'VS'}</div>
        <div><div class="n">${esc(m.away)}</div></div>
      </div>
      ${m.venue?`<div class="line" style="margin:10px 0 0;justify-content:center">${esc(m.venue)}</div>`:''}
    </div>`;

  let table = '';
  if(t.home && t.away){
    table = `<div class="sec"><h3>الترتيب</h3><div class="two">
      <div class="mini"><div class="t">${esc(m.home)}</div><div class="v" dir="rtl">${t.home.pos} · ${t.home.pts} نقطة</div>
        <div class="f">${t.home.p} ماتش · ${t.home.gf}-${t.home.ga}</div></div>
      <div class="mini"><div class="t">${esc(m.away)}</div><div class="v" dir="rtl">${t.away.pos} · ${t.away.pts} نقطة</div>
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
  const text = `<div class="sec"><h3>القراءة</h3><p>${esc(body)}</p></div>`;
  const note = `<div class="note">الغيابات والإصابات: غير متوفرة من مصدر مجاني موثوق، فمش مكتوبة هنا. الأرقام كلها من بيانات الماتش نفسها.</div>`;

  document.getElementById('dbody').innerHTML = big + table + form + conds + text + note;
  document.getElementById('detail').classList.add('open');
  document.getElementById('detail').scrollTop = 0;
}
function closeDetail(){ document.getElementById('detail').classList.remove('open'); }

fetch('data.json?t=' + Date.now()).then(r => r.json()).then(d => { DATA = d; render(); })
  .catch(e => { document.getElementById('list').innerHTML = '<div class="empty">مش قادر أحمّل البيانات. جرّب تحديث الصفحة.</div>'; });
