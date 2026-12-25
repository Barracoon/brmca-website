// All pages, contact links, full-size images and signups work without JavaScript.
const toggle = document.querySelector('.menu');
const nav = document.querySelector('#navigation');
const small = matchMedia('(max-width: 68rem)');

function setMenu(open) {
  toggle.hidden = !small.matches;
  toggle.setAttribute('aria-expanded', String(open));
  toggle.querySelector('span').textContent = open ? 'Close' : 'Menu';
  nav.hidden = small.matches && !open;
}
setMenu(false);
small.addEventListener('change', () => setMenu(false));
toggle.addEventListener('click', () => setMenu(nav.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && small.matches && !nav.hidden) {
    setMenu(false);
    toggle.focus();
  }
});
document.addEventListener('click', event => {
  if (!event.target.closest('.mast') || event.target.closest('nav a')) setMenu(false);
});
document.addEventListener('focusin', event => {
  if (!event.target.closest('.mast')) setMenu(false);
});

// Use native dialogs for focus containment, keyboard dismissal and focus return.
const join = document.querySelector('dialog.join');
if (join?.showModal) {
  document.querySelectorAll('[data-signup]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (nav.contains(link) && small.matches) toggle.focus();
      join.showModal();
    });
  });
}
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
});

const viewer = document.querySelector('.viewer');
if (viewer?.showModal) {
  const image = viewer.querySelector('img');
  const zoom = viewer.querySelector('[data-zoom]');
  const canvas = viewer.querySelector('.canvas');
  const setZoom = on => {
    canvas.classList.toggle('enlarged', on);
    zoom.textContent = on ? 'Fit image' : 'Zoom in';
    canvas.scrollLeft = (canvas.scrollWidth - canvas.clientWidth) / 2;
    canvas.scrollTop = (canvas.scrollHeight - canvas.clientHeight) / 2;
  };
  zoom.addEventListener('click', () => setZoom(!canvas.classList.contains('enlarged')));
  const toggleView = viewer.querySelector('[data-switch]');
  function showImage(link) {
    const map = link.href.includes('manor-map');
    viewer.querySelector('h2').textContent = map ? 'Illustrated street map' : 'Blue Rock Manor, 2023';
    viewer.querySelector('.view-note').textContent = map ?
      'North is up. Houses and trees are illustrative.' :
      'Concord Pike is on the left. USDA FPAC / USFS GTAC / DOI GeoPlatform, NAIP 2023.';
    image.alt = map ? 'Prospect Drive and Median Drive lead east from Concord Pike to Carr Avenue. Alders Drive runs along the park.' :
      'Aerial photograph of Blue Rock Manor, looking down on homes and tree canopy.';
    image.src = viewer.querySelector('[data-original]').href = link.href;
    toggleView.textContent = map ? 'Aerial photo' : 'Street map';
    setZoom(false);
  }
  toggleView.addEventListener('click', () => {
    const other = [...document.querySelectorAll('[data-enlarge]')].find(link => link.href !== image.src);
    showImage(other);
  });
  document.querySelectorAll('[data-enlarge]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      showImage(link);
      viewer.showModal();
    });
  });
}

// Keep the PDF viewer available without downloading a multi-megabyte issue on page load.
const original = document.querySelector('.original');
if (original) {
  original.hidden = false;
  original.addEventListener('toggle', () => {
    if (original.open && !original.querySelector('object')) {
      original.append(original.querySelector('template').content.cloneNode(true));
    }
  });
}

// Google Forms returns an opaque response. Receipt and enrollment cannot be confirmed here.
const form = document.querySelector('.signup form');
form.addEventListener('submit', async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  if (button.disabled) return;
  const status = form.querySelector('[role="status"]');
  const data = new URLSearchParams(new FormData(form));
  for (const [key, value] of data) data.set(key, value.trim());
  button.disabled = true;
  status.textContent = 'Sending your request…';
  try {
    await fetch(form.action, {
      method: 'POST', mode: 'no-cors', credentials: 'omit',
      referrerPolicy: 'no-referrer', body: data,
    });
    form.reset();
    status.textContent = 'Request sent. We can’t confirm enrollment here. If you don’t receive updates, email brmca19803@gmail.com.';
  } catch {
    status.textContent = 'We couldn’t send your request. Please try again or email brmca19803@gmail.com.';
  } finally {
    button.disabled = false;
  }
});
