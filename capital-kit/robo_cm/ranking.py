"""Elementos do formato ranking (contagem regressiva com mapa)."""
import json, csv, os
from brand import *

_GEO = os.path.join(os.path.dirname(__file__), 'geo')
_feats = json.load(open(f'{_GEO}/br_estados.json'))['features']
_cid = {}
for r in csv.DictReader(open(f'{_GEO}/municipios.csv', encoding='utf-8')):
    _cid[(r['nome'], r['codigo_uf'])] = (float(r['longitude']), float(r['latitude']))
UFCOD = {'MT': '51', 'GO': '52', 'BA': '29', 'MS': '50', 'PR': '41', 'SP': '35', 'MG': '31', 'RS': '43', 'TO': '17', 'PI': '22', 'MA': '21'}
LON0, LON1, LAT0, LAT1 = -74.2, -34.6, -33.9, 5.4
_cache = {}
RED = (226, 60, 50)


def _xy(lon, lat, s, ox, oy):
    return ox + (lon - LON0) / (LON1 - LON0) * s, oy + (LAT1 - lat) / (LAT1 - LAT0) * s


def mapa(uf, s=360):
    if (uf, s) in _cache: return _cache[(uf, s)]
    k = 3; S = s * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for f in _feats:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        on = f['properties']['sigla'] == uf
        for poly in polys:
            pts = [_xy(x, y, S, 0, 0) for x, y in poly[0]]
            d.polygon(pts, fill=GOLD + (255,) if on else (11, 46, 34, 235), outline=(232, 220, 190, 255), width=k * 2)
    im = im.resize((s, s), Image.LANCZOS); _cache[(uf, s)] = im
    return im


def ranking(img, t, r, x=680, y=190, s=360):
    from reels import ease
    p = ease(t / 0.45)
    if p <= 0: return
    m = mapa(r['uf'], s)
    # sombra
    sh = Image.new('RGBA', (s + 40, s + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, s + 40, s + 40], fill=(0, 0, 0, 0))
    yy = int(y + (1 - p) * 60)
    img.paste(m, (x, yy), m)
    lon, lat = _cid[(r['cidade'], UFCOD[r['uf']])]
    cx, cy = _xy(lon, lat, s, x, yy)
    d = ImageDraw.Draw(img)
    pulse = 14 + 8 * abs(((t * 1.6) % 2) - 1)
    d.ellipse([cx - pulse, cy - pulse, cx + pulse, cy + pulse], outline=RED, width=5)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=WHITE, width=3)
    # número da posição
    f = F(PF, 230)
    txt = f"{r['pos']}º"
    d.text((60, 430), txt, font=f, fill=GOLD, anchor='ls', stroke_width=8, stroke_fill=(7, 18, 36))
    # nome da cidade
    fn = F(I8, 56)
    d.text((64, 470), r['cidade'].upper(), font=fn, fill=WHITE, anchor='lt', stroke_width=6, stroke_fill=(7, 18, 36))
    d.text((64, 540), f"{r['uf']} • {r['produto']}", font=F(I6, 38), fill=GOLD, anchor='lt', stroke_width=5, stroke_fill=(7, 18, 36))
