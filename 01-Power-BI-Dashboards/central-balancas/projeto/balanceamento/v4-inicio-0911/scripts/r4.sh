#!/bin/bash
# v4: rotas de pesos aguardando 1º ciclo a partir de 23/11/2026
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TEMPO=230 RESDIR=res6 ANT_L=168 ANT_C=83 OVER=3 T0=1.2 T1=0.02 FER=0.5 M=1 S=0.1 LATE=0.03
mkdir -p res6
( for s in 1 2 3 4 5 6; do echo "A 30 90000000 $s 4 0.5 0.2 res5/AL_30_11.json"; done
  for s in 1 2 3; do echo "A0 30 90000000 $s 0 0 0.2 res5/A0L_30_11.json"; done
  for s in 1 2 3; do echo "Z 16 90000000 $s 4 0.5 1 res5/Z_20_2.json"; done
) | xargs -P 12 -L 1 bash -c 'TAG="$0" PREF="$4" DIST="$5" MK="$6" INIT="$7" python -I otim4.py "$1" "$2" "$3"' > r4.log 2>&1
echo FIM >> r4.log
