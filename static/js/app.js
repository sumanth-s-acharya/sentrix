/**
 * app.js
 * Frontend logic — tab switching, API calls, DOM rendering.
 * Talks to the Flask backend at /api/analyze and /api/batch.
 */

'use strict';

// ── Sample reviews ─────────────────────────────────────────────────────────
const SAMPLES = [
  "This is genuinely the best purchase I've made this year. The build quality is exceptional, delivery arrived two days early, and it works exactly as advertised. My whole team is ordering one now.",
  "Absolute waste of money. The item broke after two weeks of normal use and customer support never responded to my three emails. The packaging was already damaged on arrival.",
  "Does what it says on the box. Nothing spectacular but nothing terrible either. Delivery was a little slow but the product itself is fine for the price.",
  "Stunning design and surprisingly lightweight. Setup took five minutes and the battery lasts far longer than any competitor I've tried. Genuinely worth every penny.",
  "Looks nothing like the photos. Cheap plastic construction, no instructions included, and the sizing is completely wrong. Returning immediately and requesting a full refund.",
];
const BATCH_SAMPLES = SAMPLES.join('\n');

// ── State ──────────────────────────────────────────────────────────────────
const state = { results: [], busy: false };

// ── DOM helpers ────────────────────────────────────────────────────────────
const $ = id => document.getElementById(id);

// ── Elements ───────────────────────────────────────────────────────────────
const el = {
  singleInput:    $('singleInput'),
  charCount:      $('charCount'),
  analyzeBtn:     $('analyzeBtn'),
  analyzeBtnText: $('analyzeBtnText'),
  sampleBtn:      $('sampleBtn'),
  singleErr:      $('singleErr'),
  singleResults:  $('singleResults'),

  batchInput:     $('batchInput'),
  lineCount:      $('lineCount'),
  batchBtn:       $('batchBtn'),
  batchBtnText:   $('batchBtnText'),
  batchSampleBtn: $('batchSampleBtn'),
  batchErr:       $('batchErr'),
  batchResults:   $('batchResults'),

  sessionStats:   $('sessionStats'),
  tPos: $('tPos'), tNeg: $('tNeg'), tNeu: $('tNeu'),
  bPos: $('bPos'), bNeg: $('bNeg'), bNeu: $('bNeu'),
  clearAll:       $('clearAll'),
};

// ── Tab switching ──────────────────────────────────────────────────────────
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const tab = btn.dataset.tab;
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    $(`panel-${tab}`).classList.add('active');
  });
});

// ── Counters ───────────────────────────────────────────────────────────────
el.singleInput.addEventListener('input', () => {
  el.charCount.textContent = el.singleInput.value.length;
});
el.batchInput.addEventListener('input', () => {
  el.lineCount.textContent = el.batchInput.value.split('\n').filter(l => l.trim()).length;
});

// Keyboard shortcut
el.singleInput.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) analyzeSingle();
});

// ── Samples ────────────────────────────────────────────────────────────────
el.sampleBtn.addEventListener('click', () => {
  const s = SAMPLES[Math.floor(Math.random() * SAMPLES.length)];
  el.singleInput.value = s;
  el.charCount.textContent = s.length;
  el.singleInput.focus();
});
el.batchSampleBtn.addEventListener('click', () => {
  el.batchInput.value = BATCH_SAMPLES;
  el.lineCount.textContent = SAMPLES.length;
  el.batchInput.focus();
});

// ── Analyze single ─────────────────────────────────────────────────────────
el.analyzeBtn.addEventListener('click', analyzeSingle);

async function analyzeSingle() {
  const text = el.singleInput.value.trim();
  if (!text || state.busy) return;
  setErr(el.singleErr, '');
  setBusy(el.analyzeBtn, el.analyzeBtnText, true, 'Analyzing…');

  try {
    const res = await post('/api/analyze', { text });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    state.results.unshift(data);
    prepend(el.singleResults, buildCard(data));
    el.singleInput.value = '';
    el.charCount.textContent = '0';
    updateStats();
  } catch (err) {
    setErr(el.singleErr, err.message);
  } finally {
    setBusy(el.analyzeBtn, el.analyzeBtnText, false, 'Analyze');
  }
}

// ── Batch ──────────────────────────────────────────────────────────────────
el.batchBtn.addEventListener('click', analyzeBatch);

