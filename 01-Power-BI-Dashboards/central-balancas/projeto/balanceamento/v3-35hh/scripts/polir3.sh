#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
ic=$(python -I -c "import json;print(json.load(open('melhor.json'))['C'])")
for s in 61 62 63 64 65 66 67 68 69 70 71 72; do echo "C $s $ic"; done | xargs -P 12 -L 1 bash -c 'INIT="$2" T0=5 TAGR="_r3" python -I otim.py "$0" 11 6000000 "$1"' > polir_r3.log 2>&1
echo FIM >> polir_r3.log
