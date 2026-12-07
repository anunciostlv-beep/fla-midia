# Robô Faria Lima do Agro

Gera o pacote de posts do dia a partir de uma pauta (JSON).

- `gerar.py pauta.json SAIDA/`: gera story, manchetes, carrosséis, cotação, capa e Reels, além de `legendas.txt` e `_previa.jpg`.
- `moldura.py video.mp4 saida.mp4 --tag "VIRALIZOU NO AGRO" --titulo "..." --credito "@perfil"`: aplica a moldura da marca em um vídeo pronto.
- Chaves: as variáveis `ELEVEN_KEY` e `PIXABAY_KEY` vêm do ambiente. NUNCA grave chaves nesta pasta.

## Regras da marca
- Linguagem simples: título curto com o número em destaque (*asteriscos* = dourado) e uma frase sobre "o que muda no bolso".
- Fonte e data sempre no rodapé. Todo número é conferido em 2 fontes; se não bater, o post não sai.
- Nada de recomendar compra ou venda de ativos (CVM). Sem lado político.
- Sem saudação. O Reels termina com a assinatura "Faria Lima do Agro: o mercado do agro, sem enrolação."
- Imagens: só de bancos livres (Pixabay, Pexels, Unsplash), da Agência Brasil com licença confirmada e crédito, ou gravações próprias. Nunca do Google.
- Quadros: seg Entenda, ter Tecnologia no Agro, qua Elas no Agro, qui Jovens no Agro, sex Resumo da Semana, sáb Quanto Vale?, mais o Dicionário do Agro.
- Dia útil: story 6h, notícias 7h/10h/13h30/16h30/20h30, carrosséis 8h30/15h/19h30, Reels 12h, cotação 18h30.
