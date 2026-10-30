(function () {
  const params = new URLSearchParams(window.location.search);
  const requested = params.get('lang');
  const saved = sessionStorage.getItem('privacy-language');
  const initial = ['vi', 'en'].includes(requested) ? requested : (['vi', 'en'].includes(saved) ? saved : 'vi');
  function setLanguage(lang) {
    document.documentElement.setAttribute('data-current-lang', lang);
    document.documentElement.lang = lang;
    sessionStorage.setItem('privacy-language', lang);
    document.querySelectorAll('[data-set-lang]').forEach(button => {
      const selected = button.dataset.setLang === lang;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-pressed', String(selected));
    });
    const title = document.querySelector('meta[name="title-' + lang + '"]');
    if (title) document.title = title.content;
  }
  document.querySelectorAll('[data-set-lang]').forEach(button => button.addEventListener('click', () => setLanguage(button.dataset.setLang)));
  setLanguage(initial);
})();
