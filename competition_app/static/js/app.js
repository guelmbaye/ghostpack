// GHOSTPACK Gate 1 — UI controller (vanilla JS, no CDN deps)
'use strict';

// ── Ghost guide messages ──────────────────────────────────────────────────────
const GHOST_MSGS = {
  default:    'Upload 2–3 paper pages of the same kit — Page A, B, and optionally C.',
  conflict:   'Two pages recorded opposite answers for "Stock available". The shipment is held.',
  allowed:    'All observations agree. Shipment cleared in this training simulation.',
  missing:    'A page is absent. The stock decision can\'t be confirmed without it.',
  error:      'Something went wrong with that scan. Try re-photographing with all four corners visible.',
  uploading:  'Scanning your pages now…',
};

// ── State ─────────────────────────────────────────────────────────────────────
let selectedFiles = [];

// ── DOM refs ─────────────────────────────────────────────────────────────────
const ghostEl        = document.getElementById('ghost-guide');
const ghostTip       = document.getElementById('ghost-tooltip');
const dropzone       = document.getElementById('dropzone');
const fileInput      = document.getElementById('file-input');
const previewList    = document.getElementById('preview-list');
const uploadBtn      = document.getElementById('upload-btn');
const spinner        = document.getElementById('spinner');
const resultSection  = document.getElementById('result-section');
const techToggle     = document.getElementById('tech-toggle');
const techContent    = document.getElementById('tech-content');
const techPre        = document.getElementById('tech-pre');
const errorBox       = document.getElementById('error-box');

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  setGhost('default');
  attachDropzone();
  loadDemo('conflict');   // first screen shows conflict result immediately
});

// ── Ghost ─────────────────────────────────────────────────────────────────────
function setGhost(key) {
  ghostTip.querySelector('p').textContent = GHOST_MSGS[key] || GHOST_MSGS.default;
}

ghostEl.addEventListener('mouseenter', () => ghostTip.classList.add('visible'));
ghostEl.addEventListener('mouseleave', () => ghostTip.classList.remove('visible'));
ghostEl.addEventListener('focus',      () => ghostTip.classList.add('visible'));
ghostEl.addEventListener('blur',       () => ghostTip.classList.remove('visible'));

// ── Scenario card loading ─────────────────────────────────────────────────────
function loadDemo(type) {
  const url = `/api/demo/${type}`;
  const card = document.getElementById('scenario-card');
  card.textContent = '';
  const frag = loadingFrag();
  card.appendChild(frag);

  fetch(url)
    .then(r => r.json())
    .then(data => renderScenarioCard(data, card))
    .catch(() => {
      card.textContent = 'Could not load demo. Is the server running?';
    });
}

function loadingFrag() {
  const d = document.createElement('div');
  d.style.cssText = 'text-align:center;padding:32px;color:var(--text-muted);';
  d.textContent = '⟳ Loading…';
  return d;
}

// ── Main scenario card renderer ───────────────────────────────────────────────
function renderScenarioCard(data, container) {
  const blocked = data.status === 'DISPATCH_BLOCKED';
  container.className = `scenario-card ${blocked ? 'conflict' : 'allowed'}`;

  const statusIcon = blocked ? '🛑' : '✅';
  const statusLabel = blocked ? 'DISPATCH BLOCKED' : 'DISPATCH ALLOWED';
  const statusClass = blocked ? 'blocked' : 'allowed';

  const reasonLabels = {
    STOCK_CONFLICT:            'Two paper records disagree on stock availability',
    VERIFIED_CHAIN:            'All observations verified — training simulation',
    MISSING_PAPER_OBSERVATION: 'A required observation page is missing',
    UNVERIFIED_OR_REJECTED:    'An observation was rejected or could not be confirmed',
  };
  const reasonText = reasonLabels[data.reason] || data.reason;

  container.innerHTML = `
    <div class="case-header">
      <span class="case-id">${esc(data.case)}</span>
      <span class="status-badge ${statusClass}" role="status" aria-live="polite">
        <span class="icon" aria-hidden="true">${statusIcon}</span>
        ${statusLabel}
      </span>
    </div>
    <p class="card-reason">${esc(reasonText)}</p>
    ${renderObservations(data)}
    ${renderStages(data)}
    <div class="cta-row">
      <button class="btn btn-primary" onclick="loadDemo('conflict')" aria-label="Load conflict scenario">
        🛑 Recover conflict
      </button>
      <button class="btn btn-secondary" onclick="loadDemo('clean')" aria-label="Load clean scenario">
        ✅ Recover verified
      </button>
    </div>
  `;

  setGhost(blocked
    ? (data.reason === 'STOCK_CONFLICT' ? 'conflict' : 'missing')
    : 'allowed');
}

