(function () {
  'use strict';

  var siteMenuClone = function () {
    var jsCloneNavs = document.querySelectorAll('.js-clone-nav');
    var siteMobileMenuBody = document.querySelector('.site-mobile-menu-body');
    var mobileMenu = document.querySelector('.site-mobile-menu');
    var menuToggle = document.querySelectorAll('.js-menu-toggle');

    if (jsCloneNavs.length && siteMobileMenuBody) {
      jsCloneNavs.forEach(function (nav) {
        var navCloned = nav.cloneNode(true);
        navCloned.removeAttribute('id');
        navCloned.querySelectorAll('[id]').forEach(function (el) { el.removeAttribute('id'); });
        navCloned.setAttribute('class', 'site-nav-wrap');
        siteMobileMenuBody.appendChild(navCloned);
      });

      var hasChildren = mobileMenu ? mobileMenu.querySelectorAll('.has-children') : [];
      var counter = 0;
      hasChildren.forEach(function (hasChild) {
        var refEl = hasChild.querySelector('a');
        if (!refEl) return;
        var dropdown = hasChild.querySelector('.dropdown');
        if (!dropdown) return;
        var newElSpan = document.createElement('span');
        newElSpan.className = 'arrow-collapse collapsed';
        newElSpan.setAttribute('role', 'button');
        newElSpan.setAttribute('tabindex', '0');
        newElSpan.setAttribute('aria-expanded', 'false');
        newElSpan.setAttribute('aria-label', 'Toggle submenu');
        hasChild.insertBefore(newElSpan, refEl);

        var collapseId = 'collapseItem' + counter;
        dropdown.classList.add('collapse');
        dropdown.id = collapseId;
        newElSpan.setAttribute('data-bs-toggle', 'collapse');
        newElSpan.setAttribute('data-bs-target', '#' + collapseId);

        var toggleSubmenu = function () {
          var open = dropdown.classList.toggle('show');
          newElSpan.classList.toggle('collapsed', !open);
          newElSpan.setAttribute('aria-expanded', open ? 'true' : 'false');
        };
        newElSpan.addEventListener('click', toggleSubmenu);
        newElSpan.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            toggleSubmenu();
          }
        });
        counter++;
      });
    }

    function setMenu(open) {
      document.body.classList.toggle('offcanvas-menu', open);
      menuToggle.forEach(function (btn) {
        btn.classList.toggle('active', open);
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
    }

    menuToggle.forEach(function (btn) {
      if (!btn.hasAttribute('aria-label')) {
        btn.setAttribute('aria-label', 'Toggle navigation menu');
      }
      if (!btn.hasAttribute('aria-expanded')) {
        btn.setAttribute('aria-expanded', 'false');
      }
      btn.addEventListener('click', function () {
        setMenu(!document.body.classList.contains('offcanvas-menu'));
      });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && document.body.classList.contains('offcanvas-menu')) {
        setMenu(false);
        if (menuToggle.length) menuToggle[0].focus();
      }
    });

    if (mobileMenu) {
      document.addEventListener('click', function (event) {
        if (!document.body.classList.contains('offcanvas-menu')) return;
        if (mobileMenu.contains(event.target)) return;
        var insideToggle = false;
        menuToggle.forEach(function (btn) {
          if (btn.contains(event.target)) insideToggle = true;
        });
        if (!insideToggle) setMenu(false);
      });
    }
  };

  siteMenuClone();
})();
