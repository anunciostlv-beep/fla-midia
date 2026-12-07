"""Modelos visuais da Capital Mídia (estilo telejornal/recorte de jornal), distintos do Faria Lima do Agro."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from gerar import imagem

FD = '/root/.fonts/'
AN, PF, I4, I6, I8 = FD + 'anton.ttf', FD + 'pf800.ttf', FD + 'inter400.ttf', FD + 'inter600.ttf', FD + 'inter800.ttf'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

NAVY = (14, 38, 70); NAVY2 = (8, 22, 42); RED = (214, 40, 40); CREAM = (244, 238, 224); INK = (22, 28, 40)
MSG, MSW, MSB = (30, 140, 76), (245, 245, 245), (36, 96, 168); GOLD = (217, 174, 72)
CAPI = '/home/claude/capi/v2_3d.png'
W = 1080


def cover(path, w, h, foco=(0.5, 0.5)):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - w) * foco[0]; y = (im.height - h) * foco[1]
    return im.crop((int(x), int(y), int(x) + w, int(y) + h))


def fio(d, x0, y, x1, h=8):
    k = (x1 - x0) / 3
    for i, c in enumerate((MSG, MSW, MSB)): d.rectangle([x0 + i * k, y, x0 + (i + 1) * k, y + h], fill=c)


def marca(d, x, y, cor=(255, 255, 255), s=1.0):
    f1 = F(PF, int(34 * s)); d.text((x, y), 'CAPITAL', font=f1, fill=cor, anchor='lm')
    d.text((x + d.textlength('CAPITAL', font=f1) + 10 * s, y + 2), 'MÍDIA', font=F(I8, int(22 * s)), fill=GOLD, anchor='lm')


def wrap(d, txt, f, wmax):
    out, cur = [], ''
    for w in txt.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t.replace('*', ''), font=f) <= wmax: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out


def manchete(d, x, y, txt, f, wmax, cor=(255, 255, 255), dest=(255, 255, 255), dest_txt=NAVY, lh=1.02):
    """*palavra* = destaque em caixa (tarja)."""
    sz = f.size
    for ln in wrap(d, txt, f, wmax):
        cx = x; on = False
        for tok in ln.split(' '):
            w0 = tok
            if w0.startswith('*'): on = True; w0 = w0[1:]
            end = w0.endswith('*') or w0.rstrip('.,!?:').endswith('*')
            w0 = w0.replace('*', '')
            tw = d.textlength(w0, font=f)
            if on:
                bb = d.textbbox((cx, y), w0, font=f); sp = 0 if end else d.textlength(' ', font=f) + 8
                d.rectangle([bb[0] - 10, bb[1] - 10, bb[2] + 10 + sp, bb[3] + 12], fill=dest)
                d.text((cx, y), w0, font=f, fill=dest_txt)
            else:
                d.text((cx, y), w0, font=f, fill=cor)
            cx += tw + d.textlength(' ', font=f) + (8 if on else 0)
            if end: on = False
        y += (f.getbbox('ÁgÇ')[3]) * lh
    return y


def tag(d, x, y, txt, bg, fg=(255, 255, 255), f=None):
    f = f or F(I8, 26); tw = d.textlength(txt, font=f)
    d.rectangle([x, y, x + tw + 28, y + 44], fill=bg); d.text((x + 14, y + 22), txt, font=f, fill=fg, anchor='lm')
    return x + tw + 28


def grad(im, y0, y1, cor, a1=245):
    g = Image.new('L', (1, y1 - y0)); [g.putpixel((0, i), int(a1 * min(1, i / ((y1 - y0) * 0.6)))) for i in range(y1 - y0)]
    im.paste(Image.new('RGB', (im.width, y1 - y0), cor), (0, y0), g.resize((im.width, y1 - y0)))


# ---------- 1. Post de notícia (feed 4:5) ----------
def post_noticia(foto, editoria, local, titulo, sub, fonte, data, out):
    H = 1350; im = cover(foto, W, H); grad(im, 520, H, NAVY2)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=NAVY2); marca(d, 40, 48); d.text((W - 40, 48), 'PLANTÃO · ' + data, font=F(I6, 24), fill=(255, 255, 255), anchor='rm'); fio(d, 0, 96, W, 6)
    fs = 92
    while True:
        f = F(AN, fs); n = len(wrap(d, titulo, f, W - 120)); lh = f.getbbox('ÁgÇ')[3] * 1.02
        sl = wrap(d, sub, F(I4, 34), W - 120); bloco = 60 + n * lh + 20 + len(sl) * 46
        if bloco < 520 or fs <= 60: break
        fs -= 4
    y = H - 90 - bloco
    x = tag(d, 60, y, editoria, RED); tag(d, x, y, local, (255, 255, 255), NAVY)
    y = manchete(d, 60, y + 70, titulo, f, W - 120)
    for ln in sl: d.text((60, y + 20), ln, font=F(I4, 34), fill=(220, 228, 240)); y += 46
    d.text((60, H - 46), fonte, font=F(I6, 22), fill=(170, 185, 205), anchor='lm'); d.text((W - 60, H - 46), '@capitalmidiacg', font=F(I8, 22), fill=GOLD, anchor='rm')
    im.save(out, quality=93)


# ---------- 2. Carrossel ----------
def car_capa(foto, titulo, out, n):
    H = 1350; im = cover(foto, W, H); grad(im, 700, H, NAVY2, 200); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=NAVY2); marca(d, 40, 48); d.text((W - 40, 48), f'1/{n}', font=F(I6, 24), fill=(255, 255, 255), anchor='rm'); fio(d, 0, 96, W, 6)
    # tarja de TV
    f = F(AN, 92); linhas = wrap(d, titulo, f, W - 140); hh = int(len(linhas) * f.getbbox('ÁgÇ')[3] * 1.02) + 70; y0 = H - 170 - hh
    d.rectangle([0, y0 - 54, 250, y0], fill=RED); d.text((24, y0 - 27), 'PLANTÃO', font=F(I8, 30), fill=(255, 255, 255), anchor='lm')
    d.rectangle([0, y0, W, y0 + hh], fill=NAVY); fio(d, 0, y0 + hh, W, 8)
    manchete(d, 50, y0 + 28, titulo, f, W - 140, dest=(255, 214, 64), dest_txt=NAVY2)
    d.rectangle([0, H - 110, W, H], fill=(255, 255, 255)); d.text((50, H - 55), 'CAMPO GRANDE • ECONOMIA', font=F(I8, 26), fill=NAVY, anchor='lm')
    d.text((W - 50, H - 55), 'ARRASTA  ›››', font=F(I8, 28), fill=RED, anchor='rm')
    im.save(out, quality=93)


def car_interno(i, n, rotulo, numero, texto, foto, fonte, out):
    H = 1350; im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im)
    # textura leve de papel
    import random; random.seed(i)
    for _ in range(2500):
        x, y = random.randint(0, W), random.randint(0, H); c = random.randint(226, 236); d.point((x, y), fill=(c, c - 4, c - 14))
    d.rectangle([0, 0, W, 96], fill=NAVY); marca(d, 40, 48); d.text((W - 40, 48), f'{i}/{n}', font=F(I6, 24), fill=(255, 255, 255), anchor='rm'); fio(d, 0, 96, W, 6)
    d.text((60, 160), rotulo.upper(), font=F(I8, 30), fill=RED, anchor='lm'); d.line([(60, 190), (W - 60, 190)], fill=INK, width=3)
    d.text((60, 210), numero, font=F(AN, 150), fill=NAVY)
    y = d.textbbox((60, 210), numero, font=F(AN, 150))[3] + 40
    for ln in wrap(d, texto, F(I6, 38), W - 120): d.text((60, y), ln, font=F(I6, 38), fill=INK); y += 52
    # foto estilo recorte colado
    ph = cover(foto, 880, 520); ph = ImageOps.expand(ph, border=18, fill=(255, 255, 255))
    sh = Image.new('RGBA', (ph.width + 40, ph.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([20, 26, ph.width + 20, ph.height + 26], fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); ang = -1.6 if i % 2 else 1.4
    lay = Image.new('RGBA', sh.size, (0, 0, 0, 0)); lay.alpha_composite(sh); lay.paste(ph, (20, 20))
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(lay, ((W - lay.width) // 2, max(y + 20, 690)), lay)
    d = ImageDraw.Draw(im); d.text((60, H - 46), fonte, font=F(I6, 22), fill=(110, 110, 110), anchor='lm')
    im.save(out, quality=93)


def car_final(pergunta, out, n):
    H = 1350; im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=NAVY2); marca(d, 40, 48); d.text((W - 40, 48), f'{n}/{n}', font=F(I6, 24), fill=(255, 255, 255), anchor='rm'); fio(d, 0, 96, W, 6)
    cp = Image.open(CAPI).convert('RGBA').resize((560, 560), Image.LANCZOS)
    mk = Image.new('L', cp.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, 559, 559], fill=255)
    im.paste(cp, ((W - 560) // 2, 170), mk)
    y = manchete(d, 80, 790, pergunta, F(AN, 76), W - 160)
    d.rounded_rectangle([200, 1130, W - 200, 1220], radius=45, fill=(255, 255, 255))
    d.text((W / 2, 1175), 'COMENTA AQUI EMBAIXO', font=F(I8, 34), fill=NAVY, anchor='mm')
    d.text((W / 2, 1275), 'Siga @capitalmidiacg • a economia da Capital', font=F(I6, 28), fill=(200, 212, 230), anchor='mm')
    im.save(out, quality=93)


# ---------- 3. Story de notícia ----------
def story(foto, titulo, out):
    H = 1920; im = cover(foto, W, H); grad(im, 900, H, NAVY2); d = ImageDraw.Draw(im)
    d.rectangle([0, 160, W, 250], fill=NAVY2); marca(d, 50, 205, s=1.2); fio(d, 0, 250, W, 8)
    d.rectangle([60, 1080, 330, 1136], fill=RED); d.text((84, 1108), 'URGENTE', font=F(I8, 32), fill=(255, 255, 255), anchor='lm')
    manchete(d, 60, 1170, titulo, F(AN, 100), W - 120)
    d.rounded_rectangle([250, 1640, W - 250, 1730], radius=45, fill=(255, 255, 255))
    d.text((W / 2, 1685), 'VEJA NO FEED  ›', font=F(I8, 34), fill=NAVY, anchor='mm')
    im.save(out, quality=93)


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    usina = imagem('pixabay:foto:power plant#0'); torre = imagem('pixabay:foto:power lines#0'); turb = imagem('pixabay:foto:gas turbine power#0')
    av = '/home/claude/fotos/avenida.jpg'; pq = '/home/claude/fotos/parque.jpg'
    post_noticia(usina, 'ECONOMIA', 'CAMPO GRANDE', 'Capital ganha aval para usina de *R$ 901,5 milhões*',
                 'Termelétrica a gás natural terá 250 MW e deve operar até agosto de 2029.',
                 'Fontes: MME (Diário Oficial) e Correio do Estado', '05/12', f'{o}/1_post_noticia.jpg')
    n = 5
    car_capa(av, 'Usina de *R$ 901,5 mi* em Campo Grande: o que se sabe', f'{o}/2_carrossel_1.jpg', n)
    car_interno(2, n, 'O investimento', 'R$ 901,5 mi', 'É o valor previsto em bens e serviços para a UTE Campogrande, autorizada pelo Ministério de Minas e Energia.', usina, 'Fontes: MME (DOU) e Correio do Estado', f'{o}/2_carrossel_2.jpg')
    car_interno(3, n, 'A potência', '250 MW', 'Serão 5 unidades geradoras de 50 MW cada, todas movidas a gás natural.', torre, 'Fontes: MME (DOU) e Correio do Estado', f'{o}/2_carrossel_3.jpg')
    car_interno(4, n, 'O prazo', 'Ago/2029', 'A operação comercial das 5 unidades está prevista até 1º de agosto de 2029.', pq, 'Fontes: MME (DOU) e Correio do Estado', f'{o}/2_carrossel_4.jpg')
    car_final('Campo Grande precisa desse *investimento?*', f'{o}/2_carrossel_5.jpg', n)
    story(usina, 'Usina de *R$ 901,5 mi* é autorizada na Capital', f'{o}/3_story.jpg')