// ── Observations renderer ─────────────────────────────────────────────────────
function renderObservations(data) {
  const obs = data.observations || {};
  const t02 = obs['T02'];
  if (!t02) return '';

  const pages = Object.entries(t02);
  if (pages.length < 2) return '';

  const chips = pages.map(([page, vals]) => {
    const v = vals[0] || 'BLANK';
    const cls = v.toLowerCase();
    return `<div class="obs-chip" role="group" aria-label="Page ${esc(page)} observation">
      <span class="page-label">PAGE ${esc(page)} · Stock</span>
      <span class="mark-val ${cls}">${esc(v)}</span>
    </div>`;
  }).join(`<span class="obs-connector" aria-hidden="true">vs</span>`);

  const isConflict = data.states?.T02 === 'CONFLICT';
  const verdictClass = isConflict ? 'conflict' : 'verified';
  const verdictText  = isConflict ? '⚠ Needs review' : '✓ Consistent';

  return `
    <div class="obs-row" aria-label="Stock availability observations">
      ${chips}
      <span class="obs-verdict ${verdictClass}">${verdictText}</span>
    </div>`;
}

// ── Stage diagram renderer ────────────────────────────────────────────────────
const STAGE_INFO = {
  T01: { label: 'Order packed',    icon: '📦' },
  T02: { label: 'Stock available', icon: '📋' },
  T03: { label: 'Dispatch',        icon: '🚚' },
};

const STATE_DISPLAY = {
  DONE:            { text: '✓ DONE',    cls: 'done'     },
  CONFLICT:        { text: '⚠ CONFLICT', cls: 'conflict' },
  BLOCKED:         { text: '🔒 LOCKED',  cls: 'blocked'  },
  UNKNOWN_MISSING: { text: '? MISSING',  cls: 'missing'  },
  NOT_RECORDED:    { text: '— BLANK',    cls: 'warning'  },
  REJECTED:        { text: '✗ REJECTED', cls: 'blocked'  },
  UNCERTAIN:       { text: '~ UNCERTAIN', cls: 'warning' },
};

function renderStages(data) {
  const stageHtml = Object.entries(STAGE_INFO).map(([tid, info], i) => {
    const st = data.states?.[tid] || 'UNKNOWN';
    const disp = STATE_DISPLAY[st] || { text: st, cls: 'warning' };
    const arrow = i < 2 ? `<span class="stage-arrow" aria-hidden="true">→</span>` : '';
    return `
      <div class="stage" role="listitem" aria-label="${info.label}: ${disp.text}">
        <span class="stage-label">${info.icon} ${esc(info.label)}</span>
        <span class="stage-state ${disp.cls}">${disp.text}</span>
      </div>${arrow}`;
  }).join('');

  return `<div class="stages" role="list" aria-label="Workflow stages">${stageHtml}</div>`;
}

// ── Dropzone ──────────────────────────────────────────────────────────────────
function attachDropzone() {
  dropzone.addEventListener('click', () => fileInput.click());
  dropzone.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') fileInput.click(); });
  dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
  dropzone.addEventListener('drop', e => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
    addFiles([...e.dataTransfer.files]);
  });
  fileInput.addEventListener('change', () => {
    addFiles([...fileInput.files]);
    fileInput.value = '';
  });
  uploadBtn.addEventListener('click', submitUpload);
}

function addFiles(files) {
  const allowed = ['image/png', 'image/jpeg', 'image/jpg'];
  for (const f of files) {
    if (!allowed.includes(f.type)) {
      showError('READ_ERROR', `"${f.name}" is not a JPEG or PNG image.`);
      continue;
    }
    if (f.size > 10 * 1024 * 1024) {
      showError('FILE_TOO_LARGE', `"${f.name}" exceeds 10 MB.`);
      continue;
    }
    if (selectedFiles.length >= 3) {
      showError('TOO_MANY_FILES', 'Maximum 3 images. Remove a file first.');
      break;
    }
    if (!selectedFiles.find(x => x.name === f.name && x.size === f.size)) {
      selectedFiles.push(f);
    }
  }
  renderPreviews();
  uploadBtn.disabled = selectedFiles.length < 2;
}

