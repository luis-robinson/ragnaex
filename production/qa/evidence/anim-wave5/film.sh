#!/usr/bin/env bash
# Filmes de revisão da onda 5 (postura por classe, garras, Bispo): lineup --strip de lado e da câmera do jogo (--yaw=35 --high).
# Uso: production/qa/evidence/anim-wave5/film.sh <before|after> [filtro regex]
TAG="${1:?before|after}"
FILTER="${2:-}"
GODOT="${GODOT:-C:/Users/luisf/Desktop/Godot_v4.7.2-stable_win64.exe}"
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd -W 2>/dev/null || pwd)"
OUT="$ROOT/production/qa/evidence/anim-wave5"

# pasta:classe:build:clipe:f0:fstep
SHOTS="stance:berserker:carniceiro:atk_axe_a:2:1 stance:berserker:executor:atk_sweep_2h:2:2 stance:berserker:executor:atk_finisher:2:2
stance:assassin:laminas:atk_dual_a:2:1 stance:assassin:laminas:atk_flurry:2:1 stance:assassin:duelista:atk_thrust:2:2
stance:paladin:guardiao:atk_1h_a:2:2 stance:paladin:cruzado:atk_2h_chain_a:2:1 stance:paladin:templario:atk_hammer_ground:2:2
stance:druid:fera:atk_dual_a:2:1 stance:druid:guardiao_verde:atk_2h:2:2 stance:druid:xama:atk_staff:2:2
claws:berserker:punhos:atk_dual_a:2:1 claws:berserker:punhos:atk_dual_b:2:1 claws:berserker:punhos:atk_claw_a:2:1 claws:berserker:punhos:atk_claw_b:2:1
bishop:bishop:batalha:atk_spin:2:2 bishop:bishop:batalha:atk_hammer_ground:2:2"

for spec in $SHOTS; do
	IFS=: read -r dir cls build clip f0 fstep <<< "$spec"
	mkdir -p "$OUT/$dir/$TAG"
	for view in side game; do
		png="$OUT/$dir/$TAG/${cls}_${build}_${clip}_${view}.png"
		if [ -n "$FILTER" ] && ! [[ "$(basename "$png")" =~ $FILTER ]]; then continue; fi
		extra=()
		[ "$view" = "game" ] && extra=(--yaw=35 --high)
		timeout 180 "$GODOT" --position -4000,-4000 --audio-driver Dummy --path "$ROOT" tools/lineup/lineup.tscn -- --shot="$png" \
			--strip="$cls" --set="$build" --level=30 --anim="$clip" --frames=8 --f0="$f0" --fstep="$fstep" "${extra[@]}" </dev/null >/dev/null 2>&1
		echo "$(basename "$png") $([ -f "$png" ] && echo ok || echo FALTOU)"
	done
done
