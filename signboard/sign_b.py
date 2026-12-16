"""오빠김밥 & 커피 간판 시안 B (화이트 바탕)
사용: python3 sign_b.py <logo_png> <mascot_png> <font_dir> <data_dir> <out.jpg>
data_dir 에 strokes.npz(data_dir 에 amp.npy(& 획), comps.npy(카페 획 5개) 필요 획, 카페 획 5개) 필요
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, sys

LOGO, MASCOT, F, DATA, OUT = sys.argv[1:6]
W, H = 3200, 1500

GREEN = (8, 46, 22)        # 로고 진녹색
GREEN_SIDE = (40, 70, 50)
ORANGE = (222, 112, 0)     # 로고 주황
ORANGE_SIDE = (150, 70, 0)
BOARD = (250, 249, 245)

logo = Image.open(LOGO).convert('RGBA')
mascot = Image.open(MASCOT).convert('RGBA')
la = np.array(logo).astype(int)
alpha = la[..., 3]
darkmask = (alpha > 60) & (la[..., :3].sum(-1) < 300)
orangemask = (alpha > 60) & (la[..., 0] > 150) & (la[..., 2] < 120)
_s = np.load(DATA + '/strokes.npz')
ampm = _s['amp']
comps = _s['comps']   # 0:ㅏ 1:ㅣ 2:ㅔ세로 3:ㅋ 4:ㅍ


def to_img(m):
    im = Image.fromarray((m * 255).astype('uint8'), 'L')
    return im.crop(im.getbbox())


m_oppa = to_img((darkmask & ~ampm)[100:520, 100:1300])
m_amp = to_img(ampm)
m_swoosh = to_img(orangemask[60:300, 1000:])


def compose_word(parts):
    """parts: [(mask(bool full-size), dx_shift, flip)] 원본 y좌표 유지, x는 좌→우로 이어붙임"""
    canvas = Image.new('L', (2400, 724), 0)
    x = 20
    for m, gap, flip in parts:
        ys, xs = np.where(m)
        g = Image.fromarray((m[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype('uint8'))
        if flip:
            g = g.transpose(Image.FLIP_LEFT_RIGHT)
        x += gap
        canvas.paste(255, (x, ys.min()), g)
        x += g.width
    return canvas


# 커 = ㅋ + (ㅏ 좌우반전 = ㅓ),  피 = ㅍ + ㅣ   (로고 붓글씨 획 재조합)
keo = compose_word([(comps[3], 0, False), (comps[0], 22, True)])
pi = compose_word([(comps[4], 0, False), (comps[1], 30, False)])
keo = keo.crop(keo.getbbox()); pi_bb = pi.getbbox()
word = Image.new('L', (2400, 724), 0)
kb = Image.new('L', (2400, 724), 0)
# 다시 원본 y 기준 유지 위해 bbox 대신 열만 자름
def colcrop(im):
    bb = im.getbbox(); return im.crop((bb[0], 0, bb[2], im.height))
k2 = colcrop(compose_word([(comps[3], 0, False), (comps[0], 22, True)]))
p2 = colcrop(pi)
word.paste(k2, (0, 0)); word.paste(255, (k2.width + 45, 0), p2)
m_keopi = word.crop(word.getbbox())


def text_mask(txt, font, size):
    f = ImageFont.truetype(F + '/' + font, size)
    bb = f.getbbox(txt)
    im = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), 0)
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255)
    return im.crop(im.getbbox())


def scale_h(m, h):
    return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)


def channel(canvas, m, pos, face, side, depth=10, shadow=0.35):
    """흰 바탕용 채널문자: 옆면 + 부드러운 그림자 + 전면"""
    x, y = pos
    pad = 60
    big = Image.new('L', (m.width + pad * 2, m.height + pad * 2), 0)
    big.paste(m, (pad, pad))
    sh = big.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * shadow))
    sl = Image.new('RGBA', big.size, (0, 0, 0, 0)); sl.putalpha(sh)
    canvas.alpha_composite(sl, (x - pad + depth, y - pad + depth + 12))
    for d in range(depth, 0, -1):
        s = Image.new('RGBA', m.size, side + (255,)); s.putalpha(m)
        canvas.alpha_composite(s, (x + d // 2, y + d))
    f = Image.new('RGBA', m.size, face + (255,)); f.putalpha(m)
    canvas.alpha_composite(f, (x, y))


# ---------- scene ----------
c = Image.new('RGBA', (W, H), (18, 20, 24, 255))
d = ImageDraw.Draw(c)
for i, x in enumerate(range(150, W - 150, 740)):
    d.rectangle((x, 20, x + 680, 200), fill=(36, 34, 30))
    d.rectangle((x + 15, 35, x + 665, 185), fill=(70, 58, 40) if i % 2 else (52, 50, 48))
d.rectangle((0, 205, W, 235), fill=(55, 55, 58))

BX0, BY0, BX1, BY1 = 120, 290, W - 120, 930
d.rectangle((BX0 - 14, BY0 - 14, BX1 + 14, BY1 + 14), fill=(45, 45, 48))   # 프레임
d.rectangle((BX0, BY0, BX1, BY1), fill=BOARD)
# 상단 스포트 조명 웜 워시 + 하단 그라데이션
wash = Image.new('L', (W, H), 0)
wd = ImageDraw.Draw(wash)
for x in range(330, BX1, 450):
    wd.polygon([(x - 18, BY0), (x + 18, BY0), (x + 260, BY0 + 330), (x - 260, BY0 + 330)], fill=40)
wash = wash.filter(ImageFilter.GaussianBlur(60))
wl = Image.new('RGBA', (W, H), (255, 220, 160, 0)); wl.putalpha(wash)
board_clip = Image.new('L', (W, H), 0); ImageDraw.Draw(board_clip).rectangle((BX0, BY0, BX1, BY1), fill=255)
wl.putalpha(Image.fromarray(np.minimum(np.array(wash), np.array(board_clip))))
c.alpha_composite(wl)
grad = Image.new('RGBA', (BX1 - BX0, BY1 - BY0), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
for i in range(grad.height):
    gd.line((0, i, grad.width, i), fill=(60, 50, 40, int(28 * i / grad.height)))
c.alpha_composite(grad, (BX0, BY0))
d = ImageDraw.Draw(c)
for x in range(330, BX1, 450):
    d.line((x, BY0 - 15, x, BY0 - 60), fill=(90, 90, 92), width=8)
    d.rounded_rectangle((x - 40, BY0 - 80, x + 40, BY0 - 45), 8, fill=(40, 40, 42))
    d.ellipse((x - 26, BY0 - 50, x + 26, BY0 - 38), fill=(255, 250, 230))

# ---------- 왼쪽 문구 ----------
f1 = 'BlackHanSans-Regular.ttf'
def draw_line(parts, x, y, size):
    for t, col, side in parts:
        if t.startswith(' '):
            x += int(size * 0.3); t = t.strip()
        m = text_mask(t, f1, size)
        channel(c, m, (x, y + (size - m.height) // 2), col, side, depth=3, shadow=0.12)
        x += m.width + 6
draw_line([('매일 아침', GREEN, GREEN_SIDE), (' 직접 마는', ORANGE, ORANGE_SIDE)], 200, 500, 74)
draw_line([('수제김밥', ORANGE, ORANGE_SIDE), ('이 맛있는 집', GREEN, GREEN_SIDE)], 200, 610, 74)

# ---------- 캐릭터 박스 ----------
MX0, MY0, MX1, MY1 = 905, 360, 1315, 860
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((MX0 + 10, MY0 + 18, MX1 + 10, MY1 + 18), 30, fill=90)
sh = sh.filter(ImageFilter.GaussianBlur(16)); shl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shl.putalpha(sh); c.alpha_composite(shl)
d = ImageDraw.Draw(c)
d.rounded_rectangle((MX0, MY0, MX1, MY1), 30, fill=(255, 253, 247), outline=GREEN, width=10)
ms = mascot.resize((330, int(mascot.height * 330 / mascot.width)), Image.LANCZOS)
c.alpha_composite(ms, ((MX0 + MX1 - ms.width) // 2, MY0 + 22))
fsmall = ImageFont.truetype(F + '/NanumGothic-ExtraBold.ttf', 34)
txt = 'KIMBAP & COFFEE'; tw = d.textlength(txt, font=fsmall)
d.text(((MX0 + MX1 - tw) / 2, MY1 - 62), txt, font=fsmall, fill=GREEN)

# ---------- 메인 상호 ----------
mh = 275
X, Y = 1400, 470
m1 = scale_h(m_oppa, mh)
channel(c, m1, (X, Y), GREEN, GREEN_SIDE, depth=10, shadow=0.25)
X += m1.width + 30
m2 = scale_h(m_amp, int(mh * 0.6))
channel(c, m2, (X, Y + mh - m2.height - 10), ORANGE, ORANGE_SIDE, depth=10)
X += m2.width + 30
m3 = scale_h(m_keopi, int(mh * 0.95))
cx = X
channel(c, m3, (X, Y + mh - m3.height), ORANGE, ORANGE_SIDE, depth=12)
sw = m_swoosh.resize((int(m3.width * 1.05), int(m_swoosh.height * m3.width * 1.05 / m_swoosh.width * 0.6)), Image.LANCZOS)
channel(c, sw, (cx - 10, Y - sw.height - 25), ORANGE, ORANGE_SIDE, depth=5, shadow=0.2)
fen = ImageFont.truetype(F + '/NanumGothic-ExtraBold.ttf', 54)
en = 'OPPA  KIMBAP  &  COFFEE'
d = ImageDraw.Draw(c)
ex0, ex1 = 1400, X + m3.width
tw = d.textlength(en, font=fen); ty = Y + mh + 45
d.text(((ex0 + ex1 - tw) / 2, ty), en, font=fen, fill=GREEN)
d.line((ex0, ty + 30, (ex0 + ex1 - tw) / 2 - 30, ty + 30), fill=GREEN, width=5)
d.line(((ex0 + ex1 + tw) / 2 + 30, ty + 30, ex1, ty + 30), fill=GREEN, width=5)

# ---------- 어닝 ----------
AY0, AY1 = 960, 1130
aw = Image.new('RGBA', (W, AY1 - AY0 + 60), (0, 0, 0, 0)); ad = ImageDraw.Draw(aw)
for k, x in enumerate(range(-400, W + 400, 70)):
    col = (236, 230, 214) if k % 2 == 0 else (20, 20, 22)
    ad.polygon([(x, 0), (x + 70, 0), (x - 50, AY1 - AY0), (x - 120, AY1 - AY0)], fill=col)
ad.rectangle((0, AY1 - AY0, W, AY1 - AY0 + 50), fill=(20, 20, 22))
for x in range(0, W, 70):
    ad.rectangle((x, AY1 - AY0, x + 35, AY1 - AY0 + 50), fill=(236, 230, 214))
aw = aw.transform(aw.size, Image.QUAD, (60, 0, 0, aw.height, W, aw.height, W - 60, 0), Image.BICUBIC)
shade = Image.new('RGBA', aw.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
for i in range(aw.height):
    sd.line((0, i, W, i), fill=(0, 0, 0, int(110 * (1 - i / aw.height))))
aw = Image.alpha_composite(aw, Image.composite(shade, Image.new('RGBA', aw.size, (0, 0, 0, 0)), aw.split()[3]))
c.alpha_composite(aw, (0, AY0))
d = ImageDraw.Draw(c)
d.rectangle((90, AY0 - 14, W - 90, AY0 + 4), fill=(75, 75, 78))

# ---------- 매장 전면 ----------
d.rectangle((0, AY1 + 50, W, H), fill=(12, 13, 16))
for x in range(160, W - 160, 560):
    d.rectangle((x, AY1 + 70, x + 520, H), fill=(22, 26, 32), outline=(50, 50, 55), width=6)
dec = mascot.resize((150, int(mascot.height * 150 / mascot.width)), Image.LANCZOS)
dec.putalpha(dec.split()[3].point(lambda v: int(v * 0.85)))
for x in (420, 1540, 2660):
    c.alpha_composite(dec, (x - 75, AY1 + 130))
ig = Image.new('L', (W, H), 0); ImageDraw.Draw(ig).rectangle((200, AY1 + 200, W - 200, H), fill=50)
ig = ig.filter(ImageFilter.GaussianBlur(80)); igl = Image.new('RGBA', (W, H), (255, 200, 130, 0)); igl.putalpha(ig); c.alpha_composite(igl)

# ---------- 보조 간판 ----------
d = ImageDraw.Draw(c)
d.rounded_rectangle((20, 330, 105, 640), 10, fill=GREEN, outline=(255, 255, 255), width=4)
fv = ImageFont.truetype(F + '/BlackHanSans-Regular.ttf', 56)
for i, ch in enumerate('김밥포장'):
    tw = d.textlength(ch, font=fv); d.text((62 - tw / 2, 345 + i * 70), ch, font=fv, fill='white')
d.rectangle((W - 100, 1000, W - 20, H - 20), fill=(250, 249, 245))
fv2 = ImageFont.truetype(F + '/BlackHanSans-Regular.ttf', 58)
for i, ch in enumerate('TAKE OUT'):
    tw = d.textlength(ch, font=fv2); d.text((W - 60 - tw / 2, 1020 + i * 58), ch, font=fv2, fill=GREEN)

c.convert('RGB').save(OUT, quality=92)
# 커피 글자 단독 확인용
Image.eval(m_keopi, lambda v: 255 - v).save(OUT.replace('.jpg', '_커피획.png'))
print('saved', OUT)
