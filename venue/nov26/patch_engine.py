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
rep("else if (k === 'vo') { a.volume = 1; }", "else if (k === 'vo') { a.volume = 1; } else if (k === 'hoho') { a.volume = 0.75; }")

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
    if (av) {
      var im = el('img', 'intro-img', introEl); im.src = A.ui.avatar; im.draggable = false; im.alt = '';
      /* stand on the side that hides fewer + markers (avatar ~ 36% x 52% of the room, bubble above her) */
      var cover = function (left) { var n = 0; C.slots.forEach(function (z) { var x = z.hot[0], y = z.hot[1]; var ax = left ? x < 36 : x > 64, bx = left ? (x > 3 && x < 70) : (x > 30 && x < 97); if ((ax && y > 46) || (bx && y > 30 && y < 48)) n++; }); return n; };
      if (cover(true) < cover(false)) introEl.classList.add('side-l');
      QA.introCover = Math.min(cover(true), cover(false));
    }
    var b = el('div', 'intro-bubble' + (I.sticker && A.ui.introSticker ? ' intro-sticker' : ''), introEl);
    if (I.sticker && A.ui.introSticker) { var si = el('img', 'intro-sticker-img', b); si.src = A.ui.introSticker; si.alt = I.line; si.draggable = false; }
    else el('div', 'intro-text', b).textContent = I.line;
    var fit = function () {
      if (!introEl) return; var r = scene.getBoundingClientRect(); if (r.width < 10) return;
      var rr = root.getBoundingClientRect(); introEl.style.left = Math.round(r.left - rr.left) + 'px'; introEl.style.top = Math.round(r.top - rr.top) + 'px'; introEl.style.width = Math.round(r.width) + 'px'; introEl.style.height = Math.round(r.height) + 'px';
      introEl.style.setProperty('--ss', Math.round(r.width) + 'px');
      /* portrait phones: the line sits in the free band above the room instead of over the + markers */
      var band = !av && r.top >= 96 && innerHeight > innerWidth && (!I.sticker || r.top >= r.width * 0.32 + 76); introEl.classList.toggle('in-band', band);
      if (band) { introEl.style.setProperty('--band', Math.round(r.top) + 'px'); }
    };
    fit(); [30, 120, 400, 900].forEach(function (t) { setTimeout(fit, t); }); window.addEventListener('resize', function () { setTimeout(fit, 60); });
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (introEl) introEl.classList.add('on'); }); });
    hotLayer.style.transition = 'opacity .45s ease'; hotLayer.classList.add('intro-hold'); /* + markers wait for the intro, so nothing hides under the avatar or the line */
    var gone = false, go = function () { if (gone || !introEl) return; gone = true; hotLayer.classList.remove('intro-hold'); var e = introEl; e.classList.remove('on'); e.classList.add('off'); setTimeout(function () { if (e.parentNode) e.parentNode.removeChild(e); if (introEl === e) introEl = null; }, 650); };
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
rep("    rateEl.style.setProperty('--fw', Math.round(land ? Math.min(W, 1400) * 0.62 : W) + 'px');\n  }",
    "    rateEl.style.setProperty('--fw', Math.round(land ? Math.min(W, 1400) * 0.62 : W) + 'px');\n"
    "    /* 2026-12-01 sweep fix: shrink the frame until logo, avatar, frame and Download all fit on screen (iPad portrait cut both ends) */\n"
    "    for (var fitN = 0; fitN < 8; fitN++) {\n"
    "      var top = 1e9, bot = -1e9, lef = 1e9, rig = -1e9;\n"
    "      [].slice.call(rateEl.querySelectorAll('.re-logo, .re-card, .re-av, .re-bubble, .re-cta .cta-image')).forEach(function (e) { if (getComputedStyle(e).display === 'none') return; var r = e.getBoundingClientRect(); top = Math.min(top, r.top - rr.top); bot = Math.max(bot, r.bottom - rr.top); lef = Math.min(lef, r.left - rr.left); rig = Math.max(rig, r.right - rr.left); });\n"
    "      var over = Math.max(0, 10 - top) + Math.max(0, bot - H + 10) + Math.max(0, 6 - lef) + Math.max(0, rig - W + 6);\n"
    "      if (over < 2) break;\n"
    "      c *= Math.max(0.8, 1 - over / Math.max(H, W) * 1.3); rateEl.style.setProperty('--c', Math.round(c) + 'px');\n"
    "    }\n  }")

