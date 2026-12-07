#!/bin/bash
# film.sh <before|after>: filme da corrida/guarda do par de Titã (lado, frente, câmera do jogo, de cima perto) + montado.
# Rode da raiz do projeto (ou do worktree).
R=$(pwd -W 2>/dev/null || pwd)
D=$R/production/qa/evidence/titan-grip/run2/$1
G="C:/Users/luisf/Desktop/Godot_v4.7.2-stable_win64.exe"
mkdir -p "$D"
shot() {   # shot <nome> <flags...>
  N=$1; shift
  timeout 240 "$G" --position -4000,-4000 --audio-driver Dummy --path . tools/lineup/lineup.tscn -- "$@" --shot=$D/$N.png </dev/null > $D/$N.log 2>&1
}
for C in run_titan idle_titan; do
  B="--strip=berserker --set=executor --level=35 --titan --anim=$C"
  shot ${C}_side $B
  shot ${C}_front $B --front
  shot ${C}_game $B --view=game
  shot ${C}_high $B --high --yaw=35 --frames=6
  shot ${C}_high_back $B --high --yaw=215 --frames=6
done
shot mounted --mounted --titan
