/* Workflow animation slide: manual start, pause/resume, restart, offline fallback. */
(function () {
  'use strict';
  const H = (window.DeckHooks = window.DeckHooks || {});
  const slide = document.getElementById('s-video');
  const v = document.getElementById('wf-video');
  const play = document.getElementById('wf-play');
  const st = document.getElementById('wf-state');
  if (!slide || !v) return;
  let stTimer;
  function state(msg) { st.textContent = msg; slide.classList.add('show-state'); clearTimeout(stTimer); stTimer = setTimeout(() => slide.classList.remove('show-state'), 1400); }
  function reset() { v.pause(); try { v.currentTime = 0; } catch (e) {} slide.classList.remove('playing', 'ended'); }
  function toggle() {
    if (slide.classList.contains('failed')) return;
    if (v.ended) { restart(); return; }
    if (v.paused) { const p = v.play(); if (p && p.catch) p.catch(err => { console.warn(err); fail('Playback blocked: ' + err.name); }); }
    else { v.pause(); state('Paused. Press Enter to resume'); }
  }
  function restart() { reset(); const p = v.play(); if (p && p.catch) p.catch(() => {}); state('Restarted'); }
  function fail(why) { slide.classList.add('failed'); window.DeckToast && window.DeckToast('Video unavailable — showing storyboard fallback'); console.warn('video fallback:', why); }
  v.addEventListener('play', () => { slide.classList.add('playing'); slide.classList.remove('ended'); });
  v.addEventListener('pause', () => { if (!v.ended) slide.classList.remove('playing'); });
  v.addEventListener('ended', () => { slide.classList.remove('playing'); slide.classList.add('ended'); state('Finished. → next slide, R replays'); });
  v.addEventListener('error', () => fail(v.error && v.error.code));
  play.addEventListener('click', toggle);
  v.addEventListener('click', toggle);

  H['s-video'] = {
    enter() { reset(); },
    leave() { reset(); },
    key(e) {
      if (e.key === 'Enter' || e.key === 'k' || e.key === 'K') { toggle(); return true; }
      if (e.key === 'r' || e.key === 'R') { restart(); return true; }
      if (e.key === ' ' && !v.paused) { v.pause(); return true; }
      return false;
    },
    next() {
      // While playing, → pauses instead of skipping away by accident; press → again to leave.
      if (!v.paused && !v.ended) { v.pause(); state('Paused. Press → again to continue'); return true; }
      return false;
    }
  };
})();
