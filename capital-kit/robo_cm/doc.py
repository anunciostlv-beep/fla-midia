"""Overlays estilo documentário: cerca virtual desenhada sobre o vídeo e globo com rotas."""
import json, math
from PIL import Image, ImageDraw, ImageFilter
from brand import *

W, H = 1080, 1920


def _e(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def _perim(pts, p):
    """Pontos do contorno até a fração p do perímetro."""
    seg = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    L = [math.dist(a, b) for a, b in seg]; tot = sum(L); alvo = tot * p; out = [pts[0]]
    for (a, b), l in zip(seg, L):
        if alvo >= l: out.append(b); alvo -= l
        else:
            k = alvo / l; out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
    return out


def cerca(img, t, c):
    """c: {pts:[[x,y]...], em, dur, div:[[x,y],[x,y]], sinal:[x,y], sinal_em, rotulo}"""
    t = t - c.get('em', 0.2)
    if t < 0: return
    pts = [tuple(p) for p in c.get('pts', [[170, 800], [920, 740], [1010, 1250], [110, 1310]])]
    p = _e(t / c.get('dur', 1.8))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if p >= 1:
        a = int(70 * _e((t - c.get('dur', 1.8)) / 0.6))
        d.polygon(pts, fill=GOLD + (a,))
    pr = _perim(pts, p)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).line(pr, fill=GOLD + (255,), width=22, joint='curve')
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(lay)
    d.line(pr, fill=GOLDL + (255,), width=8, joint='curve')
    if c.get('div') and p >= 1:
        q = _e((t - c.get('dur', 1.8)) / 0.8); a, b = c['div']
        d.line([tuple(a), (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=GOLDL + (220,), width=5)
    for i, pt in enumerate(pts):
        if len(pr) > i or p >= 1:
            r = 16; d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=GREEN + (255,), outline=GOLDL + (255,), width=5)
    if p >= 1 and c.get('rotulo'):
        x = sum(q[0] for q in pts[:2]) / 2; y = sum(q[1] for q in pts[:2]) / 2 - 60
        f = F(I8, 34); tw = d.textlength(c['rotulo'], font=f)
        d.rounded_rectangle([x - tw / 2 - 26, y - 30, x + tw / 2 + 26, y + 30], radius=30, fill=GOLD + (240,))
        d.text((x, y), c['rotulo'], font=f, fill=GREEN3, anchor='mm')
    if c.get('sinal'):
        ts = t - c.get('sinal_em', 2.4)
        if ts > 0:
            sx, sy = c['sinal']
            for k in range(3):
                ph = ((ts - k * 0.35) % 1.2) / 1.2
                if ts - k * 0.35 < 0: continue
                r = 20 + ph * 140; a = int(230 * (1 - ph))
                d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 214, 64, a), width=7)
            d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(255, 214, 64, 255))
            if c.get('sinal_txt'):
                f = F(I8, 40); d.text((sx, sy - 175), c['sinal_txt'], font=f, fill=(255, 214, 64, 255), anchor='mm', stroke_width=5, stroke_fill=(5, 22, 16, 255))
    img.paste(lay, (0, 0), lay)


# ---------------- globo ----------------
L0, L1, LA0, LA1 = 100.0, 372.0, 66.0, -52.0
BW = 2600; K = BW / (L1 - L0); AH = 980; BH = int(BW * AH / W)
MY = (BH - (LA0 - LA1) * K) / 2
LUG = {'NZ': (174.8, -41.0, 'Nova Zelândia'), 'US': (-105.0, 39.5, 'EUA'), 'BR': (-50.0, -14.0, 'Brasil'),
       'AR': (-64.0, -34.0, 'Argentina'), 'UK': (-2.0, 53.0, 'Reino Unido'), 'IE': (-8.0, 53.3, 'Irlanda'),
       'AU': (134.0, -25.0, 'Austrália')}
NOMES = {'NZ': 'New Zealand', 'US': 'United States of America', 'BR': 'Brazil', 'AR': 'Argentina',
         'UK': 'United Kingdom', 'IE': 'Ireland', 'AU': 'Australia'}
_base = {}


def _sh(lon): return lon + 360 if lon < L0 - 0.01 else lon
def _xy(lon, lat): return ((_sh(lon) - L0) * K, MY + (LA0 - lat) * K)


def _polys():
    if 'g' not in _base:
        _base['g'] = json.load(open('/home/claude/robo/geo/world.geojson'))['features']
    return _base['g']


