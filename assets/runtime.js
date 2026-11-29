/* Generic single-file dual-route presentation runtime (zero network dependencies). */
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];

const authoredPage = document.documentElement.cloneNode(true);
const reducedQ = matchMedia('(prefers-reduced-motion: reduce)');
let userMotionOff = document.documentElement.dataset.motion === 'off';
let editing = false;
let chartMode = 'count';
let calibration = false;
let gapAnimation = null;
const gapState = { amplitude: 0 };

const motionOff = () => reducedQ.matches || userMotionOff;

function toast(text) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove('show'), 2600);
}

function setMenu(open) {
  $('#moreMenu').classList.toggle('open', open);
  $('#more').setAttribute('aria-expanded', String(open));
}

function deepLinkIndex() {
  const match = /^#\/(\d+)$/.exec(location.hash);
  return match ? Number(match[1]) - 1 : null;
}

const slidesInOrder = $$('.slide');
const readingDefaults = new Map();
slidesInOrder.forEach((slide, idx) => {
  const explain = $('.reading-explain', slide);
  if (explain) readingDefaults.set(idx + 1, explain.textContent);
});

function interactiveChoices(slide) {
  return $$('[data-card], .term-trigger, .line-trigger', slide);
}

function lastStep(page) {
  const slide = slidesInOrder[page - 1];
  if (!slide) return 0;
  const readingKeys = $$('[data-grammar]', slide);
  if (readingKeys.length) return readingKeys.length;
  if ($('.flow-diagram', slide)) return (DECK_CONFIG.flowSteps[page] || []).length - 1;
  if ($('#gapSvg', slide)) return 2;
  if ($('#resultsChart', slide)) return 1;
  return interactiveChoices(slide).length;
}

let teachingTimer = null;
let teachingPaused = false;
function stopTeaching() {
  clearTimeout(teachingTimer);
  teachingTimer = null;
  teachingPaused = false;
  const btn = $('#flowReplay');
  if (btn) {
    btn.textContent = '播放一轮';
    btn.disabled = motionOff();
  }
}

function settleGap() {
  if (!gapAnimation) return;
  gapAnimation.cancel();
  gapAnimation = null;
  gapState.amplitude = targetAmplitude();
  drawGap();
}

function stopMotion() {
  settleVisuals();
  stopTeaching();
  settleGap();
}

/* Optional Flow Diagram Controller */
function displayFlow(page, index, animate) {
  const slide = slidesInOrder[page - 1];
  const steps = DECK_CONFIG.flowSteps[page] || [];
  if (!steps.length) return;
  const entry = steps[Math.max(0, Math.min(steps.length - 1, index))];
  $('#flowTitle', slide).textContent = entry.title;
  $('#flowText', slide).textContent = entry.text;
  const en = $('#flowEnglish', slide);
  if (en) en.textContent = entry.en || '';
  $$('[data-pipe]', slide).forEach((btn, i) => btn.setAttribute('aria-pressed', String(i === index)));
  $$('.flow-trace', slide).forEach((line, i) => {
    line.getAnimations().forEach(a => a.cancel());
    line.style.opacity = i === index - 1 ? '1' : '0';
    if (animate && i === index - 1) {
      const len = line.getTotalLength();
      effect(line, [{ strokeDasharray: len, strokeDashoffset: len }, { strokeDasharray: len, strokeDashoffset: 0 }], { duration: 300 });
    }
  });
}

/* Optional Gap / Parameter Lab Controller */
let gapPoints = [];
let gapLine = null;
const targetAmplitude = () => ($('#noise') ? Number($('#noise').value) * (calibration ? 0.45 : 1) : 0);

function initGapLab() {
  const ideal = $('#idealPath');
  if (!ideal || typeof d3 === 'undefined') return;
  const len = ideal.getTotalLength();
  gapPoints = d3.range(101).map(i => {
    const pt = ideal.getPointAtLength(len * i / 100);
    return { x: pt.x, y: pt.y, offset: Math.sin(i * 0.22) * 0.65 * Math.sin(Math.PI * i / 100) };
  });
  gapLine = d3.line().curve(d3.curveCatmullRom);
  $('#noise').oninput = () => {
    if (!Number($('#noise').value)) calibration = false;
    deck.position = calibration ? 2 : Number($('#noise').value) > 0 ? 1 : 0;
    updateGap(false);
    deck.updateControls();
  };
  $('#calibrate').onclick = () => choose(calibration ? 1 : 2);
  updateGap(false);
}

