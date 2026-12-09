#!/bin/bash
cd /c/Users/usuario/Downloads/CentralBalancas/balanceamento/scripts
( for s in 81 82 83 84; do echo "otim.py C 11 6000000 $s 39 nosab"; done
  for s in 81 82; do echo "otim.py C 14 6000000 $s 37"; echo "otim.py C 18 6000000 $s 35"; echo "otim.py C 24 6000000 $s 35"; done
  for x in 30 40 51; do echo "cad.py $x 6000000 1"; done
) | xargs -P 13 -L 1 python -I > sens.log 2>&1
echo FIM >> sens.log
