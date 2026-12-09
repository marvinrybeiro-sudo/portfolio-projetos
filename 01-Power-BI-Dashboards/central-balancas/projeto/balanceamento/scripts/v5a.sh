#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TEMPO=230 RESDIR=res7 ANT_L=168 ANT_C=83 OVER=3 T0=2 T1=0.02 FER=0.5 M=1 S=0.1 LATE=0.03
mkdir -p res7
( for s in 1 2 3 4 5 6; do echo "A 30 90000000 $s 4 0.5 0.2 -"; done
  for s in 1 2 3; do echo "A0 30 90000000 $s 0 0 0.2 -"; done
  for s in 1 2 3; do echo "V 20 90000000 $s 0 0 0 -"; done
) | xargs -P 12 -L 1 bash -c 'if [ "$7" != "-" ]; then export INIT="$7"; fi; TAG="$0" PREF="$4" DIST="$5" MK="$6" python -I otim4.py "$1" "$2" "$3"' > v5a.log 2>&1
echo FIM >> v5a.log
