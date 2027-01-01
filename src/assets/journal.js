const root = document.documentElement;
const toggle = document.querySelector('.toggle');
const themeColor = document.querySelector('meta[name=theme-color]');

function applyTheme(mode) {
  const dark = mode === 'dark';
  root.dataset.theme = mode;
  themeColor.content = dark ? '#141e25' : '#f4f6f3';
  toggle.setAttribute('aria-pressed', dark);
  toggle.title = dark ? 'Passer en mode clair' : 'Passer en mode sombre';
}

applyTheme(root.dataset.theme);
toggle.hidden = false;
toggle.onclick = () => {
  applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');
  try { localStorage.setItem('theme', root.dataset.theme); } catch {}
};

const filters = document.querySelector('.filters');
if (filters) {
  const items = [...document.querySelectorAll('.entries li')];
  const choices = [...filters.querySelectorAll('button')];
  function filter(key) {
    for (const button of choices) {
      button.setAttribute('aria-pressed', button.dataset.choice === key);
    }
    items.forEach(item => {
      item.hidden = key !== 'tous' && item.dataset.series !== key;
    });
  }
  // The cover stands in for the latest entry until the archive is opened.
  if (location.hash === '#billets') filter('tous');
  document.querySelector('header a[href="#billets"]').onclick = () => filter('tous');
  filters.hidden = false;
  for (const button of choices) {
    button.onclick = () => filter(button.dataset.choice);
  }
}

const article = document.querySelector('article');
if (article) {
  const bar = document.querySelector('.progress');
  const sections = [...article.querySelectorAll('.prose h2[id]')];
  const links = [...article.querySelectorAll('.contents a')];
  for (const heading of sections) {
    const link = document.createElement('a');
    link.className = 'permalink';
    link.href = '#' + heading.id;
    link.setAttribute('aria-label', 'Lien vers ' + heading.textContent.trim());
    link.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7 .5l3-3a5 5 0 0 0-7-7L11 6m3 5a5 5 0 0 0-7-.5l-3 3a5 5 0 0 0 7 7L13 18"/></svg>';
    heading.append(link);
  }
  let current = -1;
  function track() {
    const bottom = article.getBoundingClientRect().bottom + scrollY;
    bar.style.transform = 'scaleX(' + Math.min(1, scrollY / Math.max(bottom - innerHeight, 1)) + ')';
    const index = sections.filter(el => el.getBoundingClientRect().top <= innerHeight / 4).length - 1;
    if (current === index) return;
    links[current]?.removeAttribute('aria-current');
    links[index]?.setAttribute('aria-current', 'location');
    current = index;
  }
  addEventListener('scroll', track, { passive: true });
  addEventListener('resize', track);
  document.fonts.ready.then(track);
}

const toc = document.querySelector('.contents');
if (toc) {
  const compact = matchMedia('(max-width: 810px)');
  const nodes = [...toc.querySelectorAll('a')];
  const title = toc.querySelector('h2');
  const details = document.createElement('details');
  const summary = document.createElement('summary');
  summary.textContent = title.textContent;
  details.append(summary);
  function fit() {
    if (compact.matches) {
      details.append(...nodes);
      toc.replaceChildren(details);
    } else {
      toc.replaceChildren(title, ...nodes);
    }
  }
  fit();
  compact.addEventListener('change', fit);
  toc.addEventListener('click', e => {
    if (e.target.closest('a')) details.open = false;
  });
}