function drawGap() {
  if (!gapLine || !$('#realPath')) return;
  $('#realPath').setAttribute('d', gapLine(gapPoints.map(p => [p.x, p.y + p.offset * gapState.amplitude])));
}

function updateGap(interpolate = false) {
  if (!$('#noise')) return;
  if (gapAnimation) {
    gapAnimation.cancel();
    gapAnimation = null;
  }
  const val = Number($('#noise').value);
  $('#noiseValue').value = val;
  $('#calibrate').setAttribute('aria-pressed', String(calibration));
  $('#calibrate').textContent = calibration ? '取消校正示意' : '开启参数校正';
  const stage = calibration ? 2 : val > 0 ? 1 : 0;
  $('#gapTitle').textContent = ['1 · 基准曲线', '2 · 扰动偏差', '3 · 校准收敛'][stage];
  $('#gapCaption').textContent = [
    '灰色虚线表示理想模型给出的基准轨迹。',
    '青色实线展示外部扰动与噪声引起的输出偏移。',
    '引入实测数据校准后，轨迹误差显著收窄。'
  ][stage];
  $('#realPath').style.opacity = stage === 0 ? '0' : '1';
  if (interpolate && !motionOff() && !editing && !document.hidden && typeof anime !== 'undefined') {
    gapAnimation = anime.animate(gapState, {
      amplitude: targetAmplitude(),
      duration: 300,
      ease: 'outQuad',
      onUpdate: drawGap,
      onComplete: () => { gapAnimation = null; drawGap(); }
    });
  } else {
    gapState.amplitude = targetAmplitude();
    drawGap();
  }
}

/* Optional D3 Comparison Chart */
let chartAxis = null;
let scoreRows = null;

function initChart() {
  const svgNode = $('#resultsChart');
  const data = DECK_CONFIG.chartData || [];
  if (!svgNode || !data.length || typeof d3 === 'undefined') return;
  const svg = d3.select(svgNode);
  chartAxis = svg.append('g').attr('transform', 'translate(0, 355)');
  scoreRows = svg.selectAll('.score-row').data(data).join('g')
    .attr('class', 'score-row')
    .attr('transform', (_, i) => `translate(0, ${48 + i * 108})`);
  scoreRows.append('text').attr('y', 30).attr('font-size', 32).attr('fill', '#0f172a').text(d => d.name);
  scoreRows.append('rect').attr('class', 'bar-total').attr('x', 270).attr('y', 0).attr('height', 42).attr('rx', 5).attr('fill', '#cbd5e1');
  scoreRows.append('rect').attr('class', 'bar-win').attr('x', 270).attr('y', 0).attr('height', 42).attr('rx', 5).attr('fill', '#0d9488');
  scoreRows.append('text').attr('class', 'score-value').attr('x', 845).attr('y', 30).attr('font-size', 32).attr('fill', '#0f172a');
  svg.append('text').attr('x', 270).attr('y', 430).attr('font-size', 28).attr('fill', '#475569').text('青色：达标样本　灰色：总样本');

  const strip = $('.score-strip');
  if (strip) {
    const total = d3.sum(data, d => d.total);
    const wins = d3.sum(data, d => d.wins);
    for (let i = 0; i < total; i++) {
      if (i % 5 === 0) strip.appendChild(Object.assign(document.createElement('span'), { className: 'score-five' }));
      const mark = document.createElement('i');
      if (i < wins) mark.className = 'won';
      strip.lastElementChild.appendChild(mark);
    }
  }
  $$('[data-chart]').forEach(btn => btn.onclick = () => choose(btn.dataset.chart === 'count' ? 0 : 1));
  renderChart('count', false);
}

