#!/bin/bash
# film.sh <before|after> <clip> [extra flags]: filme do clipe com a Empunhadura de Titã (lado, frente, câmera do jogo)
cd C:/Users/luisf/Desktop/projects/ragnaex
D=C:/Users/luisf/Desktop/projects/ragnaex/production/qa/evidence/titan-grip/$1; C=$2; shift; shift
G="C:/Users/luisf/Desktop/Godot_v4.7.2-stable_win64.exe"
for v in side front game; do
  X=""; [ $v = front ] && X="--front"; [ $v = game ] && X="--view=game"
  timeout 180 "$G" --position -4000,-4000 --audio-driver Dummy --path . tools/lineup/lineup.tscn -- --strip=berserker --set=executor --level=35 --titan --anim=$C $X "$@" --shot=$D/${C}_$v.png </dev/null > $D/${C}_$v.log 2>&1
done
