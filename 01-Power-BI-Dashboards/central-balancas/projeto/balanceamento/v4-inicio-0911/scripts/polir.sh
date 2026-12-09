#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
rodada=$1; iter=$2; T=$3
python -I melhor.py > /dev/null
for s in 21 22 23 24; do
 for c in A B C; do
  init=$(python -I -c "import json;print(json.load(open('melhor.json'))['$c'])")
  echo "$c $s $init"
 done
done | xargs -P 12 -L 1 bash -c 'INIT="$2" T0='$T' TAGR="_'$rodada'" python -I otim.py "$0" 11 '$iter' "$1"' > polir_$rodada.log 2>&1
echo FIM >> polir_$rodada.log