function renderChart(mode, animate = true) {
  if (!scoreRows) return;
  const changed = chartMode !== mode;
  chartMode = mode;
  const count = mode === 'count';
  const countEl = $('.score-count');
  const shareEl = $('.score-share');
  if (countEl && shareEl) {
    countEl.hidden = !count;
    shareEl.hidden = count;
  }
  const maxTotal = Math.max(...DECK_CONFIG.chartData.map(d => d.total), 10);
  const x = d3.scaleLinear().domain([0, count ? maxTotal : 100]).range([270, 815]);
  chartAxis.call(d3.axisBottom(x).ticks(5).tickFormat(v => count ? v : v + '%')).attr('font-size', 28).attr('color', '#475569');
  scoreRows.each(function (d) {
    const row = d3.select(this);
    const share = (d.wins / d.total) * 100;
    for (const [key, value] of [['total', count ? d.total : 100], ['win', count ? d.wins : share]]) {
      const bar = row.select('.bar-' + key).node();
      const oldW = Number(bar.getAttribute('width')) || 0;
      const newW = x(value) - x(0);
      bar.setAttribute('width', newW);
      if (animate && changed && oldW && this.closest('.slide')?.classList.contains('active')) {
        effect(bar, [{ transform: `scaleX(${oldW / newW})` }, { transform: 'scaleX(1)' }], { duration: 320 });
      }
    }
    row.select('.score-value').text(count ? `${d.wins}/${d.total}` : `${share.toFixed(1)}% (${d.wins}/${d.total})`);
  });
  $$('[data-chart]').forEach(btn => {
    const selected = btn.dataset.chart === mode;
    btn.setAttribute('aria-pressed', String(selected));
    btn.classList.toggle('btn--primary', selected);
    btn.classList.toggle('btn--secondary', !selected);
  });
}

function renderStep(page, step, animate) {
  const slide = slidesInOrder[page - 1];
  if (!slide) return;
  if ($$('[data-grammar]', slide).length) {
    const idx = step - 1;
    const defs = DECK_CONFIG.readingExplanations[page] || [];
    $('.citation', slide).classList.toggle('has-focus', step > 0);
    $$('[data-phrase]', slide).forEach(w => w.classList.toggle('focused', Number(w.dataset.phrase) === idx));
    $$('[data-grammar]', slide).forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
    $('.reading-explain', slide).textContent = step ? defs[idx] : readingDefaults.get(page);
  } else if ($('.flow-diagram', slide)) {
    displayFlow(page, step, animate);
  } else if ($('#gapSvg', slide)) {
    calibration = step === 2;
    $('#noise').value = step ? (Number($('#noise').value) || 80) : 0;
    updateGap(animate);
  } else if ($('#resultsChart', slide)) {
    renderChart(step ? 'percent' : 'count', animate);
  } else {
    interactiveChoices(slide).forEach((btn, i) => {
      const on = step === i + 1;
      btn.setAttribute('aria-pressed', String(on));
      const container = btn.closest('.word-card, .row, .retell-line');
      if (container) container.classList.toggle(container.matches('.word-card') ? 'current' : 'cue-row', on);
    });
  }
}

function choose(index) {
  if (editing) return;
  stopTeaching();
  deck.selectStep(index);
}

class SlidePresentation {
  constructor() {
    this.slides = slidesInOrder;
    this.current = 0;
    this.presented = false;
    this.position = 0;
    this.short = false;
    this.shortRoute = DECK_CONFIG.shortRoute.map(p => p - 1);
    $('#routeMode').value = 'full';
    this.scale();
    window.addEventListener('resize', () => this.scale());
    this.bind();
    this.show(deepLinkIndex() ?? 0, false);
  }

  scale() {
    const w = innerWidth;
    const h = innerHeight - (document.fullscreenElement ? 0 : 72);
    const s = Math.max(0, Math.min(w / 1920, h / 1080));
    $('#deckStage').style.transform = `translate(${(w - 1920 * s) / 2}px, ${Math.max(0, (h - 1080 * s) / 2)}px) scale(${s})`;
  }

  target(dir) {
    const pages = this.short ? this.shortRoute : this.slides.map((_, i) => i);
    return dir > 0 ? pages.find(i => i > this.current) : pages.findLast(i => i < this.current);
  }

