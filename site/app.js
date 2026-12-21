'use strict';
const $ = selector => document.querySelector(selector);
const paths = {
  Authentication: 'M14 7a5 5 0 1 0-2 6l4 4v3h4v-4l-6-6zM7 8h1',
  Media: 'M3 4h18v16H3zM3 17l5-5 4 4 4-6 5 6M8 8h1',
  'Public APIs': 'M9 3H5v18h4M15 3h4v18h-4M9 12h6',
  CMS: 'M4 3h16v18H4zM8 7h8M8 11h8M8 15h4',
  Automation: 'M4 8h12l-3-3m3 3-3 3M20 16H8l3-3m-3 3 3 3',
  Notifications: 'M4 18h16l-2-4V9a6 6 0 1 0-12 0v5zM10 21h4',
  Testing: 'M5 3h14v18H5zM8 12l3 3 5-6',
  'CI/CD': 'M4 3v18M4 13c10 0 14-2 14-9M2 4h4M2 20h4M16 4h4',
  'Domains & DNS': 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M3 12h18M12 3q-8 9 0 18 8-9 0-18z',
  Security: 'M12 2 3 6v5q1 7 9 11 8-4 9-11V6zM8 12l3 3 5-6',
  Productivity: 'M3 6h18v15H3zM8 3v6M16 3v6M3 11h18',
  Search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  'Game dev': 'M7 6h10q4 0 5 11 0 5-6-1H8q-6 6-6 1Q3 6 7 6zM6 11h4M8 9v4M16 10h.1M18 12h.1',
  brand: 'M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
  bookmark: 'M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1z',
  plus: 'M5 12h14M12 5v14', external: 'M6 18 18 6M7 6h11v11',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  sort: 'M3 6h18M3 12h13M3 18h8', down: 'm6 9 6 6 6-6',
  tune: 'M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zM13 15h4v4h-4z',
  download: 'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  Hosting: 'M7 18a5 5 0 1 1 0-10 6 6 0 0 1 12 2 4 4 0 0 1 0 8z',
  Databases: 'M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0',
  Compute: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m14 0h3M2 15h3m14 0h3',
  'AI & ML': 'm10 4 2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 2v6m-3-3h6M19 17v5m-2.5-2.5h5',
  'Dev tools': 'm7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16',
  Email: 'M3 5h18v14H3zM3 6l9 7 9-7', Monitoring: 'M2 12h5l3-9 4 18 3-9h5',
  Design: 'm4 4 13 3 4 9-5 5-9-4zM4 4l8 8m-1 1a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
  Storage: 'M3 4h18v6H3zM3 14h18v6H3zM6 7h1m-1 10h1',
  Networking: 'M12 7V3m0 4 8 12H4zM4 17v4m16-4v4',
  Learning: 'M2 5q5-2 10 1 5-3 10-1v14q-5-2-10 1-5-3-10-1zM12 6v14',
  limit: 'M3 18a10 10 0 1 1 18 0H3zm9-4 5-5',
};
function icon(name) {
  if (name === 'github') return '<img width="18" height="18" src="assets/github.svg" style="filter:invert(1)" alt="">';
  return `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${name === 'brand' ? 2.5 : 1.7}" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name] || paths['AI & ML']}"/></svg>`;
}
document.querySelectorAll('[data-i]').forEach(el => el.innerHTML = icon(el.dataset.i));
function el(tag, cls, text) {
  const node = document.createElement(tag);
  node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}
