'use strict';

// Small, dependency-free enhancements. All assets also work from a local file.
const $ = (selector, parent = document) => parent.querySelector(selector);
const all = (selector, parent = document) => Array.from(parent.querySelectorAll(selector));

function setupNavigation() {
  const menu = $('.menu');
  const nav = $('#navigation');
  const links = all('a', nav);
  const sections = all('[data-section]');
  const header = $('.navbar');

  function setOpen(open) {
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
  }
  menu.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
  document.addEventListener('click', e => {
    if (!menu.contains(e.target)) setOpen(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav.classList.contains('open')) {
      setOpen(false);
      menu.focus();
    }
  });
  header.addEventListener('focusout', e => {
    if (!header.contains(e.relatedTarget)) setOpen(false);
  });
  matchMedia('(max-width:950px)').addEventListener('change', () => setOpen(false));

  let current, pending = false;
  function update() {
    pending = false;
    const y = header.offsetHeight + 72;
    let active = sections[0];
    for (const el of sections) {
      if (el.getBoundingClientRect().top <= y) active = el;
    }
    if (scrollY + innerHeight >= document.documentElement.scrollHeight - 4) active = sections.at(-1);
    if (active === current) return;
    current = active;
    for (const a of links) {
      if (a.hash === '#' + active.dataset.section) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    }
  }
  function queue() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(update);
  }
  addEventListener('resize', queue);
  addEventListener('scroll', queue, {passive:true});
  addEventListener('load', queue);
  update();
}

function setupFigures() {
  for (const gallery of all('[data-gallery]')) {
    const choices = all('[aria-controls]', gallery);
    for (const choice of choices) {
      choice.addEventListener('click', () => {
        for (const other of choices) {
          const selected = choice === other;
          other.setAttribute('aria-pressed', String(selected));
          document.getElementById(other.getAttribute('aria-controls')).hidden = !selected;
        }
      });
    }
  }

  const dialog = $('#lightbox');
  const content = $('.viewer-content', dialog);
  const img = $('img', content);
  const zoom = $('#zoom-toggle');
  function magnify(large, focus = [.5, .5]) {
    content.classList.toggle('big', large);
    zoom.setAttribute('aria-label', large ? 'Fit image' : 'Zoom in');
    zoom.setAttribute('aria-pressed', String(large));
    content.scrollLeft = large ? focus[0] * content.scrollWidth - content.clientWidth / 2 : 0;
    content.scrollTop = large ? focus[1] * content.scrollHeight - content.clientHeight / 2 : 0;
  }
  for (const button of all('.zoom')) {
    const source = $('img', button);
    const pdf = $('figcaption a', button.closest('figure'));
    button.addEventListener('click', () => {
      if (!dialog.showModal) { window.open(pdf.href, '_blank', 'noopener'); return; }
      $('#viewer-title').textContent = source.alt;
      $('#full-figure').href = pdf.href;
      img.src = source.src;
      img.alt = source.alt;
      dialog.showModal();
      magnify(false);
    });
  }
  zoom.addEventListener('click', () => magnify(!content.classList.contains('big')));
  img.addEventListener('click', event => {
    const box = img.getBoundingClientRect();
    magnify(!content.classList.contains('big'),
      [(event.clientX - box.left) / box.width, (event.clientY - box.top) / box.height]);
  });
  $('#close-lightbox').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
}

