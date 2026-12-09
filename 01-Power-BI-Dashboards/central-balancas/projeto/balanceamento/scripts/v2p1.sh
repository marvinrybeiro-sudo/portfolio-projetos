#!/bin/bash
# Polimento X = 11 e nova tentativa de zerar em S03 (X = 10)
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
python -I melhor.py > /dev/null
ia=$(python -I -c "import json;print(json.load(open('melhor.json'))['A'])")
ic=$(python -I -c "import json;print(json.load(open('melhor.json'))['C'])")
export RESDIR=res2 OVER=800 PREC=800
( for s in 11 12 13 14; do echo "A 11 6000000 $s 8 $ia p1"; echo "C 11 6000000 $s 8 $ic p1"; done
  for s in 15 16; do echo "A 10 6000000 $s 30 res2/A_10_2_39.json x1"; echo "C 10 6000000 $s 30 res2/C_10_1_39.json x1"; done
) | xargs -P 12 -L 1 bash -c 'INIT="$5" T0="$4" TAGR="_$6" python -I otim.py "$0" "$1" "$2" "$3"' > v2p1.log 2>&1
echo FIM >> v2p1.log
