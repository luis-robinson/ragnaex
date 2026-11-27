# field_spore (Mata de Esporos) — loop de layout (WP4, 2026-11-27)

Build: `tools/blender/zones/build_spore_wood.py` (Blender 5.2 sem janela, `run_zone.py`). Fotos Workbench (cor do material;
props do jogo aparecem como caixas/cones de prévia; faces verticais saem mais escuras que no toon do jogo). A biomassa
(creep_view) não existe no Blender: a mancha oliva das fotos `it1` e `final` é a prévia `act4_fields.creep_preview`
(casas de 4 m dos nós com a máscara do GDD §7.1.2), fora do GLB.

Critérios 0-2: legibilidade · fluxo · ritmo · borda/altura · multidão.

| Iteração | Leg. | Fluxo | Ritmo | Borda | Multidão | Total | O que estava fraco / o que mudou |
|---|---|---|---|---|---|---|---|
| it1 | 1 | 2 | 2 | 1 | 2 | **8** | Biomassa já em 49,8%. Fraco: chapéus do Bosque escuros (não liam como cogumelo de cima); 3 pontos inalcançáveis (um bando em cima da roda do Ninho Velho); POIs ainda sem conferência de perto. |
| it2 (POIs limpos) | 1 | 2 | 2 | 2 | 2 | **9** | Chapéus mais claros; bando afastado do Ninho. Conferidos Pilar, Recife, Ninho, Bosque. Fraco: a Boca do Ninho olhava para leste e a câmera (sul) via a boca de perfil; Pilar e casulos velhos escuros. |
| it3 (Boca, Pilar) | 2 | 2 | 2 | 2 | 2 | **10** | Boca do Ninho virada para sul-sudeste com o largo na frente (o laço noroeste passa por ele); Pilar e casulos velhos mais claros; Bocas-de-Raiz do anel de fora viradas para dentro (alcançáveis). |
| final (exportado) | 2 | 2 | 2 | 2 | 2 | **10** | Sem mudança de layout; export. |

Notas por critério (final):
- **Legibilidade**: o cinza do Posto no centro (vala em anel, pavilhões azul-Aurora) é a única mancha fria do mapa; as duas arenas
  redondas (cratera a leste com borda de pedra, ninho ao sul com a roda de casulos) e os chapéus do Bosque a oeste leem de cima.
- **Fluxo**: 4 raios + 4 laços, nenhum beco; os largos da Boca e do Recife ficam EM CIMA dos laços (passa-se por eles).
- **Ritmo** (centro -> POI): Boca do Ninho 48 m · Cratera (largo) 52 m, centro 78 m · Ninho Velho (largo) 62 m, centro 83 m · Pilar 67 m ·
  Bosque 79 m · Recife 80 m · chegada 91 m.
- **Borda/altura**: anel de penhascos cor de osso com galhos de coral seco, 6 morros de borda, 3 afloramentos; Pilar-esporo de 20 m a
  ~11 m do laço sudoeste (fora das estradas); cogumelos-árvore de 8-12 m só no Bosque (peças `det_alto`, translúcidas na frente do boneco).
- **Multidão**: Posto de 15 m de raio, fogo de cozinha no meio; 14 pontos de bot.

Números: biomassa S0-S3 **49,9%** do vale (1 124 de 2 255 casas dentro da borda; máscara 1 859) · vivos S1 106 / S3 108 / S4 88 (pior
caso x2,4) · GLB 3,7 MB · 118 lotes `det_vcol`.

Fotos finais: `final/spore_wood_CAM_top.png` (com a prévia da biomassa), `final/spore_wood_CAM_game.png` (Posto),
`final/spore_wood_CAM_poi.png` (Cratera da Queda). POIs: `it3_boca/`, `it3_pilar/`, `it2_recife/`, `it2_ninho/`, `it2_bosque/`
(`*_CAM_poi.png`).
