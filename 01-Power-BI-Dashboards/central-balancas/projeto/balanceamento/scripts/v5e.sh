#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export TEMPO=170 RESDIR=res9 ANT_L=168 ANT_C=83 OVER=3 T0=1.2 T1=0.02 FER=0.5 M=1 S=0.1 LATE=0.03 RELAX=AR-LC05-INST-Z21-009,AR-LC05-INST-Z21-010,AR-LC05-INST-Z21-011,AR-LC05-INST-Z21-012,AR-LC05-INST-Z21-013,SCAL-LC11-Z05-BL-003 RELAX_DIAS=35 INIT=init_v5.json
( for s in 11 12 13 14 15 16 17 18; do echo "AI 40 90000000 $s 4 0.5 0.2"; done
  for s in 11 12 13 14; do echo "A0I 30 90000000 $s 0 0 0.2"; done
) | xargs -P 12 -L 1 bash -c 'TAG="$0" PREF="$4" DIST="$5" MK="$6" python -I otim4.py "$1" "$2" "$3"' > v5e.log 2>&1
echo FIM >> v5e.log
