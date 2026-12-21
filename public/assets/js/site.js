'use strict';

// Only local UI: no analytics, remote libraries, or WordPress endpoints.
const navigation = document.querySelector('#site-navigation');
const toggle = navigation?.querySelector('.menu-toggle');
if (toggle) {
  toggle.hidden = false;
  navigation.classList.add('has-toggle');
  toggle.addEventListener('click', () => {
    const open = navigation.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(open));
  });
}

const mapImage = document.querySelector('img[usemap="#m_map"]');
if (mapImage) {
  const areas = [...document.querySelectorAll('#m_map area')].map(area => ({
    element: area, coordinates: area.coords.split(',').map(Number)
  }));
  const resizeMap = () => {
    const scale = mapImage.clientWidth / 1167;
    for (const area of areas) {
      area.element.coords = area.coordinates.map(value => Math.round(value * scale)).join(',');
    }
  };
  mapImage.addEventListener('load', resizeMap);
  window.addEventListener('resize', resizeMap);
  if ('ResizeObserver' in window) new ResizeObserver(resizeMap).observe(mapImage);
  resizeMap();
}

const query = new URLSearchParams(window.location.search).get('s');
if (query !== null && document.querySelector('#search-results')) {
  const input = document.querySelector('#site-search');
  if (input) input.value = query;
  document.querySelector('#home-content').hidden = true;
  document.querySelector('#search-results').hidden = false;
  const summary = document.querySelector('#search-summary');
  const needle = query.trim().normalize('NFKC').toLocaleLowerCase('ja');
  if (!needle) {
    summary.textContent = '検索する言葉を入力してください。';
  } else if (needle.length > 200) {
    summary.textContent = '検索する言葉は200文字以内で入力してください。';
  } else {
    fetch(new URL('search-index.json', document.baseURI).href)
      .then(response => { if (!response.ok) throw new Error('search'); return response.json(); })
      .then(items => {
        const matches = items.filter(item => (item.title + ' ' + item.text).normalize('NFKC').toLocaleLowerCase('ja').includes(needle));
        summary.textContent = `「${query}」の検索結果：${matches.length}件`;
        const list = document.querySelector('#search-items');
        for (const item of matches) {
          const entry = document.createElement('li');
          const link = document.createElement('a');
          link.textContent = item.title;
          link.href = item.url;
          entry.append(link);
          const excerpt = document.createElement('p');
          const matchingLine = item.text.split('\n').find(line => line.normalize('NFKC').toLocaleLowerCase('ja').includes(needle));
          excerpt.textContent = (matchingLine || item.text).slice(0, 180);
          entry.append(excerpt);
          list.append(entry);
        }
      })
      .catch(() => { summary.textContent = '検索情報を読み込めませんでした。メニューから各ページをご覧ください。'; });
  }
}