function removeFile(idx) {
  selectedFiles.splice(idx, 1);
  renderPreviews();
  uploadBtn.disabled = selectedFiles.length < 2;
}

function renderPreviews() {
  previewList.innerHTML = '';
  selectedFiles.forEach((f, i) => {
    const url = URL.createObjectURL(f);
    const chip = document.createElement('div');
    chip.className = 'preview-chip';
    chip.innerHTML = `
      <img src="${url}" alt="Preview of ${esc(f.name)}" />
      <span class="chip-name">${esc(f.name)}</span>
      <button class="rm-btn" onclick="removeFile(${i})" aria-label="Remove ${esc(f.name)}">✕</button>`;
    previewList.appendChild(chip);
  });
}

// ── Upload submission ─────────────────────────────────────────────────────────
async function submitUpload() {
  if (selectedFiles.length < 2) return;
  hideError();
  resultSection.style.display = 'none';
  spinner.style.display = 'block';
  uploadBtn.disabled = true;
  setGhost('uploading');

  const form = new FormData();
  for (const f of selectedFiles) form.append('images', f);

  try {
    const res = await fetch('/api/recover', { method: 'POST', body: form });
    const data = await res.json();
    spinner.style.display = 'none';

    if (!res.ok) {
      const err = data.error || {};
      showError(err.code || 'ERROR', err.message || 'An unknown error occurred.');
      setGhost('error');
      return;
    }
    showUploadResult(data);
  } catch (e) {
    spinner.style.display = 'none';
    showError('NETWORK_ERROR', 'Could not reach the demo server. Check your connection and try again.');
    setGhost('error');
  } finally {
    uploadBtn.disabled = selectedFiles.length < 2;
  }
}

// ── Upload result renderer ────────────────────────────────────────────────────
function showUploadResult(data) {
  const blocked = data.status === 'DISPATCH_BLOCKED';
  const resCard = document.getElementById('result-banner');
  const resTitle = document.getElementById('result-title');
  const resReason = document.getElementById('result-reason');
  const resObs = document.getElementById('result-obs');
  const resStages = document.getElementById('result-stages');
  const resWarning = document.getElementById('result-warning');

  resCard.className = `result-banner ${blocked ? 'blocked' : 'allowed'}`;
  resTitle.innerHTML = `${blocked ? '🛑' : '✅'} ${esc(data.status.replace('_', ' '))}`;
  resReason.textContent = data.reason;
  resObs.innerHTML = renderObservations(data);
  resStages.innerHTML = renderStages(data);
  resWarning.textContent = data.warning || 'Training simulation; no real shipments released.';
  techPre.textContent = JSON.stringify(data, null, 2);

  resultSection.style.display = 'block';
  resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

  setGhost(blocked ? (data.reason === 'STOCK_CONFLICT' ? 'conflict' : 'missing') : 'allowed');
}

// ── Tech panel toggle ─────────────────────────────────────────────────────────
techToggle.addEventListener('click', () => {
  const open = techContent.classList.toggle('open');
  techToggle.setAttribute('aria-expanded', open);
});

// ── Errors ────────────────────────────────────────────────────────────────────
function showError(code, msg) {
  errorBox.style.display = 'block';
  errorBox.innerHTML = `<strong>${esc(code)}</strong>${esc(msg)}`;
}
function hideError() { errorBox.style.display = 'none'; }

// ── Offline / server status pill ─────────────────────────────────────────────
function checkServerContext() {
  const pill = document.getElementById('offline-pill');
  const isLocal = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
  if (isLocal) {
    // Local install: all processing is local after pip install
    pill.textContent = '◉ Running locally';
    pill.className = 'offline-pill ready';
    pill.setAttribute('title', 'App and all processing running on your machine');
  } else {
    // Public server: processing happens server-side, not in the browser
    pill.textContent = '◉ Server-side processing';
    pill.className = 'offline-pill server';
    pill.setAttribute('title', 'Images are processed on the demo server, not in your browser');
  }
}
window.addEventListener('load', checkServerContext);

// ── Helpers ───────────────────────────────────────────────────────────────────
function esc(s) {
  return String(s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
