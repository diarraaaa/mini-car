/* Mini-car course — progress tracking and small UI bits.
   Progress lives in localStorage, so it survives reloads but stays on this
   machine. Hand-written; build.py does not overwrite this file. */

(function () {
  'use strict';

  var KEY = 'minicar-course-progress';
  var TOTAL = document.querySelectorAll('#sidebar .nav-item[data-slug]').length;

  function read() {
    try {
      var raw = localStorage.getItem(KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];                      // private mode, or corrupted value
    }
  }

  function write(list) {
    try {
      localStorage.setItem(KEY, JSON.stringify(list));
    } catch (e) {
      /* storage unavailable: progress just won't persist */
    }
  }

  function paint() {
    var done = read();

    // Sidebar entries and home cards both carry data-slug.
    document.querySelectorAll('[data-slug]').forEach(function (el) {
      el.classList.toggle('is-done', done.indexOf(el.dataset.slug) !== -1);
    });

    var fill = document.getElementById('progress-fill');
    var label = document.getElementById('progress-label');
    if (fill && TOTAL) {
      // Count only slugs that are still part of the course.
      var current = done.filter(function (s) {
        return document.querySelector('#sidebar .nav-item[data-slug="' + s + '"]');
      });
      fill.style.width = (current.length / TOTAL * 100) + '%';
      if (label) {
        label.textContent = current.length + ' of ' + TOTAL + ' read';
      }
    }

    var box = document.getElementById('done');
    if (box) box.checked = done.indexOf(box.dataset.slug) !== -1;
  }

  // "Mark this chapter as read"
  var box = document.getElementById('done');
  if (box) {
    box.addEventListener('change', function () {
      var done = read();
      var slug = box.dataset.slug;
      var at = done.indexOf(slug);
      if (box.checked && at === -1) done.push(slug);
      if (!box.checked && at !== -1) done.splice(at, 1);
      write(done);
      paint();
    });
  }

  // Mobile sidebar
  var toggle = document.getElementById('menu-toggle');
  if (toggle) {
    toggle.addEventListener('click', function () {
      document.body.classList.toggle('nav-open');
    });
    document.querySelectorAll('#sidebar a').forEach(function (a) {
      a.addEventListener('click', function () {
        document.body.classList.remove('nav-open');
      });
    });
  }

  // Highlight the section you are currently reading.
  var subnav = document.querySelectorAll('.subnav a');
  if (subnav.length && 'IntersectionObserver' in window) {
    var links = {};
    subnav.forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });

    var seen = new Set();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) seen.add(e.target.id); else seen.delete(e.target.id);
      });
      subnav.forEach(function (a) { a.style.color = ''; });
      // The topmost visible heading wins.
      for (var i = 0; i < subnav.length; i++) {
        var id = subnav[i].getAttribute('href').slice(1);
        if (seen.has(id)) {
          subnav[i].style.color = 'var(--accent)';
          break;
        }
      }
    }, { rootMargin: '0px 0px -72% 0px' });

    Object.keys(links).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) io.observe(el);
    });
  }

  paint();
})();
