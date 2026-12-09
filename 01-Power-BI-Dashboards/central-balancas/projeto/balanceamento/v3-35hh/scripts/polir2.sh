#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
python -I melhor.py > /dev/null
ib=$(python -I -c "import json;print(json.load(open('melhor.json'))['B'])")
ic=$(python -I -c "import json;print(json.load(open('melhor.json'))['C'])")
ia=$(python -I -c "import json;print(json.load(open('melhor.json'))['A'])")
for s in 31 32 33 34 35 36 37 38; do echo "C $s $ib"; done > lista.txt
for s in 41 42; do echo "A $s $ia"; echo "B $s $ib"; done >> lista.txt
for s in 51 52; do echo "C $s $ic"; done >> lista.txt
cat lista.txt | xargs -P 12 -L 1 bash -c 'INIT="$2" T0=10 TAGR="_r2" python -I otim.py "$0" 11 6000000 "$1"' > polir_r2.log 2>&1
echo FIM >> polir_r2.log