  show(index, hash = true, fromBack = false) {
    if (!Number.isFinite(index)) return;
    index = Math.max(0, Math.min(this.slides.length - 1, Math.trunc(index)));
    if (this.short && !this.shortRoute.includes(index)) {
      this.short = false;
      $('#routeMode').value = 'full';
    }
    stopMotion();
    const previous = this.presented ? this.slides[this.current] : null;
    if (previous) renderStep(this.current + 1, 0, false);
    const direction = index < this.current ? -1 : 1;
    this.presented = true;
    const heldFocus = document.activeElement;
    this.current = index;
    this.slides.forEach((slide, i) => {
      const active = i === index;
      slide.classList.toggle('active', active);
      slide.classList.toggle('visible', active);
      slide.setAttribute('aria-hidden', String(!active));
      slide.inert = !active;
    });
    if (heldFocus?.closest('.slide, #prev, #next, #tocDialog') && !this.slides[index].contains(heldFocus)) {
      $('#deckStage').focus({ preventScroll: true });
    }
    if (hash) history.replaceState(null, '', `#/${index + 1}`);
    this.selectStep(fromBack ? lastStep(index + 1) : 0, false);
    if ($('#notesDialog').open) this.fillNotes();
    if (previous !== this.slides[index]) presentSlide(previous, this.slides[index], direction);
  }

  updateControls() {
    const pos = this.short ? this.shortRoute.indexOf(this.current) + 1 : this.current + 1;
    const total = this.short ? this.shortRoute.length : this.slides.length;
    $('#counter').textContent = `${String(pos).padStart(2, '0')} / ${String(total).padStart(2, '0')}`;
    $('#progress').style.width = (pos / total * 100) + '%';
    $('#tocTitle').textContent = this.short ? DECK_CONFIG.shortLabel : DECK_CONFIG.fullLabel;
    const end = lastStep(this.current + 1);
    $('#stepStatus').textContent = end ? `${this.position + 1} / ${end + 1} 步骤` : '';
    $('#prev').disabled = this.position === 0 && this.target(-1) === undefined;
    $('#next').disabled = this.position === end && this.target(1) === undefined;
    $$('[data-toc]').forEach(btn => {
      const i = Number(btn.dataset.toc);
      btn.hidden = this.short && !this.shortRoute.includes(i);
      if (i === this.current) btn.setAttribute('aria-current', 'page');
      else btn.removeAttribute('aria-current');
    });
  }

  selectStep(position, animate = true) {
    this.position = Math.max(0, Math.min(lastStep(this.current + 1), position));
    renderStep(this.current + 1, this.position, animate);
    this.updateControls();
  }

  step(dir) {
    if (editing) return;
    stopTeaching();
    const requested = this.position + dir;
    if (requested >= 0 && requested <= lastStep(this.current + 1)) {
      this.selectStep(requested);
      return;
    }
    const next = this.target(dir);
    if (next !== undefined) this.show(next, true, dir < 0);
  }

  fillNotes() {
    const notes = DECK_CONFIG.notes[this.current];
    $('#noteTitle').textContent = `${this.current + 1}. ${this.slides[this.current].querySelector('h2').textContent}`;
    const [body, fullBridge = ''] = notes.note.split('\n\n转场：');
    const shortBridge = this.short && DECK_CONFIG.shortBridges[this.current + 1];
    const bridge = shortBridge ? shortBridge.filter(Boolean).join('\n') : fullBridge;
    $('#noteCn').textContent = body;
    $('#noteEn').textContent = notes.en;
    $('#noteBridge').hidden = !bridge;
    $('#noteBridge').textContent = bridge ? '转场：' + bridge : '';
  }

