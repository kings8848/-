from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, sys

U = '/root/.claude/uploads/e3f69a8d-18af-51e6-8ac5-e9d32ffeb37d/'
F = '/tmp/claude-0/s/163813622720/scratchpad/fonts/'
OUT = sys.argv[1]
W, H = 3200, 1500

logo = Image.open(U + '4fa7d1e5-image.png').convert('RGBA')
mascot = Image.open(U + 'bb40e600-image.png').convert('RGBA')
la = np.array(logo).astype(int)
alpha = la[..., 3]
darkmask = (alpha > 60) & (la[..., :3].sum(-1) < 300)
orangemask = (alpha > 60) & (la[..., 0] > 150) & (la[..., 2] < 120)

def mask_crop(m, box):
    x0, y0, x1, y1 = box
    sub = m[y0:y1, x0:x1]
    im = Image.fromarray((sub * 255).astype('uint8'), 'L')
    return im.crop(im.getbbox())

ampm = np.load('amp.npy')
m_oppa = mask_crop(darkmask & ~ampm, (100, 100, 1300, 520))
m_amp = mask_crop(ampm, (1260, 150, 1440, 520))
m_swoosh = mask_crop(orangemask, (1000, 60, 2172, 300))

def text_mask(txt, font, size):
    f = ImageFont.truetype(F + font, size)
    bb = f.getbbox(txt)
    im = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), 0)
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255)
    return im.crop(im.getbbox())

def scale_h(m, h):
    return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)

