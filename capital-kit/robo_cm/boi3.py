"""Cortes do boi sobre a ilustração gerada no Canva (estilo mapa)."""
import numpy as np
from PIL import ImageFilter
from brand import *

IMG = '/home/claude/agro/boi_canva.png'
MASK = '/home/claude/agro/boi_mask.npy'
CORTES = {
 'Cupim': [(300,120),(330,85),(380,75),(425,95),(445,150),(440,170),(300,170)],
 'Acém': [(250,160),(440,168),(450,250),(300,262),(245,220)],
 'Peito': [(225,280),(320,270),(340,445),(245,425)],
 'Paleta': [(300,262),(450,250),(440,400),(340,410),(320,270)],
 'Contrafilé': [(440,148),(680,143),(680,230),(450,240)],
 'Filé mignon': [(560,230),(680,228),(680,262),(560,266)],
 'Costela': [(450,240),(560,236),(560,266),(680,262),(680,330),(600,350),(450,350)],
 'Ponta de agulha': [(440,350),(600,350),(590,425),(430,415)],
 'Fraldinha': [(600,345),(690,332),(705,385),(640,405),(590,425)],
 'Picanha': [(680,143),(820,148),(842,200),(690,200)],
 'Alcatra': [(680,200),(842,200),(832,252),(680,262)],
 'Maminha': [(680,262),(762,256),(742,332),(690,332)],
 'Coxão mole': [(762,252),(832,250),(848,332),(792,346)],
 'Lagarto': [(742,332),(792,346),(848,332),(842,400),(762,402)],
 'Patinho': [(690,332),(742,332),(762,402),(702,385)],
 'Coxão duro': [(762,402),(842,400),(842,445),(782,452)],
 'Músculo': [(338,410),(428,405),(422,600),(328,600)],
}
_c = {}


def _load():
    if _c: return
    ph = Image.open(IMG).convert('RGB'); _c['ph'] = ph
    m = np.load(MASK); _c['mask'] = Image.fromarray((m * 255).astype('uint8')).resize(ph.size)
    _c['bgcol'] = tuple(int(v) for v in np.array(ph).reshape(-1, 3)[:2000].mean(0))


def _poly_mask(nome, size, k):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in CORTES[nome]], fill=255)
    return Image.fromarray(np.minimum(np.array(m), np.array(_c['mask'])))


def frame(W, H, ativo, feitos, p, t, y=600):
    from reels import ease
    _load(); ph = _c['ph']; pw, phh = ph.size; k = pw / 1000
    img = ph.convert('RGBA')
    lay = Image.new('RGBA', (pw, phh), (0, 0, 0, 0))
    for nome in feitos:
        if nome in CORTES and nome != ativo:
            lay.paste(Image.new('RGBA', (pw, phh), (212, 175, 55, 90)), (0, 0), _poly_mask(nome, (pw, phh), k))
    # linhas dos cortes (pontilhado leve), recortadas no corpo
    ln = Image.new('L', (pw, phh), 0); ld = ImageDraw.Draw(ln)
    for nome, pts in CORTES.items():
        q = [(x * k, y * k) for x, y in pts]; ld.line(q + [q[0]], fill=150, width=2)
    ln = Image.fromarray(np.minimum(np.array(ln), np.array(_c['mask'])))
    lay.paste(Image.new('RGBA', (pw, phh), (255, 255, 255, 255)), (0, 0), ln)
    if ativo:
        am = _poly_mask(ativo, (pw, phh), k)
        glow = am.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.8 * p))
        lay.paste(Image.new('RGBA', (pw, phh), GOLD + (255,)), (0, 0), glow)
        lay.paste(Image.new('RGBA', (pw, phh), GOLD + (255,)), (0, 0), am.point(lambda v: int(v * 0.85 * p)))
        edge = am.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3))
        lay.paste(Image.new('RGBA', (pw, phh), (255, 255, 255, 255)), (0, 0), edge)
    img.alpha_composite(lay)
    BX0, BY0, BX1, BY1 = 55 * k, 55 * k, 910 * k, 620 * k
    bw, bh = BX1 - BX0, BY1 - BY0
    if ativo:
        xs = [x for x, yy in CORTES[ativo]]; ys = [yy for x, yy in CORTES[ativo]]
        cx, cy = sum(xs) / len(xs) * k, sum(ys) / len(ys) * k; z = 1.0 + 0.22 * ease(t / 0.9)
    else:
        cx, cy, z = BX0 + bw / 2, BY0 + bh / 2, 1.0 + 0.02 * t
    vw, vh = bw / z, bh / z
    x0 = min(max(cx - vw / 2, BX0), BX1 - vw); y0 = min(max(cy - vh / 2, BY0), BY1 - vh)
    crop = img.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, int(W * bh / bw)), Image.LANCZOS)
    out = Image.new('RGB', (W, H), _c['bgcol'])
    out.paste(crop.convert('RGB'), (0, y))
    # degradê nas bordas da ilustração para fundir
    g = Image.new('L', (1, 80)); [g.putpixel((0, i), int(255 * (1 - i / 79))) for i in range(80)]
    g = g.resize((W, 80))
    out.paste(Image.new('RGB', (W, 80), _c['bgcol']), (0, y), g)
    out.paste(Image.new('RGB', (W, 80), _c['bgcol']), (0, y + crop.height - 80), g.transpose(Image.FLIP_TOP_BOTTOM))
    return out