  bind() {
    $('#prev').onclick = () => this.step(-1);
    $('#next').onclick = () => this.step(1);
    $('#toc').onclick = () => {
      stopMotion();
      $('#tocDialog').showModal();
      $('#tocDialog [aria-current="page"]')?.focus();
    };
    $('#noteButton').onclick = () => {
      stopMotion();
      this.fillNotes();
      $('#notesDialog').showModal();
    };
    $('#routeMode').onchange = e => {
      this.short = e.target.value === 'short';
      const idx = this.short && !this.shortRoute.includes(this.current) ? this.target(-1) ?? 0 : this.current;
      this.show(idx);
      setMenu(false);
      $('#deckStage').focus({ preventScroll: true });
      toast(this.short ? `已切换到${DECK_CONFIG.shortLabel}` : `已切换到${DECK_CONFIG.fullLabel}`);
    };
    $$('[data-go]').forEach(btn => btn.onclick = () => this.show(Number(btn.dataset.go) - 1));
    $$('[data-toc]').forEach(btn => btn.onclick = () => {
      $('#tocDialog').close();
      this.show(Number(btn.dataset.toc));
      $('#deckStage').focus({ preventScroll: true });
    });
    $$('[data-close]').forEach(btn => btn.onclick = () => $('#' + btn.dataset.close).close());
    document.addEventListener('keydown', e => this.onKey(e));
    window.addEventListener('hashchange', () => {
      const idx = deepLinkIndex();
      if (idx !== null) this.show(idx, false);
    });
    this.bindSwipe();
  }

  onKey(event) {
    const key = event.key.toLowerCase();
    if (event.defaultPrevented || event.isComposing || $('dialog[open]')) return;
    const menuOpen = $('#moreMenu').classList.contains('open');
    if (key === 'escape') {
      if (menuOpen) { setMenu(false); $('#more').focus(); }
      else if (editing) toggleEdit(false);
      else stopMotion();
      return;
    }
    if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && key === 's') {
      event.preventDefault();
      if (!event.repeat) exportDeck();
      return;
    }
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (menuOpen || editing || event.target.closest?.('input, select, textarea, [contenteditable=true], dialog')) return;

    const forward = ['arrowright', 'arrowdown', 'pagedown'].includes(key) ||
      (key === ' ' && !event.target.closest?.('nav button:not(#prev):not(#next), a'));
    const back = ['arrowleft', 'arrowup', 'pageup'].includes(key);
    if (forward || back) {
      event.preventDefault();
      if (!event.repeat) this.step(forward ? 1 : -1);
    } else if (key === 'home' || key === 'end') {
      event.preventDefault();
      const last = this.short ? this.shortRoute.at(-1) : this.slides.length - 1;
      this.show(key === 'home' ? 0 : last);
    } else if (!event.repeat) {
      if (key === 'n') $('#noteButton').click();
      if (key === 'e') toggleEdit();
      if (key === 'f') fullscreen();
      if (key === 'm') toggleMotion();
    }
  }

  bindSwipe() {
    let touch = null;
    const stage = $('#deckStage');
    stage.addEventListener('touchstart', e => {
      touch = null;
      if (editing || e.touches.length !== 1 || e.target.closest('button, input, a, [contenteditable=true]')) return;
      touch = { id: e.touches[0].identifier, x: e.touches[0].clientX, y: e.touches[0].clientY };
    }, { passive: true });
    stage.addEventListener('touchend', e => {
      if (!touch) return;
      const end = [...e.changedTouches].find(t => t.identifier === touch.id);
      if (end) {
        const dx = end.clientX - touch.x;
        const dy = end.clientY - touch.y;
        if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.5) this.step(dx < 0 ? 1 : -1);
      }
      touch = null;
    }, { passive: true });
  }
}

/* Bind per-slide interactive widgets */
slidesInOrder.forEach(slide => {
  interactiveChoices(slide).forEach((btn, i) => btn.onclick = () => choose(deck.position === i + 1 ? 0 : i + 1));
  $$('[data-grammar]', slide).forEach((btn, i) => btn.onclick = () => choose(i + 1));
  $$('[data-pipe]', slide).forEach((btn, i) => btn.onclick = () => choose(i));
});

if ($('#flowStep')) $('#flowStep').onclick = () => deck.step(1);
if ($('#flowReset')) $('#flowReset').onclick = () => choose(0);
if ($('#flowReplay')) {
  $('#flowReplay').onclick = () => {
    if (editing || motionOff()) return;
    if (teachingTimer && !teachingPaused) {
      clearTimeout(teachingTimer);
      teachingTimer = null;
      teachingPaused = true;
      $('#flowReplay').textContent = '继续播放';
      return;
    }
    if (!teachingPaused) deck.selectStep(0, false);
    teachingPaused = false;
    $('#flowReplay').textContent = '暂停演示';
    const maxStep = lastStep(deck.current + 1);
    const advance = () => {
      deck.selectStep(deck.position + 1);
      if (deck.position >= maxStep) stopTeaching();
      else teachingTimer = setTimeout(advance, 1100);
    };
    teachingTimer = setTimeout(advance, 900);
  };
}

