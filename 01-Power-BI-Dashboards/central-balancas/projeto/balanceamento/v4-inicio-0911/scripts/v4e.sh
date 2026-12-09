#!/bin/bash
# Troca entre movimentos e semana em que as atrasadas zeram (sem preferências), a partir de plano viável
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
until [ -f v4d.fim ]; do sleep 5; done
export RESDIR=res4 ANT_L=168 ANT_C=83 M=1 S=0.1 LATE=0.002 MK=0 PREF=0 DIST=0 FER=0.5 OVER=3 T0=1.5 T1=0.02 INIT=res4/A0a_20_1.json TAG=A0t
for X in 24 30 40 47; do for s in 1 2 3; do echo "$X 15000000 $s"; done; done | xargs -P 12 -L 1 python -I otim4.py > v4e.log 2>&1
echo FIM >> v4e.log
