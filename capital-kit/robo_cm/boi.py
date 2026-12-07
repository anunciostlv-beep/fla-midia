"""Boi estilizado (vista lateral, cabeça à esquerda) com os cortes em regiões."""
import numpy as np
from brand import *

CW, CH = 1000, 640
SIL = [(50,330),(58,280),(85,220),(125,182),(175,165),(230,185),(275,175),(300,140),(330,112),(365,108),(395,128),(420,150),
       (520,150),(640,148),(760,150),(850,150),(905,165),(930,195),(945,240),(942,300),(930,360),(915,410),
       (905,470),(900,600),(870,605),(860,500),(845,470),(800,470),(760,465),(740,470),
       (720,470),(600,478),(470,478),(420,470),(400,475),(395,600),(360,605),(355,480),(330,465),(300,455),
       (265,420),(245,370),(230,320),(200,335),(150,352),(100,360),(65,355)]


def _smooth(pts, n=8):
    P = np.array(pts + pts[:3], float); out = []
    for i in range(len(pts)):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return [tuple(x) for x in out]


# regiões (polígonos grosseiros; ficam recortados pela silhueta)
CORTES = {
    'Cupim':        [(290,90),(420,90),(420,175),(290,175)],
    'Acém':         [(250,150),(290,150),(290,175),(430,175),(430,290),(250,290)],
    'Peito':        [(230,290),(330,290),(330,500),(230,500)],
    'Paleta':       [(330,290),(430,290),(430,470),(330,470)],
    'Músculo':      [(330,470),(430,470),(430,640),(330,640),(840,470),(940,470),(940,640),(840,640)],
    'Contrafilé':   [(430,130),(690,130),(690,240),(430,240)],
    'Filé mignon':  [(560,240),(690,240),(690,275),(560,275)],
    'Costela':      [(430,240),(560,240),(560,275),(690,275),(690,400),(430,400)],
    'Fraldinha':    [(560,400),(760,400),(760,500),(560,500)],
    'Ponta de agulha': [(430,400),(560,400),(560,500),(430,500)],
    'Picanha':      [(690,130),(960,130),(960,200),(820,215),(690,215)],
    'Alcatra':      [(690,215),(820,215),(820,320),(690,320)],
    'Maminha':      [(690,320),(820,320),(820,400),(690,400)],
    'Patinho':      [(760,400),(840,400),(840,470),(760,470)],
    'Coxão mole':   [(820,215),(960,200),(960,330),(820,330)],
    'Lagarto':      [(820,330),(960,330),(960,400),(820,400)],
    'Coxão duro':   [(840,400),(960,400),(960,470),(840,470)],
}
# os demais (cabeça, pescoço) ficam neutros
HEAD = [(0,0),(250,0),(250,640),(0,640)]


def desenhar(s, ativo=None, feitos=(), p=1.0):
    """devolve RGBA do boi em escala s (largura px)"""
    k = 2; sc = s * k / CW
    S = lambda pts: [(x * sc, y * sc) for x, y in pts]
    w, h = int(CW * sc), int(CH * sc)
    sil = Image.new('L', (w, h), 0); ImageDraw.Draw(sil).polygon(S(_smooth(SIL)), fill=255)
    base = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    d.rectangle([0, 0, w, h], fill=(22, 70, 52, 255))
    for nome, pts in CORTES.items():
        if nome == 'Músculo':
            polys = [pts[:4], pts[4:]]
        else:
            polys = [pts]
        if nome == ativo:
            a = int(255 * p); col = GOLD + (255,)
            lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for q in polys: ld.polygon(S(q), fill=GOLD + (a,))
            base.alpha_composite(lay)
        elif nome in feitos:
            for q in polys: d.polygon(S(q), fill=(96, 84, 44, 255))
    # linhas de corte
    for nome, pts in CORTES.items():
        polys = [pts[:4], pts[4:]] if nome == 'Músculo' else [pts]
        for q in polys: d.line(S(q) + [S(q)[0]], fill=(232, 220, 190, 200), width=3 * k)
    d.polygon(S(HEAD), fill=(14, 52, 38, 255))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.paste(base, (0, 0), sil)
    ImageDraw.Draw(out).line(S(_smooth(SIL)) + [S(_smooth(SIL))[0]], fill=(240, 230, 205, 255), width=5 * k)
    # olho, orelha, chifre simples
    od = ImageDraw.Draw(out)
    od.ellipse(S([(132, 222), (148, 238)]), fill=(240, 230, 205, 255))
    od.polygon(S([(190, 180), (250, 150), (232, 195)]), fill=(240, 230, 205, 255))
    od.line(S([(170, 170), (160, 125), (185, 100)]), fill=(240, 230, 205, 255), width=7 * k)
    # rabo
    od.line(S([(935, 210), (970, 300), (975, 420)]), fill=(240, 230, 205, 255), width=6 * k)
    return out.resize((s, int(s * CH / CW)), Image.LANCZOS)


def centro(nome, s):
    pts = CORTES[nome][:4] if nome == 'Músculo' else CORTES[nome]
    xs = [x for x, y in pts]; ys = [y for x, y in pts]
    return (sum(xs) / len(xs)) * s / CW, (sum(ys) / len(ys)) * s / CW
