"""Gera o pacote do dia a partir de uma pauta JSON.
Uso: python3 gerar.py pauta.json SAIDA/
Chaves: variáveis ELEVEN_KEY e PIXABAY_KEY (nunca gravar chaves neste código)."""
import os, sys, json, hashlib, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
import estaticos as E

CACHE = os.path.expanduser('~/.fla_cache'); os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0'}


def _get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180)


def imagem(ref):
    """'pixabay:foto:nelore cattle#2' | 'pixabay:video:cattle drone#0' | caminho local | URL direta"""
    if not isinstance(ref, str) or not ref.startswith(('pixabay:', 'http')):
        return ref
    h = hashlib.md5(ref.encode()).hexdigest()[:12]
    if ref.startswith('http'):
        p = f'{CACHE}/{h}' + ('.mp4' if '.mp4' in ref else '.jpg')
        if not os.path.exists(p): open(p, 'wb').write(_get(ref).read())
        return p
    _, kind, q = ref.split(':', 2)
    idx = 0
    if '#' in q: q, idx = q.rsplit('#', 1); idx = int(idx)
    key = os.environ['PIXABAY_KEY']
    if kind == 'foto':
        p = f'{CACHE}/{h}.jpg'
        if not os.path.exists(p):
            d = json.load(_get('https://pixabay.com/api/?' + urllib.parse.urlencode({'key': key, 'q': q, 'per_page': 20, 'image_type': 'photo', 'safesearch': 'true'})))
            open(p, 'wb').write(_get(d['hits'][idx]['largeImageURL']).read())
    else:
        p = f'{CACHE}/{h}.mp4'
        if not os.path.exists(p):
            d = json.load(_get('https://pixabay.com/api/videos/?' + urllib.parse.urlencode({'key': key, 'q': q, 'per_page': 20, 'safesearch': 'true'})))
            v = d['hits'][idx]['videos']; v = v.get('large') if v.get('large', {}).get('url') else v['medium']
            open(p, 'wb').write(_get(v['url']).read())
    return p


def resolve(o):
    if isinstance(o, dict):
        return {k: (imagem(v) if k in ('foto', 'video') else resolve(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [resolve(x) for x in o]
    return o


def contato(paths, out, h=480):
    ims = []
    for p in paths:
        im = Image.open(p); ims.append(im.resize((int(im.width * h / im.height), h)))
    cols = 5; rows = (len(ims) + cols - 1) // cols
    cw = max(i.width for i in ims) + 12
    S = Image.new('RGB', (cols * cw, rows * (h + 12)), WHITE)
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * cw, (i // cols) * (h + 12)))
    S.save(out, quality=85)


def main(pauta_path, outdir):
    P = resolve(json.load(open(pauta_path)))
    os.environ['CM_DATA'] = P.get('data', '')
    os.makedirs(outdir, exist_ok=True)
    feitos, leg = [], []
    for item in P['posts']:
        nome = item['arquivo']; tipo = item['tipo']; o = os.path.join(outdir, nome)
        if tipo == 'manchete': E.manchete(item, o + '.png'); feitos.append(o + '.png')
        elif tipo == 'cotacao': E.cotacao(item, o + '.png'); feitos.append(o + '.png')
        elif tipo == 'story': E.story(item, o + '.png'); feitos.append(o + '.png')
        elif tipo == 'capa_reels': E.capa_reels(item, o + '.png'); feitos.append(o + '.png')
        elif tipo == 'carrossel': feitos += E.carrossel(item['paginas'], outdir, nome)
        elif tipo == 'reels':
            import reels as R
            info = R.render(item, os.path.join(outdir, '_work_' + nome), o + '.mp4', os.environ.get('ELEVEN_KEY', ''))
            print('reels', nome, info)
        if item.get('legenda'):
            leg.append(f"===== {item.get('horario', '')}  {nome} =====\n{item['legenda']}\n")
        print('ok', nome, flush=True)
    open(os.path.join(outdir, 'legendas.txt'), 'w').write('\n'.join(leg))
    pngs = [f for f in feitos if f.endswith('.png')]
    if pngs: contato(pngs, os.path.join(outdir, '_previa.jpg'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
