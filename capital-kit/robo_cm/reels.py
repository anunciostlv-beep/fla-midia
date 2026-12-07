"""Faria Lima do Agro — Reels 1080x1920 a partir de uma lista de cenas.
Cada cena: fala (narração), fundo (vídeo ou foto), e elementos opcionais:
abertura {linhas, numero}, card {label, grande, fonte, em}, selo {texto, em},
faixa {titulo, sub}, final (tela da marca)."""
import os, json, base64, subprocess, urllib.request, concurrent.futures as cf, re
import numpy as np
from brand import *

W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = Image.open('/home/claude/final/CapitalMidia_CG_perfil_1080.png').convert('RGBA')
_mk = Image.new('L', LOGO.size, 0); ImageDraw.Draw(_mk).ellipse([0, 0, LOGO.size[0] - 1, LOGO.size[1] - 1], fill=255); LOGO.putalpha(_mk)
TRILHA = os.path.join(AQUI, 'trilha_cm.wav')
VOZ = 'eUAnqvLQWNX29twcYLUM'  # Dyego (ElevenLabs)
ASSINATURA = 'Siga a Capital Mídia.'


def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3


_KK = {}
def tts_kokoro(cenas, work, voz='pm_alex', vel=1.08):
    """Voz grátis local (Kokoro). Gera alinhamento aproximado por trecho de frase."""
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    if 'k' not in _KK: _KK['k'] = Kokoro('/home/claude/tts/kokoro-v1.0.onnx', '/home/claude/tts/voices-v1.0.bin')
    k = _KK['k']; tot = 0
    for c in cenas:
        partes = [p for p in re.split(r'(?<=[.,!?:;])\s+', c['fala'].strip()) if p]
        audio = []; chars = []; st = []; en = []; t = 0.0; sr = 24000
        for i, p in enumerate(partes):
            s, sr = k.create(p, voice=voz, speed=vel, lang='pt-br')
            s = np.asarray(s, dtype='float32')
            nz = np.where(np.abs(s) > 0.01)[0]
            a0 = (nz[0] / sr) if len(nz) else 0.0; a1 = (nz[-1] / sr) if len(nz) else len(s) / sr
            n = len(p)
            for j, ch in enumerate(p):
                chars.append(ch); st.append(t + a0 + (a1 - a0) * j / n); en.append(t + a0 + (a1 - a0) * (j + 1) / n)
            t += len(s) / sr; audio.append(s)
            if i < len(partes) - 1:
                gap = np.zeros(int(sr * 0.12), dtype='float32'); audio.append(gap)
                chars.append(' '); st.append(t); en.append(t + 0.12); t += 0.12
        sf.write(f"{work}/{c['id']}.wav", np.concatenate(audio), sr)
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f"{work}/{c['id']}.wav", '-b:a', '160k', f"{work}/{c['id']}.mp3"], check=True)
        json.dump({'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}, open(f"{work}/{c['id']}.json", 'w'))
        tot += len(c['fala'])
    return tot


OA_INSTR = ("Fale em português do Brasil, com sotaque brasileiro natural, tom de apresentador de telejornal: "
            "firme, confiante, ritmo dinâmico.")
def tts_openai(cenas, work, voz='onyx', vel=1.25):
    """Voz OpenAI (gpt-4o-mini-tts, voz Onyx), sempre acelerada para 1,25x. Alinhamento por trecho de frase."""
    import numpy as np, soundfile as sf, io
    tot = 0
    def gera(p, dst):
        body = json.dumps({'model': 'gpt-4o-mini-tts', 'voice': voz, 'input': p, 'instructions': OA_INSTR, 'response_format': 'wav'}).encode()
        rq = urllib.request.Request('https://api.openai.com/v1/audio/speech', data=body,
                                    headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'Content-Type': 'application/json'})
        open(dst + '_raw.wav', 'wb').write(urllib.request.urlopen(rq, timeout=180).read())
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', dst + '_raw.wav', '-af', f'atempo={vel}', '-ar', '24000', '-ac', '1', dst + '.wav'], check=True)
        s, sr = sf.read(dst + '.wav', dtype='float32'); return s, sr
    for c in cenas:
        partes = [p for p in re.split(r'(?<=[.!?:;])\s+', c['fala'].strip()) if p]
        jobs = []
        with cf.ThreadPoolExecutor(4) as ex:
            jobs = list(ex.map(lambda ip: gera(ip[1], f"{work}/{c['id']}_p{ip[0]}"), enumerate(partes)))
        audio = []; chars = []; st = []; en = []; t = 0.0; sr = 24000
        for i, (p, (s, sr)) in enumerate(zip(partes, jobs)):
            nz = np.where(np.abs(s) > 0.01)[0]
            a0 = (nz[0] / sr) if len(nz) else 0.0; a1 = (nz[-1] / sr) if len(nz) else len(s) / sr
            n = len(p)
            for j, ch in enumerate(p):
                chars.append(ch); st.append(t + a0 + (a1 - a0) * j / n); en.append(t + a0 + (a1 - a0) * (j + 1) / n)
            t += len(s) / sr; audio.append(s)
            if i < len(partes) - 1:
                chars.append(' '); st.append(t); en.append(t + 0.01)
        sf.write(f"{work}/{c['id']}.wav", np.concatenate(audio), sr)
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f"{work}/{c['id']}.wav", '-b:a', '160k', f"{work}/{c['id']}.mp3"], check=True)
        json.dump({'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}, open(f"{work}/{c['id']}.json", 'w'))
        tot += len(c['fala'])
    return tot


def tts(cenas, work, key):
    if os.environ.get('VOZ_MOTOR', 'openai') == 'openai' and os.environ.get('OPENAI_API_KEY'):
        return tts_openai(cenas, work)
    if os.environ.get('VOZ_MOTOR', 'kokoro') == 'kokoro' or not key:
        return tts_kokoro(cenas, work)
    def go(c):
        body = json.dumps({"text": c['fala'], "model_id": "eleven_v3",
                           "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.0, "use_speaker_boost": True}}).encode()
        r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128",
                                   data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(r, timeout=180))
        open(f"{work}/{c['id']}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
        json.dump(d["alignment"], open(f"{work}/{c['id']}.json", "w"))
        return len(c['fala'])
    with cf.ThreadPoolExecutor(3) as ex:
        return sum(ex.map(go, cenas))


def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def prep_video(src, dst, inicio, dura):
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-ss', str(inicio), '-t', str(dura + 0.5), '-stream_loop', '-1', '-i', src,
                    '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1', '-an',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', dst], check=True)


class BG:
    def __init__(s, path):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        s.i = -1; s.last = Image.new('RGB', (W, H), GREEN3)
    def at(s, t):
        want = int(t * FPS)
        while s.i < want:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            s.last = Image.frombytes('RGB', (W, H), b); s.i += 1
        return s.last.copy()
    def close(s):
        try: s.p.kill()
        except Exception: pass


_g = np.clip((np.arange(H) - H * 0.45) / (H * 0.55), 0, 1) ** 1.3
GB = Image.fromarray(np.repeat((230 * _g).astype('uint8')[:, None], W, 1), 'L')
_t = np.clip(1 - np.arange(H) / 330, 0, 1)
GT = Image.fromarray(np.repeat((190 * _t).astype('uint8')[:, None], W, 1), 'L')
DK = Image.new('RGB', (W, H), GREEN3); BK = Image.new('RGB', (W, H), (0, 0, 0))


def finish_bg(fr, dark=0.15, tint=None):
    if tint: fr = Image.blend(fr, Image.new('RGB', (W, H), GREEN), tint)
    if dark: fr = Image.blend(fr, DK, dark)
    fr.paste(DK, (0, 0), GB); fr.paste(BK, (0, 0), GT)
    return fr


class Foto:
    def __init__(s, path, foco=(0.5, 0.5), zoom=(1.0, 1.12)):
        im = Image.open(path).convert('RGB')
        k = max(W / im.width, H / im.height) * 1.15
        s.im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        s.foco, s.zoom = foco, zoom
    def at(s, t, d):
        z = (s.zoom[0] + (s.zoom[1] - s.zoom[0]) * min(1, t / max(d, 0.1))) / 1.15
        cw, ch = min(W / z, s.im.width), min(H / z, s.im.height)
        x = (s.im.width - cw) * s.foco[0]; y = (s.im.height - ch) * s.foco[1]
        return s.im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.BILINEAR)


def topbar(img):
    import datetime
    d = ImageDraw.Draw(img)
    d.text((50, 100), 'CAPITAL', font=F(PF, 40), fill=WHITE, anchor='lm')
    d.text((50 + d.textlength('CAPITAL', font=F(PF, 40)) + 12, 102), 'MÍDIA', font=F(I8, 26), fill=GOLD, anchor='lm')
    d.text((W - 50, 100), 'PLANTÃO · ' + (os.environ.get('CM_DATA') or datetime.date.today().isoformat())[8:10] + '/' + (os.environ.get('CM_DATA') or datetime.date.today().isoformat())[5:7], font=F(I6, 24), fill=WHITE, anchor='rm')
    for i, c in enumerate(((30, 130, 76), (240, 240, 240), (36, 96, 168))):
        d.rectangle([i * W // 3, 140, (i + 1) * W // 3, 146], fill=c)


def _norm(w): return re.sub(r'[^\wà-ú%$]', '', w.lower())


def chunks(align, off, trocas):
    ch, st, en = align['characters'], align['character_start_times_seconds'], align['character_end_times_seconds']
    words, cur, s0, last = [], '', None, 0
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if cur: words.append((cur, s0, last)); cur = ''
            continue
        if not cur: s0 = s
        cur += c; last = e
    if cur: words.append((cur, s0, last))
    for ph, rep in trocas:
        toks = [_norm(x) for x in ph.split()]; n = len(toks); i = 0
        while i <= len(words) - n:
            if [_norm(w[0]) for w in words[i:i + n]] == toks:
                tail = re.findall(r'[.,?!:…]+$', words[i + n - 1][0])
                words[i:i + n] = [(rep.rstrip('.,!?:') + (tail[0] if tail else ''), words[i][1], words[i + n - 1][2])]
            i += 1
    out, g = [], []
    for w in words:
        g.append(w)
        if len(g) >= 4 or w[0][-1] in '.,?!:…':
            out.append(g); g = []
    if g: out.append(g)
    res = []
    for i, g in enumerate(out):
        s = g[0][1] + off
        e = (out[i + 1][0][1] + off) if i + 1 < len(out) else g[-1][2] + off + 0.35
        res.append((s, e, ' '.join(x[0] for x in g).replace('...', '').replace('…', '')))
    return res


YEL = (255, 214, 64)
AN = '/root/.fonts/anton.ttf'
RED = (214, 40, 40); NAVY = (14, 38, 70); NAVY2 = (8, 22, 42); CREAM_ = (244, 238, 224)
TICKER = []



def caption(img, txt):
    d = ImageDraw.Draw(img); f = F(I8, 50)
    lines = wrap(d, txt, f, 900); y = 1600 - (len(lines) - 1) * 64
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.rectangle([W / 2 - tw / 2 - 22, y - 36, W / 2 + tw / 2 + 22, y + 34], fill=NAVY)
        d.text((W / 2, y), ln, font=f, fill=WHITE, anchor='mm')
        y += 70

def faixa(img, t, title, sub, y=1240):
    """tarja de TV: local em vermelho + manchete em azul"""
    p = ease(t / 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img); f = F(AN, 58)
    tw = d.textlength(title.upper(), font=f); bw = int(min(W - 40, tw + 80) * p)
    st = d.textlength(sub.upper(), font=F(I8, 28))
    d.rectangle([0, y - 52, st + 40, y], fill=RED); d.text((20, y - 26), sub.upper(), font=F(I8, 28), fill=WHITE, anchor='lm')
    d.rectangle([0, y, bw, y + 96], fill=NAVY)
    if p > 0.5: d.text((40, y + 48), title.upper(), font=f, fill=WHITE, anchor='lm')
    d.rectangle([0, y + 96, bw, y + 102], fill=(255, 214, 64))

def _conta(big, t, dur=1.4):
    import re
    m = re.search(r'(\d[\d.]*,?\d*)', big)
    if not m: return big
    raw = m.group(1); dec = len(raw.split(',')[1]) if ',' in raw else 0
    val = float(raw.replace('.', '').replace(',', '.'))
    q = ease(min(1, max(0, t) / dur)); v = val * q
    txt = f'{v:,.{dec}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return big[:m.start()] + txt + big[m.end():]


def card(img, t, label, big, src, y=560, conta=False):
    p = ease(t / 0.45)
    if p <= 0: return
    if conta: big = _conta(big, t)
    cw, ch = 900, 420
    rgb = Image.new('RGB', (cw, ch), CREAM_); dr = ImageDraw.Draw(rgb)
    dr.rectangle([0, 0, cw - 1, 14], fill=RED)
    dr.text((44, 66), label.upper(), font=F(I8, 30), fill=RED, anchor='lm')
    dr.line([(44, 96), (cw - 44, 96)], fill=(30, 30, 40), width=3)
    fs = 170
    while dr.textlength(big, font=F(AN, fs)) > cw - 88: fs -= 10
    dr.text((44, 245), big, font=F(AN, fs), fill=NAVY, anchor='lm')
    dr.text((44, ch - 40), src, font=F(I6, 22), fill=(110, 110, 110), anchor='lm')
    x = int(W / 2 - cw / 2) - int((1 - p) * 120); yy = y
    a = Image.new('L', (cw, ch), int(255 * min(1, p * 1.5)))
    sh = Image.new('L', img.size, 0); sh.paste(a, (x + 14, yy + 18))
    img.paste(BK, (0, 0), sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.45)))
    img.paste(rgb.rotate(-1.2, expand=False, fillcolor=CREAM_), (x, yy), a)

def selo(img, t, text, x=640, y=520):
    p = ease(t / 0.35)
    if p <= 0: return
    f = F(I8, 34); tw = ImageDraw.Draw(img).textlength(text, font=f)
    lay = Image.new('RGBA', (int(tw + 60), 70), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([0, 0, tw + 59, 69], radius=35, fill=(226, 77, 66, 255))
    ld.text((30, 35), text.upper(), font=f, fill=WHITE, anchor='lm')
    lay = lay.rotate(-4 * p, expand=True, resample=Image.BICUBIC)
    img.paste(lay, ((W - lay.width) // 2, y), lay.split()[3].point(lambda v: int(v * p)))


def abertura(img, t, linhas, numero):
    """Tarja de abertura compacta, no terço de baixo, sem tampar o vídeo."""
    p = ease(t / 0.3)
    f = F(AN, 84)
    d0 = ImageDraw.Draw(img)
    while max(d0.textlength(l.upper(), font=f) for l in linhas) > 880: f = F(AN, f.size - 6)
    lh = int(f.size * 1.15); tw = max(d0.textlength(l.upper(), font=f) for l in linhas)
    bwf = int(tw + 80); hh = len(linhas) * lh + 34; y0 = 1150
    bw = int(bwf * p)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if bw > 0:
        d.rectangle([0, y0 - 54, min(bw, 250), y0], fill=RED + (255,))
        d.text((24, y0 - 27), 'PLANTÃO', font=F(I8, 32), fill=WHITE + (255,), anchor='lm')
        d.rectangle([0, y0, bw, y0 + hh], fill=NAVY + (225,))
        k = bwf / 3
        for i, c in enumerate(((30, 140, 76), (245, 245, 245), (36, 96, 168))):
            if bw > i * k: d.rectangle([i * k, y0 + hh, min(bw, (i + 1) * k), y0 + hh + 8], fill=c + (255,))
    if t > 0.2:
        for i, l in enumerate(linhas):
            d.text((40, y0 + 18 + i * lh), l.upper(), font=f, fill=WHITE + (255,))
    if numero and t > 0.6:
        q = ease((t - 0.6) / 0.25); nw = d.textlength(numero, font=F(I8, 38))
        d.rectangle([0, y0 + hh + 20, (nw + 60) * q, y0 + hh + 80], fill=WHITE + (255,))
        if q > 0.6: d.text((30, y0 + hh + 50), numero, font=F(I8, 38), fill=NAVY + (255,), anchor='lm')
    img.paste(lay, (0, 0), lay)

def final_frame(t):
    import math
    img = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(img)
    p = ease(t / 0.25)
    s = int(620 * (0.85 + 0.15 * p) * (1 + 0.035 * math.sin(t * 5)))
    cp = Image.open('/home/claude/capi/v2_3d.png').convert('RGBA').resize((s, s), Image.LANCZOS)
    mk = Image.new('L', (s, s), 0); ImageDraw.Draw(mk).ellipse([0, 0, s - 1, s - 1], fill=255)
    cp.putalpha(mk); cp = cp.rotate(4 * math.sin(t * 6), resample=Image.BICUBIC)
    a = cp.split()[3].point(lambda v: int(v * p))
    img.paste(cp, ((W - s) // 2, 690 - s // 2 - int(18 * math.sin(t * 5))), a)
    d.text((W / 2, 1120), 'CAPITAL', font=F(PF, 110), fill=WHITE, anchor='mm')
    d.text((W / 2, 1210), 'M Í D I A', font=F(I8, 44), fill=GOLD, anchor='mm')
    k = 520 / 3
    for i, c in enumerate(((30, 140, 76), (245, 245, 245), (36, 96, 168))): d.rectangle([280 + i * k, 1255, 280 + (i + 1) * k, 1265], fill=c)
    q = ease((t - 0.15) / 0.25)
    if q > 0:
        w2 = int((W - 340) * q)
        d.rectangle([W / 2 - w2 / 2, 1330, W / 2 + w2 / 2, 1430], fill=WHITE)
        if q > 0.7: d.text((W / 2, 1380), 'SIGA @CAPITALMIDIACG', font=F(I8, 42), fill=NAVY, anchor='mm')
        d.text((W / 2, 1490), 'A economia de Campo Grande, direto ao ponto.', font=F(I6, 34), fill=(200, 212, 230), anchor='mm')
    return img

def ticker(img, T):
    if not TICKER: return
    d = ImageDraw.Draw(img); y = H - 92
    d.rectangle([0, y, W, H - 40], fill=WHITE); d.rectangle([0, y, 210, H - 40], fill=RED)
    d.text((105, y + 26), 'CG AGORA', font=F(I8, 26), fill=WHITE, anchor='mm')
    s = '   •   '.join(TICKER) + '   •   '; f = F(I6, 28); sw = d.textlength(s, font=f)
    x0 = 220 - (T * 110) % sw
    lay = Image.new('RGB', (W - 210, 52), WHITE); ld = ImageDraw.Draw(lay)
    for k in range(3): ld.text((x0 - 220 + k * sw, 26), s, font=f, fill=NAVY, anchor='lm')
    img.paste(lay, (210, y))


def render(spec, work, out, key):
    os.makedirs(work, exist_ok=True)
    cenas = spec['cenas']
    if not cenas[-1].get('final'):
        cenas.append({'id': 'fim', 'fala': ASSINATURA, 'final': True})
    for i, c in enumerate(cenas): c.setdefault('id', f's{i + 1}')
    chars = tts(cenas, work, key)
    LEAD = 0.15
    for c in cenas:
        c['_d'] = LEAD + dur(f"{work}/{c['id']}.mp3") + (0.35 if c.get('final') else 0.4)
    trocas = spec.get('trocas', [])
    TICKER[:] = spec.get('ticker', []); T0 = 0.0
    files = []
    for c in cenas:
        d = c['_d']; n = int(round(d * FPS))
        caps = [] if (c.get('final') or c.get('abertura')) else chunks(json.load(open(f"{work}/{c['id']}.json")), LEAD, trocas)
        src = []  # (t0, objeto)
        if c.get('mapa'):
            import marcas as _mc
            al = json.load(open(f"{work}/{c['id']}.json"))
            _times = _mc.brand_times(al, c['mapa'].get('marcas', []), LEAD)
        for k, f in enumerate(c.get('fundos', [c['fundo']] if c.get('fundo') else [])):
            t0 = f.get('de', 0)
            if 'video' in f:
                dst = f"{work}/bg_{c['id']}_{k}.mp4"; prep_video(f['video'], dst, f.get('inicio', 0), d)
                src.append((t0, 'v', BG(dst), f))
            else:
                src.append((t0, 'f', Foto(f['foto'], tuple(f.get('foco', (0.5, 0.5))), tuple(f.get('zoom', (1.0, 1.12)))), f))
        tmp = f"{work}/{c['id']}.tmp.mp4"
        pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(n):
            t = i / FPS
            if c.get('final'):
                im = final_frame(t)
            elif 'boi' in c:
                import boi as _bo
                import boi3 as _b3
                b = c['boi']; q = ease(t / 0.4)
                im = _b3.frame(W, H, b.get('ativo'), b.get('feitos', []), q, t, y=b.get('y', 620))
                topbar(im); dd = ImageDraw.Draw(im)
                if b.get('ativo'):
                    nm = b['ativo']; fN = F(PF, 96)
                    dd.text((W / 2, 400 + int((1 - q) * 20)), nm, font=fN, fill=GOLD, anchor='mm', stroke_width=5, stroke_fill=(5, 22, 16))
                    if b.get('desc'): dd.text((W / 2, 490), b['desc'], font=F(I6, 40), fill=WHITE, anchor='mm')
                if b.get('preco'):
                    pr_ = b['preco']; fy = 250
                    for i_, (lab, val) in enumerate(pr_):
                        if t < 0.4 + i_ * 0.9: continue
                        qq = ease((t - 0.4 - i_ * 0.9) / 0.35)
                        dd.rounded_rectangle([90, fy + i_ * 105, W - 90, fy + i_ * 105 + 88], radius=22, fill=(250, 246, 236) if i_ < len(pr_) - 1 else GOLD)
                        dd.text((120, fy + i_ * 105 + 44), lab, font=F(I8, 38), fill=GREEN3, anchor='lm')
                        dd.text((W - 120, fy + i_ * 105 + 44), val, font=F(PF, 50), fill=GREEN3, anchor='rm')
                if c.get('abertura'): abertura(im, t, c['abertura']['linhas'], c['abertura'].get('numero'))
                if c.get('faixa'): faixa(im, t - c['faixa'].get('em', 0.3), c['faixa']['titulo'], c['faixa']['sub'])
                for s0, e0, tx in caps:
                    if s0 <= t < e0: caption(im, tx)
            elif c.get('globo'):
                import doc as _dc
                im = _dc.globo(t, c['globo'], y=c['globo'].get('y', 520))
                topbar(im)
                if c.get('abertura'): abertura(im, t, c['abertura']['linhas'], c['abertura'].get('numero'))
                if c.get('card'): card(im, t - c['card'].get('em', 0.3), c['card']['label'], c['card']['grande'], c['card']['fonte'], y=c['card'].get('y', 230), conta=c['card'].get('conta', False))
                for s0, e0, tx in caps:
                    if s0 <= t < e0: caption(im, tx)
            elif c.get('mapa'):
                mp = c['mapa']; _k = sum(1 for x in _times if x is not None and x <= t)
                im = _mc.frame(t, mp, _times, mp.get('antes', []), (mp.get('ate', 0) + _k, mp['total']) if mp.get('total') else None)
                topbar(im)
                if c.get('abertura'): abertura(im, t, c['abertura']['linhas'], c['abertura'].get('numero'))
                if c.get('faixa'): faixa(im, t - c['faixa'].get('em', 0.3), c['faixa']['titulo'], c['faixa']['sub'])
                for s0, e0, tx in caps:
                    if s0 <= t < e0: caption(im, tx)
            else:
                cur = [s for s in src if s[0] <= t][-1]
                fr = cur[2].at(t - cur[0]) if cur[1] == 'v' else cur[2].at(t - cur[0], d - cur[0])
                im = finish_bg(fr, cur[3].get('escurecer', 0.15), cur[3].get('tingir'))
                topbar(im)
                if c.get('cerca'):
                    import doc as _dc
                    _dc.cerca(im, t, c['cerca'])
                if c.get('ranking'):
                    from ranking import ranking as _rk
                    _rk(im, t, c['ranking'])
                if c.get('abertura'): abertura(im, t, c['abertura']['linhas'], c['abertura'].get('numero'))
                if c.get('card'): card(im, t - c['card'].get('em', 0.3), c['card']['label'], c['card']['grande'], c['card']['fonte'], y=c['card'].get('y', 560), conta=c['card'].get('conta', False))
                if c.get('selo'): selo(im, t - c['selo'].get('em', 2.0), c['selo']['texto'])
                if c.get('faixa'): faixa(im, t - c['faixa'].get('em', 0.3), c['faixa']['titulo'], c['faixa']['sub'])
                for s0, e0, tx in caps:
                    if s0 <= t < e0: caption(im, tx)
            if not c.get('final'): ticker(im, T0 + t)
            pr.stdin.write(im.tobytes())
        pr.stdin.close(); pr.wait()
        for s in src:
            if s[1] == 'v': s[2].close()
        os.replace(tmp, f"{work}/{c['id']}.mp4"); files.append(c['id']); T0 += d
    # áudio
    for c in cenas:
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f"{work}/{c['id']}.mp3", '-af', f"adelay=150:all=1,apad=whole_dur={c['_d']}",
                        '-ar', '44100', '-ac', '2', f"{work}/a_{c['id']}.wav"], check=True)
    open(f'{work}/al.txt', 'w').write(''.join(f"file 'a_{k}.wav'\n" for k in files))
    open(f'{work}/vl.txt', 'w').write(''.join(f"file '{k}.mp4'\n" for k in files))
    tot = sum(c['_d'] for c in cenas)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/al.txt', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=7', '-ar', '44100', f'{work}/voz.wav'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{work}/voz.wav', '-stream_loop', '-1', '-i', TRILHA, '-filter_complex',
                    f"[1:a]atrim=0:{tot},volume=0.30,afade=t=in:d=0.6,afade=t=out:st={tot - 1.6}:d=1.6[m];[0:a]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=400[md];[v1][md]amix=inputs=2:duration=first:normalize=0[o]",
                    '-map', '[o]', '-ar', '44100', f'{work}/mix.wav'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/vl.txt', '-c', 'copy', f'{work}/v.mp4'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{work}/v.mp4', '-i', f'{work}/mix.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    return {'segundos': round(tot, 1), 'caracteres_voz': chars}
