/* ============================================================
   APP — Application initialization
   ============================================================ */

(function() {
  'use strict';

  // ── Mobile Menu Toggle ──
  const menuBtn = document.getElementById('mobile-menu-btn');
  const nav = document.querySelector('.header-nav');

  if (menuBtn && nav) {
    menuBtn.addEventListener('click', () => {
      const isOpen = nav.classList.contains('open');
      nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', !isOpen);
    });
  }

  // ── Close mobile menu when clicking a nav link ──
  document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
      if (nav) nav.classList.remove('open');
      if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');
    });
  });

  // ── Close mobile menu on Escape key ──
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && nav && nav.classList.contains('open')) {
      nav.classList.remove('open');
      menuBtn.setAttribute('aria-expanded', 'false');
      menuBtn.focus();
    }
  });

  // ── Log data mode ──
  console.log(
    `%c${AppConfig.APP_NAME} v${AppConfig.APP_VERSION}%c — Data mode: ${AppConfig.DATA_MODE}`,
    'font-weight: bold; color: #245447;',
    'color: inherit;'
  );

  if (AppConfig.DATA_MODE === 'mock') {
    console.log(
      '%cRunning with demo data. Set AppConfig.DATA_MODE = "api" and configure API_BASE_URL to connect to the FastAPI backend.',
      'color: #B76E52; font-style: italic;'
    );
  }

  // ── Initialize Router ──
  Router.init();

})();
