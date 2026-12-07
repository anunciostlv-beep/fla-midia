"""Gera story 'Novo post/Reels no perfil': python3 story_novo.py imagem_ou_video saida.jpg [reels]"""
import sys, subprocess; sys.path.insert(0, '/home/claude/robo')
import estaticos as E
from brand import *
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]; reels = len(sys.argv) > 3
if src.endswith('.mp4'):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '1.5', '-i', src, '-frames:v', '1', '/tmp/_sf.png']); src = '/tmp/_sf.png'
W, H = 1080, 1920; s = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(s)
E.header(s, y=120)
tx = 'NOVO REELS NO PERFIL' if reels else 'NOVO POST NO PERFIL'
tw = d.textlength(tx, font=F(I8, 30)); pill(s, W / 2 - tw / 2 - 24, 250, tx, F(I8, 30))
im = Image.open(src).convert('RGB'); size = (720, 1280) if reels else (900, 1125)
im = im.resize(size); x = (W - size[0]) // 2; s.paste(im, (x, 340))
d.rounded_rectangle([x - 2, 338, x + size[0] + 2, 340 + size[1] + 2], radius=8, outline=GOLD, width=4)
d.text((W / 2, 1720 if reels else 1620), 'Toque no perfil para ver', font=F(I6, 42), fill=WHITE, anchor='mm')
d.text((W / 2, 1790 if reels else 1690), HANDLE, font=F(I8, 40), fill=GOLD, anchor='mm')
s.save(out, quality=92)
