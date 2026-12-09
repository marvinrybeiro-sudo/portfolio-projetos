#!/bin/sh
# Capturas do protótipo rodape-programacao (Edge sem janela). Uso: sh prototipos/rodape-programacao/captura.sh
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
AQUI="C:/Users/usuario/Downloads/CentralBalancas/prototipos/rodape-programacao"
PERFIL="$(cygpath -w "${TMPDIR:-/tmp}")\edge-rodape-prog"
cap() {  # nome, consulta, largura, altura
  timeout 90 "$E" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="$PERFIL-$1" \
    --window-size=${3:-1600},${4:-900} --virtual-time-budget=5000 --screenshot="$AQUI/captura/$1.png" "file:///$AQUI/index.html?captura=1&$2" >/dev/null 2>&1
  r=$?; i=0; while [ ! -f "$AQUI/captura/$1.png" ] && [ $i -lt 20 ]; do sleep 1; i=$((i+1)); done; echo "$1: $r $([ -f "$AQUI/captura/$1.png" ] && echo ok)"
}
# k = semanas a partir da semana de hoje (2026-S49): S50 = 1, S51 = 2, S52 = 3, S53 = 4, 2027-S06 = 10, 2027-S26 = 30
cap s52-atual "modo=atual&k=3"
cap s52-proposta-A "k=3&dicaCab=3"
cap s52-proposta-B "k=3&texto=B"
cap s52-ideal-proposta-A "k=3&visao=ideal&dicaDia=3"
cap s51-normal-proposta-A "k=2"
cap s53-anonovo-proposta-A "k=4"
cap 2027s06-carnaval-proposta-A "k=10&dicaCab=2"
cap s50-conceicao-proposta-A "k=1&dicaDia=1"
cap 2027s26-ponte-proposta-A "k=30&dicaCab=0"
cap 2027s26-ponte-atual "modo=atual&k=30"
# Horizonte de Atividades (k = semanas a partir de 2026-S49: S52 = 3, S53 = 4, 2027-S06 = 10)
caph() {  # nome, consulta
  timeout 90 "$E" --headless=new --disable-gpu --hide-scrollbars --no-first-run --allow-file-access-from-files --user-data-dir="$PERFIL-$1" \
    --window-size=1600,900 --virtual-time-budget=6000 --screenshot="$AQUI/captura/$1.png" "file:///$AQUI/horizonte/index.html?captura=1&sem_anim=1&$2" >/dev/null 2>&1
  r=$?; i=0; while [ ! -f "$AQUI/captura/$1.png" ] && [ $i -lt 20 ]; do sleep 1; i=$((i+1)); done; echo "$1: $r $([ -f "$AQUI/captura/$1.png" ] && echo ok)"
}
caph horizonte-proposta-planejado-S52 "semana=3&hover=3"
caph horizonte-atual-planejado-S52 "modo=atual&semana=3&hover=3"
caph horizonte-proposta-ideal "visao=ideal&hover=4"
caph horizonte-proposta-52sem-carnaval "semanas=52&hover=10"
