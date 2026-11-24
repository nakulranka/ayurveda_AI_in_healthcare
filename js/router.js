/* ============================================================
   ROUTER — Hash-based SPA routing
   ============================================================ */

const Router = {
  routes: {
    '/': 'home',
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

    // Update navigation active state
    document.querySelectorAll('.nav-link').forEach(link => {
      const navKey = link.dataset.nav;
      link.classList.toggle('active', navKey === routeName);
    });

    // Close mobile menu
    const nav = document.querySelector('.header-nav');
    const menuBtn = document.getElementById('mobile-menu-btn');
    if (nav) nav.classList.remove('open');
    if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');

    // Render the page
    const main = document.getElementById('main-content');
    this.currentRoute = routeName;

    switch (routeName) {
      case 'home':
        Pages.renderHome(main);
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
      default:
        Pages.renderHome(main);
    }

    // Scroll to top on page change
    window.scrollTo({ top: 0, behavior: 'auto' });

    // Update document title
    const titles = {
      home: 'AyurVidya — Evidence-Grounded Ayurvedic Knowledge Explorer',
      explore: 'Explore Remedies — AyurVidya',
      methodology: 'Sources & Methodology — AyurVidya',
      about: 'About — AyurVidya',
    };
    document.title = titles[routeName] || titles.home;
  },
};
