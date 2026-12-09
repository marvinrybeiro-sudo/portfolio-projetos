#!/bin/bash
# Rodada v2: X = 10 (zerar em 2027-S03) e X = 11 (2027-S04); penalidades mais suaves para atravessar regiões inviáveis.
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
mkdir -p res2
export OVER=800 PREC=800 T0=60 RESDIR=res2
for s in 1 2 3 4 5 6; do
  echo "A 10 4000000 $s"; echo "C 10 4000000 $s"; echo "A 11 4000000 $s"; echo "C 11 4000000 $s"
done | xargs -P 12 -L 1 python -I otim.py > v2grade.log 2>&1
echo FIM >> v2grade.log
