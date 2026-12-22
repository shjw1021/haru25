/* 해설 시트를 '해설 · 예문 · 유의어 · 반의어 …' 칸으로 나눠 한 번에 하나씩 보여 준다 (테마와 함께 주입) */
(function(){
  const SHEETS = '#fb, .panel:not([hidden]) .qcard .explain';
  const label = el => {
    if (el.classList.contains('exl')) return '예문';
    if (el.classList.contains('dr-g')) { const w = (el.textContent.trim().split(/\s+/)[0] || '연습').replace(/[·]/g, ''); return w === '관련' ? '관련어' : w; }
    return '해설';
  };
  function build(sheet){
    // 칸 나누기: .dr 안의 묶음은 하나씩, .exl은 예문, 나머지는 해설 한 칸으로
    const secs = []; const add = (name, node) => { let s = secs.find(x => x.name === name && name === '해설'); if (!s) { s = { name, nodes:[] }; secs.push(s); } s.nodes.push(node); };
    const walk = parent => [...parent.children].forEach(c => {
      if (c.classList.contains('pg-bar') || c.classList.contains('row') && c.querySelector('#next')) return;
      if (c.classList.contains('dr')) { [...c.children].forEach(g => { if (g.classList.contains('dr-g')) add(label(g), g); }); return; }
      if (c.classList.contains('dr-top')) return;
      add(label(c), c);
    });
    walk(sheet);
    if (secs.length < 2) return;
    sheet.dataset.pg = '1';
    const bar = document.createElement('div'); bar.className = 'pg-bar';
    bar.innerHTML = '<div class="pg-tabs">' + secs.map((s, i) => '<button type="button" data-i="' + i + '">' + s.name + '</button>').join('') + '</div><button type="button" class="pg-next" aria-label="다음 칸">▶</button>';
    sheet.prepend(bar);
    let cur = 0;
    const show = i => {
      cur = Math.max(0, Math.min(secs.length - 1, i));
      secs.forEach((s, k) => s.nodes.forEach(n => n.classList.toggle('pg-off', k !== cur)));
      bar.querySelectorAll('.pg-tabs button').forEach((b, k) => b.setAttribute('aria-pressed', String(k === cur)));
      const nx = bar.querySelector('.pg-next'); nx.hidden = cur >= secs.length - 1; nx.textContent = cur < secs.length - 1 ? secs[cur + 1].name + ' ▶' : '';
      sheet.scrollTop = 0;
    };
    bar.querySelectorAll('.pg-tabs button').forEach(b => b.onclick = () => show(+b.dataset.i));
    bar.querySelector('.pg-next').onclick = () => show(cur + 1);
    let x0 = null;
    sheet.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive:true });
    sheet.addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 60) show(cur + (dx < 0 ? 1 : -1)); }, { passive:true });
    sheet._pg = { next: () => { if (cur < secs.length - 1) { show(cur + 1); return true; } return false; } };
    show(0);
  }
  const scan = () => document.querySelectorAll(SHEETS).forEach(s => {
    const open = s.id === 'fb' ? s.children.length > 0 : !s.hidden;
    if (open && !s.querySelector(':scope > .pg-bar') && s.getClientRects().length) build(s);
  });
  new MutationObserver(() => requestAnimationFrame(scan)).observe(document.body, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] });
  // Enter: 입력칸 밖에서 누르면 다음 칸 먼저, 마지막 칸이면 원래대로 다음 문제
  document.addEventListener('keydown', e => {
    if (e.key !== 'Enter' || e.isComposing) return;
    const t = e.target; if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return;
    const s = [...document.querySelectorAll(SHEETS)].find(x => x._pg && (x.id === 'fb' ? x.children.length : !x.hidden));
    if (s && s._pg.next()) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
})();
