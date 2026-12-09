#!/bin/bash
# 2ª rodada: A do zero com mais sementes; C com penalidade maior para dia muito cheio; S03 sem o agrupamento (premissa minha).
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
python -I melhor.py > /dev/null
ic=$(python -I -c "import json;print(json.load(open('melhor.json'))['C'])")
export RESDIR=res2 OVER=800 PREC=800
( for s in 21 22 23 24 25; do echo "A 11 6000000 $s 60 - p2"; done
  for s in 26 27 28 29; do echo "C 11 6000000 $s 20 $ic p2"; done
) | xargs -P 9 -L 1 bash -c 'if [ "$5" != "-" ]; then export INIT="$5"; fi; T0="$4" TAGR="_$6" python -I otim.py "$0" "$1" "$2" "$3"' > v2p2.log 2>&1 &
( for s in 31 32 33 34 35; do echo "A 10 6000000 $s"; done ) | SEM_GRUPO=1 RESDIR=res_sg T0=60 xargs -P 5 -L 1 python -I otim.py > v2sg.log 2>&1 &
wait
echo FIM >> v2p2.log
