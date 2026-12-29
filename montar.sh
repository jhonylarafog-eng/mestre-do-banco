#!/bin/sh
# Copia o jogo para a pasta pública, com os ajustes do site. Uso: ./montar.sh https://endereco
set -e
J=/home/claude/jogo; cp $J/dados.js $J/motor.js $J/arcos.js $J/contexto.js $J/analise.js $J/online.js $J/tela.js publico/
URL="$1" python3 - <<'P'
import os
u=os.environ['URL']; s=open('/home/claude/jogo/index.html').read()
s=s.replace('<title>Aprova ou Cai</title>','''<title>Aprova ou Cai: o jogo do presidente</title>
<meta name="description" content="Você é o presidente. Escreva a lei mais absurda que conseguir e faça o Brasil aceitar. Jogo grátis no navegador, sem precisar de conta.">
<meta property="og:type" content="website"><meta property="og:title" content="Aprova ou Cai"><meta property="og:description" content="Você é o presidente. Faça o Congresso aprovar a lei mais absurda do Brasil."><meta property="og:url" content="%s/"><meta property="og:image" content="%s/capa.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icone.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icone.png"><meta name="theme-color" content="#142c94"><meta name="apple-mobile-web-app-title" content="Aprova ou Cai">'''%(u,u),1)
import re; s=re.sub(r'<script>window.LINK_SITE=[^<]*</script>','',s)
s=s.replace('<script src="dados.js">','<script>window.SITE=1</script><script src="dados.js">',1)
open('publico/index.html','w').write(s)
P
