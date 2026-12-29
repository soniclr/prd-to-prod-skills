(() => {
  const id = name => document.getElementById(name);
  const menu = id('menuButton'), aside = id('left'), expand = id('expand');
  const links = [...aside.querySelectorAll('nav a')];
  const folds = [...document.querySelectorAll('main details')];
  const targets = links.map(a => id(decodeURIComponent(a.hash.slice(1))));
  function menuState(open) {
    aside.classList.toggle('show', open);
    menu.setAttribute('aria-expanded', String(open));
  }
  function jump() {
    let node;
    try { node = id(decodeURIComponent(location.hash.slice(1))); } catch { return; }
    if (!node) return;
    if (node.matches('tr[hidden]')) {
      const search = node.closest('table')?.previousElementSibling?.querySelector('input[type=search]');
      if (search) {
        search.value = '';
        search.dispatchEvent(new Event('input'));
      }
    }
    for (let el = node; el; el = el.parentElement) {
      if (el.tagName === 'DETAILS') el.open = true;
    }
    requestAnimationFrame(() => node.scrollIntoView());
  }
  function track() {
    let current = 0;
    targets.forEach((node, i) => { if (node.getBoundingClientRect().top <= 140) current = i; });
    if (window.scrollY > 0 && window.scrollY + innerHeight >= document.documentElement.scrollHeight - 1) {
      current = links.length - 1;
    }
    links.forEach((a,i) => i === current ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'));
  }
  function updateLabel() {
    expand.textContent = folds.every(d => d.open) ? '收起全部细节' : '展开全部细节';
  }
  menu.addEventListener('click', () => menuState(!aside.classList.contains('show')));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && aside.classList.contains('show')) { menuState(false); menu.focus(); }
  });
  document.addEventListener('click', e => {
    if (menu.contains(e.target)) return;
    const link = e.target.closest('a');
    if (link || !aside.contains(e.target)) menuState(false);
    if (link && link.hash && link.hash === location.hash) jump();
  });
  expand.hidden = !folds.length;
  expand.addEventListener('click', () => {
    const open = !folds.every(d => d.open);
    const section = targets[links.findIndex(a => a.hasAttribute('aria-current'))] || targets[0];
    const top = section.getBoundingClientRect().top;
    folds.forEach(d => d.open = open);
    scrollBy(0,section.getBoundingClientRect().top - top);
    menuState(false); updateLabel(); track();
  });
  folds.forEach(d => d.addEventListener('toggle', () => { updateLabel(); track(); }));

  // The Markdown table is the only copy of the scenario data.
  for (const table of document.querySelectorAll('main table')) {
    const rows = [...table.tBodies].flatMap(group => [...group.rows]);
    if (table.hasAttribute('data-cases')) {
      const box = document.createElement('div'), bar = document.createElement('div');
      const output = document.createElement('div');
      output.className = 'sr-only';
      output.setAttribute('aria-live', 'polite');
      box.className = 'case-widget'; bar.className = 'switches';
      bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', '切换示例场景');
      table.before(box); box.append(bar, table, output);
      const titles = rows.map(r => r.cells[0].textContent.trim());
      const buttons = [...titles, '对照全表'].map((label,i) => {
        const button = document.createElement('button');
        button.textContent = label;
        button.addEventListener('click', () => select(i));
        bar.append(button);
        return button;
      });
      function select(index) {
        buttons.forEach((b,i) => b.setAttribute('aria-pressed', String(index === i)));
        rows.forEach((r,i) => r.hidden = index < rows.length && index !== i);
        output.textContent = rows[index]?.textContent || '已显示所有场景';
      }
      select(rows.length);
    } else if (rows.length >= 9) {
      const filter = document.createElement('div'), input = document.createElement('input');
      const count = document.createElement('span');
      filter.className = 'filter'; input.type = 'search';
      input.placeholder = '筛选表格内容'; input.setAttribute('aria-label', input.placeholder);
      count.setAttribute('aria-live', 'polite');
      filter.append(input, count); table.before(filter);
      function apply() {
        const query = input.value.trim().toLowerCase();
        rows.forEach(row => row.hidden = !row.textContent.toLowerCase().includes(query));
        count.textContent = '显示 ' + rows.filter(r=>!r.hidden).length + ' / ' + rows.length + ' 项';
      }
      input.addEventListener('input', apply); apply();
    }
  }
  let hidden = [], closed = [];
  addEventListener('beforeprint', () => {
    closed = folds.filter(d => !d.open);
    hidden = [...document.querySelectorAll('main tr[hidden]')];
    closed.forEach(d => d.open = true); hidden.forEach(row => row.hidden = false);
  });
  addEventListener('afterprint', () => {
    closed.forEach(d => d.open = false); hidden.forEach(row => row.hidden = true);
  });
  document.documentElement.classList.add('js');
  updateLabel(); jump(); track();
  addEventListener('hashchange', jump);
  addEventListener('load', jump, {once:true});
  addEventListener('scroll', track, {passive:true});
  addEventListener('resize', track);
})();
