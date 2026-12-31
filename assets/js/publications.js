(() => {
  const form = document.querySelector('#paper-filters');
  const {query, year, journalRanks} = form.elements;
  const rankings = document.querySelectorAll('[data-journal-ranks]');
  const types = [...form.querySelectorAll('.filter-types button')];
  const status = document.querySelector('#paper-results');
  const normalize = text => text.toLowerCase().replace(/[-‐‑–*]/g, ' ').replace(/\s+/g, ' ').trim();
  const groups = [...document.querySelectorAll('.catalog')];
  let category = '';

  function addOption(select, value, en, zh) {
    const option = new Option(en, value);
    option.dataset.enLabel = en;
    option.dataset.zhLabel = zh;
    select.add(option);
  }

  const papers = [...document.querySelectorAll('.papers > li')].map(row => {
    const title = normalize(row.querySelector('h3').textContent);
    const text = normalize([title, row.querySelector('p')?.textContent,
      row.querySelector('.citation').textContent, row.dataset.series].join(' '));
    return {row, text, group: row.closest('.catalog').id};
  });

  const years = [...new Set(papers.map(p => p.row.dataset.year))].sort((a,b) => Number(b) - Number(a));
  for (const value of years) {
    if (value === 'early access') addOption(year, value, 'Early access', '在线发表');
    else year.add(new Option(value, value));
  }
  function translate() {
    const zh = document.documentElement.lang === 'zh-CN';
    document.querySelectorAll('[data-en-label]').forEach(el => {
      el.textContent = zh ? el.dataset.zhLabel : el.dataset.enLabel;
    });
  }
  new MutationObserver(translate).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  translate();

  function filter() {
    for (const rank of rankings) rank.hidden = !journalRanks.checked;
    const words = normalize(query.value).split(' ');
    const counts = {'': 0};
    for (const group of groups) counts[group.id] = 0;
    for (const {row, text, group} of papers) {
      const match = (!year.value || row.dataset.year === year.value)
        && words.every(word => text.includes(word));
      if (match) {
        counts[group]++;
        counts['']++;
      }
      row.hidden = !match || !!category && category !== group;
    }
    for (const button of types) {
      button.setAttribute('aria-pressed', String(category === button.value));
      button.querySelector('.count').textContent = counts[button.value];
    }
    for (const group of groups) group.hidden = !counts[group.id] || !!category && category !== group.id;
    status.hidden = !(category || query.value || year.value);
    document.querySelector('#no-papers').hidden = counts[category] !== 0;
    status.querySelector('strong').textContent = counts[category] + ' / ' + papers.length;
  }
  types.forEach(button => button.addEventListener('click', () => {
    category = button.value;
    filter();
  }));
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', filter);
  form.addEventListener('reset', () => {
    category = '';
    requestAnimationFrame(filter);
  });
  filter();
  document.querySelector('#paper-jump').hidden = true;
  form.hidden = false;
})();
