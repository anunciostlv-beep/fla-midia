import sys, math
sys.path.insert(0, '/home/claude/robo_cm')
from cm_modelos import *

def bomdia(foto, dia, manchete_txt, fonte, pergunta, out):
    H = 1920
    im = cover(foto, W, H); im = im.filter(ImageFilter.GaussianBlur(3))
    ov = Image.new('RGB', (W, H), NAVY2); im = Image.blend(im, ov, 0.55); d = ImageDraw.Draw(im)
    # topo
    d.rectangle([0, 150, W, 240], fill=NAVY2); marca(d, 50, 195, s=1.2); fio(d, 0, 240, W, 8)
    # capivara
    s = 380; cp = Image.open(CAPI).convert('RGBA').resize((s, s), Image.LANCZOS)
    mk = Image.new('L', (s, s), 0); ImageDraw.Draw(mk).ellipse([0, 0, s - 1, s - 1], fill=255); cp.putalpha(mk)
    d.ellipse([W / 2 - s / 2 - 10, 300 - 10, W / 2 + s / 2 + 10, 300 + s + 10], fill=GOLD)
    im.paste(cp, (W // 2 - s // 2, 300), cp)
    d.text((W / 2, 760), 'BOM DIA, CAMPO GRANDE!', font=F(AN, 92), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 838), dia, font=F(I6, 36), fill=GOLD, anchor='mm')
    # cartão da manchete (papel)
    y0 = 910
    fm = F(AN, 80); nl = len(wrap(d, manchete_txt, fm, W - 200)); hc = 60 + nl * fm.getbbox('ÁgÇ')[3] * 1.02 + 90
    d.rectangle([60, y0, W - 60, y0 + hc], fill=CREAM)
    tag(d, 60, y0 - 22, 'MANCHETE DO DIA', RED)
    ye = manchete(d, 100, y0 + 60, manchete_txt, F(AN, 80), W - 200, cor=INK, dest=NAVY, dest_txt=(255, 255, 255))
    d.text((100, y0 + hc - 45), fonte, font=F(I4, 26), fill=(90, 90, 100), anchor='lm')
    # pergunta da Capi + espaço da enquete
    y1 = int(y0 + hc + 90)
    d.text((W / 2, y1), 'A CAPI QUER SABER:', font=F(I8, 34), fill=GOLD, anchor='mm')
    yy = y1 + 40
    for ln in wrap(d, pergunta, F(I8, 52), W - 160):
        d.text((W / 2, yy + 30), ln, font=F(I8, 52), fill=(255, 255, 255), anchor='mm'); yy += 66
    # área reservada ao adesivo de enquete
    by = yy + 30
    for x in range(140, W - 140, 28): d.line([x, by, x + 14, by], fill=(255, 255, 255), width=3); d.line([x, by + 150, x + 14, by + 150], fill=(255, 255, 255), width=3)
    im.save(out, quality=93)

if __name__ == '__main__':
    bomdia('/home/claude/fotos/catedral.jpg', 'segunda-feira, 14 de dezembro',
           'Natal deve movimentar *R$\u00a0198\u00a0mi* no comércio da Capital',
           'Fonte: CDL Campo Grande, via Correio do Estado e A Crítica', 'Seu 13º vai para presente ou para pagar conta?',
           '/home/claude/dia_cm/estreia/out/story_bomdia.jpg')