# ---------- 2026-12-01 Olha's feedback (Asana Nov26_playable, comment 1221017203826272) ----------
# (4) intro stays until the first tap; hand/auto-open wait for it
rep("    idleTimer = setTimeout(fn, started ? 3800 : ((C.hook || C.intro) ? (C.handEarly || 2400) : 700));",
    "    var fn2 = function () { if (introEl) { idleTimer = setTimeout(fn2, 400); return; } fn(); };\n"
    "    idleTimer = setTimeout(fn2, started ? 3800 : ((C.hook || C.intro) ? (C.handEarly || 2400) : 700));")
rep("    setTimeout(go, C.introMs || 3400);",
    "    if (C.introMs) setTimeout(go, C.introMs);\n"
    "    if (C.introBtn) { var ib = el('div', 'intro-btn', b); ib.textContent = C.introBtn; }\n"
    "    document.body.classList.add('intro-up');")
rep("hotLayer.classList.remove('intro-hold'); var e = introEl;",
    "hotLayer.classList.remove('intro-hold'); document.body.classList.remove('intro-up'); var e = introEl; setTimeout(function () { if (!started) pointHandAtNextHotspot(); }, 700);")

# (1) browse: the panel stays open after a pick; tapping cards swaps live; another + opens its panel (like the game)
rep("        im.draggable = false;\n      }\n      card.addEventListener",
    "        im.draggable = false;\n      }\n      if (C.browse && slot._picked === opt.img) card.classList.add('card-sel');\n      card.addEventListener")
rep("    setTimeout(function () {\n      closeTray();\n      busy = false;",
    "    clearTimeout(endTimer); clearTimeout(browseTimer);\n"
    "    setTimeout(function () {\n      if (!C.browse) closeTray();\n      busy = false;")
rep("      if (picksDone >= totalSlots) setTimeout(C.ending === 'rating' ? ratingEnd : (C.ending === 'vote' ? submitBeat : payoff), C.ending === 'vote' ? 600 : (C.ending === 'rating' ? 650 : 850));",
    "      /* (5) browse: the end waits until the player stops switching (each card tap restarts the wait) */\n"
    "      if (picksDone >= totalSlots && C.browse) { endTimer = setTimeout(function () { if (!busy) { closeTray(); C.ending === 'rating' ? ratingEnd() : payoff(); } }, C.endWait || 2600); return; }\n"
    "      if (picksDone >= totalSlots) setTimeout(C.ending === 'rating' ? ratingEnd : (C.ending === 'vote' ? submitBeat : payoff), C.ending === 'vote' ? 600 : (C.ending === 'rating' ? 650 : 850));\n"
    "      if (C.browse) { var mbb = repick ? null : midFor(); if (mbb) midBeat(mbb);\n"
    "        /* the open panel never hides a +: where it sits over the room (desktop / landscape) it folds away after a pause */\n"
    "        browseTimer = setTimeout(function () { if (busy) return; if (trayInRoomNow()) { closeTray(); QA.state = 'idle'; } pointHandAtNextHotspot(); }, C.browseWait || 2200); return; }")
rep("  function slotById(id) {",
    "  var endTimer = null, browseTimer = null;\n"
    "  function trayInRoomNow() { var t = trayGrid.getBoundingClientRect(), sr = scene.getBoundingClientRect(); return t.top < sr.bottom - 4 && t.bottom > sr.top; }\n"
    "  function slotById(id) {")
rep("  function onHotspot(slot, auto) {\n    if (busy) { if (!auto) pendingSlot = slot; return; }",
    "  function onHotspot(slot, auto) {\n    if (busy) { if (!auto) pendingSlot = slot; return; }\n    if (C.browse) { clearTimeout(browseTimer); if (endTimer) { clearTimeout(endTimer); endTimer = setTimeout(function () { if (!busy) { closeTray(); C.ending === 'rating' ? ratingEnd() : payoff(); } }, (C.endWait || 2600) + 2400); } }")

