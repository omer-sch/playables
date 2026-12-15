import glob, sys, os
from PIL import Image, ImageDraw, ImageFont
k = sys.argv[1]; ev = os.path.basename(k); out = sys.argv[2]; S = 300
bg = Image.open(glob.glob(f'{k}/Background/*.png')[0]).convert('RGBA').resize((S, S))
slots = sorted({os.path.basename(p).split('_')[1] for p in glob.glob(f'{k}/Blanks/*_Object.png')})
allb = bg.copy()
L = lambda p: Image.open(p).convert('RGBA').resize((S, S))
for s in slots: allb.alpha_composite(L(glob.glob(f'{k}/Blanks/{ev}_{s}_m_Blank_Object.png')[0]))
rows = []
for s in slots:
    objs = sorted(glob.glob(f'{k}/Objects/{ev}_{s}_m_Item*_Object.png'))
    pick = [objs[i] for i in (1, 4, 7) if i < len(objs)]
    row = [allb]
    for o in pick:
        t = allb.copy(); t.alpha_composite(L(o)); row.append(t)
    th = [Image.open(f'{k}/ItemThumbnails/' + os.path.basename(o).split('_')[-2] + '_Thumbnail.jpg').convert('RGBA').resize((S//2, S//2)) for o in pick]
    rows.append((s, row, th, len(objs)))
W = 4 * S + S // 2 * 3
sh = Image.new('RGB', (W, len(rows) * (S + 22)), 'white'); d = ImageDraw.Draw(sh); f = ImageFont.load_default(size=18)
for r, (s, row, th, n) in enumerate(rows):
    y = r * (S + 22); d.text((4, y + 1), f'{s}  ({n} options)  blanks | opt2 | opt5 | opt8 | thumbs', fill='black', font=f)
    for i, t in enumerate(row): sh.paste(t.convert('RGB'), (i * S, y + 22))
    for i, t in enumerate(th): sh.paste(t.convert('RGB'), (4 * S + i * S // 2, y + 22))
sh.save(out, quality=75)
