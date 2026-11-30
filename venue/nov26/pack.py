"""Venue Nov26: client event kit -> PLAYABLE_CFG slots + PLAYABLE_ASSETS (same format as venue/vote builds).

python3 pack.py <kitDir> <EventId> <spec.json> <out.json>
spec.json: {"order": [slot ids, guide order], "z": [slot ids back->front], "labels": {slot: label}, "hot": {slot: [x%, y%]} (optional overrides)}
Every layer is a full 2048 frame rendered by Superbloom at its final place: we only crop to the alpha box (+4 px)
and remember the box. Shadows ship at 1024 and are upscaled to 2048 before cropping. Client pixels are never edited.
"""
import base64, glob, io, json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

kit, ev, spec_p, out_p = sys.argv[1:5]
spec = json.load(open(spec_p))
LS, SS, Q_ITEM, Q_SH, THUMB, ROOM = 0.42, 0.17, 64, 60, 256, 860
F = 2048

def webp(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def load2048(p):
    im = Image.open(p).convert('RGBA')
    if im.size != (F, F): im = im.resize((F, F), Image.LANCZOS)
    return im

def crop(im, scale, q):
    bb = im.getchannel('A').point(lambda a: 255 if a > 2 else 0).getbbox()
    if not bb: return None, None
    x0, y0, x1, y1 = max(0, bb[0] - 4), max(0, bb[1] - 4), min(F, bb[2] + 4), min(F, bb[3] + 4)
    c = im.crop((x0, y0, x1, y1))
    c = c.resize((max(1, round(c.width * scale)), max(1, round(c.height * scale))), Image.LANCZOS)
    return webp(c, q), [x0, y0, x1, y1]

A = {'items': {}, 'thumbs': {}, 'blanks': {}, 'shadows': {}, 'boxes': {}}
bg = Image.open(glob.glob(f'{kit}/Background/*_Background.png')[0]).convert('RGB')
A['room'] = webp(bg.resize((ROOM, ROOM), Image.LANCZOS), 80)
A['roomTiny'] = webp(bg.resize((160, 160), Image.LANCZOS), 60)

slots, masks = {}, {}
for sid in spec['order']:
    s = {'id': sid, 'layer': True, 'blank': f'{sid}_blank', 'label': spec['labels'].get(sid, sid), 'options': []}
    bo = glob.glob(f'{kit}/Blanks/{ev}_{sid}_*_Blank_Object.png')[0]
    im = load2048(bo)
    masks[sid] = np.array(im.getchannel('A').resize((256, 256))) > 40
    A['blanks'][s['blank']], A['boxes'][s['blank']] = crop(im, LS, Q_ITEM)
    bs = glob.glob(f'{kit}/Blanks/{ev}_{sid}_*_Blank_Shadow.png')
    if bs:
        u, b = crop(load2048(bs[0]), SS, Q_SH)
        if u: s['blankSh'] = f'{sid}_blank_sh'; A['shadows'][s['blankSh']] = u; A['boxes'][s['blankSh']] = b
    objs = sorted(glob.glob(f'{kit}/Objects/{ev}_{sid}_*_Item*_Object.png'), key=lambda p: int(re.search(r'_Item(\d+)_', p).group(1)))
    seen = set()
    for p in objs:
        item = re.search(r'_(Item\d+)_Object', p).group(1)
        if item in seen: continue  # never repeat a choice
        if len(seen) >= spec.get('max', 9): break  # 9 options per pick, like the game (Limor, Nov26)
        seen.add(item)
        k = f'{sid}_{item}'
        A['items'][k], A['boxes'][k] = crop(load2048(p), LS, Q_ITEM)
        o = {'img': k, 'thumb': k}
        sh = p.replace('_Object.png', '_Shadow.png')
        if os.path.exists(sh):
            u, b = crop(load2048(sh), SS, Q_SH)
            if u: o['sh'] = k + '_sh'; A['shadows'][o['sh']] = u; A['boxes'][o['sh']] = b
        th = Image.open(f'{kit}/ItemThumbnails/{item}_Thumbnail.jpg').convert('RGB')
        th.thumbnail((THUMB, THUMB), Image.LANCZOS)
        A['thumbs'][k] = webp(th, 80)
        s['options'].append(o)
    slots[sid] = s

# z: back -> front
for i, sid in enumerate(spec['z']): slots[sid]['z'] = 10 + i
# hotspot: inside the slot's VISIBLE pixels (not covered by slots in front), farthest from other slots and the frame edge
for sid in spec['order']:
    if sid in spec.get('hot', {}): slots[sid]['hot'] = spec['hot'][sid]; continue
    zi = spec['z'].index(sid)
    vis = masks[sid].copy()
    for o in spec['z'][zi + 1:]: vis &= ~masks[o]
    others = np.zeros_like(vis)
    for o in spec['z']:
        if o != sid: others |= masks[o]
    pad = np.pad(vis & ~others if (vis & ~others).sum() > 200 else vis, 1)
    dt = ndimage.distance_transform_edt(pad)[1:-1, 1:-1]
    y, x = np.unravel_index(np.argmax(dt), dt.shape)
    slots[sid]['hot'] = [round((x + .5) / 256 * 100, 1), round((y + .5) / 256 * 100, 1)]

json.dump({'slots': [slots[s] for s in spec['order']], 'assets': A}, open(out_p, 'w'))
for s in spec['order']: print(s, slots[s]['z'], slots[s]['hot'], len(slots[s]['options']), 'sh' if 'blankSh' in slots[s] else '')
print('bytes', os.path.getsize(out_p))
