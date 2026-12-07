# Rotina diária — @farialimadoagro

Toda noite, às 21h (horário de Campo Grande), montar o dia seguinte (segunda a sábado) e agendar tudo.

## Grade do dia
| Hora | Post |
|---|---|
| 06:00 | Story da manhã (fechamento de ontem + radar do dia) |
| 07:00 | Notícia (manchete) |
| 08:30 | Carrossel 1 (o quadro do dia) |
| 10:00 | Notícia |
| 12:00 | Reels (30s, voz Dyego, trilha calma) |
| 13:30 | Notícia |
| 15:00 | Carrossel 2 (só a partir da semana 2) |
| 16:30 | Notícia |
| 18:30 | Card de cotação (montado às 17h50 com o fechamento do dia) |
| 19:30 | Carrossel de engajamento (pergunta no final: "e aí, você vendeu ou segurou?") |
| 20:30 | Notícia |
| +5 min de cada post do feed | Story "Novo post no perfil" |

Quadros: Seg Entenda • Ter Tecnologia no Agro • Qua Elas no Agro • Qui Jovens no Agro • Sex Resumo da Semana • Sáb Quanto Vale?

## Passos
1. Pesquisar notícias do agro do dia (priorizar MS/Centro-Oeste e o que mexe no bolso).
2. Todo número conferido em 2 fontes. Número sem 2ª fonte sai do post.
3. Escrever pauta.json em /home/claude/dia/AAAA-MM-DD/ (formato de /home/claude/dia/2026-12-01/pauta.json).
4. Renderizar: `cd /home/claude/robo && source /home/claude/keys/env.sh && ELEVEN_KEY=$(cat /home/claude/keys/el.txt) python3 gerar.py <pauta> <out>`.
5. Conferir a prévia (olhar a imagem). Gerar stories "novo post" (código de 01/12).
6. Converter para JPG em /home/claude/fla-midia/AAAA-MM-DD/, commit + push.
7. Agendar cada horário com send_later (pub.py para feed, story_pub.py para story).
8. Agendar a cotação das 17h50 e a rotina das 21h do dia seguinte (domingo: pular, segunda às 6h volta).
9. Só avisar o usuário se algo der errado.

## Vídeos de terceiros (moldura)
- Nunca marcar (@) o perfil de onde o vídeo veio, nem no vídeo nem na legenda.
- O crédito é sempre o veículo que aparece no vídeo (ex.: Jornal Nacional, Jornal Hoje, SBT), como "Fonte: <veículo>".

## Carrosséis com imagem (pedido do usuário em 01/12)
- Todo card interno do carrossel leva uma foto ("foto": "pixabay:foto:<busca>#i" ou arquivo local) que ocupa o espaço abaixo do texto.
- Escolher foto que combine com o assunto do card (gado, lavoura, porto, dinheiro, máquina etc.). Só bancos gratuitos/licenciados.
- Textos dos cards mais curtos para sobrar espaço para a imagem.
- O usuário gostou do estilo com mais imagens ("mais dopamina"): manter foto em todo card, capas com foto forte, Reels com troca de cena a cada frase.

## Testes aprovados pelo usuário (a partir de 03/12) — ver reação do público
1. Capa de carrossel com número gigante por cima da foto (ex.: "R$ 400").
2. Reels com movimento: zoom lento (Ken Burns) nas fotos e número "subindo" na tela no card principal.
3. Carrossel "antes x depois" (ex.: boi em 2024 x hoje), números sempre com 2 fontes.
Alternar os testes ao longo da semana e anotar no sábado quais tiveram mais curtidas/salvamentos/compartilhamentos (pegar insights pela API).
- Card de cotação (18h30): boi (Cepea SP), soja (Cepea Paranaguá), milho (Cepea Campinas) e dólar do dia. Cada número com 2 fontes; sem 2ª fonte, a linha sai.
- Reportagem com moldura: baixar pelo snapinsta (Chrome do usuário → Downloads), moldura formato jornal (manchete em cima, vídeo no meio, pergunta embaixo; recortar legenda queimada com --recorte) e acelerar para 1,25x (aprovado em 04/12).
- Sábado 05/12 já tem: 12h Reels café (moldura) e 19h Reels Top 10 cidades. Não usar esses horários.
- Domingo 06/12 (exceção pedida pelo usuário): 19h Reels 30 gigantes do agro.

## GRADE NOVA (aprovada pelo usuário em 04/12, vale a partir de segunda 07/12, em teste)
- 06h story bom dia (com fechamentos)
- 12h Reels forte (Entenda / ranking / gigantes / reportagem com moldura 1,25x)
- 15h carrossel de pergunta ou quiz (foto em cada card) — 1 por dia
- 19h Reels forte
- 18h30 fechamento do mercado SÓ NO STORY (card de cotação vira story, não vai pro feed)
- stories de chamada 5 min depois de cada post
- 07h 1 notícia em imagem por dia (a melhor do dia), capa com número gigante — TESTE de 1 semana; se seguir com ~0 curtida, cortar
- story de manhã "3 notícias do agro hoje" (as demais notícias vão para o story)
- notícia muito quente vira Reels (moldura ou narrado)
- Sábado 05/12 (transição): já tem 12h Reels café e 19h Reels Top 10; completar só com 1 carrossel (Quanto Vale? / antes x depois) e stories. Domingo 06/12: 19h Reels 30 gigantes (exceção).

## Já reservado
- Segunda 07/12 12h: Reels da cerca virtual (Halter) JÁ PRONTO e agendado (dia/2026-12-07/pauta_halter.json). Ao montar a segunda, não criar outro Reels das 12h.
