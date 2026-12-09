#!/bin/bash
# Grade v3: modo fm (A-2 e C-14 sexta + segunda), várias semanas-limite para as atrasadas
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
mkdir -p res3
export MODO=fm RESDIR=res3
for X in 13 14 16 20; do for s in 1 2 3; do echo "A $X 8000000 $s"; done; done | xargs -P 12 -L 1 python -I otim3.py > v3g.log 2>&1
echo FIM >> v3g.log
