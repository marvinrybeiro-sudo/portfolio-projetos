#!/bin/bash
# Rodada final: mais iterações e sementes (X = última semana permitida para atrasadas; índice 11 = 2027-S04)
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
mkdir -p res
for s in 11 12 13 14 15 16; do
  echo "A 11 6000000 $s"; echo "A 12 6000000 $s"; echo "B 11 6000000 $s"; echo "C 11 6000000 $s"; echo "D 11 6000000 $s"
done | xargs -P 12 -L 1 python -I otim.py > final.log 2>&1
echo FIM >> final.log
