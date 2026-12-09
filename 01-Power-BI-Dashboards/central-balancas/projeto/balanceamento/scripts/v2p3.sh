#!/bin/bash
# 3ª rodada: polimento A e C; sensibilidade sem sábado (com A-2 e C-14 começando na sexta, único jeito de manter o dia de parada).
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
python -I melhor.py > /dev/null
ia=$(python -I -c "import json;print(json.load(open('melhor.json'))['A'])")
ic=$(python -I -c "import json;print(json.load(open('melhor.json'))['C'])")
export OVER=800 PREC=800
( for s in 41 42 43 44; do echo "A 11 6000000 $s 8 $ia p3"; echo "C 11 6000000 $s 8 $ic p3"; done ) | RESDIR=res2 xargs -P 8 -L 1 bash -c 'INIT="$5" T0="$4" TAGR="_$6" python -I otim.py "$0" "$1" "$2" "$3"' > v2p3.log 2>&1 &
( python -I otim.py C 11 1000 1 39 nosab > v2ns_estrito.log 2>&1
  for s in 51 52 53 54; do echo "C 11 6000000 $s 39 nosab"; done | EXC_SEXTA=1 RESDIR=res_ns T0=60 xargs -P 4 -L 1 python -I otim.py > v2ns.log 2>&1 ) &
wait
echo FIM >> v2p3.log
