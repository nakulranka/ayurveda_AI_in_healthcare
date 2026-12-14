/* ============================================================
   ROUTER — Hash-based SPA routing with smooth view transitions
   ============================================================ */

const Router = {
  routes: {
    '/': 'home',
    '/results': 'results',
    '/explore': 'explore',
    '/methodology': 'methodology',
    '/about': 'about',
  },

  currentRoute: null,

  init() {
    window.addEventListener('hashchange', () => this.handleRoute());
    this.handleRoute();
  },

  handleRoute() {
    const hash = window.location.hash.replace('#', '') || '/';
    const routeName = this.routes[hash] || 'home';
    const navKeyActive = routeName === 'results' ? 'home' : routeName;

    // Highlight active nav item
    document.querySelectorAll('.nav-link').forEach(link => {
      link.classList.toggle('active', link.dataset.nav === navKeyActive);
    });

    // Close mobile drawer if open
    const nav = document.getElementById('header-nav');
    const backdrop = document.getElementById('nav-drawer-backdrop');
    const menuBtn = document.getElementById('mobile-menu-btn');
    if (nav) nav.classList.remove('open');
    if (backdrop) backdrop.classList.remove('open');
    if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');

    const main = document.getElementById('main-content');
    this.currentRoute = routeName;

    switch (routeName) {
      case 'results':
        if (window._lastResponse) {
          Pages.renderResults(main, window._lastResponse);
        } else {
          window.location.hash = '#/';
          return;
        }
        break;
      case 'explore':
        Pages.renderExplore(main);
        break;
      case 'methodology':
        Pages.renderMethodology(main);
        break;
      case 'about':
        Pages.renderAbout(main);
        break;
      case 'home':
      default:
        Pages.renderHome(main);
    }

    window.scrollTo({ top: 0, behavior: 'auto' });

    const titles = {
      home: 'Symptom Analyzer — AyurVidya',
      results: 'Analysis Results — AyurVidya',
      explore: 'Remedy Catalog — AyurVidya',
      methodology: 'Methodology & Benchmarks — AyurVidya',
      about: 'About & Safety — AyurVidya',
    };
    document.title = titles[routeName] || titles.home;
  },
};
