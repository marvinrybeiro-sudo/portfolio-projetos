#!/bin/bash
# Viabilidade: janelas maiores para as atrasadas e para a antecipação (limites meus, não do usuário)
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
export RESDIR=res4 T0=2.5 T1=0.1 OVER=1 PARA_VIAVEL=1
( for s in 1 2 3 4; do echo "viabW 47 20000000 $s 168 83"; echo "viabM 30 20000000 $s 84 42"; echo "viabN 47 20000000 $s 84 42"; done
) | xargs -P 12 -L 1 bash -c 'TAG="$0" ANT_L="$4" ANT_C="$5" python -I otim4.py "$1" "$2" "$3"' > v4b.log 2>&1
echo FIM >> v4b.log
