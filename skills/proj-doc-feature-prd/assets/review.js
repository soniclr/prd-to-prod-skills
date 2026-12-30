(() => {
  'use strict';
  const one = (sel, root = document) => root.querySelector(sel);
  const all = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const menu = one('#menu'), rail = one('#rail'), expand = one('#expand');
  const nav = all('nav a');
  const targets = nav.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  function showMenu(on) {
    menu.setAttribute('aria-expanded', String(on));
    rail.classList.toggle('visible', on);
  }
  menu.onclick = () => showMenu(!rail.classList.contains('visible'));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && rail.classList.contains('visible')) {
      showMenu(false); menu.focus();
    }
  });
  const folds = all('main details');
  function sync() {
    expand.hidden = !folds.length;
    expand.textContent = folds.every(d => d.open) ? '收起细节' : '展开细节';
  }
  function follow() {
    let index = 0;
    targets.forEach((el, i) => { if (el && el.getBoundingClientRect().top < 134) index = i; });
    const total = document.documentElement.scrollHeight - innerHeight;
    if (total > 0 && scrollY >= total - 2) index = nav.length - 1;
    one('#track').style.width = Math.max(0, Math.min(100, scrollY * 100 / Math.max(1, total))) + '%';
    if (!nav[index].hasAttribute('aria-current')) {
      nav.forEach(a => a.removeAttribute('aria-current'));
      const link = nav[index];
      link.setAttribute('aria-current', 'location');
      const r = link.getBoundingClientRect(), view = rail.getBoundingClientRect();
      if (r.top < view.top || r.bottom > view.bottom) rail.scrollTop += r.top - view.top - rail.clientHeight / 2;
    }
  }
  folds.forEach(d => d.addEventListener('toggle', () => {sync(); follow();}));
  expand.onclick = () => {
    const anchor = targets[nav.findIndex(a => a.hasAttribute('aria-current'))] || targets[0];
    const y = anchor.getBoundingClientRect().top;
    const open = folds.some(d => !d.open);
    folds.forEach(d => d.open = open);
    window.scrollBy(0, anchor.getBoundingClientRect().top - y);
    sync(); follow();
  };
  function reveal(hash) {
    if (!hash || hash === '#') return;
    let id;
    try {id = decodeURIComponent(hash.slice(1));} catch {return;}
    const target = document.getElementById(id);
    if (!target) return;
    for (let el = target; el; el = el.parentElement) {
      if (el.tagName === 'DETAILS') el.open = true;
    }
    if (target.matches('tr[hidden]')) {
      const box = target.closest('table').previousElementSibling;
      const field = one('input', box);
      field.value = ''; field.dispatchEvent(new Event('input'));
    }
    target.scrollIntoView({block:'start'});
    follow();
  }
  document.addEventListener('click', e => {
    const link = e.target.closest('a[href^="#"]');
    if (!menu.contains(e.target) && (!rail.contains(e.target) || link)) showMenu(false);
    if (link && link.hash === location.hash) reveal(location.hash);
  });
  addEventListener('hashchange', () => reveal(location.hash));
  addEventListener('scroll', follow, {passive:true});
  addEventListener('resize', follow);
  for (const sim of all('.sim')) {
    const tabs = all('.switch button', sim), panes = all('.shot', sim), role = one('select', sim);
    function showResult(pane, done) {
      one('.feedback', pane).hidden = !done;
      const next = one('.choices', pane);
      if (next) next.hidden = !done;
      one('.do', pane).disabled = done;
      all('dd span', pane).forEach(el => el.hidden = done);
      all('dd strong', pane).forEach(el => el.hidden = !done);
    }
    function activate(idx) {
      tabs.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
      panes.forEach((pane, i) => {
        pane.hidden = i !== idx;
        showResult(pane, false);
      });
    }
    tabs.forEach((b, i) => b.onclick = () => activate(i));
    if (role) role.onchange = () => {
      tabs.forEach((tab, i) => {
        tab.hidden = !!role.value && one('.screenbar b', panes[i]).textContent !== role.value;
      });
      activate(tabs.findIndex(tab => !tab.hidden));
    };
    function jump(i) {
      if (role && role.value && tabs[i].hidden) {
        role.value = '';
        tabs.forEach(tab => tab.hidden = false);
      }
      activate(i);
      (tabs[i] || one('.do', panes[i])).focus({preventScroll:true});
      sim.scrollIntoView({block:'start'});
    }
    all('[data-next]', sim).forEach(b => b.onclick = () => jump(Number(b.dataset.next)));
    if (sim.id === 'play') all('[data-replay]').forEach(a => a.onclick = () => jump(Number(a.dataset.replay)));
    for (const pane of panes) {
      const act = one('.do', pane), reset = one('.reset', pane);
      act.onclick = () => {
        showResult(pane, true);
        reset.focus({preventScroll:true});
      };
      reset.onclick = () => {showResult(pane, false); act.focus({preventScroll:true});};
    }
  }
  const dialog = one('dialog');
  all('.zoom').forEach(btn => btn.onclick = () => {
    one('div', dialog).replaceChildren(one('ol', btn.closest('.process')).cloneNode(true));
    dialog.showModal();
  });
  dialog.addEventListener('click', e => {if (e.target === dialog) dialog.close();});
  all('.search').forEach(box => {
    const input = one('input', box), rows = all('tbody tr', box.nextElementSibling);
    const keywords = rows.map(r => (r.textContent + ' ' + r.dataset.topics).toLowerCase());
    input.oninput = () => {
      const q = input.value.trim().toLowerCase();
      rows.forEach((r,i) => r.hidden = !keywords[i].includes(q));
      const n = rows.filter(r=>!r.hidden).length;
      one('output', box).textContent = n ? n + ' / ' + rows.length + ' 条' : '无匹配，试试其他词';
    };
    input.oninput();
  });
  for (const box of all('.calculator')) {
    const fields = all('input',box), out = all('output',box);
    function update() {
      if (!fields.every(i=>i.validity.valid)) {
        out.forEach(o=>o.textContent = '请检查输入');return;
      }
      const [vol,min,hour,ratio,fee,monthly] = fields.map(i=>i.valueAsNumber);
      const gain = vol * min / 60 * hour * 12 * ratio / 100;
      const cost = fee + monthly * 12;
      [gain,cost,gain-cost].forEach((n,i)=>out[i].textContent = n.toLocaleString('zh-CN',{maximumFractionDigits:2}) + ' 元');
      out[3].textContent = cost ? ((gain-cost)*100/cost).toFixed(1)+'%' : '成本为零，不计算';
    }
    fields.forEach(i=>i.addEventListener('input',update));
    all('[data-scale]',box).forEach(b=>b.onclick=()=>{
      const k=Number(b.dataset.scale);
      if (k === 1) fields.forEach(i=>i.value=i.defaultValue);
      else fields[0].value = Number(fields[0].defaultValue) * k;
      update();
    });
    update();
  }
  sync(); follow(); reveal(location.hash);
})();