async function analyzeBatch() {
  const reviews = el.batchInput.value.split('\n').map(l => l.trim()).filter(Boolean);
  if (!reviews.length || state.busy) return;
  setErr(el.batchErr, '');
  el.batchResults.innerHTML = '';
  setBusy(el.batchBtn, el.batchBtnText, true, 'Processing…');

  try {
    const res = await post('/api/batch', { reviews });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    const frag = document.createDocumentFragment();
    data.results.forEach(r => { state.results.unshift(r); frag.appendChild(buildCard(r)); });
    el.batchResults.prepend(frag);
    el.batchInput.value = '';
    el.lineCount.textContent = '0';
    updateStats();
  } catch (err) {
    setErr(el.batchErr, err.message);
  } finally {
    setBusy(el.batchBtn, el.batchBtnText, false, 'Run Batch');
  }
}

// ── Clear ──────────────────────────────────────────────────────────────────
el.clearAll.addEventListener('click', () => {
  state.results = [];
  el.singleResults.innerHTML = '';
  el.batchResults.innerHTML = '';
  updateStats();
});

// ── Build card DOM ─────────────────────────────────────────────────────────
function buildCard(data) {
  const s   = data.sentiment || 'neutral';
  const cls = s === 'positive' ? 'pos' : s === 'negative' ? 'neg' : 'neu';
  const lbl = s.charAt(0).toUpperCase() + s.slice(1);
  const conf = data.confidence ?? 0;
  const aspects = Object.entries(data.aspects || {}).filter(([, v]) => v);

  const card = document.createElement('div');
  card.className = 'result-card';

  // Header
  const head = document.createElement('div');
  head.className = 'card-head';
  head.innerHTML = `
    <div class="sentiment-tag ${cls}">
      <span class="tag-dot"></span>${lbl}
    </div>
    <div class="conf-group">
      <span class="conf-lbl">Confidence</span>
      <div class="conf-track"><div class="conf-fill ${cls}" style="width:${conf}%"></div></div>
      <span class="conf-pct">${conf}%</span>
    </div>
  `;

  // Body
  const body = document.createElement('div');
  body.className = 'card-body';
  body.innerHTML = `
    <p class="card-quote">${esc(data.text)}</p>
    <p class="card-summary">${esc(data.summary)}</p>
  `;

  // Footer
  const foot = document.createElement('div');
  foot.className = 'card-foot';

  if (data.keyPhrases?.length) {
    foot.innerHTML += `
      <div class="foot-section">
        <span class="foot-label">Key Phrases</span>
        <div class="phrase-row">${data.keyPhrases.map(p => `<span class="phrase">${esc(p)}</span>`).join('')}</div>
      </div>`;
  }
  if (aspects.length) {
    foot.innerHTML += `
      <div class="foot-section">
        <span class="foot-label">Aspects</span>
        <div class="aspects-row">${aspects.map(([k, v]) => {
          const ac = v === 'positive' ? 'pos' : v === 'negative' ? 'neg' : 'neu';
          return `<span class="aspect ${ac}">${cap(k)}: ${cap(v)}</span>`;
        }).join('')}</div>
      </div>`;
  }

  card.appendChild(head);
  card.appendChild(body);
  if (data.keyPhrases?.length || aspects.length) card.appendChild(foot);
  return card;
}

// ── Stats ──────────────────────────────────────────────────────────────────
function updateStats() {
  const pos = state.results.filter(r => r.sentiment === 'positive').length;
  const neg = state.results.filter(r => r.sentiment === 'negative').length;
  const neu = state.results.filter(r => r.sentiment === 'neutral').length;
  const total = state.results.length;

  el.tPos.textContent = pos;
  el.tNeg.textContent = neg;
  el.tNeu.textContent = neu;
  el.bPos.style.width = total ? `${(pos/total)*100}%` : '0%';
  el.bNeg.style.width = total ? `${(neg/total)*100}%` : '0%';
  el.bNeu.style.width = total ? `${(neu/total)*100}%` : '0%';

  el.sessionStats.classList.toggle('hidden', total === 0);
}

// ── Helpers ────────────────────────────────────────────────────────────────
function post(url, body) {
  return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
}
function prepend(container, el) { container.insertBefore(el, container.firstChild); }
function setErr(el, msg) { el.textContent = msg; el.classList.toggle('hidden', !msg); }
function setBusy(btn, textEl, busy, label) {
  state.busy = busy;
  btn.disabled = busy;
  textEl.textContent = label;
}
function esc(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function cap(str) { return str.charAt(0).toUpperCase() + str.slice(1); }
