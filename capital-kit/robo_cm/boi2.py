"""Cortes do boi sobre foto real de nelore (p85), cabeça à direita. Coordenadas na escala 1000x666 da foto."""
from PIL import ImageFilter
from brand import *

FOTO = '/home/claude/agro/pix/p85.jpg'
FS = 1000 / 1280
CORTES = {
 'Cupim': [(520,112),(560,104),(620,120),(650,150),(640,185),(530,182)],
 'Acém': [(530,182),(640,185),(685,230),(665,282),(560,272),(522,232)],
 'Paleta': [(522,232),(560,272),(665,282),(645,380),(560,392),(522,330)],
 'Peito': [(665,282),(705,292),(692,380),(642,420),(602,398),(645,380)],
 'Contrafilé': [(330,150),(520,140),(522,232),(330,232)],
 'Filé mignon': [(330,232),(440,232),(440,262),(330,262)],
 'Costela': [(440,232),(522,232),(522,330),(545,392),(420,400),(400,300),(440,262)],
 'Ponta de agulha': [(420,400),(545,392),(565,412),(452,432)],
 'Fraldinha': [(280,330),(400,300),(420,400),(452,432),(372,440),(302,410)],
 'Picanha': [(172,165),(330,150),(330,200),(182,215)],
 'Alcatra': [(182,215),(330,200),(330,262),(252,290),(200,280)],
 'Maminha': [(252,290),(330,262),(400,262),(400,300),(280,330)],
 'Coxão mole': [(132,222),(182,215),(200,280),(200,360),(142,380),(126,300)],
 'Lagarto': [(200,280),(252,290),(280,330),(302,410),(245,430),(240,380),(200,360)],
 'Coxão duro': [(142,380),(200,360),(240,380),(245,430),(150,442)],
 'Patinho': [(245,430),(302,410),(292,470),(242,470)],
 'Músculo': [(545,400),(605,400),(600,560),(555,560)],
}
_cache = {}


def _base():
    if 'b' in _cache: return _cache['b']
    ph = Image.open(FOTO).convert('RGB')
    _cache['b'] = ph; return ph


def frame(W, H, ativo, feitos, p, t):
    from reels import ease
    ph = _base(); pw, phh = ph.size
    # fundo: foto desfocada preenchendo
    bg = ph.resize((int(H * pw / phh), H)).filter(ImageFilter.GaussianBlur(30))
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (5, 22, 16)), 0.55)
    # camada da foto com cortes, em resolução da foto
    k = pw / 1000
    lay = Image.new('RGBA', (pw, phh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    S = lambda pts: [(x * k, y * k) for x, y in pts]
    for nome, pts in CORTES.items():
        if nome == ativo: continue
        if nome in feitos: d.polygon(S(pts), fill=(212, 175, 55, 70))
    for nome, pts in CORTES.items():
        d.line(S(pts) + [S(pts)[0]], fill=(255, 255, 255, 150), width=3)
    if ativo:
        pts = S(CORTES[ativo])
        gl = Image.new('RGBA', (pw, phh), (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon(pts, fill=GOLD + (int(200 * p),))
        gl = gl.filter(ImageFilter.GaussianBlur(6))
        lay.alpha_composite(gl)
        ImageDraw.Draw(lay).polygon(pts, fill=GOLD + (int(170 * p),), outline=(255, 255, 255, 255))
        ImageDraw.Draw(lay).line(pts + [pts[0]], fill=(255, 255, 255, 255), width=5)
    img = ph.convert('RGBA'); img.alpha_composite(lay)
    # câmera: zoom leve no corte ativo
    if ativo:
        xs = [x for x, y in CORTES[ativo]]; ys = [y for x, y in CORTES[ativo]]
        cx, cy = sum(xs) / len(xs) * k, sum(ys) / len(ys) * k; z = 1.0 + 0.35 * ease(t / 0.8)
    else:
        cx, cy, z = pw / 2, phh / 2, 1.0 + 0.03 * t
    vw, vh = pw / z, phh / z
    x0 = min(max(cx - vw / 2, 0), pw - vw); y0 = min(max(cy - vh / 2, 0), phh - vh)
    img = img.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, int(W * phh / pw)), Image.LANCZOS)
    bg.paste(img.convert('RGB'), (0, 600))
    return bg
