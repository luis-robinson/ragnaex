# field_living (Campos Vivos) — loop de layout (WP4, 2026-11-27)

Build: `tools/blender/zones/build_living_fields.py` (Blender 5.2 sem janela, `run_zone.py`). Fotos Workbench (cor do material;
props do jogo aparecem como caixas/cones de prévia; faces verticais saem mais escuras que no toon do jogo). A biomassa
(creep_view) não existe no Blender: a mancha oliva das fotos `it1`, `it2` e `final` é a prévia `act4_fields.creep_preview`
(casas de 4 m dos nós com a máscara do GDD §7.1.2), fora do GLB.

Critérios 0-2: legibilidade · fluxo · ritmo · borda/altura · multidão.

| Iteração | Leg. | Fluxo | Ritmo | Borda | Multidão | Total | O que estava fraco / o que mudou |
|---|---|---|---|---|---|---|---|
| it1 | 1 | 2 | 1 | 1 | 2 | **7** | Só 9 talhões (os retalhos de lavoura, que são a identidade da zona, não leem); nó `(30,-90)` inalcançável; biomassa 24,5% (alvo 30%); marco sem conferência de perto. |
| it2 | 2 | 2 | 2 | 1 | 2 | **9** | Talhões menores (14 x 8 m) numa grade inclinada: 37; raios dos nós ajustados: 29,8%; todos os pontos alcançáveis. Ainda fraco: raízes do Poço liam como patas; árvore tapando o Espantalho; CAM_poi do marco cortada. |
| it3 / it4 (POIs limpos) | 2 | 2 | 2 | 2 | 2 | **10** | 43 talhões; chão livre em volta do morro do Espantalho; raízes do Celeiro tiradas (ficam as costelas); conferidos de perto Celeiro, Posto, Espantalho. |
| final (exportado) | 2 | 2 | 2 | 2 | 2 | **10** | Raízes do Poço de Raiz deitadas e sinuosas (não leem mais como aranha); spawners a menos de 40 m do centro afastados. |

Notas por critério (final):
- **Legibilidade**: terreiro claro da Granja no centro com telhado vermelho e paiol de palha; quatro raios saem das porteiras; o
  Espantalho (13 m com o morro) aparece do laço sudeste e do Posto.
- **Fluxo**: 4 raios + 4 laços (`laco_no/ne/se/so`), tudo catmull, nenhum beco: toda ponta de estrada é um largo de POI ou um entroncamento.
- **Ritmo** (centro -> POI): Trigal 55 m · Poço de Raiz 60 m · Posto 83 m · Capela 84 m · Celeiro 86 m · Espantalho 93 m · chegada 93 m.
- **Borda/altura**: anel de morros com cerca-viva (moitas nos patamares), 6 morros de borda, 3 afloramentos, marco num morro de 3,6 m.
- **Multidão**: terreiro de 15 m de raio, só o poço (1,8 m) no meio; 14 pontos de bot.

Números: biomassa S0 **29,9%** do vale (672 de 2 246 casas dentro da borda; máscara 1 889) · S2 (só os 6 nós `unless hx4_mother`)
**16,1%** · vivos S0 91 / S1 77 / S2 65 / S4 56 (pior caso x2,4 = 1,6 x 1,5) · GLB 4,0 MB · 138 lotes `det_vcol`.

Fotos finais: `final/living_fields_CAM_top.png` (com a prévia da biomassa), `final/living_fields_CAM_game.png` (Granja),
`final/living_fields_CAM_poi.png` (Poço de Raiz). Sem a prévia: `it3_posto/living_fields_CAM_top.png`. POIs: `it3_celeiro/`,
`it3_posto/`, `it4_espantalho/` (`*_CAM_poi.png`).
