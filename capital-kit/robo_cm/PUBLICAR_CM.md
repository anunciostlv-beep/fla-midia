# Publicar Reels da Capital Mídia pelo navegador (token fica só no Chrome do usuário)

- Token longo (até ~fev/2027) salvo em localStorage 'cm_lt' na origem https://developers.facebook.com (Chrome do usuário, Browser 3).
- IG user id Capital: 17841473377935243. Página FB Capital Mídia: 1515503214980053. Portfólio "Capital mídia Cg" (business 1067965128559735).
- Vídeos públicos: https://raw.githubusercontent.com/anunciostlv-beep/fla-midia/main/<pasta>/<arquivo>.mp4
- Legenda: campo posts[0].legenda da pauta (json).

Passos (claude-in-chrome, numa aba em developers.facebook.com):
1. JS: t=localStorage.cm_lt; POST /17841473377935243/media com media_type=REELS, video_url, caption, share_to_feed=true -> id do container.
2. Esperar status_code=FINISHED (GET /{container}?fields=status_code, a cada 10s).
3. POST /17841473377935243/media_publish creation_id={container}.
Nunca ler/exibir o valor do token.

ATENÇÃO (06/12): stories e posts da Capital NUNCA pelos scripts de /home/claude/robo (pub.py, story_pub.py, pub_reel_simples.py) — eles usam o token do Faria Lima do Agro. Em 06/12 um story de vídeo da Capital (capivara "SIGA @CAPITALMIDIACG") saiu por engano no @farialimadoagro. Os scripts do agro agora bloqueiam arquivos cm-/capital/dia_cm.
