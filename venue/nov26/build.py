"""Build one Nov26 Venue playable.
python3 build.py <pack.json> <event.json> <out.html>
Template = the live approved Full build venue/vote/trend-193.html (wrapper, layout, styles, hero-fit, UI art, SFX).
We swap: engine (engine_new -> engine_nov), CFG (slots + Nov26 copy/ending), ASSETS (kit images + optional music/sfx/avatar).
"""
import base64, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
pack_p, ev_p, out_p = sys.argv[1:4]
P = json.load(open(pack_p)); E = json.load(open(ev_p))
tpl = open(os.path.join(here, '../vote/trend-193.html'), encoding='utf-8').read()
# 2026-12-15 Fable (Dec26 round 1): after the wrapper flips a label below its +, the engine's late clampChip
# re-triggers fitChip, which then read its own flipped top as the 'above' base and put the label ON the +.
# Patched only in the build output (the template is a live approved file and stays untouched).
_fc_old = "var engBelow = c.classList.contains('chip-below') && !c.classList.contains('v37-below');\n    var cr = R(c), ax = cr.left + cr.width / 2, ay = engBelow ? cr.top - 8 : cr.bottom + 8;"
_fc_new = "var engBelow = c.classList.contains('chip-below') && !c.classList.contains('v37-below'), wasFlip = c.classList.contains('v37-below');\n    var cr = R(c), ax = cr.left + cr.width / 2, ay = (engBelow || wasFlip) ? cr.top - 8 : cr.bottom + 8;"
_fc_old2 = "var top0 = engBelow ? (parseFloat(c.style.top) - 14) + '%' : c.style.top,"
_fc_new2 = "var top0 = (engBelow || wasFlip) ? (parseFloat(c.style.top) - 14) + '%' : c.style.top,"

eng_old = open(os.path.join(here, '../src/engine_new.js'), encoding='utf-8').read()
eng_new = open(os.path.join(here, 'engine_nov.js'), encoding='utf-8').read()
css = open(os.path.join(here, 'nov.css'), encoding='utf-8').read()
dec = json.JSONDecoder()

i = tpl.index('window.PLAYABLE_CFG=') + len('window.PLAYABLE_CFG=')
cfg, n = dec.raw_decode(tpl[i:]); cfg_end = i + n
j = tpl.index(';window.PLAYABLE_ASSETS=', cfg_end) + len(';window.PLAYABLE_ASSETS=')
ast, m = dec.raw_decode(tpl[j:]); ast_end = j + m

def uri(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()

# ---- CFG ----
cfg['slots'] = P['slots']
cfg['title'] = E['name']
cfg['copy']['hero'] = []; cfg['copy']['verb'] = ''; cfg['copy']['rest'] = ''
cfg['hook'] = False
cfg['intro'] = E['intro']; cfg['introMs'] = E.get('introMs', 3400); cfg['handEarly'] = E.get('handEarly', 3600)
for k in ('introBtn', 'browse', 'logoCta', 'logoCtaAfter', 'popCenter', 'endWait', 'stickerRatio', 'endBgFinal', 'dec26', 'hotLand', 'introCardW', 'introCardWLand'):
    if k in E: cfg[k] = E[k]
cfg['ending'] = 'rating'
cfg['rating'] = E['rating']
n = len(P['slots'])
cfg['midBeats'] = [{'after': a, 'text': t, 'light': True} for a, t in zip(E.get('beatsAfter', [2, max(3, n // 2 + 1), n - 1]), ['Beautiful!', 'Great choice!', 'Looks amazing!'])]

# ---- ASSETS ----
A = {k: P['assets'][k] for k in ('room', 'roomTiny', 'items', 'thumbs', 'blanks', 'shadows', 'boxes')}
A['ui'] = {k: v for k, v in ast['ui'].items() if k != 'duels'}
A['audio'] = dict(ast['audio'])
for k, p in E.get('audio', {}).items(): A['audio'][k] = uri(p, 'audio/mpeg')
for k, p in E.get('ui', {}).items(): A['ui'][k] = uri(p, 'image/webp' if p.endswith('.webp') else 'image/png')
A['endcardImgs'] = []; A['endcardHtml'] = ast['endcardHtml']; A['endcardTable'] = ast['endcardTable']

h = tpl[:i] + json.dumps(cfg, ensure_ascii=False) + tpl[cfg_end:j] + json.dumps(A, ensure_ascii=False) + tpl[ast_end:]
assert h.count(eng_old) == 1
h = h.replace(eng_old, eng_new)
if E.get('dec26'):
    assert h.count(_fc_old) == 1 and h.count(_fc_old2) == 1, 'fitChip patch target moved'
    h = h.replace(_fc_old, _fc_new).replace(_fc_old2, _fc_new2)
    _fp_old = "p.style.width = Math.round(side - 20) + 'px';\n    p.style.top = Math.round((logo ? R(logo).bottom - rr.top : 50) + 10) + 'px';"
    assert h.count(_fp_old) == 1, 'fitPill patch target moved'
    h = h.replace(_fp_old, "p.style.width = Math.round(side - 28) + 'px'; p.style.setProperty('left', '14px', 'important');\n    p.style.top = Math.round((logo ? R(logo).bottom - rr.top : 50) + 14) + 'px';")
h = h.replace('</head>', '<style>' + css + '</style></head>', 1)
h = re.sub(r"<title>[^<]*</title>", f"<title>{E['name']}</title>", h, count=1)
open(out_p, 'w', encoding='utf-8').write(h)
print(out_p, len(h.encode()))
