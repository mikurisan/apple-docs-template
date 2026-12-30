(() => {
  'use strict';

  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const sidebar = $('#sidebar');
  const menu = $('#menu-toggle');
  const backdrop = $('.sidebar-backdrop');
  const compact = matchMedia('(max-width: 900px)');
  const search = $('#search');
  const results = $('#search-results');
  const topbar = $('.topbar');
  const position = $('#reading-position');
  const pageTitle = position.textContent;

  // Do not request remote fonts for local or offline copies.
  function enableFonts() {
    const fonts = $('#web-fonts');
    if (fonts && navigator.onLine && /^https?:$/.test(location.protocol)) fonts.media = 'all';
  }
  enableFonts();
  addEventListener('online', enableFonts);

  function setNavigator(open) {
    sidebar.classList.toggle('open', compact.matches && open);
    document.body.classList.toggle('nav-collapsed', !compact.matches && !open);
    backdrop.hidden = !compact.matches || !open;
    sidebar.inert = !open;
    menu.setAttribute('aria-expanded', String(open));
    if (position.matches('button')) position.setAttribute('aria-expanded', String(open));
  }

  function closeDrawer() {
    setNavigator(false);
    menu.focus({preventScroll: true});
  }

  setNavigator(!compact.matches);
  compact.addEventListener('change', () => setNavigator(!compact.matches));
  menu.addEventListener('click', () => setNavigator(sidebar.inert));
  backdrop.addEventListener('click', closeDrawer);
  sidebar.addEventListener('click', event => {
    if (compact.matches && event.target.closest('a')) closeDrawer();
  });
  if (!compact.matches) {
    $('.toc [aria-current=page]')?.scrollIntoView({block: 'nearest', behavior: 'instant'});
  }

  const headings = (window.DOCS_CHAPTERS ?? []).flatMap(chapter => chapter.headings.map(heading => ({
    title: heading.title,
    chapter: `${chapter.number} · ${chapter.title}`,
    url: `${document.body.dataset.root}${chapter.url}#${heading.id}`,
  })));

  function filterHeadings() {
    const query = search.value.trim().toLowerCase();
    results.replaceChildren();
    $('.toc').hidden = Boolean(query);
    if (!query) return;
    for (const heading of headings) {
      if (!`${heading.title} ${heading.chapter}`.toLowerCase().includes(query)) continue;
      const link = document.createElement('a');
      const label = document.createElement('span');
      const context = document.createElement('small');
      link.href = heading.url;
      label.textContent = heading.title;
      context.textContent = heading.chapter;
      link.append(label, context);
      results.append(link);
      if (results.childElementCount === 40) break;
    }
    if (!results.childElementCount) {
      const message = document.createElement('p');
      message.className = 'search-empty';
      message.textContent = results.dataset.empty;
      results.append(message);
    }
  }

  function clearSearch() {
    search.value = '';
    filterHeadings();
  }

  search.addEventListener('input', filterHeadings);
  document.addEventListener('keydown', event => {
    if (event.isComposing) return;
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      setNavigator(true);
      search.focus();
      search.select();
      return;
    }
    if (event.key === 'Escape' && event.target === search && search.value) {
      event.preventDefault();
      clearSearch();
      return;
    }
    if (backdrop.hidden) return;
    if (event.key === 'Escape') closeDrawer();
    if (event.key === 'Tab') {
      const controls = [menu, ...sidebar.querySelectorAll('a[href], input')].filter(el => el.getClientRects().length);
      const current = controls.indexOf(document.activeElement);
      const next = current < 0 ? 0 : (current + (event.shiftKey ? -1 : 1) + controls.length) % controls.length;
      event.preventDefault();
      controls[next].focus();
    }
  });

  const sections = all('.chapter-content h2[id]');
  const outline = new Map(all('.chapter-outline a').map(link => [link.getAttribute('href').slice(1), link]));
  let active = null;
  if (position.matches('a')) {
    position.addEventListener('click', event => {
      event.preventDefault();
      clearSearch();
      setNavigator(true);
      const target = outline.get(active?.id) ?? $('.chapter-outline a');
      target.scrollIntoView({block: 'nearest', behavior: 'instant'});
      target.classList.add('is-revealed');
      clearTimeout(target._revealTimer);
      target._revealTimer = setTimeout(() => target.classList.remove('is-revealed'), 1500);
      target.focus({preventScroll: true});
    });
  } else if (position.matches('button')) {
    // The landing page and source previews have no current chapter section.
    // Their reading-position label still opens the sidebar instead of looking
    // clickable but doing nothing.
    position.addEventListener('click', () => {
      clearSearch();
      setNavigator(true);
    });
  }

  function updatePosition() {
    topbar.classList.toggle('is-scrolled', scrollY > 0);
    if (!sections.length) return;
    const threshold = topbar.getBoundingClientRect().bottom + 40;
    const scroller = document.scrollingElement;
    // A short last section may never reach the top of the viewport.
    const atEnd = scrollY > 0 && Math.ceil(scrollY + scroller.clientHeight) >= scroller.scrollHeight;
    let current = null;
    for (const heading of sections) {
      if (heading.getBoundingClientRect().top > threshold) break;
      current = heading;
    }
    if (atEnd) current = sections.at(-1);
    if (active === current) return;
    outline.get(active?.id)?.removeAttribute('aria-current');
    active = current;
    outline.get(active?.id)?.setAttribute('aria-current', 'location');
    position.textContent = active ? active.dataset.title || active.textContent : pageTitle;
  }

  let pending = false;
  function schedulePosition() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      updatePosition();
    });
  }
  addEventListener('scroll', schedulePosition, {passive: true});
  addEventListener('resize', schedulePosition);
  addEventListener('pageshow', schedulePosition);
  document.fonts.ready.then(schedulePosition);
  new ResizeObserver(schedulePosition).observe($('#main'));
  updatePosition();

  for (const button of all('.copy-code')) {
    const label = button.textContent;
    let reset;
    button.addEventListener('click', async () => {
      const code = button.closest('.code-block').querySelector('code');
      try {
        await navigator.clipboard.writeText(code.textContent.replace(/\n$/, ''));
        button.textContent = button.dataset.copied;
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = button.dataset.selected;
      }
      clearTimeout(reset);
      reset = setTimeout(() => { button.textContent = label; }, 1500);
    });
  }

  let openedForPrint = [];
  addEventListener('beforeprint', () => {
    openedForPrint = all('details:not([open])');
    for (const item of openedForPrint) item.open = true;
  });
  addEventListener('afterprint', () => {
    for (const item of openedForPrint) item.open = false;
    openedForPrint = [];
  });
  $('#print-button').addEventListener('click', () => print());
})();
