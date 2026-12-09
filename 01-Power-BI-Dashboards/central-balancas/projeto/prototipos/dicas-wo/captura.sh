#!/bin/sh
# Capturas do protótipo dicas-wo (Edge sem janela). Uso: sh prototipos/dicas-wo/captura.sh
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
AQUI="C:/Users/usuario/Downloads/CentralBalancas/prototipos/dicas-wo"
PERFIL="$(cygpath -w "${TMPDIR:-/tmp}")\edge-dicas-wo"
cap() {  # nome, url relativa, largura, altura
  timeout 90 "$E" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="$PERFIL" \
    --window-size=${3:-1600},${4:-900} --virtual-time-budget=6000 --screenshot="$AQUI/captura/$1.png" "file:///$AQUI/$2" >/dev/null 2>&1
  echo "$1: $?"
}
cap horizonte-proposta-balanca "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&dicaNo=97773220"
cap horizonte-proposta-rota "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&dicaNo=94076834"
cap horizonte-proposta-alancar "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&dica=alancar"
cap horizonte-proposta-ideal "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&visao=ideal&dica=ideal"
cap horizonte-atual-balanca "horizonte/index.html?modo=atual&captura=1&sem_anim=1&dicaNo=97773220"
cap horizonte-proposta-segmento "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&visao=ideal&hoverSeg=3"
cap horizonte-atual-segmento "horizonte/index.html?modo=atual&captura=1&sem_anim=1&visao=ideal&hoverSeg=3"
cap programacao-proposta-balanca "programacao/index.html?modo=proposta&captura=1&dicaNo=97773220"
cap programacao-proposta-rota "programacao/index.html?modo=proposta&captura=1&dicaNo=94076834"
cap programacao-proposta-alancar "programacao/index.html?modo=proposta&captura=1&dica=alancar"
cap programacao-atual-balanca "programacao/index.html?modo=atual&captura=1&dicaNo=97773220"
cap rodape-exemplos "index.html?so=rodape" 1600 1100