async function fullscreen() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    toast('浏览器未允许全屏，可使用系统全屏快捷键。');
  }
}

function updateMotionControl() {
  const btn = $('#motionButton');
  btn.disabled = reducedQ.matches;
  btn.textContent = reducedQ.matches ? '系统已减少动效' : userMotionOff ? '开启动效' : '关闭动效';
}

function toggleMotion() {
  if (reducedQ.matches) return;
  userMotionOff = !userMotionOff;
  document.documentElement.dataset.motion = userMotionOff ? 'off' : '';
  stopMotion();
  updateMotionControl();
  toast(userMotionOff ? '动效已关闭。' : '动效已开启。');
}

/* Inline editing + standalone HTML export */
const editEls = $$('[data-edit]');
const editDefaults = editEls.map(el => el.innerHTML);
const exportedId = document.documentElement.dataset.exportId;
const storageKey = exportedId ? `${DECK_CONFIG.storageKey}:${exportedId}` : DECK_CONFIG.storageKey;

try {
  const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
  editEls.forEach((el, i) => { if (typeof saved[i] === 'string') el.innerHTML = saved[i]; });
} catch {}

function saveEdits() {
  const changes = {};
  editEls.forEach((el, i) => { if (el.innerHTML !== editDefaults[i]) changes[i] = el.innerHTML; });
  try { localStorage.setItem(storageKey, JSON.stringify(changes)); } catch {}
}

function toggleEdit(force) {
  editing = force ?? !editing;
  stopMotion();
  document.body.classList.toggle('edit-active', editing);
  editEls.forEach(el => { el.contentEditable = String(editing); });
  $('#editButton').textContent = editing ? '结束编辑' : '编辑文字';
}

editEls.forEach(el => {
  el.addEventListener('input', saveEdits);
  el.addEventListener('paste', e => {
    e.preventDefault();
    document.execCommand('insertText', false, e.clipboardData.getData('text/plain'));
  });
});

function exportDeck() {
  stopMotion();
  const clone = authoredPage.cloneNode(true);
  clone.dataset.exported = 'true';
  clone.dataset.exportId = Date.now().toString(36) + Math.random().toString(36).slice(2);
  clone.dataset.motion = userMotionOff ? 'off' : '';
  $$('[data-edit]', clone).forEach((el, i) => { if (editEls[i]) el.innerHTML = editEls[i].innerHTML; });
  const url = URL.createObjectURL(new Blob(['<!DOCTYPE html>\n' + clone.outerHTML], { type: 'text/html;charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = DECK_CONFIG.exportFilename || 'presentation-edited.html';
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  toast('已导出离线 HTML。');
}

$('#more').onclick = () => setMenu(!$('#moreMenu').classList.contains('open'));
document.addEventListener('click', e => { if (!e.target.closest('.more-wrap')) setMenu(false); });
$('#fullButton').onclick = fullscreen;
$('#motionButton').onclick = toggleMotion;
$('#editButton').onclick = () => toggleEdit();
$('#exportButton').onclick = exportDeck;
$('#printButton').onclick = () => { setMenu(false); stopMotion(); window.print(); };
window.addEventListener('beforeprint', stopMotion);
document.addEventListener('visibilitychange', () => { if (document.hidden) stopMotion(); });
reducedQ.addEventListener('change', () => { stopMotion(); updateMotionControl(); });

let hudTimer;
function showHud() {
  document.documentElement.classList.add('hud-visible');
  clearTimeout(hudTimer);
  hudTimer = setTimeout(() => document.documentElement.classList.remove('hud-visible'), 1800);
}
document.addEventListener('fullscreenchange', () => {
  document.documentElement.classList.toggle('is-fullscreen', !!document.fullscreenElement);
  deck.scale();
  if (document.fullscreenElement) { setMenu(false); showHud(); }
});
document.addEventListener('pointermove', e => { if (document.fullscreenElement && e.clientY > innerHeight - 85) showHud(); });

updateMotionControl();
initGapLab();
initChart();
window.deck = new SlidePresentation();
