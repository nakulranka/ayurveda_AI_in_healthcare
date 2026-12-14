/* ============================================================
   APP — Application initialization, mobile drawer & health badge
   ============================================================ */

(function () {
  'use strict';

  const menuBtn = document.getElementById('mobile-menu-btn');
  const closeBtn = document.getElementById('mobile-close-btn');
  const nav = document.getElementById('header-nav');
  const backdrop = document.getElementById('nav-drawer-backdrop');

  const setDrawerOpen = (open) => {
    if (!nav) return;
    nav.classList.toggle('open', open);
    if (backdrop) backdrop.classList.toggle('open', open);
    if (menuBtn) menuBtn.setAttribute('aria-expanded', String(open));
    if (!open && menuBtn && document.activeElement && nav.contains(document.activeElement)) {
      menuBtn.focus();
    }
  };

  if (menuBtn && nav) {
    menuBtn.addEventListener('click', () => setDrawerOpen(!nav.classList.contains('open')));
  }
  if (closeBtn) {
    closeBtn.addEventListener('click', () => setDrawerOpen(false));
  }
  if (backdrop) {
    backdrop.addEventListener('click', () => setDrawerOpen(false));
  }

  document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => setDrawerOpen(false));
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && nav && nav.classList.contains('open')) {
      setDrawerOpen(false);
    }
  });

  // Check live backend status for header status pill
  const updateHeaderStatus = async () => {
    const pill = document.getElementById('system-status-pill');
    if (!pill) return;
    const label = pill.querySelector('.status-label');
    const health = await AyurService.getHealthStatus();
    pill.classList.remove('checking', 'online', 'offline', 'demo');

    if (health.status === 'healthy') {
      pill.classList.add('online');
      if (label) label.textContent = 'Live API Ready';
    } else if (health.status === 'demo') {
      pill.classList.add('demo');
      if (label) label.textContent = 'Demo Mode';
    } else {
      pill.classList.add('offline');
      if (label) label.textContent = 'Offline Fallback';
    }
  };

  updateHeaderStatus();
  Router.init();
})();
