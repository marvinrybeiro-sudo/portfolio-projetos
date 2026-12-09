#!/bin/sh
# Capturas do protótipo depto-wo (Edge sem janela, 1600 × 900). Uso: sh prototipos/depto-wo/captura.sh
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
AQUI="C:/Users/usuario/Downloads/CentralBalancas/prototipos/depto-wo"
PERFIL="$(cygpath -w "${TMPDIR:-/tmp}")\\edge-depto-wo"
cap() {  # nome, url relativa
  timeout 60 "$E" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="$PERFIL" \
    --window-size=1600,900 --virtual-time-budget=5000 --screenshot="$AQUI/captura/$1.png" "file:///$AQUI/$2" >/dev/null 2>&1
  echo "$1: $?"
}
cap horizonte-proposta "horizonte/index.html?modo=proposta&captura=1&sem_anim=1"
cap horizonte-atual "horizonte/index.html?modo=atual&captura=1&sem_anim=1"
cap horizonte-proposta-dica "horizonte/index.html?modo=proposta&captura=1&sem_anim=1&dicaLinha=4"
cap programacao-proposta "programacao/index.html?modo=proposta&captura=1&k=3"
cap programacao-atual "programacao/index.html?modo=atual&captura=1&k=3"
cap programacao-proposta-dica "programacao/index.html?modo=proposta&captura=1&k=3&dicaLinha=0"
cap programacao-proposta-exportar "programacao/index.html?modo=proposta&captura=1&k=3&exportar=1"
# teste das specs em Vega (atual × rascunho)
capv() {  # nome, url, largura, altura
  timeout 60 "$E" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="$PERFIL" \
    --window-size=$3,$4 --virtual-time-budget=5000 --screenshot="$AQUI/captura/$1.png" "file:///$AQUI/$2" >/dev/null 2>&1
  echo "$1: $?"
}
capv vega-lista "deneb/teste.html?v=lista&dica=1" 900 1000
capv vega-programacao "deneb/teste.html?v=prog&dica=0" 1380 1600
