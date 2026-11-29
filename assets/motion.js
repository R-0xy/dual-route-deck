/* Lightweight Web Animations API slide transition helper. */
const visualEffects = new Set();
const softEase = 'cubic-bezier(.2,.72,.22,1)';

function effect(el, frames, options = {}) {
  if (!el || !el.animate || motionOff() || editing || document.hidden) return;
  const animation = el.animate(frames, {
    duration: 320,
    easing: softEase,
    fill: 'backwards',
    ...options
  });
  visualEffects.add(animation);
  const release = () => visualEffects.delete(animation);
  animation.onfinish = release;
  animation.oncancel = release;
  return animation;
}

function settleVisuals() {
  for (const animation of visualEffects) animation.cancel();
  visualEffects.clear();
  $$('.slide.departing').forEach(slide => slide.classList.remove('departing'));
}

function enterGroup(root, selector, { delay = 35, step = 50, distance = 8, axis = 'Y', duration = 320 } = {}) {
  $$(selector, root).forEach((el, i) => {
    effect(
      el,
      [
        { opacity: 0.56, transform: `translate${axis}(${distance}px)` },
        { opacity: 1, transform: 'none' }
      ],
      { delay: delay + i * step, duration }
    );
  });
}

function presentSlide(previous, slide, direction) {
  if (motionOff() || editing || document.hidden || !slide.animate) return;
  const chapterChange = previous && previous.dataset.chapter !== slide.dataset.chapter;
  if (previous && previous !== slide) {
    previous.classList.add('departing');
    const dissolve = effect(previous, [{ opacity: 1 }, { opacity: 0 }], {
      duration: chapterChange ? 180 : 120,
      easing: 'linear'
    });
    dissolve?.addEventListener('finish', () => previous.classList.remove('departing'), { once: true });
  }
  if (slide.classList.contains('cover')) {
    enterGroup(slide, '.cover-copy h1, .cover-cn, .cover-sub, .cover-copy button', { step: 50, distance: 12 });
    return;
  }
  enterGroup(slide, '.slide-header > div', {
    delay: 0,
    distance: direction * (chapterChange ? 16 : 8),
    axis: 'X',
    duration: 260
  });
  enterGroup(slide, '.citation, .word-card, .row, .card-box, .pipeline, .gap-lab > div, .result-summary, .closing-text > p', {
    step: 45,
    distance: 8
  });
}
