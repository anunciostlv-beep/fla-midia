"""Formato 'marcas no mapa': estados acendem e marcas aparecem no momento em que a voz fala."""
import json, numpy as np
from brand import *
from ranking import _feats

W, H = 1080, 1920
LON0, LON1, LAT0, LAT1 = -74.2, -34.6, -33.9, 5.4
S = 2400  # mapa grande
SH = 3700; OY = (SH - S) // 2
BG = (5, 22, 16)


def _xy(lon, lat):
    return (lon - LON0) / (LON1 - LON0) * S, (LAT1 - lat) / (LAT1 - LAT0) * S + OY


_base = None; _masks = {}; _cent = {}


def _prep():
    global _base
    if _base is not None: return
    _base = Image.new('RGB', (S, SH), BG); d = ImageDraw.Draw(_base)
    for f in _feats:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        uf = f['properties']['sigla']
        m = Image.new('L', (S, SH), 0); md = ImageDraw.Draw(m)
        big = max(polys, key=lambda p: len(p[0]))
        for poly in polys:
            pts = [_xy(x, y) for x, y in poly[0]]
            d.polygon(pts, fill=(14, 52, 38)); md.polygon(pts, fill=255)
        _masks[uf] = m
        a = np.array(m) > 0; ys, xs = np.nonzero(a)
        _cent[uf] = (xs.mean(), ys.mean())
    for f in _feats:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            d.line([_xy(x, y) for x, y in poly[0]] + [_xy(*poly[0][0])], fill=(120, 150, 130), width=4)


def brand_times(align, nomes, off):
    """acha o início de cada nome na fala"""
    txt = ''.join(align['characters']).lower(); st = align['character_start_times_seconds']
    out, pos = [], 0
    for n in nomes:
        k = txt.find(n.lower().split()[0], pos)
        if k < 0: out.append(None); continue
        out.append(st[k] + off); pos = k + 1
    return out


def frame(t, c, times, lit_before, prog):
    """c: cena com 'uf' e 'marcas'; times: início de cada marca; lit_before: ufs já acesas"""
    from reels import ease
    _prep()
    uf = c.get('uf')
    img = _base.copy()
    gold_old = Image.new('RGB', (S, SH), (120, 98, 40)); gold = Image.new('RGB', (S, SH), GOLD)
    for u in lit_before:
        img.paste(gold_old, (0, 0), _masks[u].point(lambda v: v * 0.55))
    if uf:
        p = ease(t / 0.5)
        img.paste(gold, (0, 0), _masks[uf].point(lambda v: int(v * p)))
    # câmera: Brasil inteiro -> zoom no estado
    if uf:
        cx, cy = _cent[uf]; z = 1.0 + 0.6 * ease(t / 0.9)
    else:
        cx, cy = S * 0.6, SH * 0.5; z = 1.0 + 0.05 * t / 5
    vw = S / 1.25 / z; vh = vw * H / W
    x0 = min(max(cx - vw / 2, 0), S - vw); y0 = min(max(cy - vh / 2, 0), SH - vh)
    crop = img.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(crop)
    # marcas
    if uf:
        sx, sy = (cx - x0) * W / vw, (cy - y0) * H / vh
        f = F(I8, 54); n = len(c['marcas'])
        for i, (m, tm) in enumerate(zip(c['marcas'], times)):
            if tm is None or t < tm - 0.05: continue
            q = ease((t - tm) / 0.25)
            tw = d.textlength(m, font=f); bw, bh = tw + 60, 96
            yy = sy + 120 + i * 112 + (1 - q) * 30
            xx = min(max(sx - bw / 2, 40), W - 40 - bw)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            a = int(255 * q)
            ld.rounded_rectangle([xx + 6, yy + 8, xx + bw + 6, yy + bh + 8], radius=26, fill=(0, 0, 0, int(a * 0.45)))
            ld.rounded_rectangle([xx, yy, xx + bw, yy + bh], radius=26, fill=(250, 246, 236, a), outline=GOLD + (a,), width=4)
            ld.text((xx + bw / 2, yy + bh / 2), m, font=f, fill=GREEN3 + (a,), anchor='mm')
            crop.paste(lay, (0, 0), lay)
        # nome do estado
        d.text((W / 2, 330), c['estado'].upper(), font=F(PF, 74), fill=GOLD, anchor='mm', stroke_width=6, stroke_fill=BG)
    # contador
    if prog:
        k, tot = prog
        d.rounded_rectangle([W - 250, 180, W - 50, 250], radius=35, fill=GOLD)
        d.text((W - 150, 215), f'{k}/{tot}', font=F(I8, 38), fill=GREEN3, anchor='mm')
    return crop