def channel(canvas, m, pos, face, side=(40, 40, 40), depth=10, glow=None, glow_r=28, glow_a=0.55):
    x, y = pos
    pad = glow_r * 3
    big = Image.new('L', (m.width + pad * 2, m.height + pad * 2), 0)
    big.paste(m, (pad, pad))
    if glow:
        g = big.filter(ImageFilter.GaussianBlur(glow_r))
        g = g.point(lambda v: int(v * glow_a))
        layer = Image.new('RGBA', big.size, glow + (0,))
        layer.putalpha(g)
        canvas.alpha_composite(layer, (x - pad, y - pad))
    for d in range(depth, 0, -1):
        sl = Image.new('RGBA', m.size, side + (255,))
        sl.putalpha(m)
        canvas.alpha_composite(sl, (x + d // 2, y + d))
    fl = Image.new('RGBA', m.size, face + (255,))
    fl.putalpha(m)
    canvas.alpha_composite(fl, (x, y))

# ---------- scene ----------
c = Image.new('RGBA', (W, H), (18, 20, 24, 255))
d = ImageDraw.Draw(c)
# upper floor windows (warm)
for i, x in enumerate(range(150, W - 150, 740)):
    d.rectangle((x, 20, x + 680, 200), fill=(36, 34, 30))
    d.rectangle((x + 15, 35, x + 665, 185), fill=(70, 58, 40) if i % 2 else (52, 50, 48))
d.rectangle((0, 205, W, 235), fill=(55, 55, 58))

# fascia board
BX0, BY0, BX1, BY1 = 120, 290, W - 120, 930
d.rectangle((BX0 - 10, BY0 - 10, BX1 + 10, BY1 + 10), fill=(60, 60, 62))
d.rectangle((BX0, BY0, BX1, BY1), fill=(14, 14, 16))
# subtle panel grain
noise = Image.effect_noise((BX1 - BX0, BY1 - BY0), 6).convert('L')
nl = Image.new('RGBA', noise.size, (255, 255, 255, 0)); nl.putalpha(noise.point(lambda v: int(v * 0.05)))
c.alpha_composite(nl, (BX0, BY0))

# spotlights + light wash
for x in range(330, BX1, 450):
    cone = Image.new('L', (W, H), 0)
    ImageDraw.Draw(cone).polygon([(x - 18, BY0 - 50), (x + 18, BY0 - 50), (x + 230, BY0 + 300), (x - 230, BY0 + 300)], fill=110)
    cone = cone.filter(ImageFilter.GaussianBlur(60))
    cl = Image.new('RGBA', (W, H), (255, 244, 220, 0)); cl.putalpha(cone)
    c.alpha_composite(cl)
d = ImageDraw.Draw(c)
for x in range(330, BX1, 450):
    d.line((x, BY0 - 15, x, BY0 - 60), fill=(90, 90, 92), width=8)
    d.rounded_rectangle((x - 40, BY0 - 80, x + 40, BY0 - 45), 8, fill=(40, 40, 42))
    d.ellipse((x - 26, BY0 - 50, x + 26, BY0 - 38), fill=(255, 250, 230))

# ---------- left copy (2 lines, channel letters) ----------
f1 = 'BlackHanSans-Regular.ttf'
WHITE, YEL, ORG = (252, 250, 244), (255, 212, 0), (240, 120, 20)
line1 = [('매일 아침', WHITE), (' 직접 마는', YEL)]
line2 = [('수제김밥', YEL), ('이 맛있는 집', WHITE)]
def draw_line(parts, x, y, size):
    for t, col in parts:
        m = text_mask(t if not t.startswith(' ') else t.strip(), f1, size)
        if t.startswith(' '):
            x += int(size * 0.3)
        channel(c, m, (x, y + (size - m.height) // 2), col, depth=6, glow=col, glow_r=14, glow_a=0.35)
        x += m.width + 6
    return x
draw_line(line1, 200, 500, 74)
draw_line(line2, 200, 610, 74)

# ---------- mascot lightbox ----------
MX0, MY0, MX1, MY1 = 905, 360, 1315, 860
gl = Image.new('L', (W, H), 0)
ImageDraw.Draw(gl).rounded_rectangle((MX0, MY0, MX1, MY1), 30, fill=120)
gl = gl.filter(ImageFilter.GaussianBlur(30))
gll = Image.new('RGBA', (W, H), (255, 245, 225, 0)); gll.putalpha(gl); c.alpha_composite(gll)
d = ImageDraw.Draw(c)
d.rounded_rectangle((MX0, MY0, MX1, MY1), 30, fill=(250, 246, 236), outline=(20, 60, 35), width=10)
ms = mascot.resize((330, int(mascot.height * 330 / mascot.width)), Image.LANCZOS)
c.alpha_composite(ms, ((MX0 + MX1 - ms.width) // 2, MY0 + 22))
fsmall = ImageFont.truetype(F + 'NanumGothic-ExtraBold.ttf', 34)
txt = 'KIMBAP & COFFEE'
tw = d.textlength(txt, font=fsmall)
d.text(((MX0 + MX1 - tw) / 2, MY1 - 62), txt, font=fsmall, fill=(20, 60, 35))

# ---------- main channel letters ----------
mh = 300
m1 = scale_h(m_oppa, mh)
X = 1380; Y = 450
channel(c, m1, (X, Y), WHITE, side=(70, 70, 70), depth=14, glow=(255, 255, 240), glow_r=34, glow_a=0.55)
X += m1.width + 25
m2 = scale_h(m_amp, int(mh * 0.62))
channel(c, m2, (X, Y + mh - m2.height - 10), ORG, side=(90, 40, 0), depth=10, glow=ORG, glow_r=24, glow_a=0.6)
X += m2.width + 25
m3 = text_mask('커피', 'Jua-Regular.ttf', 330)
m3 = scale_h(m3, int(mh * 0.86))
cx = X
channel(c, m3, (X, Y + mh - m3.height - 5), YEL, side=(110, 80, 0), depth=12, glow=YEL, glow_r=30, glow_a=0.6)
sw = m_swoosh.resize((int(m3.width * 1.05), int(m_swoosh.height * m3.width * 1.05 / m_swoosh.width * 0.75)), Image.LANCZOS)
channel(c, sw, (cx + 20, Y - sw.height + 25), ORG, side=(90, 40, 0), depth=6, glow=ORG, glow_r=18, glow_a=0.6)
# english sub
fen = ImageFont.truetype(F + 'NanumGothic-ExtraBold.ttf', 54)
en = 'OPPA  KIMBAP  &  COFFEE'
d = ImageDraw.Draw(c)
ex0 = 1380; ex1 = X + m3.width
tw = d.textlength(en, font=fen)
ty = Y + mh + 45
d.text(((ex0 + ex1 - tw) / 2, ty), en, font=fen, fill=(225, 225, 220))
d.line((ex0, ty + 30, (ex0 + ex1 - tw) / 2 - 30, ty + 30), fill=(200, 200, 195), width=5)
d.line(((ex0 + ex1 + tw) / 2 + 30, ty + 30, ex1, ty + 30), fill=(200, 200, 195), width=5)

# ---------- awning ----------
AY0, AY1 = 960, 1130
aw = Image.new('RGBA', (W, AY1 - AY0 + 60), (0, 0, 0, 0))
ad = ImageDraw.Draw(aw)
for k, x in enumerate(range(-400, W + 400, 70)):
    col = (236, 230, 214) if k % 2 == 0 else (20, 20, 22)
    ad.polygon([(x, 0), (x + 70, 0), (x + 70 - 120, AY1 - AY0), (x - 120, AY1 - AY0)], fill=col)
ad.rectangle((0, AY1 - AY0, W, AY1 - AY0 + 50), fill=(20, 20, 22))
for k, x in enumerate(range(0, W, 70)):
    ad.rectangle((x, AY1 - AY0, x + 35, AY1 - AY0 + 50), fill=(236, 230, 214))
# perspective shrink at top
aw = aw.transform(aw.size, Image.QUAD, (60, 0, 0, aw.height, W, aw.height, W - 60, 0), Image.BICUBIC)
shade = Image.new('RGBA', aw.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(shade)
for i in range(aw.height):
    sd.line((0, i, W, i), fill=(0, 0, 0, int(110 * (1 - i / aw.height))))
aw = Image.alpha_composite(aw, Image.composite(shade, Image.new('RGBA', aw.size, (0, 0, 0, 0)), aw.split()[3]))
c.alpha_composite(aw, (80 if False else 0, AY0))
d = ImageDraw.Draw(c)
d.rectangle((90, AY0 - 14, W - 90, AY0 + 4), fill=(75, 75, 78))

# ---------- storefront ----------
d.rectangle((0, AY1 + 50, W, H), fill=(12, 13, 16))
for x in range(160, W - 160, 560):
    d.rectangle((x, AY1 + 70, x + 520, H), fill=(22, 26, 32), outline=(50, 50, 55), width=6)
# window decals: small mascot heads
dec = mascot.resize((150, int(mascot.height * 150 / mascot.width)), Image.LANCZOS)
dec.putalpha(dec.split()[3].point(lambda v: int(v * 0.85)))
for x in (420, 1540, 2660):
    c.alpha_composite(dec, (x - 75, AY1 + 130))
# warm interior glow
ig = Image.new('L', (W, H), 0)
ImageDraw.Draw(ig).rectangle((200, AY1 + 200, W - 200, H), fill=50)
ig = ig.filter(ImageFilter.GaussianBlur(80))
igl = Image.new('RGBA', (W, H), (255, 200, 130, 0)); igl.putalpha(ig); c.alpha_composite(igl)

# ---------- side signs ----------
d = ImageDraw.Draw(c)
# left projecting box
d.rounded_rectangle((20, 330, 105, 640), 10, fill=(214, 40, 40), outline=(255, 255, 255), width=4)
fv = ImageFont.truetype(F + 'BlackHanSans-Regular.ttf', 56)
for i, ch in enumerate('김밥포장'):
    tw = d.textlength(ch, font=fv); d.text((62 - tw / 2, 345 + i * 70), ch, font=fv, fill='white')
# right vertical TAKE OUT
d.rectangle((W - 100, 1000, W - 20, H - 20), fill=(235, 235, 228))
fv2 = ImageFont.truetype(F + 'BlackHanSans-Regular.ttf', 58)
for i, ch in enumerate('TAKE OUT'):
    tw = d.textlength(ch, font=fv2); d.text((W - 60 - tw / 2, 1020 + i * 58), ch, font=fv2, fill=(20, 20, 22))

c.convert('RGB').save(OUT, quality=92)
print('saved', OUT)