def _mapa(destaque):
    key = tuple(sorted(destaque))
    if key in _base: return _base[key]
    im = Image.new('RGB', (BW, BH), (8, 22, 42)); d = ImageDraw.Draw(im)
    # grade
    for lo in range(120, 372, 30):
        x = (lo - L0) * K; d.line([(x, 0), (x, BH)], fill=(14, 44, 33), width=2)
    for la in range(-45, 61, 15):
        y = MY + (LA0 - la) * K; d.line([(0, y), (BW, y)], fill=(14, 44, 33), width=2)
    alvo = {NOMES[k]: k for k in destaque}
    for f in _polys():
        nm = f['properties'].get('ADMIN') or f['properties'].get('NAME')
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        on = nm in alvo
        for poly in polys:
            if nm == 'Antarctica': continue
            ring = [(_sh(lo), la) for lo, la in poly[0]]
            xs = [lo for lo, la in ring]
            if max(xs) - min(xs) > 180:
                ring = [(lo - 360 if lo > 300 else lo, la) for lo, la in poly[0]]
            pts = [((lo - L0) * K, MY + (LA0 - la) * K) for lo, la in ring]
            d.polygon(pts, fill=GOLD if on else (24, 78, 57), outline=GOLDL if on else (44, 108, 82))
    _base[key] = im
    return im


def _view(z, cx, cy):
    vw = BW / z; vh = BH / z
    x0 = min(max(cx - vw / 2, 0), BW - vw); y0 = min(max(cy - vh / 2, 0), BH - vh)
    return x0, y0, vw, vh


def globo(t, c, y=470):
    """c: {destaque:[...], foco:'NZ'|None, zoom:1.8, arcos:[['NZ','US'],..], arcos_antes:[..], pontos:[..], arco_em:0.6}"""
    out = Image.new('RGB', (W, H), (8, 22, 42))
    base = _mapa(c.get('destaque', []))
    q = _e(t / 1.2)
    if c.get('foco'):
        fx, fy = _xy(*LUG[c['foco']][:2]); z = 1 + (c.get('zoom', 1.8) - 1) * q
        z0 = c.get('de_zoom');
        if z0: z = z0 + (c.get('zoom', 1.8) - z0) * q
        cx = BW / 2 + (fx - BW / 2) * q; cy = BH / 2 + (fy - BH / 2) * q
        if c.get('de_foco'):
            ox, oy = _xy(*LUG[c['de_foco']][:2]); cx = ox + (fx - ox) * q; cy = oy + (fy - oy) * q
    else:
        z, cx, cy = 1.0 + 0.03 * t, BW / 2, BH / 2
    x0, y0, vw, vh = _view(z, cx, cy)
    crop = base.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, AH), Image.LANCZOS)
    out.paste(crop, (0, y))
    s = W / vw
    def scr(k):
        bx, by = _xy(*LUG[k][:2]); return ((bx - x0) * s, (by - y0) * s + y)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def arco(a, b, p):
        A, B = scr(a), scr(b); mx, my = (A[0] + B[0]) / 2, min(A[1], B[1]) - abs(A[0] - B[0]) * 0.28
        n = max(2, int(60 * p)); pts = []
        for i in range(n + 1):
            u = p * i / n; pts.append(((1 - u) ** 2 * A[0] + 2 * (1 - u) * u * mx + u * u * B[0], (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * my + u * u * B[1]))
        d.line(pts, fill=GOLDL + (255,), width=7, joint='curve')
        if p < 1: x, yy = pts[-1]; d.ellipse([x - 13, yy - 13, x + 13, yy + 13], fill=(255, 214, 64, 255))
    for a, b in c.get('arcos_antes', []): arco(a, b, 1)
    for i, (a, b) in enumerate(c.get('arcos', [])):
        p = _e((t - c.get('arco_em', 0.6) - i * 0.9) / 1.1)
        if p > 0: arco(a, b, p)
    pts_on = set(c.get('pontos', [])) | {k for ab in c.get('arcos', []) + c.get('arcos_antes', []) for k in ab}
    for k in pts_on:
        x, yy = scr(k); ph = (t % 1.4) / 1.4
        r = 16 + ph * 40; d.ellipse([x - r, yy - r, x + r, yy + r], outline=(255, 214, 64, int(200 * (1 - ph))), width=5)
        d.ellipse([x - 13, yy - 13, x + 13, yy + 13], fill=(226, 77, 66, 255), outline=WHITE + (255,), width=4)
        f = F(I8, 38); tw = d.textlength(LUG[k][2], font=f); lx = min(max(x, tw / 2 + 30), W - tw / 2 - 30)
        d.text((lx, yy - 48), LUG[k][2], font=f, fill=WHITE + (255,), anchor='mm', stroke_width=6, stroke_fill=(5, 22, 16, 255))
    out.paste(lay, (0, 0), lay)
    # degradê nas bordas do mapa
    g = Image.new('L', (1, 120)); [g.putpixel((0, i), int(255 * (1 - i / 119))) for i in range(120)]; g = g.resize((W, 120))
    out.paste(Image.new('RGB', (W, 120), (8, 22, 42)), (0, y), g)
    out.paste(Image.new('RGB', (W, 120), (8, 22, 42)), (0, y + AH - 120), g.transpose(Image.FLIP_TOP_BOTTOM))
    return out
