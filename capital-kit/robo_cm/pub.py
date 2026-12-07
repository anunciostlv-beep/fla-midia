"""Publica um post da pauta no IG: python3 pub.py pauta.json arquivo  (mídia já no repo fla-midia/<data>/)"""
import json, sys, time, urllib.request, urllib.parse
pauta=json.load(open(sys.argv[1])); nome=sys.argv[2]
item=[p for p in pauta['posts'] if p['arquivo']==nome][0]
T=open('/home/claude/keys/ig_fla_token.txt').read().strip(); U=open('/home/claude/keys/ig_fla_user_id.txt').read().strip()
G='https://graph.facebook.com/v21.0/'; R=f"https://raw.githubusercontent.com/anunciostlv-beep/fla-midia/main/{pauta['data']}/"
def post(path, **kw):
    kw['access_token']=T
    try: return json.load(urllib.request.urlopen(urllib.request.Request(G+path, data=urllib.parse.urlencode(kw).encode()),timeout=180))
    except urllib.error.HTTPError as e: raise SystemExit('ERRO: '+json.load(e)['error'].get('message','?'))
leg=item.get('legenda','')
if item['tipo']=='carrossel':
    kids=[post(f'{U}/media',image_url=f'{R}{nome}_{i}.jpg',is_carousel_item='true')['id'] for i in range(1,len(item['paginas'])+1)]
    c=post(f'{U}/media',media_type='CAROUSEL',children=','.join(kids),caption=leg)['id']
elif item['tipo']=='reels':
    c=post(f'{U}/media',media_type='REELS',video_url=f'{R}{nome}.mp4',caption=leg,share_to_feed='true')['id']
    for _ in range(60):
        s=json.load(urllib.request.urlopen(f'{G}{c}?fields=status_code&access_token={T}'))['status_code']
        if s=='FINISHED': break
        if s=='ERROR': raise SystemExit('ERRO no processamento do video')
        time.sleep(10)
else:
    c=post(f'{U}/media',image_url=f'{R}{nome}.jpg',caption=leg)['id']
time.sleep(3)
r=post(f'{U}/media_publish',creation_id=c); print('publicado',nome,r)
