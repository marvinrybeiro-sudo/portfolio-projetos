#!/bin/bash
# Controle: mesmas regras da v2 (dia de parada obrigatório), mas validade 365/183. Só para medir o efeito da validade; não é entregável.
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
until grep -q FIM "$1"; do sleep 5; done
export VALID_ANTIGA=1 RESDIR=res_ctrl MELHOR=melhor_ctrl.json OVER=800 PREC=800
mkdir -p res_ctrl
for s in 1 2 3 4 5 6; do echo "A 11 4000000 $s"; echo "C 11 4000000 $s"; done | T0=60 xargs -P 12 -L 1 python -I otim.py > ctrl1.log 2>&1
python -I melhor.py > /dev/null
ia=$(python -I -c "import json;print(json.load(open('melhor_ctrl.json'))['A'])")
ic=$(python -I -c "import json;print(json.load(open('melhor_ctrl.json'))['C'])")
for s in 11 12 13 14 15 16; do echo "A 11 6000000 $s 8 $ia p1"; echo "C 11 6000000 $s 8 $ic p1"; done | xargs -P 12 -L 1 bash -c 'INIT="$5" T0="$4" TAGR="_$6" python -I otim.py "$0" "$1" "$2" "$3"' > ctrl2.log 2>&1
python -I melhor.py > ctrl_melhor.txt
echo FIM >> ctrl2.log