# (2) the VENUE logo opens the store during play (from the first pick; the network wrapper still needs 2+ taps)
rep("      if (picksDone === 3 && C.logoCta === true) {", "      if (picksDone >= (C.logoCtaAfter || 3) && C.logoCta === true) {")

# (3) pops in the middle of the room
rep("    var p = el('div', 'cheer-pop-pill', root); p.textContent = mb.text;\n    var sr = scene.getBoundingClientRect(), rr = root.getBoundingClientRect(), band = sr.top - rr.top, sideB = sr.left - rr.left;",
    "    var p = el('div', 'cheer-pop-pill', root); p.textContent = mb.text;\n    var sr = scene.getBoundingClientRect(), rr = root.getBoundingClientRect(), band = sr.top - rr.top, sideB = sr.left - rr.left;\n"
    "    if (C.popCenter) { p.style.left = Math.round(sr.left - rr.left + sceneSide / 2) + 'px'; p.style.top = Math.round(sr.top - rr.top + sceneSide * 0.42) + 'px'; p.classList.add('pop-center'); }\n    else {")
rep("      p.style.top = Math.round(sr.top - rr.top + sceneSide * best[1]) + 'px'; }\n    }\n    play('sparkle');",
    "      p.style.top = Math.round(sr.top - rr.top + sceneSide * best[1]) + 'px'; }\n    }\n    }\n    play('sparkle');")

# ---------- 2026-12-01 critic round 2 ----------
# (1) no hand, chip or idle hand while the intro is up (Limor: no hand on the intro)
rep("  function pointHandAtNextHotspot() {\n", "  function pointHandAtNextHotspot() {\n    if (introEl) return;\n")
rep("  function pointHandAtMarker(slot) {\n", "  function pointHandAtMarker(slot) {\n    if (introEl) return;\n")
rep("  function showChipFor(next) {\n", "  function showChipFor(next) {\n    if (introEl) return;\n")
rep("    if (!C.idleWatch || hooking || !hand || !QA.beats.roomShown) return;", "    if (!C.idleWatch || hooking || !hand || !QA.beats.roomShown || introEl) return;")
# (7) pops on phones: just above the room, where the eye is, and a little longer
rep("    if (rr.width <= rr.height && band >= 90) p.style.top = Math.round(Math.max(logoBottom() + 28, band * 0.58)) + 'px';",
    "    if (rr.width <= rr.height && band >= 90) { p.style.top = Math.round(Math.max(logoBottom() + 30, band - 40)) + 'px'; p.classList.add('pop-phone'); }")
rep("    setTimeout(function () { p.classList.remove('on'); }, 1250);\n    setTimeout(function () { if (p.parentNode) p.parentNode.removeChild(p); }, 1700);",
    "    setTimeout(function () { p.classList.remove('on'); }, 1800);\n    setTimeout(function () { if (p.parentNode) p.parentNode.removeChild(p); }, 2250);")
# (4) end card: a class when a speaker (avatar / Santa) leans on the frame
rep("    if (R.avatar && A.ui.avatarEnd) { var ra = el('img', 're-av', card);", "    if (R.avatar && A.ui.avatarEnd) { rateEl.classList.add('re-has-av'); var ra = el('img', 're-av', card);")

# (5) Limor 1 Dec: Christmas end cards show 5 stars instead of "★ ???"
rep("    var pill = el('div', 're-pill', card);\n", "    var pill = el('div', 're-pill', card);\n    if (R.stars) pill.classList.add('re-pill-stars');\n")
rep("    el('span', 're-q', pill).textContent = R.score || '?.??';\n",
    "    if (R.stars) { pill.innerHTML = ''; for (var si = 0; si < R.stars; si++) { if (A.ui.star) { var s5 = el('img', 're-star', pill); s5.src = A.ui.star; s5.draggable = false; } else el('span', 're-star-t', pill).textContent = '\u2605'; } }\n    else el('span', 're-q', pill).textContent = R.score || '?.??';\n")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
