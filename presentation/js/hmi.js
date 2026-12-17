/* Inspection screen, concept demo (Part C, slide 11), drawn as a card on the drawing sheet.
 * Everything shown is SCRIPTED (js/hmi-data.js, from animation/demo_flags.py); no model runs,
 * and the slide says so. Two states: 0 = the six AOI alarms on board 02, waiting;
 * 1 (one →) = every AI result at once, with the count of areas left for a person. */
(function () {
  'use strict';
  const D = window.HMI_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  const slide = document.getElementById('s-hmi');
  if (!slide || !D) return;
  const $ = id => document.getElementById(id);
  const B = D['02'], F = B.flags;
  const LABEL = { false: 'False alarm', unsure: 'Not sure' };
  let state = 0;

  $('hmi-img').src = B.img;
  $('hmi-boxes').innerHTML = F.map(f =>
    `<span class="hb" data-id="${f.id}" data-v="${f.verdict}" style="left:${f.box[0] * 100}%;top:${f.box[1] * 100}%;width:${f.box[2] * 100}%;height:${f.box[3] * 100}%"><i>${f.id}</i></span>`).join('');
  $('hmi-list').innerHTML = F.map(f =>
    `<li data-id="${f.id}" data-v="${f.verdict}"><img src="${f.img}" alt=""><i>${f.id}</i>` +
    `<p class="r"><b>${f.ref}</b><span class="aoi">AOI: ${f.aoi}</span><span class="ai">${f.ai}</span></p>` +
    `<span class="chip"><span class="w">Waiting for AI</span><span class="d">${LABEL[f.verdict] || f.cls}</span></span></li>`).join('');

  function render(n) {
    state = n ? 1 : 0;
    slide.dataset.state = state;
    const nFalse = F.filter(f => f.verdict === 'false').length, nPerson = F.length - nFalse;
    $('hmi-sum').innerHTML = state
      ? `<b>${F.length}</b> AOI alarms <span class="ar">→</span> <b class="go">${nFalse}</b> false alarms cleared <span class="ar">→</span> <b class="stop">${nPerson}</b> areas for a person`
      : `<b>${F.length}</b> AOI alarms on board 02, waiting for the AI`;
  }

  H['s-hmi'] = {
    enter() {},
    step(n) { render(n); },
    get state() { return state; }
  };
  render(0);
})();
