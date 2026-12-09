#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
for X in 10 11 12 13 14; do for cen in A B; do for s in 1 2 3; do echo "$cen $X 3000000 $s"; done; done; done | xargs -P 6 -L 1 python -I otim.py > grade.log 2>&1
echo FIM >> grade.log
