# Ato V — Masmorras, cidadela e raide: regras de estágio e de Tributo

> **Status**: Aprovado pelo usuário em 2026-12-03 (revisão do WP6). Altera o GDD [`ato5-tributo-55-60.md`](ato5-tributo-55-60.md)
> §0 D6, §2.3 e §3.2 nos pontos abaixo. A implementação é a parte de sim do WP6 (catálogo), não o Blender.

## 1. Arena dos Mil Juramentos (`dg_arena`) muda de grau com o estágio
- Antes de S2 (`hx5_arena` não feita): monstros **Votivo** (`_g1`). A partir de S2: **Ungido** (`_g2`), como os campos.
- Como: os spawners do `dg_arena` ganham pares `_g1` (`unless hx5_arena`) / `_g2` (`if hx5_arena`) no catálogo (o `build_graph`
  do Blender não tem condição; o catálogo duplica cada spawner).
- `dg_foundry` e a cidadela continuam sempre Ungidos (abrem depois de S2).

## 2. Altares da cidadela secam em S4
- Os 3 altares da `throne_citadel` (e os 2 guardas de cada) param de renascer quando o Campeão Eterno cai (`unless hx5_champion`),
  como nos campos. As levas de Tributo da cidadela também.

## 3. Galeria dos Campeões sorteia o eco
- Cada um dos 6 nichos usa `monster_ids` com **os 6 ecos** (`votive_echo_*`), sorteio a cada nascimento; `monster_id` = o 1º da lista
  (regra do `TributeSystem`). Vizinhos não precisam ser diferentes.

## 4. Tributo só nos campos e na cidadela
- `tribute: true` só em `field_ash`, `field_forge` e `throne_citadel`. **Masmorras (`dg_arena`, `dg_foundry`) e raide
  (`throne_heart`) sem medidor** (muda o D6, que incluía as masmorras).
- Os chefes que usam a regra na luta continuam: a arena do Campeão (`tribute_arena`, medidor da arena) e o `tribute_feed` dos chefes
  são regra do chefe, não do mapa. O Lanista e a Fundidora usam `tribute_feed` local (WP8); o Trono Rubro, a F4 (§4.1) usa o Tributo
  da arena do próprio chefe.

## 5. Critérios
- `_check_act5_maps`: `dg_arena` com g1 em S0–S1 e g2 em S2+; altares da cidadela ausentes em S4; nichos da galeria com 6 ids;
  `MapDef.tribute` vazio em `dg_arena`, `dg_foundry` e `throne_heart`.
