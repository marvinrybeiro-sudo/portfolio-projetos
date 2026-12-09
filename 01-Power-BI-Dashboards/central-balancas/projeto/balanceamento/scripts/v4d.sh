#!/bin/bash
# A0 = sem preferências; A = com preferências (10 dias + distribuição); viab = semanas mais cedo
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export RESDIR=res4 ANT_L=168 ANT_C=83
I=res4/viabX20_20_2.json
( M=1 S=0.1 LATE=0.002 MK=0.2 PREF=0 DIST=0 FER=0.5 OVER=3 T0=1.2 T1=0.02 INIT=$I TAG=A0a bash -c 'for s in 1 2 3 4; do echo "20 15000000 $s"; done | xargs -P 4 -L 1 python -I otim4.py' > v4d_a0.log 2>&1 ) &
( M=1 S=0.1 LATE=0.002 MK=0.2 PREF=1.5 DIST=0.3 FER=0.5 OVER=3 T0=1.2 T1=0.02 INIT=$I TAG=Aa bash -c 'for s in 1 2 3 4; do echo "20 15000000 $s"; done | xargs -P 4 -L 1 python -I otim4.py' > v4d_a.log 2>&1 ) &
( OVER=1 T0=1.5 T1=0.1 PARA_VIAVEL=1 INIT=res4/viabX18_18_1.json TAG=viabY bash -c 'for s in 1 2; do echo "18 20000000 $s"; echo "17 20000000 $s"; done | xargs -P 4 -L 1 python -I otim4.py' > v4d_v.log 2>&1 ) &
wait
echo FIM > v4d.fim
