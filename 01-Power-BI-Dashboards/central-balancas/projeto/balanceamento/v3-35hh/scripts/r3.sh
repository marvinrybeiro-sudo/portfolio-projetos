#!/bin/bash
# Rodada curta: mais peso para atender cedo as atrasadas (em especial as balanças já vencidas)
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TEMPO=230 RESDIR=res5 ANT_L=168 ANT_C=83 OVER=3 T0=1.2 T1=0.02 FER=0.5 M=1 S=0.1 LATE=0.03
( for s in 11 12 13 14 15 16 17 18; do echo "AL 30 90000000 $s 4 0.5 0.2 res5/A_30_6.json"; done
  for s in 11 12 13 14; do echo "A0L 30 90000000 $s 0 0 0.2 res5/A0_30_1.json"; done
) | xargs -P 12 -L 1 bash -c 'TAG="$0" PREF="$4" DIST="$5" MK="$6" INIT="$7" python -I otim4.py "$1" "$2" "$3"' > r3.log 2>&1
echo FIM >> r3.log
