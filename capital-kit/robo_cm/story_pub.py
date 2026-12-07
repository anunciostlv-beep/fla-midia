"""Publica um story: python3 story_pub.py AAAA-MM-DD arquivo_sem_ext"""
import json, sys, time, urllib.request, urllib.parse
T=open('/home/claude/keys/ig_fla_token.txt').read().strip(); U=open('/home/claude/keys/ig_fla_user_id.txt').read().strip()
G='https://graph.facebook.com/v21.0/'; url=f"https://raw.githubusercontent.com/anunciostlv-beep/fla-midia/main/{sys.argv[1]}/{sys.argv[2]}.jpg"
def post(path, **kw):
    kw['access_token']=T
    try: return json.load(urllib.request.urlopen(urllib.request.Request(G+path, data=urllib.parse.urlencode(kw).encode()),timeout=180))
    except urllib.error.HTTPError as e: raise SystemExit('ERRO: '+json.load(e)['error'].get('message','?'))
c=post(f'{U}/media',media_type='STORIES',image_url=url)['id']; time.sleep(5)
print('story publicado', post(f'{U}/media_publish',creation_id=c))
