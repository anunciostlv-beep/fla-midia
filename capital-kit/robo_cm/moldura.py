"""Moldura Faria Lima do Agro para vídeo pronto (estilo portal de notícia).
Uso: python3 moldura.py video.mp4 saida.mp4 --tag "VIRALIZOU NO AGRO" --titulo "texto" [--credito "@perfil"]
- Vídeo vertical: o vídeo ocupa a tela toda e a manchete fica em faixas no canto de baixo.
- Vídeo horizontal: fundo verde da marca, manchete em cima e o vídeo no meio (formato jornal).
O áudio original é mantido."""
import argparse, subprocess, json, os
from brand import *

W, H = 1080, 1920


def info(p):
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'json', p]))['streams'][0]
    w, h = s['width'], s['height']
    rot = 0
    for sd in s.get('side_data_list', []):
        rot = abs(int(sd.get('rotation', 0)))
    return (h, w) if rot in (90, 270) else (w, h)


def faixas(img, x, y, tag, titulo, maxw=860):
    d = ImageDraw.Draw(img)
    f_tag, f_t = F(I8, 30), F(I8, 46)
    tw = d.textlength(tag, font=f_tag)
    d.rectangle([x, y, x + tw + 36, y + 54], fill=GOLD)
    d.text((x + 18, y + 27), tag, font=f_tag, fill=GREEN3, anchor='lm')
    y += 54
    for ln in wrap(d, titulo.upper(), f_t, maxw):
        lw = d.textlength(ln, font=f_t)
        d.rectangle([x, y, x + lw + 36, y + 66], fill=CREAM)
        d.text((x + 18, y + 34), ln, font=f_t, fill=GREEN3, anchor='lm')
        y += 66
    return y


def overlay_vertical(tag, titulo, credito):
    # sombra suave embaixo e em cima para leitura
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a = np.clip((np.arange(H) - H * 0.55) / (H * 0.45), 0, 1) * 190
    a += np.clip(1 - np.arange(H) / 260, 0, 1) * 150
    base.putalpha(Image.fromarray(np.repeat(a.astype('uint8')[:, None], W, 1), 'L'))
    alpha = base.split()[3]
    tmp = Image.new('RGB', (W, H), (1, 2, 3))
    logo(tmp, 50, 112, 1.05)
    lines_end = faixas(tmp, 50, 1330, tag, titulo)
    dd = ImageDraw.Draw(tmp)
    dd.text((50, lines_end + 40), HANDLE, font=F(I6, 30), fill=GOLD)
    if credito: dd.text((W - 50, lines_end + 40), f'Fonte: {credito}', font=F(I4, 26), fill=WHITE, anchor='ra')
    arr = np.array(tmp); m = np.any(arr != (1, 2, 3), axis=2)
    out = np.zeros((H, W, 4), 'uint8')
    out[..., 3] = np.array(alpha)
    out[m, :3] = arr[m]; out[m, 3] = 255
    return Image.fromarray(out, 'RGBA')


def overlay_horizontal(tag, titulo, credito, vh, pergunta=''):
    """fundo verde com manchete em cima; janela transparente para o vídeo (largura 1080, altura vh)"""
    img = Image.new('RGB', (W, H), GREEN)
    ov, m = vgrad(W, H, GREEN2, 0.6, 0.0, 0.0, 0.6); img.paste(ov, (0, 0), m)
    logo(img, 50, 112, 1.05)
    d = ImageDraw.Draw(img)
    d.text((W - 50, 100), 'MERCADO • BOI • GRÃOS', font=F(I6, 22), fill=GOLD, anchor='rm')
    # manchete acima do vídeo
    vy = (H - vh) // 2 + 120
    f_t = F(PF, 62)
    lines = wrap(d, titulo.replace('*',''), f_t, 960)
    th = 64 + len(lines) * 74
    y = vy - th - 40
    tw = d.textlength(tag, font=F(I8, 28))
    pill(img, 60, y, tag, F(I8, 28))
    y += 76
    from estaticos import segs
    draw_rich(img, 60, y, segs(titulo, WHITE), f_t, 960, 74)
    if pergunta:
        fq = F(I8, 40); ql = wrap(d, pergunta, fq, 880)
        by = vy + vh + 110; bh = 60 + len(ql) * 52
        d.rounded_rectangle([60, by, W - 60, by + bh], radius=22, fill=CREAM)
        yy = by + 30
        for ln in ql:
            d.text((W / 2, yy), ln, font=fq, fill=GREEN, anchor='ma'); yy += 52
    d.text((60, vy + vh + 40), HANDLE, font=F(I6, 30), fill=GOLD)
    if credito: d.text((W - 60, vy + vh + 40), f'Fonte: {credito}', font=F(I4, 26), fill=(200, 214, 205), anchor='ra')
    d.text((W / 2, H - 90), 'O mercado do agro, sem enrolação.', font=F(I6, 30), fill=(200, 214, 205), anchor='mm')
    rgba = img.convert('RGBA'); a = Image.new('L', (W, H), 255)
    ImageDraw.Draw(a).rectangle([0, vy, W, vy + vh], fill=0)
    rgba.putalpha(a)
    return rgba, vy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('saida')
    ap.add_argument('--tag', default='AGRO'); ap.add_argument('--titulo', required=True)
    ap.add_argument('--credito', default=''); ap.add_argument('--pergunta', default='')
    ap.add_argument('--recorte', default='', help='vídeo vertical no formato jornal: faixa da altura a manter, ex. 0:0.62')
    a = ap.parse_args()
    vw, vh0 = info(a.video)
    work = a.saida + '_ov.png'
    crop = ''
    if a.recorte:
        y0, y1 = [float(x) for x in a.recorte.split(':')]
        ch = int(vh0 * (y1 - y0)) // 2 * 2; cy = int(vh0 * y0)
        crop = f'crop={vw}:{ch}:0:{cy},'; vh0 = ch
    if vh0 >= vw and not crop:  # vertical
        overlay_vertical(a.tag.upper(), a.titulo, a.credito).save(work)
        vf = f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30[b];[b][1:v]overlay=0:0,format=yuv420p[v]'
    else:
        vh = int(round(W * vh0 / vw / 2) * 2)
        ov, vy = overlay_horizontal(a.tag.upper(), a.titulo, a.credito, vh, a.pergunta)
        ov.save(work)
        vf = f'color=c=black:s={W}x{H}:r=30[bg];[0:v]{crop}scale={W}:{vh},setsar=1,fps=30[vv];[bg][vv]overlay=0:{vy}:shortest=1[b];[b][1:v]overlay=0:0,format=yuv420p[v]'
    cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', a.video, '-i', work, '-filter_complex', vf, '-map', '[v]', '-map', '0:a?',
           '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.saida]
    subprocess.run(cmd, check=True)
    os.remove(work)


if __name__ == '__main__':
    main()
