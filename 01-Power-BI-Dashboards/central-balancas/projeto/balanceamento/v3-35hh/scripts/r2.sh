#!/bin/bash
# Rodada curta (até ~5 min): A0 sem preferências, A com as duas preferências, Z zerar mais cedo com preferências.
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TEMPO=230 RESDIR=res5 ANT_L=168 ANT_C=83 OVER=3 T0=1.2 T1=0.02 FER=0.5 M=1 S=0.1 LATE=0.002
mkdir -p res5
I=res4/A0t_30_3.json
( for s in 1 2 3; do echo "A0 30 20000000 $s 0 0 0.2 $I"; done
  for s in 1 2 3 4 5 6 7 8; do echo "A 30 20000000 $s 4 0.5 0.2 $I"; done
  for s in 1 2; do echo "Z 20 20000000 $s 4 0.5 1 res4/A0a_20_1.json"; echo "Z 18 20000000 $s 4 0.5 1 res4/viabY_18_1.json"; done
) | xargs -P 12 -L 1 bash -c 'TAG="$0" PREF="$4" DIST="$5" MK="$6" INIT="$7" python -I otim4.py "$1" "$2" "$3"' > r2.log 2>&1
echo FIM >> r2.log
