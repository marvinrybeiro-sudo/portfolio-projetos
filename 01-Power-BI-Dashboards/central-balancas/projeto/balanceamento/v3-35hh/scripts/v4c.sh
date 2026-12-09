#!/bin/bash
# Viabilidade com antecipação larga: menor semana para zerar as atrasadas
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export RESDIR=res4 T0=2.5 T1=0.1 OVER=1 PARA_VIAVEL=1 ANT_L=168 ANT_C=83
for X in 13 14 15 16 18 20; do for s in 1 2; do echo "viabX$X $X 25000000 $s"; done; done | xargs -P 12 -L 1 bash -c 'TAG="$0" python -I otim4.py "$1" "$2" "$3"' > v4c.log 2>&1
echo FIM >> v4c.log
