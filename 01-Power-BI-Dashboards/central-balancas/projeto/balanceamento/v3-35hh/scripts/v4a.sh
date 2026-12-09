#!/bin/bash
# Busca pura de viabilidade: só as regras rígidas, sem custo de movimento
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TAG=viab RESDIR=res4 T0=3 T1=0.05 OVER=1
for X in 13 16 20 11; do for s in 1 2 3; do echo "$X 10000000 $s"; done; done | xargs -P 12 -L 1 python -I otim4.py > v4a.log 2>&1
echo FIM >> v4a.log