const key = `saved:${document.body.dataset.brand}`;
let saved = new Set();
try { saved = new Set(JSON.parse(localStorage.getItem(key) || '[]')); } catch {}
let data, category = '', onlySaved = false;
const sort = $('#order'), query = $('#query'), grid = $('#grid');
const filters = {
  'No credit card': r => r.card === 'No',
  'Known card policy': r => r.card !== 'Unknown',
  'Open source': r => r.model === 'Open source',
  'Hosted free tier': r => r.model === 'Hosted',
  'Self-hosted': r => r.limit.startsWith('Self-hosted'),
  'Added this week': r => (Date.now() - Date.parse(r.added)) < 7 * 86400000,
  'Link reachable': r => r.status >= 200 && r.status < 300,
  'Needs review': r => [404, 410].includes(r.status),
};
for (const label of Object.keys(filters)) {
  const opt = el('label', '', label), box = el('input', '');
  box.type = 'checkbox'; box.value = label; box.onchange = render;
  opt.prepend(box); $('#options').append(opt);
}
const selection = new Set();
function updateSelection() {
  $('#shortlist').hidden = !selection.size;
  $('#selection').textContent = `${selection.size} / 3 selected`;
  $('#compare').disabled = selection.size < 2;
  for (const b of document.querySelectorAll('.choose')) {
    const chosen = selection.has(b.dataset.name);
    b.disabled = !chosen && selection.size === 3;
    b.setAttribute('aria-pressed', chosen);
    b.textContent = chosen ? '✓ Selected' : '+ Compare';
  }
}
$('#clear').onclick = () => { selection.clear(); updateSelection(); };
$('#compare').onclick = () => {
  const modal = $('dialog'), title = el('h2', '', 'Compare tools');
  title.id = 'detail-title';
  const tools = data.items.filter(r => selection.has(r.name));
  const table = el('table','');
  for (const [key, label] of Object.entries({name:'Tool', category:'Category', limit:'Free limit', card:'Credit card', model:'Type', description:'Best for', reviewed:'Reviewed', url:'Source'})) {
    const row = table.insertRow(); row.append(el('th','',label));
    for (const r of tools) {
      const cell = row.insertCell();
      if (key === 'url') {
        const a = el('a','','Official page ↗'); a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; cell.append(a);
      } else cell.textContent = r[key];
    }
  }
  const scroller = el('div','scroll'); scroller.append(table);
  $('#detail').replaceChildren(title, scroller);
  modal.classList.add('wide'); modal.showModal();
};
$('dialog').onclose = () => $('dialog').classList.remove('wide');
function logo(r) {
  const box = el('div', 'logo');
  box.style.setProperty('--logo', `#${r.color}`);
  if (r.icon) {
    box.style.setProperty('--icon', `url(assets/${r.icon}.svg)`);
    box.append(el('span', ''));
  } else box.textContent = r.name[0];
  return box;
}
function details(r) {
  const title = el('h2', '', r.name), facts = el('dl', ''), link = el('a', 'primary', 'View official source ↗');
  title.id = 'detail-title'; link.href = r.url; link.target = '_blank'; link.rel = 'noopener';
  const status = !r.checked ? 'Not checked' : r.status >= 200 && r.status < 300 ? 'Reachable' : [404,410].includes(r.status) ? 'Missing · needs review' : 'Unconfirmed';
  for (const [k,v] of Object.entries({'Free limit':r.limit, 'Card':r.card, 'Type':r.model, 'Reviewed':r.reviewed, 'Link check':`${status} ${r.checked || ''}`, 'Added':r.added})) {
    facts.append(el('dt', '', k), el('dd', '', v));
  }
  $('#detail').replaceChildren(logo(r), title, el('p', '', r.description), facts, link);
  $('dialog').showModal();
}
function card(r) {
  const article = el('article',''), top = el('div','cardtop'), save = el('button','save');
  save.innerHTML = icon('bookmark');
  save.setAttribute('aria-label', `Save ${r.name}`);
  save.setAttribute('aria-pressed', saved.has(r.name));
  save.onclick = () => {
    if (saved.has(r.name)) saved.delete(r.name); else saved.add(r.name);
    try { localStorage.setItem(key, JSON.stringify([...saved])); } catch {}
    if (onlySaved) render();
    else { save.setAttribute('aria-pressed', saved.has(r.name)); $('#saved small').textContent = saved.size; }
  };
  top.append(logo(r), el('span','tag',r.category), save);
  const title = el('button', 'title', r.name), limit = el('div','limit', r.limit);
  title.insertAdjacentHTML('beforeend', icon('external')); title.onclick = () => details(r);
  limit.insertAdjacentHTML('afterbegin', icon('limit'));
  const bar = el('div','cardbar'), choose = el('button','choose');
  choose.dataset.name = r.name;
  choose.setAttribute('aria-label', `Compare ${r.name}`);
  choose.onclick = () => {
    if (selection.has(r.name)) selection.delete(r.name); else if (selection.size < 3) selection.add(r.name);
    updateSelection();
  };
  const label = r.card === 'Required' ? 'Card required' : r.card === 'No' ? 'No card' : 'Card unknown';
  const kind = r.limit.startsWith('Self-hosted') ? 'Self-hosted' : r.model;
  bar.append(el('span','',`${kind} · ${label}`), choose);
  article.append(top, title, el('p','',r.description), limit, bar);
  return article;
}
function render() {
  if (!data) return;
  const terms = query.value.toLowerCase().trim().split(/\s+/);
  const active = [...document.querySelectorAll('#options :checked')].map(box => filters[box.value]);
  $('#options input[value="Hosted free tier"]').disabled = !!$('#options input[value="Self-hosted"]:checked, #options input[value="Open source"]:checked');
  for (const box of document.querySelectorAll('#options input[value="Self-hosted"],#options input[value="Open source"]')) box.disabled = !!$('#options input[value="Hosted free tier"]:checked');
  $('#filters').classList.toggle('applied', !!active.length);
  $('#saved small').textContent = saved.size;
  $('#saved').classList.toggle('active', onlySaved);
  $('#explore').classList.toggle('active', !onlySaved);
  const rows = data.items.filter(r => (!onlySaved || saved.has(r.name)) && active.every(fn => fn(r)) &&
    terms.every(t => [r.name,r.category,r.description,r.limit,r.model,r.url].join(' ').toLowerCase().includes(t)));
  const cats = [...new Set(data.items.map(r => r.category))];
  const catsEl = $('#categories');
  if (!catsEl.children.length) {
    for (const name of ['', ...cats]) {
      const button = el('button','', name || 'All tools');
      button.insertAdjacentHTML('afterbegin', icon(name || 'grid'));
      button.append(el('small','')); button.dataset.category = name;
      button.onclick = () => { category = name; render(); };
      catsEl.append(button);
    }
  }
  for (const button of catsEl.children) {
    const name = button.dataset.category;
    button.querySelector('small').textContent = name ? rows.filter(r => r.category === name).length : rows.length;
    button.classList.toggle('selected', category === name);
    button.setAttribute('aria-pressed', category === name);
  }
  const visible = rows.filter(r => !category || r.category === category);
  if (sort.value === 'Name A–Z') visible.sort((a,b) => a.name.localeCompare(b.name));
  if (sort.value === 'Newest') visible.sort((a,b) => b.added.localeCompare(a.added));
  if (sort.value === 'Last reviewed') visible.sort((a,b) => b.reviewed.localeCompare(a.reviewed));
  $('#heading').textContent = category || (onlySaved ? 'Saved tools' : 'All tools');
  $('#count').textContent = visible.length;
  $('#empty').hidden = !!visible.length;
  grid.replaceChildren(...visible.map(card));
  updateSelection();
}
$('#filters').onclick = () => {
  $('#options').hidden = !$('#options').hidden;
  $('#filters').setAttribute('aria-expanded', !$('#options').hidden);
};
function reset(showSaved) {
  onlySaved = showSaved; category = ''; query.value = ''; sort.selectedIndex = 0;
  document.querySelectorAll('#options input').forEach(box => box.checked = false);
  render();
}
$('#saved').onclick = () => reset(true);
$('#explore').onclick = $('#reset').onclick = () => reset(false);
query.oninput = sort.onchange = render;
document.addEventListener('keydown', e => {
  if (e.key === '/' && !e.ctrlKey && !e.metaKey && !$('dialog').open && document.activeElement !== query) {
    e.preventDefault(); query.focus();
  }
});
fetch('resources.json').then(r => r.json()).then(result => {
  data = result;
  saved = new Set(data.items.filter(r => saved.has(r.name)).map(r => r.name));
  $('#freshness').textContent = `Updated ${data.date} UTC · Limits reviewed manually · Links checked daily`;
  if (data.removed.length) {
    const archive = el('details',''); archive.append(el('summary','','Removed listings'));
    data.removed.forEach(r => archive.append(el('p','',`${r.name} · ${r.removed}`)));
    $('main').append(archive);
  }
  render();
}).catch(() => grid.textContent = 'Could not load tools. Reload the page or download the CSV.');