function setupResults() {
  const {metrics, models, rows} = window.CYBERCLEAR_RESULTS;
  const choices = all('#backbones button');
  const body = $('#score-rows');
  const headings = $('#metric-headings');
  const scroller = $('.table-scroller');
  let model = choices.find(b => b.getAttribute('aria-pressed') === 'true').textContent;
  let sort = -1, descending = true;
  const mobile = matchMedia('(max-width:720px)');
  const modelField = $('#mobile-backbone');
  const metricField = $('#mobile-metric');
  const table = $('table', scroller);
  for (const name of models) modelField.add(new Option(name, name));
  for (const name of metrics) metricField.add(new Option(name, name));
  metricField.add(new Option('All metrics', 'all'));
  metricField.value = 'Single';

  function render() {
    const col = mobile.matches ? metrics.indexOf(metricField.value) : -1;
    const compact = col >= 0;
    table.classList.toggle('compact', compact);
    modelField.value = model;
    for (const b of choices) b.setAttribute('aria-pressed', String(b.textContent === model));
    const [code, semantic] = all('thead [scope="colgroup"]', table);
    code.hidden = compact && col >= 4;
    semantic.hidden = compact && col < 4;
    code.colSpan = compact ? 1 : 4;
    semantic.colSpan = compact ? 1 : 5;
    if (compact && sort !== col) sort = -1;
    const subset = rows.filter(row => row[1] === model);
    const best = metrics.map((_, i) => Math.max(...subset.map(row => Number(row[i + 2]))));
    if (sort !== -1) {
      subset.sort((a, b) => (a[sort + 2] - b[sort + 2]) * (descending ? -1 : 1));
    }
    all('th', headings).forEach((cell, i) => {
      cell.hidden = compact && i !== col;
      if (i === sort) cell.setAttribute('aria-sort', descending ? 'descending' : 'ascending');
      else cell.removeAttribute('aria-sort');
    });
    body.replaceChildren();
    for (const [name, , ...values] of subset) {
      const row = body.insertRow();
      row.classList.toggle('ours', name === 'CyberProvenance');
      const label = document.createElement('th');
      label.scope = 'row';
      label.textContent = name;
      row.append(label);
      values.forEach((value, i) => {
        const cell = row.insertCell();
        cell.textContent = value;
        cell.hidden = compact && i !== col;
        if (compact) cell.style.setProperty('--percent', Number(value) * 100 + '%');
        if (Number(value) === best[i]) {
          cell.className = 'best';
          cell.setAttribute('aria-label', value + ', highest score');
        }
      });
    }
    $('#table-caption').textContent = 'Main results for ' + model;
    $('#table-status').textContent = sort < 0 ? 'Select a metric to sort the results.' :
      model + ' · ' + metrics[sort] + (descending ? ' · High to low' : ' · Low to high');
  }

  metrics.forEach((name, i) => {
    const th = document.createElement('th');
    th.scope = 'col';
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = name;
    button.title = 'Sort by ' + name;
    const mark = document.createElement('span');
    mark.className = 'sort';
    mark.setAttribute('aria-hidden', 'true');
    button.append(mark);
    button.addEventListener('click', () => {
      // Repeated selection cycles through high, low and the paper's original order.
      if (i !== sort) { sort = i; descending = true; }
      else if (descending) descending = false;
      else sort = -1;
      render();
    });
    th.append(button);
    headings.append(th);
  });
  for (const button of choices) {
    button.addEventListener('click', () => {
      model = button.textContent;
      render();
      if (sort === -1) scroller.scrollLeft = 0;
    });
  }
  modelField.addEventListener('change', () => {
    model = modelField.value;
    render();
  });
  metricField.addEventListener('change', () => {
    scroller.scrollLeft = 0;
    render();
  });
  mobile.addEventListener('change', () => {
    if (mobile.matches && sort !== -1) metricField.value = metrics[sort];
    scroller.scrollLeft = 0;
    render();
  });
  render();
}

function setupCitation() {
  const button = $('#copy-bibtex');
  const code = $('#bibtex-code code');
  let reset;
  button.addEventListener('click', async () => {
    let ok = false;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(code.textContent.trim());
        ok = true;
      }
    } catch { /* File URLs sometimes disable the clipboard API. */ }
    if (!ok) {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
      try { ok = document.execCommand('copy'); } catch { /* Leave the citation selected. */ }
      if (ok) selection.removeAllRanges();
    }
    $('span', button).textContent = ok ? 'Copied' : 'Selected';
    $('#copy-status').textContent = ok ? 'Citation copied.' : 'Citation selected. Use your device’s copy command.';
    clearTimeout(reset);
    reset = setTimeout(() => {
      $('span', button).textContent = 'Copy';
      $('#copy-status').textContent = '';
    }, 2500);
  });
}

setupNavigation();
setupFigures();
setupCitation();
setupResults();
