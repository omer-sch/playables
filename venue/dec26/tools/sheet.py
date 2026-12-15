import glob, sys, os
from PIL import Image, ImageDraw, ImageFont
k = sys.argv[1]; ev = os.path.basename(k); out = sys.argv[2]
S = 420
bg = Image.open(glob.glob(f'{k}/Background/*.png')[0]).convert('RGBA').resize((S, S))
th = Image.open(f'{k}/EventThumbnail/thumbnail_large.jpg').convert('RGBA'); th.thumbnail((S, S))
slots = sorted({os.path.basename(p).split('_')[1] for p in glob.glob(f'{k}/Blanks/*_Object.png')})
tiles = [('background', bg), ('game thumbnail', th)]
allb = bg.copy()
for s in slots:
    b = Image.open(glob.glob(f'{k}/Blanks/{ev}_{s}_m_Blank_Object.png')[0]).convert('RGBA').resize((S, S)); allb.alpha_composite(b)
tiles.append(('all blanks', allb))
for s in slots:
    t = allb.copy()
    o = sorted(glob.glob(f'{k}/Objects/{ev}_{s}_m_Item*_Object.png'))[0]
    t.alpha_composite(Image.open(o).convert('RGBA').resize((S, S)))
    tiles.append((s, t))
cols = 4; rows = (len(tiles) + cols - 1) // cols
sh = Image.new('RGB', (cols * S, rows * (S + 24)), 'white'); d = ImageDraw.Draw(sh)
f = ImageFont.load_default(size=20)
for i, (n, t) in enumerate(tiles):
    x, y = (i % cols) * S, (i // cols) * (S + 24)
    sh.paste(t.convert('RGB'), (x, y + 24)); d.text((x + 6, y + 2), n, fill='black', font=f)
sh.save(out, quality=78)
