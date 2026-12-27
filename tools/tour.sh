#!/bin/bash
# tour.sh 초 세력번호... : 세력마다 새 게임을 시작해 장면을 out/t번호.png 에 모음
export PYTHONUTF8=1 WIN=1; T=$1; shift
for f in "$@"; do
 python tools/emu.py quick "../기렌의 야망 액시즈의 위협 V (한글).iso" && python tools/nav.py $f 0 && python tools/auto.py $T 40 "o w.8|r1 w.6|o w.8|tri w.8|x w.8" out/t$f.png
done
python tools/emu.py stop
