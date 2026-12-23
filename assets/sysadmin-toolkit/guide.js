/* Local language and contents search only; no network calls or third-party code. */
(() => {
  const allowed = ['vi', 'en'];
  const query = new URLSearchParams(location.search).get('lang');
  let stored;
  try { stored = sessionStorage.getItem('privacy-language'); } catch (_) { /* Storage is optional. */ }
  let language = allowed.includes(query) ? query : (allowed.includes(stored) ? stored : 'vi');
  const input = document.getElementById('guide-search');
  const cards = [...document.querySelectorAll('[data-search]')];
  const normalize = value => value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
  function search() {
    const value = normalize(input?.value || '').trim();
    let found = 0;
    cards.forEach(card => { card.hidden = !normalize(card.dataset.search).includes(value); if (!card.hidden) found++; });
    document.querySelectorAll('.tool-group').forEach(group => { group.hidden = ![...group.querySelectorAll('[data-search]')].some(card => !card.hidden); });
    const status = document.getElementById('search-status');
    if (status) status.textContent = value ? (language === 'vi' ? `${found} hướng dẫn phù hợp` : `${found} matching guides`) : '';
  }
  function setLanguage(next) {
    language = next;
    document.documentElement.lang = next;
    document.documentElement.dataset.currentLang = next;
    try { sessionStorage.setItem('privacy-language', next); } catch (_) { /* Links preserve the preference. */ }
    document.querySelectorAll('[data-set-lang]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.setLang === next)));
    document.title = document.querySelector(`meta[name="title-${next}"]`).content;
    const current = new URL(location.href);
    current.searchParams.set('lang', next);
    history.replaceState(null, '', current);
    document.querySelectorAll('a[href]').forEach(anchor => {
      const target = new URL(anchor.getAttribute('href'), location.href);
      if (target.origin !== location.origin || !target.pathname.endsWith('.html')) return;
      target.searchParams.set('lang', next);
      anchor.href = target.href;
    });
    search();
  }
  document.querySelectorAll('[data-set-lang]').forEach(button => button.addEventListener('click', () => setLanguage(button.dataset.setLang)));
  input?.addEventListener('input', search);
  setLanguage(language);
  // Switching the language changes the page height and cancels the browser's own jump to the #section of the link.
  function showLinkedSection() {
    if (location.hash.length > 1) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({ behavior: 'instant' });
  }
  showLinkedSection();
  if (document.readyState !== 'complete') addEventListener('load', showLinkedSection, { once: true });
})();
