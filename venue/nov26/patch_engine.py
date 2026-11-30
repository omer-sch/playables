"""engine_new.js (Nov 12 Venue engine) -> engine_nov.js with the Nov26 brief (Limor, Asana 1221020857544347):
- C.intro = {line, avatar}: opening line in a speech bubble; with avatar:true the avatar (A.ui.avatar) stands in the
  room's lower right with the bubble above her. Leaves on the first tap or after introMs. Pointer-events none.
- C.rating.lines: end-card headline lines; C.rating.noHand; C.rating.avatar -> A.ui.avatarEnd leaning on the frame;
  C.rating.bubble = {big, text}: small speech bubble on the frame corner (Christmas "Ho Ho Ho");
  C.rating.sound: audio key played when the end card lands; C.rating.theme: css class on the end card.
"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)

# audio: extra one-shot
rep("['music', 'open', 'reveal', 'sparkle', 'tick', 'vo']", "['music', 'open', 'reveal', 'sparkle', 'tick', 'vo', 'hoho']")
rep("else if (k === 'vo') { a.volume = 1; }", "else if (k === 'vo' || k === 'hoho') { a.volume = 1; }")

# hand waits for the intro like it waits for the hook
rep("idleTimer = setTimeout(fn, started ? 3800 : (C.hook ? (C.handEarly || 2400) : 700));",
    "idleTimer = setTimeout(fn, started ? 3800 : ((C.hook || C.intro) ? (C.handEarly || 2400) : 700));")

# intro, built right after the hook block
rep("    buildHotspots();\n", "    buildHotspots();\n    if (C.intro) buildIntro();\n")

intro_fn = r'''
  /* ---------- Nov26 intro: avatar + speech bubble, or the line alone ---------- */
  var introEl = null;
  function buildIntro() {
    var I = C.intro, av = I.avatar && A.ui.avatar;
    introEl = el('div', 'intro' + (av ? ' intro-av' : ' intro-line'), root);
    if (av) { var im = el('img', 'intro-img', introEl); im.src = A.ui.avatar; im.draggable = false; im.alt = ''; }
    var b = el('div', 'intro-bubble', introEl); b.textContent = I.line;
    var fit = function () {
      if (!introEl) return; var r = scene.getBoundingClientRect(); if (r.width < 10) return;
      var rr = root.getBoundingClientRect(); introEl.style.left = Math.round(r.left - rr.left) + 'px'; introEl.style.top = Math.round(r.top - rr.top) + 'px'; introEl.style.width = Math.round(r.width) + 'px'; introEl.style.height = Math.round(r.height) + 'px';
      introEl.style.setProperty('--ss', Math.round(r.width) + 'px');
      /* portrait phones: the line sits in the free band above the room instead of over the + markers */
      var band = !av && r.top >= 96 && innerHeight > innerWidth; introEl.classList.toggle('in-band', band);
      if (band) { introEl.style.setProperty('--band', Math.round(r.top) + 'px'); }
    };
    fit(); [30, 120, 400, 900].forEach(function (t) { setTimeout(fit, t); }); window.addEventListener('resize', function () { setTimeout(fit, 60); });
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (introEl) introEl.classList.add('on'); }); });
    var gone = false, go = function () { if (gone || !introEl) return; gone = true; var e = introEl; e.classList.remove('on'); e.classList.add('off'); setTimeout(function () { if (e.parentNode) e.parentNode.removeChild(e); if (introEl === e) introEl = null; }, 650); };
    setTimeout(go, C.introMs || 3400);
    var t0 = Date.now();
    document.addEventListener('pointerdown', function introTap() { if (Date.now() - t0 < 350) return; document.removeEventListener('pointerdown', introTap, true); go(); }, true);
    QA.beats.intro = Date.now();
  }
'''
rep("  /* ---------- payoff ---------- */", intro_fn + "  /* ---------- payoff ---------- */")

# rating end card additions
rep("    var frame = el('div', 're-frame', card);",
    "    if (R.theme) rateEl.classList.add(R.theme);\n    var frame = el('div', 're-frame', card);")
rep("    el('span', 're-q', pill).textContent = R.score || '?.??';",
    "    el('span', 're-q', pill).textContent = R.score || '?.??';\n"
    "    if (R.avatar && A.ui.avatarEnd) { var ra = el('img', 're-av', card); ra.src = A.ui.avatarEnd; ra.draggable = false; ra.alt = ''; }\n"
    "    if (R.bubble) { var rb = el('div', 're-bubble', card); if (R.bubble.big) el('div', 're-b-big', rb).textContent = R.bubble.big; if (R.bubble.text) el('div', 're-b-text', rb).textContent = R.bubble.text; }")
rep("    el('div', 're-title', side).textContent = R.title || \"Find out your design's rating\";",
    "    var rt = el('div', 're-title', side);\n"
    "    if (R.lines) { R.lines.forEach(function (ln, i) { el('div', 're-l re-l' + i, rt).textContent = ln; }); rateEl.classList.add('re-lines'); }\n"
    "    else rt.textContent = R.title || \"Find out your design's rating\";")
rep("    setTimeout(function () { ecHand(cta.querySelector('.cta-image'), rateEl); }, 1900);",
    "    if (!R.noHand) setTimeout(function () { ecHand(cta.querySelector('.cta-image'), rateEl); }, 1900);\n"
    "    if (R.sound) setTimeout(function () { play(R.sound); }, R.soundAt || 1000);")
rep("    rateEl.style.setProperty('--c', Math.round(c) + 'px');",
    "    if (C.rating && C.rating.cScale) c *= C.rating.cScale;\n    rateEl.style.setProperty('--c', Math.round(c) + 'px');")
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
