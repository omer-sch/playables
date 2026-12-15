"""Dec26: some kits place one choice in several spots (Biscuit3 x7, Lantern x4, Flower x2...).
Each spot is a full 2048 frame rendered by Superbloom. We merge the spots of one item into ONE layer
(alpha 'over', pixels untouched) so pack.py sees one slot = one layer, like the Nov26 kits.
Also renames slot ids with '.' (Frame.001 -> Frame2)."""
import glob, os, re, sys, shutil
from collections import defaultdict
from PIL import Image
src, dst = sys.argv[1:3]
ev = os.path.basename(src.rstrip('/'))
F = 2048
def ld(p):
    im = Image.open(p).convert('RGBA')
    return im if im.size == (F, F) else im.resize((F, F), Image.LANCZOS)
def merge(paths, out):
    if len(paths) == 1:
        shutil.copy(paths[0], out); return
    base = Image.new('RGBA', (F, F), (0, 0, 0, 0))
    for p in sorted(paths): base.alpha_composite(ld(p))
    base.save(out)
def sid_clean(s): return s.replace('.001', '2').replace('.', '')
for d in ('Background', 'ItemThumbnails', 'EventThumbnail'):
    shutil.copytree(f'{src}/{d}', f'{dst}/{d}', dirs_exist_ok=True)
os.makedirs(f'{dst}/Blanks', exist_ok=True); os.makedirs(f'{dst}/Objects', exist_ok=True)
# blanks: {ev}_{sid}_{inst}_Blank_{Object|Shadow}.png
g = defaultdict(list)
for p in glob.glob(f'{src}/Blanks/*.png'):
    m = re.match(rf'{ev}_(.+?)_(.+)_Blank_(Object|Shadow)\.png$', os.path.basename(p))
    g[(m.group(1), m.group(3))].append(p)
for (sid, kind), ps in g.items():
    merge(ps, f'{dst}/Blanks/{ev}_{sid_clean(sid)}_m_Blank_{kind}.png')
# objects: {ev}_{sid}_{inst}_{Item}_{Object|Shadow}.png
g = defaultdict(list)
for p in glob.glob(f'{src}/Objects/*.png'):
    m = re.match(rf'{ev}_(.+?)_([^_]+)_(Item\d+)_(Object|Shadow)\.png$', os.path.basename(p))
    if not m: print('skip', p); continue
    g[(m.group(1), m.group(3), m.group(4))].append(p)
for (sid, item, kind), ps in g.items():
    merge(ps, f'{dst}/Objects/{ev}_{sid_clean(sid)}_m_{item}_{kind}.png')
print(ev, 'slots', sorted({k[0] for k in g}), 'files', len(g))
