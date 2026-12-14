extends Node
## Todas as constantes de balanceamento num lugar só (autoload `Balance`).

const MAX_LEVEL := 60                # Ato V (design/gdd/ato5-tributo-55-60.md §8.1; Ferrúndia 55-60). Era 55 (Ato IV), 50 (Ato III), 45 (Ato II)
const ASC_LEVEL := 35                # ascensão de classe libera neste nível (com a missão hx_asc_<classe>)
const ATTRS := ["FOR", "AGI", "VIT", "WILL", "INT"]
## Escala dos atributos: cada ponto vale 1/ATTR_SCALE do antigo (a teia dá +1 na estrada e +5..+10 nos círculos).
## Os catálogos de equipamento e conjuntos seguem na escala antiga e são multiplicados ao carregar (GameData.load_all).
const ATTR_SCALE := 10
## Poder das skills de cada build (setor da teia) x isto, aplicado ao carregar (GameData.load_all). Calibrado com
## dps_probe (dano no boneco) e boss_probe --lead=<classe>:<build> (vitórias solo): ver docs/DESIGN.md "Equilíbrio entre builds".
## 2026-11-23 (combat-plan C5, dps_probe --on_only --full_rot 30/40/45, depois do conserto do equipamento dos bots e das caudas
## INT/AGI): raio 1,35 -> 0,6, cruzado -> 0,72, fogo -> 0,75, xamã -> 0,6, atirador -> 0,65 (acima da mediana); ceifador 0,85 -> 1,4,
## inquisidor 0,6 -> 0,52, pestilento -> 1,45 (a cauda da INT os levou para baixo), carniceiro 0,88 -> 1,05, executor -> 1,12, punhos -> 1,12, corsário -> 1,15 (C6).
## 2026-11-24: punhos 1,12 -> 1,16 (a conversão de atributos do Druida subiu a mediana do 30; Punhos caiu para -25%; 1,2 deixava o 45 em +24%, perto do teto).
## Supremas (GDD ultimates-lv40) foram calibradas (16-22, 2026-11-19) com o peso de build daquele dia: ficam com ele, para o
## equilíbrio das builds não mexer nelas (antes = BUILD_POWER de 2026-11-19).
const ULT_BUILD_POWER := {"inquisidor": 0.6, "ceifador": 0.85, "invocador": 0.85, "carniceiro": 0.88, "batalha": 0.88,
	"laminas": 2.3, "duelista": 1.7, "fera": 1.6, "raio": 1.35, "guardiao": 1.5}
const BUILD_POWER := {"inquisidor": 0.52, "ceifador": 1.4, "invocador": 0.85, "carniceiro": 1.05, "batalha": 0.88,
	"laminas": 2.3, "duelista": 1.7, "fera": 1.6, "raio": 0.6, "guardiao": 1.5, "cruzado": 0.72, "fogo": 0.75, "xama": 0.6,
	"atirador": 0.65, "pestilento": 1.45, "corsario": 1.15, "executor": 1.12, "punhos": 1.16}

## Peso da magia-assinatura por build (x SIGNATURE_POWER; sem entrada = 1.0), calibrado com dps_probe.
const SIGNATURE_BUILD_POWER := {
	"punhos": 0.8, "fera": 0.8, "xama": 0.85, "lanceiro": 0.8, "laminas": 0.8, "duelista": 0.55, "corsario": 0.7,
	"gelo": 0.9, "ceifador": 0.8, "pestilento": 0.7,
	"guardiao_verde": 0.85,     # Urso: assinatura = Esmagar (cone do malho), não mais o Fogo Lunar do Xamã (2026-11-19)
}
## Números do efeito da arma lendária de cada build ([base, por tier] ou fixo); kind/name/skill ficam na build
## (classes_catalog `legend`). Tipos e regras em LegendEffects. Toda build tem entrada (há check).
## Passivos da teia por build (um por nó do braço, em ciclo; Stats.STAT_KEYS) e bônus extra do conjunto (peças -> stat:
## [base, por tier]). Antes no classes_catalog; mesmos números. Sem entrada = sem passivo próprio.
const BUILD_PASSIVES := {
	"templario": [{"atk_pct": 3}, {"crit": 1.5}],
	"carniceiro": [{"aspd_pct": 3}, {"lifesteal": 1}],     # velocidade de ataque e roubo de vida (árvore e conjunto)
	"executor": [{"atk_pct": 3}, {"hp_pct": 4}, {"def_pct": 3}],     # tanque de apoio: vida e defesa na árvore e no conjunto, sem perder o dano
	"punhos": [{"evasion": 4}, {"aspd_pct": 3}],     # esquiva e velocidade (árvore e conjunto); a arma dá Punho Vingativo (contra-ataque mais forte)
	"sacerdote": [{"heal_pct": 4}, {"buff_pct": 6}],     # suporte: cura mais forte e bênçãos que duram mais (árvore e conjunto)
	"inquisidor": [{"matk_pct": 3}, {"radiance": 2}],     # luz: dano mágico e Radiância (parte do dano cura o aliado mais ferido por perto)
	"batalha": [{"atk_pct": 3}, {"heal_pct": 4}],
	"guardiao_verde": [{"hp_pct": 4}, {"def_pct": 3}],
	"fera": [{"aspd_pct": 3}, {"crit": 1.5}],
	"xama": [{"matk_pct": 3}, {"buff_pct": 6}],     # natureza: magia, invocações e bênçãos que duram mais
	"cacador": [{"atk_pct": 3}, {"pet_pct": 5}],     # companheiro mais forte (árvore e conjunto)
	"atirador": [{"atk_pct": 3}, {"crit": 1.5}],
	"lanceiro": [{"atk_pct": 3}, {"hp_pct": 3}],     # linha de frente leve: ataque e vida (árvore), vida no conjunto de 3
	"laminas": [{"aspd_pct": 3}, {"evasion": 3}, {"backstab": 6}, {"hp_pct": 4}],     # velocidade, esquiva e pelas costas (árvore e conjunto)
	"duelista": [{"atk_pct": 3}, {"def_pct": 3}, {"crit": 1.5}],     # equilibrado: ataque, defesa e um pouco de crítico
	"corsario": [{"atk_pct": 3}, {"crit": 1.5}, {"def_pct": 3}],     # crítico e defesa (árvore e conjunto: casaca grossa de abordagem); a arma dá Bala na Agulha (golpe às vezes dispara a pistola de graça)
	"fogo": [{"matk_pct": 3}, {"fire_pct": 4}],
	"gelo": [{"matk_pct": 3}, {"frost_pct": 4}, {"hp_pct": 3}],
	"raio": [{"matk_pct": 3}, {"storm_pct": 4}],
	"invocador": [{"matk_pct": 3}, {"pet_pct": 5}],
	"ceifador": [{"matk_pct": 3}, {"lifesteal": 1}, {"hp_pct": 3}],
	"pestilento": [{"matk_pct": 3}, {"mp_pct": 4}],
}
const BUILD_SET_EXTRA := {
	"templario": {3: {"crit": [3.0, 0.8], "matk_to_hp": [50.0, 0.0]}},     # Vida da Fé: metade do MATK vira vida máxima (paga o INT da build)
	"carniceiro": {3: {"lifesteal": [2.0, 0.5]}},
	"executor": {3: {"hp_pct": [5.0, 1.5], "def_pct": [5.0, 1.5]}},
	"punhos": {3: {"evasion": [6.0, 1.0], "crit": [3.0, 0.6]}},
	"sacerdote": {3: {"buff_pct": [10.0, 3.0]}},
	"inquisidor": {3: {"radiance": [6.0, 1.5]}},
	"batalha": {3: {"def_pct": [5.0, 1.5]}},
	"guardiao_verde": {3: {"hp_pct": [5.0, 1.5]}},
	"fera": {3: {"aspd_pct": [6.0, 2.0]}},
	"xama": {3: {"buff_pct": [10.0, 3.0]}},
	"cacador": {3: {"pet_pct": [10.0, 3.0]}},
	"atirador": {3: {"crit": [4.0, 1.0]}},
	"lanceiro": {3: {"hp_pct": [5.0, 1.5]}},
	"laminas": {3: {"evasion": [6.0, 1.5], "backstab": [10.0, 3.0]}},
	"duelista": {3: {"def_pct": [5.0, 1.5], "crit": [3.0, 0.5]}},
	"corsario": {3: {"crit": [3.0, 0.8], "def_pct": [5.0, 1.5]}},
	"fogo": {3: {"fire_pct": [6.0, 2.0]}},
	"gelo": {3: {"frost_pct": [6.0, 2.0]}},
	"raio": {3: {"storm_pct": [6.0, 2.0]}},
	"invocador": {3: {"pet_pct": [10.0, 3.0]}},
	"ceifador": {3: {"lifesteal": [1.0, 0.3]}},
}
const LEGEND_NUMBERS := {
	"guardiao": {"chance": [15, 2], "pct": [35, 5]},          # Lâmina Justa (espada): chance de +pct% do ATK em dano sagrado (conta ameaça)
	"cruzado": {"chance": [12, 2], "dur": [0.8, 0.1], "icd": 6.0},
	"templario": {"pct": [120, 24], "stacks": 5, "radius": 2.5},
	"carniceiro": {"pct": [4, 0.6], "max": 5},
	"executor": {"pct": [30, 6], "below": 0.3},
	"punhos": {"pct": [30, 6]},
	"sacerdote": {"pct": [15, 3]},
	"inquisidor": {"chance": [18, 3]},
	"batalha": {"pct": [8, 2]},
	"guardiao_verde": {"icd": 20.0},
	"fera": {"chance": [30, 4], "pct": [12, 2]},
	"xama": {"chance": [18, 3]},
	"atirador": {"pct": [40, 6], "radius": 2.5},
	"cacador": {"pct": [8, 2]},
	"lanceiro": {"pct": [2.4, 0.48], "max": 5, "bleed": [8, 1.6]},
	"laminas": {"chance": [35, 4], "pct": [10, 2]},
	"duelista": {"pct": [80, 10]},
	"corsario": {"chance": [25, 3], "pct": [45, 6]},
	"fogo": {"chance": [20, 4]},
	"gelo": {"icd": 20.0},
	"raio": {"targets": [1, 0.34], "pct": [60, 6]},
	"invocador": {"icd": 12.0, "time": [15, 2]},
	"ceifador": {"pct": [6, 1.2]},
	"pestilento": {"chance": [12, 2]},
}

# --- atributos -> stats derivados (por ponto da escala antiga = ATTR_SCALE pontos de hoje) ---
const HP_PER_VIT := 12.0
const MP_PER_WILL := 8.0
const PATK_PER_FOR := 2.0
const PATK_PER_AGI_RANGED := 2.2      # arco: AGI substitui FOR
const PATK_PER_AGI_DAGGER := 1.0      # adaga: AGI complementa FOR
const PATK_PER_AGI_OTHER := 0.25
const PATK_PER_AGI_SPEAR := 1.6       # lança (Ranger Lanceiro): AGI manda, FOR ajuda (arma de caçador, meio arco, meio corpo a corpo)
const PATK_PER_FOR_SPEAR := 1.0
const MATK_PER_INT := 2.5
const PDEF_PER_VIT := 1.5
const MDEF_PER_WILL := 1.5
const CRIT_BASE := 5.0
const CRIT_PER_AGI := 0.4             # % por ponto
const MCRIT_PER_INT := 0.4
## Cauda da INT (combat-plan C5, decisão do usuário 2026-11-23: "trazer os conjuradores para baixo" na escala 30->45).
## INT (escala antiga) acima de INT_TAIL_REF vale INT_TAIL_MULT no MATK e no crítico mágico (Stats.int_power). REF = a INT de
## um conjurador no 30 (66-83): o 30 quase não muda, o 45 (~180) perde ~25% de MATK. Medido com dps_probe --on_only.
const INT_TAIL_REF := 75.0
const INT_TAIL_MULT := 0.5
## Mesma cauda na AGI do ATK de arco/mosquete/lança (Stats.agi_ranged_power): o couro dá AGI de atributo principal e o
## Atirador/Lanceiro/Caçador cresciam como o conjurador (+53/+29/+27% no 45 depois do conserto do equipamento dos bots).
const AGI_TAIL_REF := 75.0
const AGI_TAIL_MULT := 0.5
## Regra do projeto (C5): builds de dano dentro de ±DPS_SPREAD_PCT da mediana em alvo único (tanque/cura fora), nos níveis
## DPS_SPREAD_LEVELS; luta de DPS_SPREAD_SECS s por build (check _check_dps_spread; medida longa: dps_probe --on_only --full_rot).
const DPS_SPREAD_PCT := 25.0
const DPS_SPREAD_LEVELS := [30, 45]
const DPS_SPREAD_SECS := 30.0
## C11 (combat-plan 2026-11-23): tempo de abate (s) de lixo e elite por faixa, bot da build TTK_REF_BUILD no nível do monstro,
## monstro parado (check _check_ttk_targets; lixo = vida mediana da faixa, elite = maior vida fora chefe). Escritos a partir da
## medida de 2026-11-23 (docs/DESIGN.md "Tempo de abate"); o band_probe mede a caçada de verdade (movimento, dano recebido).
const TTK_REF_BUILD := ["assassin", "duelista"]
const TTK_FIGHT_MAX := 60.0
## Medido (s, lixo / elite): 1-10 0,4 / 2,3 (Colmeia) · 10-20 0,4 / 2,5 (Guardiã élfica) · 20-30 0,4 / 0,9 · 30-40 0,7 / 1,1 ·
## 40-45 1,2 / 2,0 · 45-50 1,2 / 2,0. Faixa = medida x0,5 .. x2 (mexeu em vida de monstro ou no dano das builds: refaça).
const TTK_TARGETS := [
	{"name": "1-10", "from": 1, "to": 10, "trash": [0.2, 1.0], "elite": [1.2, 6.5]},     # elite 1-10 = Colmeia (1800 de vida desde 2026-11-25, pedido do usuário)
	{"name": "10-20", "from": 11, "to": 20, "trash": [0.2, 1.0], "elite": [1.3, 5.0]},
	{"name": "20-30", "from": 21, "to": 30, "trash": [0.2, 1.0], "elite": [0.5, 2.0]},
	{"name": "30-40", "from": 31, "to": 40, "trash": [0.35, 1.5], "elite": [0.6, 2.2]},
	{"name": "40-45", "from": 41, "to": 45, "trash": [0.6, 2.4], "elite": [1.0, 4.0]},
	{"name": "45-50", "from": 46, "to": 50, "trash": [0.6, 2.4], "elite": [1.0, 4.0]},
]
const CRIT_MULT := 1.5
const HEAL_PER_WILL := 0.03           # +3% de cura por ponto
const BLOCK_BASE_SHIELD := 12.0       # % chance base com escudo
const BLOCK_PER_FOR_SHIELD := 0.6     # % chance por FOR com escudo
const BLOCK_REDUCTION_BASE := 30.0    # % de redução ao bloquear
const BLOCK_REDUCTION_PER_FOR := 0.5  # com arma física
const BLOCK_REDUCTION_CAP := 60.0
const BLOCK_REDUCTION_MAGIC_WEAPON := 15.0
const BLOCK_MP_PER_SEC := 2.0
const BLOCK_ARC_DEG := 140.0           # guarda e chance passiva só valem para golpes dentro deste arco à frente
const BLOCK_MIN_MP := 5.0              # guarda quebrada (MP zerado) só volta soltando o botão e com este MP
const PARRY_WINDOW := 0.22             # s: erguer o escudo logo antes do golpe = aparar
const PARRY_COOLDOWN := 0.9            # s entre tentativas (segurar ou martelar não apara)
const PARRY_REDUCTION := 90.0          # % do dano
const PARRY_EFFECT_MULT := 2.0         # a reação do escudo vale o dobro
const PARRY_STUN := 0.6                # s de atordoamento em quem bateu de perto
const PARRY_MELEE_RANGE := 4.0
const SHIELD_OATH_MAX := 5             # Juramento (paladino): cargas por bloqueio; aparar vale 2
const SHIELD_OATH_TIME := 10.0         # s até as cargas sumirem
const SHIELD_OATH_POWER := 0.08        # +8% por carga na próxima skill sagrada ou de escudo
const CT_OATH_MAX := 8                 # Voto do Escudo (talento de classe nv 5): teto do Juramento
## Martelos do Paladino (Templário: Martelo da Ira, Martelos Abençoados; Cruzado: Martelo da Justiça)
const PAL_WRATH_STUN := 0.4            # s: Martelo da Ira atordoa de leve (abertura barata)
const PAL_JUSTICE_STUN := 1.0          # s: Martelo da Justiça (arremessado, volta para a mão)
const PAL_HAMMERS_POWER := 0.25        # power de cada batida dos Martelos Abençoados (a do lançamento e cada pulso)
const PAL_HAMMERS_TIME := 6.0          # s que os martelos giram (efeito "orbit")
const PAL_HAMMERS_EVERY := 0.5         # s entre batidas (múltiplo de AURA_TICK: o pulso anda no relógio das auras)
const PAL_HAMMERS_RADIUS := 2.8        # m em volta de quem lança
const SHIELD_DEF_POWER := 0.003        # skill de escudo: +0,3% por DEF do escudo
const SHIELD_DEF_POWER_MAX := 0.3
## VIT do Paladino (decisão do usuário 2026-11-18, opção "Forte": o Guardião quase de dano). VIT na escala de HOJE (a da janela,
## ATTR_SCALE pontos = 1 da antiga): "+1% a cada 2 VIT" da proposta = 2 VIT antigos = 20 de hoje. VIT medida (2026-11-18, teia de bot):
## Guardião nv 30 ~580 com equipamento comum (+29%) e ~1280 com o lendário do 30 (teto); nv 45 ~1000 comum (teto).
## Cruzado ~195 (nv 30) / ~305 (nv 45) = +10% / +15%; Templário ~330 / ~500 (escudo +16% / +25%). Tabela em docs/DESIGN.md.
const SHIELD_VIT_PER_PCT := 20.0       # skill de escudo do Paladino: +1% de poder a cada 20 VIT (ShieldSystem.vit_power), soma com a DEF
const SHIELD_VIT_MAX := 0.25           # teto +25% (era 45%: o Guardião passava o Cruzado em dano, decisão 2026-11-18)
const VIT_SWORD_CLASSES := ["paladin"]           # classes cuja espada converte VIT em dano
const VIT_SWORD_WEAPONS := ["sword", "sword2h"]  # espada de 1 ou 2 mãos na mão principal
const VIT_SWORD_PER_PCT := 20.0        # +1% de dano a cada 20 VIT com espada (Stats.vit_sword_pct; Combat.calc_damage)
const VIT_SWORD_PER_PCT_2H := 10.0     # espada de 2 mãos (Cruzado, pouca VIT): rende o dobro, +1% a cada 10 VIT
const VIT_SWORD_CAP := 40.0            # teto +40%
const SHIELD_GRACE_PCT := 5.0          # Graça (bispo): bloquear cura 5% do HP do aliado mais ferido...
const SHIELD_GRACE_CD := 4.0           # ...no máximo a cada 4 s: reforço, não imortalidade de graça
const SHIELD_GRACE_RANGE := 12.0
const SHIELD_WARD_PCT := 8.0           # aparar dá escudo de 8% do HP aos aliados por perto
const SHIELD_WARD_TIME := 4.0
const SHIELD_WARD_RANGE := 6.0
const SHIELD_BARRIER_TIME := 5.0        # barreira de escudo (Abraço, Muro) some depois disso
const SHIELD_REACT_CD := 0.4           # s entre reações do mesmo escudo
const SHIELD_LEGENDARY_SHARE := 0.3    # chance do lendário de quem usa escudo ser um escudo nomeado
const GUARD_HOLD_REDUCTION_BONUS := 25.0  # segurando RMB: redução extra (bloqueio "ativo")
const DEF_FACTOR := 0.5               # dano -= def * DEF_FACTOR
const DMG_VARIANCE := 0.1

# --- progressão (lenta: ~15 kills/nível no início, ~500 perto do 30; ~3800 kills até o máximo) ---
## XP por nível sai do tempo de jogo: minutos no nível (XP_MIN_BASE + XP_MIN_PER_LEVEL × (lv-1)) × abates por minuto ×
## XP de um monstro do nível (XP_MOB_BASE + XP_MOB_PER_LEVEL × lv) ÷ parte que vem de abates. Dá ~2h (1-10), ~5h (10-20), ~8h (20-30).
## 2026-11-24 (pedido do usuário: os mapas já têm opcionais bastante): subir de nível exige XP_LEVEL_MULT × a curva base;
## as recompensas continuam na curva base (quests ~45% da faixa BASE = ~22% da exigida; o resto vem do opcional).
const XP_LEVEL_MULT := 2.0
## 2026-12-08 (pedido do jogador: "triplique a XP de 45 a 60"): do nível XP_LATE_FROM em diante a exigida é × XP_LATE_MULT
## por cima do XP_LEVEL_MULT; recompensas e a Maestria do 60 (Paragon) seguem na curva sem este ×.
const XP_LATE_FROM := 45
const XP_LATE_MULT := 3.0
const XP_MIN_BASE := 6.5
const XP_MIN_PER_LEVEL := 1.75
const XP_KILLS_PER_MIN := 3.0            # solo, contando o caminho entre um e outro
const XP_MOB_BASE := 6.0
const XP_MOB_PER_LEVEL := 4.5
const XP_QUEST_SHARE := 0.45             # quests (não repetíveis) dão ~45% da faixa; abates, caçadas e quadros o resto
## 1-10: mais quests no 6-7; 10-20: quests pedem mais abates e pagam mais; 20-30: a guarnição e o grupo matam muito,
## então a guerra paga mais por quest; 30-35, 35-40 e 40-45 (Ato II, (H) do GDD F1); 45-50 (Ato III §6.1) igual ao 40-45
const XP_QUEST_SHARE_BAND := {1: 0.5, 10: 0.55, 20: 0.78, 30: 0.55, 35: 0.55, 40: 0.5, 45: 0.5, 50: 0.5, 55: 0.5}     # 50-55: Ato IV §6.1; 55-60: Ato V §6.1
## Ato II (GDD F1, "achatar"): do nível XP_ACT2_FROM em diante o tempo por nível cresce XP_MIN_PER_LEVEL_ACT2 por nível
const XP_ACT2_FROM := 30
const XP_MIN_PER_LEVEL_ACT2 := 0.75

## Parte da XP da faixa que começa em `band_start` que vem de quests.
static func quest_share(band_start: int) -> float:
	return float(XP_QUEST_SHARE_BAND.get(band_start, XP_QUEST_SHARE))
const XP_BANDS := [[1, 10], [10, 20], [20, 30], [30, 35], [35, 40], [40, 45], [45, 50], [50, 55], [55, 60]]
const DEATH_XP_PENALTY := 0.03
# pontos da teia (estilo Path of Exile): aprimoramentos das skills, evoluções, atributos e notáveis. 7 por nível (+1 no 10/20/30/40)
# = 206 no 30, 241 no 35, 277 no 40, 312 no 45 e 348 no 50, numa teia de ~250-360 nós: muita liberdade, mas não dá para pegar tudo.
# 8 -> 7 (2026-11-18): a maestria saiu da teia (rank no Mestre de Skills), os ~45-65 pontos dela no 30 iam para atributos
# (web_probe no 30 com 8: ATK x1,38 HP x1,39 > faixa); por círculo de skill o jogador gasta <= 2 (Aprimorada + Ágil).
const MASTERY_POINTS_PER_LEVEL := 7
const MASTERY_BONUS_LEVELS := [10, 20, 30, 40, 50, 55, 60]  # +1 ponto extra (40: Ato II, GDD R7; 50: Ato III §6.5; 55: Ato IV §6.5 = 384 pontos; 60: Ato V §6.5 = 420)
const MASTERY_MAX := 5
const MASTERY_BONUS_PCT := 0.1     # cada nível de maestria: +10% nos bônus de buff e forma (só os positivos; tempo não muda)
const SKILL_LEARN_COST := 1               # custo do nó "<Skill> Aprimorada" (o antigo nó da skill; skills vêm pelo nível desde 2026-11-18)
## Skills por nível + ranks no Mestre de Skills (2026-11-18, plano tidy-painting-biscuit): toda skill da classe (fora ascensão)
## chega sozinha no nível dela; o rank 1-5 (e.mastery, efeitos da maestria de sempre) sobe com ouro + materiais da faixa.
const SKILL_UP_POWER := 0.15               # nó "<Skill> Aprimorada" (<classe>_s_<id>): +15% de poder (dano/cura) da skill
const SKILL_QUICK_PCT := 0.12              # nó "<Skill> Ágil" (<classe>_m_<id>): -12% de recarga e de MP da skill
const SKILL_QUICK_COST := 1
## Cargas de skill (2026-11-21): nó da teia "<Skill> em Cargas" (<classe>_k_<id>, kind skill_charge) nas skills de dano/controle
## com recarga base >= SKILL_CHARGE_MIN_CD (fora buffs longos, auras, formas, invocações, Supremas, ascensão; TreeCatalog.charge_ok).
## Com o nó a skill guarda até SKILL_CHARGE_MAX usos; as cargas voltam uma de cada vez (fila), cada uma em
## recarga (já com Ágil/redução) x SKILL_CHARGE_RECHARGE_MULT. MP por uso. Regra em ChargeSystem. Ocupa o 2º passivo do círculo.
const SKILL_CHARGE_MIN_CD := 8.0
const SKILL_CHARGE_MAX := 3
const SKILL_CHARGE_RECHARGE_MULT := 1.3
const SKILL_CHARGE_COST := 1
const SKILL_TRAINER_ROLES := ["trainer"]   # papel do NPC que sobe o rank (MapDef.npcs[].role; Mestre de Skills)
const SKILL_RANK_LEVEL_STEP := 3           # rank r pede nível >= nível da skill + STEP × (r-1) (teto MAX_LEVEL)
const SKILL_RANK_GOLD_BASE := 40           # ouro = base × (tier da skill + 1) × rank^1.5 (tier por COMMON_TIER_LEVELS)
## Materiais por tier da skill (COMMON_TIER_LEVELS: 1, 8, 16, 24, 32, 40, 48, 54, 58), os mesmos das joias (RecipesCatalog.JEWEL_MATS):
## [comum, raro]. Rank r pede r + 1 do comum; do rank SKILL_RANK_RARE_FROM em diante, (r - FROM + 1) do raro.
const SKILL_RANK_MATS := [["iron_ore", "crab_shell"], ["spider_silk", "grave_dust"], ["bone_shard", "bandit_badge"],
	["star_ore", "ancient_relic"], ["orc_tusk", "goblin_fang"], ["orc_steel", "troll_tusk"],
	["festim_ribbon", "weeping_porcelain"],     # 48: Ato III (Fita do Festim / Porcelana Chorosa, GDD ato3 §3/§8)
	["living_chitin", "synapse_gland"],         # 54: Ato IV (Quitina Viva / Glândula de Sinapse, GDD ato4 §8.2)
	["votive_bronze", "votive_ember"]]          # 58: Ato V (Bronze Jurado / Brasa de Juramento, GDD ato5 §3.3/§8.2)
const SKILL_RANK_RARE_FROM := 4
## Título por repetições de um repetível (Ato V §8.4: "Quebra-Altares" = Q5-R01 x10). Sem campo novo no save: a missão fica até
## `count` vezes em quests_completed (QuestSystem.complete; repeat_count conta) e honor_title lê dali.
const QUEST_COUNT_TITLES := {"hx5_board_altars": {"count": 10, "title": "Quebra-Altares"}}
## Bots não pagam rank: rank = nível / BOT_SKILL_RANK_PER_LEVELS (o antigo nível/6 da maestria), até o que o nível
## liberaria para um jogador (SKILL_RANK_LEVEL_STEP), nas skills da build. Começo rápido usa a mesma conta.
const BOT_SKILL_RANK_PER_LEVELS := 6
## Quanto a teia rende no 30 (bot da build, com e sem tree_bonus; web_probe e _check_web_strength).
## Média das builds de ATK e HP dentro da faixa; cada build com ATK×HP dentro de WEB_GAIN_BUILD (tanque troca ATK por HP).
const WEB_GAIN_ATK := [1.25, 1.5]          # 1,3 -> 1,25 (2026-11-10): anel/capa/amuleto mais fortes, a teia rende um pouco menos em proporção
const WEB_GAIN_HP := [1.1, 1.42]           # 1,35 -> 1,42 (2026-11-21): anel de base (CORE_NOTABLES) soma ~+5% de HP em todas as classes, de propósito (média medida x1,39-1,40)
const WEB_GAIN_BUILD := [1.2, 2.3]
## Skills cedo perto do início (2026-11-24, pedido do usuário: o Berserker pagava 12 pontos de estrada até as skills do nível 1).
## Skill inicial ou de nível <= WEB_EARLY_LEVEL ganha atalhos: as estradas que faltam no caminho mais curto da grade até a
## entrada do círculo (TreeCatalog._early_shortcuts). Só acrescenta nós: ids e posições da teia não mudam (saves valem).
const WEB_EARLY_LEVEL := 10
const WEB_EARLY_REACH_MAX := 10            # pontos de caminho até a Aprimorada de skill de nível <= WEB_EARLY_LEVEL (check; web_probe --reach FLAG)
const WEB_START_REACH_MAX := 4             # ... e das skills iniciais da classe
const WEB_GAIN_LEVEL := 30                 # nível em que as faixas acima foram calibradas (Ato I); o Ato II mede à parte (web_probe --level=35 / --level=40)
## Faixas do Ato II (Fronteira da teia), mesmas regras do 30 nos níveis 40 e 45: crescem pouco (o equipamento do tier novo
## também cresce, e a razão é teia sobre o resto). F5 (ato2-horda): a ascensão (+14,5% no 40, +21,5% no 45) fica abaixo de
## um terço do ganho da teia medido em ATK×HP (média >= x1,45 no 40 e >= x1,65 no 45).
const WEB_GAIN_LATE := {
	40: {"atk": [1.3, 1.6], "hp": [1.12, 1.42], "build": [1.25, 2.5]},     # hp 1,35 -> 1,42: anel de base (2026-11-21)
	45: {"atk": [1.35, 1.7], "hp": [1.12, 1.4], "build": [1.3, 2.8]},
	50: {"atk": [1.35, 1.75], "hp": [1.12, 1.42], "build": [1.35, 3.0]},     # Ato III §6.5 (Orla). atk 1,4 -> 1,35 (2026-11-23, C5: a cauda da INT/AGI faz a INT/AGI da teia render menos no topo; média x1,38)
	55: {"atk": [1.4, 1.85], "hp": [1.14, 1.46], "build": [1.35, 3.2]},     # Ato IV §6.5 (Orla Funda) (H). atk 1,45 -> 1,4 (2026-11-30, decisão do usuário: a média x1,45 ficava no piso e virava com qualquer mudança do mundo do teste)
	60: {"atk": [1.4, 1.95], "hp": [1.16, 1.5], "build": [1.35, 3.4]},     # Ato V §6.5 (Orla de Bronze) (H); piso de ATK 1,4 pela mesma razão do 55
}
## Teto próprio de ATK×HP por classe e nível (no lugar do "build" acima): o Elementalista tem a vida base mais baixa e o anel
## de base dele é todo sobrevivência (Mana em Carne + HP), então a razão de HP sobe mais (medido 2,4-2,8 no 30; 2026-11-21).
const WEB_GAIN_BUILD_CLASS := {"elementalist": {30: [1.2, 2.9], 40: [1.25, 3.0], 45: [1.3, 3.1], 50: [1.35, 3.2], 55: [1.35, 3.4], 60: [1.35, 3.6]}}
## Fronteira (data/catalog/tree_catalog.gd `_outer_web`): casas livres até WEB_OUTER_GRID_K (a teia do 30 vai até 5), tudo do 31 em diante.
const WEB_OUTER_GRID_K := 7
const WEB_OUTER_CELLS := 6                 # casas por setor de build: 2 notáveis da build, 1 de elo, 1 de elo/papel, pedra-angular, Ápice
const WEB_OUTER_GERAL_CELLS := 3           # Geral (VIT): 2 notáveis + pedra-angular (o Geral já é o depósito de VIT)
const WEB_OUTER_LEVEL := [31, 38]          # nível exigido: borda de dentro -> fundo
const WEB_OUTER_EDGE_KEEP := 0.5           # estradas além da árvore mínima (rotas)
const WEB_OUTER_RING_ATTR := 4             # 2 dos 5 nós do anel de cada círculo da Fronteira dão o atributo da build (2 outros: +1); os do 30 dão +5..+10
const WEB_OUTER_RING_ATTR2 := 3            # e 1 nó dá o 2º atributo da build (VIT no 2º não vira tanque de graça)
const WEB_OUTER_NOTABLE_ATTR := 8         # atributo principal nos notáveis da Fronteira (os do 30 dão +6..+12)
const WEB_OUTER_PASSIVE_MULT := 0.5        # notável da build = passivo da build x isto
const WEB_OUTER_ARM_SCALE := 0.3           # notável de papel "Maior" = ARM_NOTABLES x isto (os do 30: x0,2)
const WEB_HYBRID_ATTR := 6                 # notável de elo: +6 de cada atributo principal das duas builds
const WEB_HYBRID_EDGE := 0.35              # 4ª casa a mais disto da meia-largura do setor = divisa (elo com a vizinha; a 3ª é sempre elo)
const WEB_KEYSTONE_LEVEL := 40
const WEB_KEYSTONE_ATTR := 6
const WEB_KEYSTONE_SCALE := 1.0
const WEB_APEX_LEVEL := 45
const WEB_APEX_ATTR := 12
const WEB_APEX_MULT := 1.0                 # Ápice = todos os passivos da build x isto
## Orla (Ato III §6.5, níveis 46-50; data/catalog/tree_catalog.gd `_rim_web`): anel de casas depois da Fronteira, sorteio próprio.
## Por setor de build: 1 notável da build, 1 de elo (vizinha) e 1 pedra-angular menor (2 opções que se excluem); o Geral: 1 notável + 1 pedra menor.
const WEB_RIM_GRID_K := 10                 # casas livres até isto (a Fronteira vai até WEB_OUTER_GRID_K)
const WEB_RIM_MIN_K := 6.0                 # ... e a partir disto (em casas do centro): a Orla fica por fora, não tapa buraco de dentro
const WEB_RIM_CELLS := 3
const WEB_RIM_GERAL_CELLS := 2
const WEB_RIM_LEVEL := [46, 49]            # nível exigido: borda de dentro -> fundo
const WEB_RIM_KEYSTONE_LEVEL := 48
const WEB_RIM_KEYSTONE_SCALE := 0.5        # pedra-angular menor = KEYSTONES x isto
const WEB_RIM_KEYSTONE_ATTR := 4
const WEB_RIM_NOTABLE_ATTR := 10           # atributo principal nos notáveis da Orla
const WEB_RIM_PASSIVE_MULT := 0.6          # notável da build da Orla = passivo da build x isto (2 passivos)
## Orla Funda (Ato IV §6.5, níveis 51-55; tree_catalog `_rim_web` no anel 2): 2º anel por fora da Orla, mesma construção, sorteio próprio.
const WEB_DEEP_RIM_GRID_K := 13            # casas livres até isto (a Orla vai até WEB_RIM_GRID_K)
const WEB_DEEP_RIM_MIN_K := 9.0            # ... e a partir disto: fica por fora da Orla
const WEB_DEEP_RIM_CELLS := 3
const WEB_DEEP_RIM_GERAL_CELLS := 2
const WEB_DEEP_RIM_LEVEL := [51, 54]       # nível exigido: borda de dentro -> fundo
const WEB_DEEP_RIM_KEYSTONE_LEVEL := 53
const WEB_DEEP_RIM_KEYSTONE_SCALE := 0.5   # pedra-angular "Profunda" = KEYSTONES x isto
const WEB_DEEP_RIM_KEYSTONE_ATTR := 6
const WEB_DEEP_RIM_NOTABLE_ATTR := 16      # atributo principal nos notáveis da Orla Funda
const WEB_DEEP_RIM_PASSIVE_MULT := 1.0     # notável da build da Orla Funda = passivo da build x isto (2 passivos)
## Orla de Bronze (Ato V §6.5, níveis 56-60; tree_catalog `_rim_web` no anel 3): 3º anel por fora da Orla Funda, mesma construção, sorteio próprio. (H)
const WEB_BRONZE_RIM_GRID_K := 16          # casas livres até isto (a Orla Funda vai até WEB_DEEP_RIM_GRID_K)
const WEB_BRONZE_RIM_MIN_K := 12.0         # ... e a partir disto: fica por fora da Orla Funda
const WEB_BRONZE_RIM_CELLS := 3
const WEB_BRONZE_RIM_GERAL_CELLS := 2
const WEB_BRONZE_RIM_LEVEL := [56, 59]     # nível exigido: borda de dentro -> fundo
const WEB_BRONZE_RIM_KEYSTONE_LEVEL := 58
const WEB_BRONZE_RIM_KEYSTONE_SCALE := 0.5 # pedra-angular "de Bronze" = KEYSTONES x isto
const WEB_BRONZE_RIM_KEYSTONE_ATTR := 8
const WEB_BRONZE_RIM_NOTABLE_ATTR := 22    # atributo principal nos notáveis da Orla de Bronze (passo de +6 por anel: 10 -> 16 -> 22)
const WEB_BRONZE_RIM_PASSIVE_MULT := 1.0   # notável da build da Orla de Bronze = passivo da build x isto (2 passivos)
## Sobrevivência dos conjuradores de pano sem VIT (2026-12-04, boss_probe do Trono Rubro no 60: o Invocador tinha ~910 de vida e
## caía num golpe só da Mão do Trono, ~1370). O anel de base do Necromancer é todo de invocação (nenhum HP, o do Elementalista é
## sobrevivência) e os passivos do Invocador/Sombras são MATK/invocação, então a Fronteira e as Orlas não davam vida nenhuma.
## O Inquisidor (Bispo de INT, pano) tem a mesma causa e era o mais baixo de todos (~860 no 60).
## {build: {stats}} somado a cada notável da PRÓPRIA build da Fronteira (2) e de cada Orla (1 por anel; TreeCatalog._late_extra):
## 2 notáveis no 40-45, 3 no 50, 4 no 55, 5 no 60. Stats só de Stats.STAT_KEYS. A teia do 30 não muda.
## Medido no 60 (hp_probe/web_probe): Invocador 911 -> ~1320 de vida e 4% -> 14% de redução; Mão do Trono derrubando-o num golpe
## só: 61 -> 4 em 40 lutas (boss_probe --comp=...,necromancer:invocador --why, linha QUEDA).
const WEB_LATE_BUILD_STATS := {
	"invocador": {"hp_pct": 10, "dr_pct": 2},
	"pestilento": {"hp_pct": 10, "dr_pct": 2},
	"inquisidor": {"hp_pct": 10, "dr_pct": 2},
	"fogo": {"hp_pct": 8, "dr_pct": 3},        # 2026-12-04 (usuário): Elementalista Fogo/Raio, vida base da classe baixa (1066/1039 no 60)
	"raio": {"hp_pct": 10, "dr_pct": 2},
}
const BOT_WEB_SPEND_GUARD := 500           # compras de passivo por chamada do bot_spend (era 200: no 45 sobravam pontos)
const SKILL_SLOTS := 6
const LOADOUT_TOWN_ONLY := false            # true = trocar skills da barra só na cidade (2026-11-16: liberado em qualquer lugar)

# --- combate / game feel ---
const INPUT_BUFFER_TICKS := 15              # 0,25 s: apertar durante o golpe não se perde
# Trava no chefe (Tab, só apresentação: game/player/boss_lock.gd; decisão 2026-11-18)
const BOSS_LOCK_RANGE := 30.0               # m: Tab só trava chefe de verdade até aqui
const BOSS_LOCK_RELEASE := 40.0             # m: passou disto, a trava solta sozinha
const BOSS_LOCK_CURSOR_PAD := 2.0           # m além do raio do chefe: o que está sob o cursor vence o mais perto
const BOSS_LOCK_ORBIT_AHEAD := 1.2          # m de arco à frente que A/D persegue no círculo (não espirala para fora)
const BOSS_LOCK_MIN_GAP := 0.5              # m entre os raios: W não empurra mais para dentro do chefe
const CAST_MOVE_MULT := 0.6                 # anda a 60% durante golpes e magias rápidas
const CAST_MOVE_MULT_HEAVY := 0.25          # magias longas (preparo >= CAST_HEAVY_STARTUP) quase param
const CAST_HEAVY_STARTUP := 0.45
const CANCEL_AFTER_MAX := 0.08              # teto da espera entre o fim do golpe e poder cancelar
const BIG_SWING_WEAPONS := ["sword2h", "mace2h", "axe2h"]     # armas corpo a corpo de duas mãos: golpe básico largo
const BIG_SWING_STARTUP := 0.2              # onda 1 da animação (A4): preparo do básico de duas mãos (o de uma mão é 0,12); a recuperação desconta a diferença, a duração e a cadência não mudam
const BIG_SWING_REACH_MULT := 1.4          # alcance do golpe básico x1,4
const BIG_SWING_ARC_DEG := 150.0           # e arco mais aberto (o normal é 110°)
const BIG_SWING_MAX_TARGETS := 4           # acerta até 4 (o normal é 2)
const BUFF_DURATION_CAP := 80.0            # % máximo de duração extra das bênçãos
## Buffs de "ligar e esquecer" (armaduras, bênçãos, hinos, Pacto Sombrio, Matilha, Lâmina Pestilenta; decisão 2026-11-19):
## duram isto. Os de explosão curta (Fúria, Ira Vingadora, Muralha, Reflexos...) e os escudos absorventes continuam curtos.
const BUFF_KEEP_S := 60.0
## Armadura de Gelo (decisão 2026-11-19): em vez de +DEF, corta o dano recebido em BASE% + 1% a cada PER_INT de INT, até CAP%
## (buff com "dr_int"; soma no Stats.dr_pct, que tem o teto geral DR_CAP). Bater o teto cedo é escolha de build.
const FROST_ARMOR_DR_BASE := 15.0
const FROST_ARMOR_DR_PER_INT := 10.0
const FROST_ARMOR_DR_CAP := 40.0
const RADIANCE_CAP := 40.0                 # % máximo de Radiância
const RADIANCE_RANGE := 10.0               # m: alcance da cura da Radiância
## Postura de tanque: ameaça a mais gerada pelo dano na forma de Urso (o mesmo papel da Aura do Bastião do Guardião, +150%);
## o Ent soma +30. Sem isto o grupo do Urso passava 32-40% do tempo segurando skills pela ameaça (boss_probe "freio").
const BEAR_THREAT_PCT := 150
## Druida: formas de animal (buff enquanto transformado) e a arma que cada forma exige
## Urso/Ent: hp_pct 25/35 -> 21/31 (2026-11-18): o HP base por nível do Druida subiu (não tanques), o tanque na forma fica igual.
const FORM_STATS := {"wolf": {"aspd_pct": 25, "speed_pct": 20, "atk_pct": 10, "crit": 5}, "bear": {"def_pct": 40, "hp_pct": 21, "atk_pct": 10, "speed_pct": -10, "threat_pct": BEAR_THREAT_PCT},
	"phantom": {"speed_pct": 25, "evasion": 20, "matk_pct": 10},          # Necromancer: forma fantasma (rápida, difícil de acertar)
	"demon": {"matk_pct": 20, "hp_pct": 25, "def_pct": 20, "lifesteal": 6},   # Necromancer: demônio (grande, aguenta e drena)
	"lich": {"matk_pct": LORD_LICH_MATK_PCT},                             # Necromante ascendido (45): Forma de Lich
	# Druida ascendido (Forma Ancestral, DruidAscension): a 3ª forma de cada build (H; F5)
	"ent": {"def_pct": 55, "hp_pct": 31, "atk_pct": 10, "speed_pct": -12, "threat_pct": BEAR_THREAT_PCT + 30, "dr_pct": 2},     # Urso -> Ent: aguenta mais e segura o aggro
	"alpha": {"aspd_pct": 28, "speed_pct": 22, "atk_pct": 12, "crit": 6},                       # Lobo -> Lobo Alfa
	"bird": {"speed_pct": 25, "matk_pct": 8}}     # Xamã -> Pássaro Arcano (voa: só desenho). matk 3 -> 8 (2026-11-23, C5: com o BUILD_POWER do Xamã 0,6 a forma rendia x0,995)
const FORM_REQUIRES := {"wolf": "dual_mace", "bear": "mace2h", "phantom": "scythe", "demon": "scythe", "lich": "scythe",
	"ent": "mace2h", "alpha": "dual_mace", "bird": "staff"}
## Druida (2026-11-24, decisão do usuário): conversão de atributos pela forma/arma (a forma exige a arma: FORM_REQUIRES).
## Cajado (humano/Pássaro) = mago, duas maças (Lobo/Alfa) = dano, malho (Urso/Ent) = tanque. ATTR_CONVERT_PCT% do atributo de
## origem vai para o destino depois de somar equipamento/buffs/conjuntos/teia (Stats.compute). Chave de arma: "<principal>|<secundária>".
const ATTR_CONVERT_PCT := 100
const ATTR_CONVERT := {"druid": {
	"staff|": {"FOR": "INT", "AGI": "WILL"},
	"mace|mace": {"INT": "FOR", "WILL": "AGI"}, "mace|": {"INT": "FOR", "WILL": "AGI"},
	"mace2h|": {"FOR": "VIT", "INT": "WILL"}}}
const FORM_DURATION := {"phantom": 10.0, "lich": LORD_LICH_TIME}     # s; forma fora daqui fica até desligar (lobo, urso, demônio)
const AMBUSH_MULT := 1.6                  # golpe que sai da furtividade
## Metamorfose de monstro (ShiftSystem; MonsterDef.shift_forms): xamã que vira bicho ao entrar em combate
const ACT3_CONVERT_SHIFT_CAST := 0.25     # s: Convertido (Ato III) troca de forma rápido (WP9: com 1 s a conjuração comia a luta, 7% de vida perdida)
const SHIFT_CAST_S := 1.0                 # s de conjuração antes de trocar de forma (MonsterDef.shift_cast > 0 vence)
const SHIFT_REVERT_S := 6.0               # s fora de combate (sem alvo, combat_timer zerado) até voltar à forma base
const SHIFT_AMBUSH_MULT := 1.8            # forma furtiva (lobo): o 1º golpe saindo da furtividade
const SHIFT_STEALTH_S := 8.0              # s de furtividade ao virar a forma com shift_stealth
const SHIFT_STEALTH_MIN_S := 1.5          # s mínimos espreitando (sem golpe nem skill) antes do bote furtivo
const SHIFT_KITE_DIST := 6.0              # forma com kite (gavião): recua entre os tiros se o alvo chegar mais perto que isto (m)
## Ranger Atirador: o mosquete atira mais devagar e bate muito mais forte que o arco
const RIFLE_COOLDOWN_MULT := 1.8
const RIFLE_POWER_MULT := 1.9
const RIFLE_RANGE_MULT := 1.2
## Ranger Lanceiro: a lança estoca em linha, mais longe que espada e machado e bem mais perto que o arco
const SPEAR_REACH := 3.3                 # m (espada ~1,9; montante ~2,7; arco 13)
const SPEAR_ARC_DEG := 40.0              # estocada estreita: o que está na frente da ponta
const SPEAR_MAX_TARGETS := 4             # atravessa a fila (era 3 num cone de 40°; agora faixa reta, 2026-11-16)
## Saltos (GROUND com dash: Salto do Predador, Salto Selvagem, Salto da Fé, Passo das Sombras): pousam no cursor, no máximo
## o `dash`; com o cursor em cima de quem salta, um pulinho mínimo
const LEAP_MIN_HOP := 1.0
## Bola de Fogo: explosão no impacto (raio m, fração do poder em quem está em volta; o alvo leva o golpe cheio)
const FIREBALL_EXPLODE_RADIUS := 1.5
const FIREBALL_EXPLODE_PCT := 0.45            # com a explosão o poder caiu 1,8 -> 1,7 (alvo único -5,5%)
## Muralha de Fogo: faixa no chão (largura m, s acesa, s entre pulsos que reacendem a queimadura)
const FIRE_WALL_WIDTH := 1.4
const FIRE_WALL_TIME := 5.0
const FIRE_WALL_PULSE := 0.5
## Tiro de Dispersão: empurrão (m)
const SCATTER_PUSH := 2.5
## Tiro Fantasma (talento): meia-largura da fila atrás do alvo e alvos no total
const PIERCE_SHOT_HALF := 0.6
const GHOST_SHOT_TARGETS := 3
const SPEAR_LINE_WIDTH := 1.0            # m: largura da faixa da estocada (básico e Estocada Dupla); SkillDef.line_width
const SPEAR_POWER_MULT := 1.15
const SPEAR_COOLDOWN_MULT := 1.1
const BLEED_TIME_DEFAULT := 4.0          # s do sangramento das skills de lança (dot com atk_pct)
## Dano no tempo (veneno, queimadura, sangramento) bate em pulsos: o acumulado sai a cada DOT_PULSE_S s (1º pulso
## 0,5 s depois de aplicar; o resto sai quando acaba, mesmo total). Antes saía quase todo tick (60/s).
const DOT_PULSE_S := 0.5
## Dano no tempo de monstro (chefe, lacaio, invocação de monstro; veneno e fogo) dura x0,7 (mesmo dps: total x0,7). 2026-11-17.
const MONSTER_DOT_TIME_MULT := 0.7
## Dano no tempo mágico do jogador: no máximo 3 cópias por (quem lançou, skill) no alvo; a 4ª substitui a mais antiga.
const PLAYER_DOT_MAX_STACKS := 3
const ARCHER_RANGE_MULT := 1.35          # skills de arco/mosquete alcançam mais (o arqueiro luta de longe)
## armadilhas: arma em 0,6 s, no máximo 3 por ranger (a mais antiga some)
const TRAP_ARM_TIME := 0.6
const TRAP_MAX := 3
## companheiro do Caçador: parte da vida/ataque/defesa do dono
const PET_HP_SHARE := 0.7
const PET_ATK_SHARE := 0.5
const PET_DEF_SHARE := 0.8
## invocação com status do dono: ataque = MATK x share x (ATK do monstro / ref), limitado
const SUMMON_MATK_SHARE := 0.45
# efeito-assinatura da build (LegendEffects.signature_on_hit): magia de graça ao acertar, sem depender de arma
const ESCORT_RING := 2.6               # m do líder até a vaga da escolta
const ESCORT_RESPAWN := 25.0           # s para repor um da escolta que caiu (com o líder vivo)

# --- Ato II, a Horda (design/gdd/ato2-horda.md F2/F4) ---
## F2: atributos dos monstros 30-45 por papel. stat(papel, L) = ANCHOR30 × (1 + k × (L − 30)) × mod_unidade;
## DEF/MDEF somam d × (L − 30) (comum: HORDE_D_DEF_COMMON). mdef é hipótese (H): o GDD só fixa HP/ATK/DEF.
const HORDE_ANCHOR30 := {
	"comum": {"hp": 720.0, "atk": 60.0, "def": 12.0, "mdef": 10.0},
	"bruto": {"hp": 1200.0, "atk": 88.0, "def": 38.0, "mdef": 16.0},
	"elite": {"hp": 3600.0, "atk": 75.0, "def": 42.0, "mdef": 28.0},
	"chefe": {"hp": 90000.0, "atk": 100.0, "def": 34.0, "mdef": 32.0},
}
const HORDE_K_HP := 0.065              # HP × 1,975 no 45
const HORDE_K_ATK := 0.04              # ATK × 1,6 no 45
const HORDE_D_DEF := 1.8               # DEF por nível (bruto/elite/chefe)
const HORDE_D_DEF_COMMON := 0.8        # DEF por nível do comum
## Decisão do autor (2026-11-12): os comuns/brutos 35+ batiam 0-10% da vida do bot do nível (band_probe "trivial");
## o ATK deles ganha este fator por papel (a vida fica: o TTK já estava no alvo). Chefes/elites não mudam (calibrados no
## boss_probe). O bruto (corpo a corpo, físico) bate na DEF do bot 35+ quase no piso: precisa de fator maior que o comum.
const HORDE_ATK_35_LEVEL := 35
## Medido 2026-11-12 (band_probe --hits/duelo, boss_probe, raid_probe): com {comum 1,3, bruto 1,6} o golpe dos brutos 35+ vai a
## 16-21% da vida, mas o duelo continua "trivial" (o bot mata em 1,3-2,5 s antes do golpe: 0% de vida perdida no guerreiro/troll)
## e o que estava calibrado cai: porto C1 sozinho 17 -> 12/20, Mestre Besteiro sorteado 70% -> 55%. Em 1,0 até o autor decidir.
const HORDE_ATK_35 := {"comum": 1.0, "bruto": 1.0}
## Decisão do autor (2026-11-12, 2ª): o ATK fica 1,0; os 35+ ganham vida e golpe mais rápido. Medido (band_probe --trace): o bruto
## ABRIA com a skill lenta (grito 0,6 s, de que o bot foge; pancada 0,8 s) e o bot esquiva o golpe básico de 0,4-0,5 s
## (`BotBrain._danger_escape`); a luta acabava em ~1,5 s com 0-0,1 golpe por monstro. A partir de HORDE_ATK_35_LEVEL o papel ganha:
## `hp` × vida, `startup`/`cooldown` × preparação/intervalo do golpe BÁSICO (skills não mudam) e `skill_delay` = s antes da 1ª skill
## especial (MonsterDef.skill_delay: abre no básico). Chefes/elites fora (calibrados no boss_probe).
const HORDE_LATE_35 := {
	"bruto": {"hp": 1.3, "startup": 0.5, "cooldown": 0.75, "skill_delay": 2.0},
	"comum": {"startup": 0.75, "cooldown": 0.85, "skill_delay": 2.0},
}
## F4: aura de facção de monstro (MonsterDef.aura = chave daqui). Receptores = monstros da mesma MonsterDef.faction
## a `radius` m; o buff renova pelo id (não soma) a cada AURA_TICK e some AURA_KEEP s depois. Morto o dono, quem está a
## `demoralize.radius` m recebe o desânimo por `duration` s.
const MOB_AURAS := {
	"agitator": {"id": "horde_fury", "radius": 10.0, "ally": {"atk_pct": 20.0, "aspd_pct": 10.0, "speed_pct": 10.0},
		"demoralize": {"id": "horde_dismay", "atk_pct": -15.0, "speed_pct": -10.0, "duration": 8.0, "radius": 12.0}},
	"agitator_boss": {"id": "horde_fury", "radius": 14.0, "ally": {"atk_pct": 30.0, "aspd_pct": 10.0, "speed_pct": 10.0},
		"demoralize": {"id": "horde_dismay", "atk_pct": -15.0, "speed_pct": -10.0, "duration": 8.0, "radius": 12.0}},
	# Estandarte do Clã do Lobo (Durgash F2, kharzun-fase3-plan §4): a Horda em volta corre e golpeia mais rápido
	"clan_wolf": {"id": "clan_wolf", "radius": 30.0, "ally": {"atk_pct": 0.0, "aspd_pct": 20.0, "speed_pct": 25.0}},
	# Ato III (ato3-excesso-45-50 §9): Mestre de Cerimônias (visual próprio no WP12: fitas do Festim; desânimo = fitas murchas)
	"festim": {"id": "festim", "radius": 12.0, "ally": {"atk_pct": 0.0, "aspd_pct": 15.0, "speed_pct": 15.0},
		"demoralize": {"id": "festim_dismay", "atk_pct": -15.0, "speed_pct": -10.0, "duration": 8.0, "radius": 12.0}},
	# Matriarca Velada (§3.1): o bando corre mais (+15% de velocidade); sem desânimo (visual próprio no WP12: névoa rosa)
	"sede": {"id": "sede", "radius": 12.0, "ally": {"atk_pct": 0.0, "aspd_pct": 0.0, "speed_pct": 15.0}},
	# Pedestal da Visão (Eco de Amarante F2): o Eco e os outros pedestais em volta golpeiam mais forte. Sem esquiva de monstro (D4 = b):
	# no lugar do "+esquiva" do GDD §4.1. Buff do Ato II como visual provisório (WP12)
	"sense_sight": {"id": "horde_fury", "radius": 30.0, "ally": {"atk_pct": 15.0, "aspd_pct": 0.0, "speed_pct": 0.0}},
	# Ato IV (ato4-enxame-50-55 §7.2/§9.2): sinapses do enxame. `elo` = o bando no raio pega o alvo da sinapse quando está
	# sem alvo (AuraSystem.mob_aura); `feral` no desânimo = o bando larga alvo/ameaça e foge sem atacar (MonsterBrain)
	"synapse": {"id": "elo", "radius": 12.0, "elo": true, "ally": {"atk_pct": 15.0, "aspd_pct": 10.0, "speed_pct": 0.0},
		"demoralize": {"id": "ferino", "atk_pct": -30.0, "speed_pct": 0.0, "dr_pct": -20.0, "duration": 4.0, "radius": 14.0, "feral": true}},
	"synapse_link": {"id": "elo", "radius": 16.0, "elo": true, "ally": {"atk_pct": 15.0, "aspd_pct": 10.0, "speed_pct": 0.0},
		"demoralize": {"id": "ferino", "atk_pct": -30.0, "speed_pct": 0.0, "dr_pct": -20.0, "duration": 4.0, "radius": 18.0, "feral": true}},
	"synapse_great": {"id": "elo", "radius": 16.0, "elo": true, "ally": {"atk_pct": 20.0, "aspd_pct": 15.0, "speed_pct": 0.0},
		"demoralize": {"id": "ferino", "atk_pct": -30.0, "speed_pct": 0.0, "dr_pct": -20.0, "duration": 5.0, "radius": 18.0, "feral": true}},
	"choir": {"id": "elo", "radius": 40.0, "elo": true, "ally": {"atk_pct": 10.0, "aspd_pct": 0.0, "speed_pct": 0.0}},
	# Pedestais-sinapse da raide (Coração do Coro F2, §4.1): Elo = o enxame da sala bate mais; Casca = o chefe leva menos dano
	"pedestal_link": {"id": "elo", "radius": 40.0, "ally": {"atk_pct": ACT4_PEDESTAL_ELO_ATK, "aspd_pct": 0.0, "speed_pct": 0.0}},
	"pedestal_shell": {"id": "coro_casca", "radius": 40.0, "ally": {"atk_pct": 0.0, "aspd_pct": 0.0, "speed_pct": 0.0, "dr_pct": ACT4_PEDESTAL_CASCA_DR}},
	# Ato V (ato5 §3): Porta-Estandarte = tribute_fervor local de 10 m (mesmo id e números de TRIBUTE_FERVOR: não soma com o do medidor);
	# Estandarte Ungido morto = os Votivos a <= 10 m ficam enfurecidos 4 s (+25% ATK, -20% de redução = levam mais dano)
	"votive_banner": {"id": "tribute_fervor", "radius": 10.0, "ally": {"atk_pct": 15.0, "aspd_pct": 10.0, "speed_pct": 0.0}},
	"votive_banner_g2": {"id": "tribute_fervor", "radius": 10.0, "ally": {"atk_pct": 15.0, "aspd_pct": 10.0, "speed_pct": 0.0},
		"demoralize": {"id": "votive_frenzy", "atk_pct": 25.0, "speed_pct": 0.0, "dr_pct": -20.0, "duration": 4.0, "radius": 10.0}},
}
## Sinapse (§7.2): troca de alvo do elo só se o alvo atual está mais que isto mais longe que o da sinapse; fuga do ferino.
const SYNAPSE_RETARGET_M := 6.0
const SYNAPSE_FERAL_FLEE_S := 1.5

## Biomassa do enxame (CreepSystem; ato4-enxame-50-55 §7.1, §9.3). F-C1: t_cheio = ceil(casas / (GROW × k_mãe)) × TICK;
## t_limpo = ceil(casas / RECEDE) × TICK (nó de 20 m ≈ 79 casas: cheio 80 s, limpo 40 s).
const CREEP_CELL := 4.0                 # m por casa (3–6)
const CREEP_TICK_S := 2.0               # s entre passos de crescer/recuar (1–4)
const CREEP_GROW_CELLS := 2             # casas por passo, nó vivo (1–6)
const CREEP_RECEDE_CELLS := 4           # casas por passo, nó morto (2–10)
const CREEP_MOTHER_MULT := 2.0          # × no crescimento com nó-mãe vivo no mapa (1,5–3)
const CREEP_FULL_SPAWN_DIST := 40.0     # m: nó que renasce com o jogador mais longe que isto já nasce cheio (30–60)
const CREEP_TOWN_MARGIN := 8.0          # m além do town_radius sem biomassa (4–16)
const CREEP_SAFE_R := 10.0              # m em volta de cristal, chegada, ponto seguro e NPC de serviço (4–16)
const CREEP_EFFECT_S := 0.5             # s entre passadas do efeito (= DOT_PULSE_S; 0,25–1)
const CREEP_STATUS_KEEP := 1.0          # s que biomassa/devorar duram depois de sair (0,5–2)
const CREEP_SWARM_SPEED_PCT := 15.0     # enxame em cima: +% de velocidade (0…+25)
const CREEP_SWARM_REGEN_PCT := 1.0      # enxame em cima: % da vida máx. por s (0–2)
const CREEP_SLOW_PCT := -20.0           # personagem em cima: % de velocidade (−10…−35; chão, não controle: cc_resist não corta)
const CREEP_DRAIN_PCT := 1.0            # personagem em cima: % da vida máx. por s (0,5–2)
const CREEP_DRAIN_FLOOR := 0.10         # fração da vida em que o dreno para (5–30%)
const CREEP_SMOKE_S := 30.0             # Fumo de Fungo: s sem devorar (15–60)
const CREEP_SPAWN_TRIES := 6            # spawner creep_only: sorteios por passo (3–10)
const CREEP_WITHER_S := 3.0             # s fora da biomassa até a Boca-de-Raiz murchar (1–6)
const NODE_RESPAWN_S := 90.0            # s para o nó da colmeia renascer (60–180)
const VALVE_OPEN_S := 90.0              # s que a válvula das Câmaras de Digestão fica aberta depois do nó dela morrer (= NODE_RESPAWN_S)
const CREEP_SWARM_FACTION := "swarm"    # facção que a biomassa fortalece
## Monstros do enxame (ato4-enxame-50-55 §6.2/§9.2; WP3). mod_unidade "enxame" (sinapses não levam) × mod_ninhada,
## por cima do mod do monstro (MonstersCatalog._act4_mods, piso ACT3_MOD_FLOOR). Ninhada: faixa segura 1,0–1,5 (check).
const SWARM_UNIT_MOD := {"hp": 0.7, "atk": 1.0}
const BROOD_MODS := {1: {"hp": 1.0, "atk": 1.0}, 2: {"hp": 1.15, "atk": 1.1}, 3: {"hp": 1.3, "atk": 1.2}}
const SWARM_SPAWN_MULT := 2.5           # spawners do enxame nascem com × isto (WP5 1,5; 2,5 a pedido do jogador 2026-12-08: "falta monstro"; 1,0–3,0)
## × a mais por mapa, sobre o SWARM_SPAWN_MULT (vale também para spawner de 1): Campos Vivos (50-52) em dobro a pedido do jogador 2026-12-09 ("muito pouco"). 1,0–3,0.
const SWARM_MAP_SPAWN_MULT := {"field_living": 2.0}
const MINION_MAP_CAP := 24              # lacaios vivos por mapa de fontes que não são chefe (nós, Boca-de-Raiz; GDD ato4 §11.2)
const ACT4_ID_BADGE_CHANCE := 0.2       # Placa de Identificação por Tomado abatido (hx4_names_1 pede 5: ~25 Tomados; 0,1–0,35)
const NODE_CHITIN_CHANCE := 0.25        # Nó da Colmeia: chance de 1 Quitina Viva (0,1–0,5)
const CREEP_SWARM_BUFF := "biomassa"
const CREEP_DEBUFF := "devorar"

## Ato V — os Votivos (ato5-tributo-55-60 §3, §6.2; WP3). mod_unidade "votivo" (o oposto do enxame) × mod_grau (Votivo/Ungido)
## por cima do mod do monstro (MonstersCatalog._act5_mods). Todo elite votive (Porta-Estandarte, Carrasco, ecos) tem vida >=
## VOTIVE_ELITE_HP_FLOOR × um comum do mesmo nível × unidade × grau (piso de campeão; o eco forte do limiar 75 × VOTIVE_ECHO_STRONG_HP depois).
const VOTIVE_UNIT_MOD := {"hp": 1.3, "atk": 1.1}
const VOTIVE_GRADE_MODS := {1: {"hp": 1.0, "atk": 1.0}, 2: {"hp": 1.15, "atk": 1.1}}     # Ungido: 1,0–1,5 (check)
const VOTIVE_SPAWN_MULT := 0.8          # spawners votivos nascem com × isto (WP5; 0,6–1,0)
## Mapa votivo com bando a mais (pedido 2026-12-11: Campos de Cinza com o triplo): × a contagem de todo spawner votivo comum e dos cães
## (altar, ondas do Tributo e chefes fora); o raio não muda (bando mais denso; o lugar do Arauto fica livre).
const VOTIVE_MAP_SPAWN_MULT := {"field_ash": 3.0, "field_forge": 3.0}
const VOTIVE_ELITE_HP_FLOOR := 2.0      # piso de vida do elite votivo em comuns do mesmo nível (1,5–3,0)
## Elite leve (Porta-Estandartes, "vida ×0,8" do GDD §3): piso menor (decisão do usuário 2026-12-03; solo perdia 1-2 de 8 duelos com 54% de vida).
const VOTIVE_LIGHT_ELITE_HP_FLOOR := 1.6
const VOTIVE_LIGHT_ELITES := ["votive_bearer"]   # famílias de elite leve
const VOTIVE_ECHO_STRONG_HP := 1.5      # eco forte (limiar 75): × a vida do eco depois do piso (1,2–2,0)
const VOTIVE_FRONT_GUARD := 0.5         # Ungido de Lâmina: corte do golpe físico de frente (no lugar do aparar; 0,3–0,6)
## `mob_pick` (vítima própria da skill) vale para chefes e para estas facções (Ato V: o Cão caça o mais fraco / quem foge).
const MOB_PICK_FACTIONS := ["votive"]
## Execução de monstro (efeito "execute" com quem lança sendo monstro; Carrasco): × do golpe com o alvo abaixo da fração da vida.
const MOB_EXECUTE_BELOW := 0.3          # fração da vida do alvo (0,2–0,35)
const MOB_EXECUTE_MULT := 1.5           # × do golpe abaixo do limiar (1,25–2,0); acima = 1,0

## Tributo de Sangue (TributeSystem; ato5-tributo-55-60 §7.1, §7.7). F-T1: Δ = W(vítima) × k_matador × k_região × k_mãe × k_estágio.
## Ritmo medido no tribute_probe (WP-T, AC5-08): ver o relatório do WP-T em production/session-state/agent-act5-wpt.md.
const TRIBUTE_MAX := 100.0              # escala do medidor (fixo; os limiares são frações dele)
const TRIBUTE_THRESHOLDS := [25.0, 50.0, 75.0, 100.0]     # faixas 1..4 (F-T2)
## Peso por vítima: papel F2 (stat_role) do monstro, eco (spawner tribute_min + elite), lacaio (0 XP, de chefe, ou do Tributo), personagem.
const TRIBUTE_W := {"comum": 0.5, "bruto": 0.75, "elite": 1.0, "lacaio": 0.25, "eco": 2.0, "personagem": 5.0}
const TRIBUTE_MOTHER_MULT := 2.0        # × com altar-mãe vivo no mapa (1,5–3)
const TRIBUTE_WORLD_BOT_MULT := 0.3     # × quando um bot de fora do grupo do jogador mata o monstro (0,1–0,5)
const TRIBUTE_ALTAR_DRAIN := 25.0       # quanto um altar quebrado tira (15–40)
const TRIBUTE_ALTAR_REGION_R := 40.0    # m da região de um altar quebrado (25–60)
const TRIBUTE_ALTAR_REGION_MULT := 0.5  # × do ganho na região até o altar renascer (0,3–0,8)
const TRIBUTE_ALTAR_RESPAWN_S := 120.0  # s para o altar renascer (60–240)
const TRIBUTE_ALTAR_SAFE_R := 30.0      # m mínimos de cristal, chegada e lugar com NPC (20–50)
const TRIBUTE_DECAY_PER_S := 0.5        # decaimento por s sem altar vivo (0,25–1,0)
const TRIBUTE_HYSTERESIS := 10.0        # pontos abaixo do limiar para descer de faixa e recolher (5–15)
const TRIBUTE_SPAWN_RESPAWN_S := 90.0   # respawn dos spawners tribute_min (lido no catálogo; 60–180)
const TRIBUTE_TICK_S := 1.0             # s da passada lenta (0,5–2)
const TRIBUTE_FERVOR_KEEP := 2.0        # s que o tribute_fervor dura depois da última renovação (1–4)
const TRIBUTE_FERVOR := {"id": "tribute_fervor", "atk_pct": 15.0, "aspd_pct": 10.0, "speed_pct": 0.0}     # (H) +10…+25 / 0…+15
const TRIBUTE_FERVOR_BAND := 2          # faixa a partir da qual o tribute_fervor vale (50)
const TRIBUTE_FACTION := "votive"       # facção que recebe o tribute_fervor
const TRIBUTE_FEED_RADIUS := 8.0        # m do alimentador mais perto (5–12)
const TRIBUTE_FEED_GAIN := 2.0          # W do lacaio que alimenta (1–4)
## Efeito no chefe alimentador por id (WP8 preenche: Hargo {heal_pct 3, atk_pct 5, atk_max 6}); `reap` = Colheita (toda vítima).
## Arauto (Chefe de Mundo): a Colheita não cura (pedido 2026-12-11: chefe de mundo não se cura; com o triplo de votivos dos
## Campos de Cinza, 5% por morte a 30 m o punha de volta a 100%); continua contando para o medidor.
const TRIBUTE_FEED := {"herald": {"heal_pct": 0.0, "atk_pct": 0.0, "atk_max": 0, "reap": true},
	"boss_hargo": {"heal_pct": 3.0, "atk_pct": 5.0, "atk_max": 6}}     # Bandeira Faminta (§4.1)
const TRIBUTE_HERALD_ID := "herald"     # Chefe de Mundo que o 100 chama (D12)
const TRIBUTE_HERALD_WARN_S := 20.0     # s de aviso antes de o Arauto nascer (10–60)
const TRIBUTE_HERALD_REAP_R := 30.0     # m da Colheita do Arauto (20–40)
const TRIBUTE_ARENA_START := 40.0       # medidor de arena do Campeão no começo da luta (20–60)
const TRIBUTE_ARENA_FEED := 15.0        # eco morto perto do Campeão (10–20)
const TRIBUTE_ARENA_BRAZIER := -25.0    # eco morto num Braseiro com o Campeão longe (−15…−40)
const TRIBUTE_ARENA_DEATH := 10.0       # personagem morto na arena (0–20)
const TRIBUTE_ARENA_MAX := 100.0
const TRIBUTE_ARENA_HP_FLOOR := 0.01    # vida em que o Campeão para com o medidor de arena > 0 (0,005–0,03)
const TRIBUTE_ARENA_RANGE := 40.0       # m do chefe em que a morte de personagem conta como "na arena"
const TRIBUTE_BRAZIER_R := 3.0          # m do Braseiro (2–5)
const TRIBUTE_ARENA_F4_DECAY := 0.0     # /s na F4 (0 = desligado)
const TRIBUTE_LANISTA_FAST_AT := 40.0   # medidor de arena do Lanista que acelera o Desafio (20–60)
const TRIBUTE_LANISTA_FAST_GAP := 12.0  # s do Desafio acelerado (8–16)
const CHAMPION_ECHO_HP_PCT := 0.03      # vida do eco-lacaio do Campeão = × a dele (0,02–0,05)
const CHAMPION_ECHO_ATK_PCT := 0.25     # ATK do eco-lacaio = × o do Campeão (0,15–0,40)
## ---- Ato V, chefes votivos (WP8; GDD ato5-tributo-55-60 §4; (H) = calibrado no boss_probe) ----
const ACT5_BOSS_LEVELS := {"boss_hargo": 56, "boss_houndmistress": 58, "boss_lanista": 57, "boss_founder": 59,
	"boss_eternal_champion": 60, "herald": 60, "boss_red_throne": 60}
## mod_unidade de cada chefe (H; os lacaios em % da vida saem daqui)
const ACT5_BOSS_MODS := {"boss_hargo": {"hp": 2.4, "atk": 1.4}, "boss_houndmistress": {"hp": 4.8, "atk": 1.45},
	"boss_lanista": {"hp": 5.5, "atk": 1.7}, "boss_founder": {"hp": 4.8, "atk": 1.7}, "boss_eternal_champion": {"hp": 6.0, "atk": 1.55},
	"herald": {"hp": 6.0, "atk": 0.6}, "boss_red_throne": {"hp": 12.4, "atk": 0.8}}
const ACT5_HARGO_FEED_R_F3 := 11.0      # m da Bandeira Faminta na F3 ("mais larga"; o normal é TRIBUTE_FEED_RADIUS)
const ACT5_HARGO_CALL_EVERY := 20.0     # s entre as Lâminas da F2 (Bandeira Faminta)
const ACT5_HUNT_EVERY := 24.0           # Caçada da Matilheira (s; F3 = ACT5_HUNT_EVERY_F3)
const ACT5_HUNT_EVERY_F3 := 16.0
const ACT5_HUNT_GAP := 12.0             # m até o aliado mais perto acima do qual a vítima leva o salto
const ACT5_HUNT_WARN := 1.5             # s do aviso em linha
const ACT5_HUNT_POWER := 1.8
const ACT5_HUNT_HOUNDS := 2             # Cães Ungidos (lacaio) por salto
const ACT5_DUEL_EVERY := 20.0           # Desafio do Lanista (o rápido é TRIBUTE_LANISTA_FAST_GAP)
const ACT5_DUEL_R := 6.0                # m do anel
const ACT5_DUEL_TIME := 8.0
const ACT5_DUEL_TICK_POWER := 0.6       # quem ENTRA no anel (fora o desafiado), por tique de BOSS_LINGER_TICK
const ACT5_DUEL_DEATH := 20.0           # medidor de arena do Lanista quando o desafiado cai
const ACT5_ARENA_DEATH_ATK := 10.0      # % de ATK do Lanista por desafiado que cai (o Trono usa ACT5_THRONE_DEATH_ATK)
const ACT5_MOLD_EVERY := 26.0           # Moldar o Ungido (canal R-C)
const ACT5_MOLD_TIME := 4.0
const ACT5_MOLD_VULN := 15.0
const ACT5_MOLD_VULN_S := 6.0
const ACT5_SLAG_EVERY := 30.0           # Maré de Escória (ilhas = 4 bigornas; F3 = ACT5_SLAG_EVERY_F3)
const ACT5_SLAG_EVERY_F3 := 20.0
const ACT5_SLAG_DELAY := 3.0
const ACT5_SLAG_POWER := 1.5
const ACT5_ECHO_EVERY := 30.0           # ecos-lacaio do Campeão (2 por onda, nos Braseiros)
const ACT5_HERALD_CHAINS_EVERY := 18.0  # correntes (R-B spread em 3)
const ACT5_HERALD_CHAINS_POWER := 1.6
const ACT5_HERALD_FEED_MULT_F3 := 2.0   # Colheita da F3: cura × isto
const ACT5_THRONE_COUNTER_CAP := 1.6    # teto do contragolpe da Muralha do Trono (fúria média ~10 batia sempre no teto 2,5 e matava o conjurador de vida cheia na frente)
const ACT5_THRONE_MARK_SOAK := 2.4      # Brinde Dividido do Trono (F2+)
const ACT5_THRONE_MARK_SPREAD := 1.2
const ACT5_THRONE_TIDE_EVERY := 22.0    # meia arena de biomassa (F3+)
const ACT5_THRONE_TIDE_WARN := 2.0
const ACT5_THRONE_TIDE_POWER := 2.0
const ACT5_THRONE_DEATH_ATK := 20.0     # % de ATK do Trono por queda na F4 (o Lanista segue em ACT5_ARENA_DEATH_ATK)
const ACT5_THRONE_F4 := 0.15            # vida em que a F4 começa: queda conta no medidor (+ATK do deus)
## Troféus dos chefes (WP11 cria os itens; até lá o saque não os cita)
const ACT5_TROPHIES := {"boss_hargo": "hargo_banner", "boss_houndmistress": "broken_chain", "boss_lanista": "lanista_mask",
	"boss_founder": "founder_mold", "boss_eternal_champion": "champion_sword", "herald": "herald_horn", "boss_red_throne": "broken_crown"}
const CREEP_SMOKE_BUFF := "fumo_de_fungo"
## Bots (WP9; números da §9.3; regras em BotSwarm/BotBrain)
const BOT_CREEP_NODE_R := 18.0
const BOT_CREEP_NODE_WEIGHT := 3.0
const BOT_SYNAPSE_WEIGHT := 2.5
const BOT_SYNAPSE_FOCUS_R := 16.0       # m: DPS de longe (ranged/caster) mira a sinapse do bando até aqui, com linha livre (§7.3)
const BOT_FERAL_CHASE_M := 8.0
const BOT_CREEP_DETOUR := 1.3
const BOT_CREEP_PAD := 0.4               # m de folga na borda da biomassa / da metade (golpe de chão vivo)
const BOT_CREEP_ESCAPE_R := 14.0         # m: até onde procura casa limpa para fugir do Pulso/Maré Viva (sala cheia: fica e luta)
const BOT_CREEP_ANCHOR_W := 0.35         # peso da distância ao alvo na escolha da casa limpa (corpo a corpo não atravessa a sala)
## Bots do Ato V (GDD ato5-tributo-55-60 §7.3/§7.7; regras em BotTribute, chamadas pelo BotBrain; WP9)
const BOT_BLOCK_REGAP := 1.0            # s sem guarda depois de uma guarda reativa contra monstro que não é chefe (0 = como antes)
const BOT_TRIBUTE_ALTAR_R := 25.0        # m: altar vivo entra na escolha de alvo (15–40)
const BOT_TRIBUTE_ALTAR_R_HIGH := 45.0   # m com o medidor >= 50: e o bot à toa vai até ele (30–60)
const BOT_TRIBUTE_ALTAR_WEIGHT := 3.0    # nota do altar na escolha ÷ isto; no foco do bando × BOT_FOCUS_RALLY (1,5–5)
const BOT_TRIBUTE_AREA_R := 40.0         # m: com o medidor >= 50 o ponto de caça com altar vivo tão perto vira o altar
const BOT_TRIBUTE_SAFE_PCT := 15.0       # pontos de vida a mais para poção/recuar com o medidor >= 75 (0–25)
const BOT_TRIBUTE_FEED_WEIGHT := 0.5     # peso do lacaio dentro da Bandeira Faminta no foco (0,2–1)
const BOT_TRIBUTE_FEED_PAD := 1.5        # m de folga no círculo do alimentador / do Campeão (o lacaio anda até cair)
const BOT_TRIBUTE_FEED_KITE := 3.0       # m além do círculo para onde quem é perseguido leva o lacaio
const BOT_TRIBUTE_HUNT_MARGIN := 3.0     # Caçada: fica a ACT5_HUNT_GAP − isto do aliado mais perto (e chega até − 2×)
const BOT_TRIBUTE_RING_PAD := 0.8        # m de folga fora do anel do Desafio
const BOT_TRIBUTE_RING_STEP := 0.8       # m: passo à frente conferido contra o anel
const BOT_TRIBUTE_BRAZIER_CLEAR := 2.0   # m além do raio do eco (8): o alvo do Campeão o tira de perto dos ecos vivos
const BOT_TRIBUTE_DRAG_STEP := 4.0       # m do passo de arrasto para longe dos ecos
const BOT_HOME_AT := {"city_semeadura": 0, "city_concordia": 0}     # povoado-casa com degrau próprio (no lugar de BOT_HOME_STEP_UP): Forte Semeadura aos 50 (§7.3)

## F3: regeneração do troll (MonsterDef.regen × isto × vida máxima por segundo; MobSystem.update_regen). Zero enquanto queima
## ou está envenenado (qualquer dano no tempo que não seja sangramento) e por TROLL_REGEN_LINGER s depois do último efeito.
const TROLL_REGEN_PCT := 0.015         # fração da vida por segundo
const TROLL_REGEN_LINGER := 2.0        # s sem regenerar depois do fogo/veneno
const BOT_REGEN_CUT_SCORE := 1.6       # bot: peso da skill de fogo/veneno contra troll que está regenerando (BotBrain._best_skill)
const BOT_FUSION_SCORE := 2.5           # bot: peso da skill que dispara a Fusão na hora certa (E1 Vapor: gelo em alvo que queima; FusionEffects.bot_skill_mult)
const TROLL_REGEN_BUFF := "troll_regen"   # brilho verde enquanto regenera (BuffLooks); some quando queima

## Boneco de treino (MonsterDef.dummy; MobSystem.update_dummy): nunca cai de 1 HP; sem levar golpe por DUMMY_REGEN_DELAY s
## volta à vida cheia em ~1/DUMMY_REGEN_PCT s e ao lugar dele. Só o jogador (e as invocações dele) o acertam.
const DUMMY_REGEN_DELAY := 4.0         # s sem dano até começar a se recompor
const DUMMY_REGEN_PCT := 0.5           # fração da vida por segundo depois disso (2 s do zero ao cheio)

## Foco dos bots num bando (GDD ato2-horda AC-20, pergunta 7; BotBrain._focus): quem emite aura de facção (Agitador), quem
## dá grito de guerra (rally) e, para quem tem fogo/veneno, o troll que regenera. Vale só fora de luta de chefe; o tanque
## do grupo não troca (segura o bando). Candidato: monstro em luta (ou a até BOT_FOCUS_PACK m do alvo atual) a até
## BOT_FOCUS_RANGE m do bot. Peso maior ganha; troca só se o candidato vale mais que o alvo atual.
const BOT_FOCUS_EVERY := 0.5           # s entre reavaliações (custo: 1 varredura do mapa por bot em luta)
const BOT_FOCUS_RANGE := 11.0          # m do bot até o candidato
const BOT_FOCUS_PACK := 7.0            # m do alvo atual: mesmo bando, mesmo se ainda não entrou na luta
const BOT_FOCUS_REGEN := 3.0           # troll que regenera, para quem tem fogo/veneno
const BOT_FOCUS_AURA := 2.0            # emissor de aura (Agitador)
const BOT_FOCUS_RALLY := 1.0           # quem tem grito de guerra (Guerreiro Orc)

## F3: tempo efetivo para matar um troll que regenera, dado T = vida ÷ DPS (s). INF = o DPS não vence a regeneração.
static func troll_ttk(t_no_regen: float, regen_mult: float = 1.0) -> float:
	var rt := TROLL_REGEN_PCT * regen_mult * t_no_regen
	return INF if rt >= 1.0 else t_no_regen / (1.0 - rt)

## Decisão (2026-11-12, Kharzun WP3, mesma linha da 2ª decisão dos 35+): no 40+ os bots matam o comum em ~1 s mesmo com
## mod_unidade no teto (band_probe 40-45: vida perdida 7-9%); a vida do papel ganha este fator por cima do HORDE_LATE_35
## (luta mais longa, golpe normal). Chefes/elites fora (boss_probe / caçada única).
## `atk` (decisão do usuário 2026-11-23): os bots ficaram mais fortes (acessórios, lendários, cargas) e o 40-44 voltou a 3-10% de
## vida perdida (trivial em 7 de 10; alvo R8 do kharzun-fase3-plan: 14-20%). O ATK do papel ganha este fator (horde_stat "atk");
## elite entra (só ATK); chefe NUNCA; lacaios de chefe não têm stat_role. Vale também no 45+ (ACT3_LATE_45.atk compensa).
const HORDE_LATE_40_LEVEL := 40
const HORDE_LATE_40 := {"comum": {"hp": 4.4, "cooldown": 0.8, "atk": 1.8}, "bruto": {"hp": 1.3, "cooldown": 0.8, "atk": 2.0}, "elite": {"atk": 2.0}}

## Fator dos 35+ (HORDE_LATE_35) do papel: `key` = hp | startup | cooldown; 1.0 abaixo de HORDE_ATK_35_LEVEL ou sem entrada.
## No 40+ a mesma chave multiplica também HORDE_LATE_40 (vida e ritmo do golpe).
static func horde_late(role: String, key: String, level: int, fallback: float = 1.0) -> float:
	if level < HORDE_ATK_35_LEVEL:
		return fallback
	var v := float((HORDE_LATE_35.get(role, {}) as Dictionary).get(key, fallback))
	if level >= HORDE_LATE_40_LEVEL:
		v *= float((HORDE_LATE_40.get(role, {}) as Dictionary).get(key, 1.0))
	if level >= ACT3_LATE_45_LEVEL:          # Ato III (45+): vida de comum/bruto × ACT3_LATE_45 (fim do arquivo)
		v *= float((ACT3_LATE_45.get(role, {}) as Dictionary).get(key, 1.0))
	return v

## F2: um atributo de monstro da Horda. `stat` = hp | atk | def | mdef; `mods` = mod_unidade (só hp/atk; 1.0 se faltar).
static func horde_stat(role: String, stat: String, level: int, mods: Dictionary = {}) -> float:
	var base: float = float(HORDE_ANCHOR30[role][stat])
	var dl := float(level - 30)
	match stat:
		"hp":
			return base * (1.0 + HORDE_K_HP * dl) * float(mods.get("hp", 1.0)) * horde_late(role, "hp", level)
		"atk":
			var late: float = float(HORDE_ATK_35.get(role, 1.0)) if level >= HORDE_ATK_35_LEVEL else 1.0
			return base * (1.0 + HORDE_K_ATK * dl) * float(mods.get("atk", 1.0)) * late * horde_late(role, "atk", level)   # 45+: ACT3_LATE_45.atk
		"def":                             # Ato IV: placa (×1,5) e nó frágil (×0,5) pelo mod "def"
			return (base + (HORDE_D_DEF_COMMON if role == "comum" else HORDE_D_DEF) * dl) * float(mods.get("def", 1.0))
		_:
			return base + (HORDE_D_DEF_COMMON if role == "comum" else HORDE_D_DEF) * dl
const PATROL_PACE := 0.45              # líder em ronda anda devagar (a escolta acompanha)
## Aparência (design/gdd/aparencia-ampliada.md §3.3/§3.5/§7): controle de tom das cores e pele de fantasia dos bots.
const LOOK_SHADE_STEP := 0.08          # luminosidade (HSL) por passo do tom; faixa segura 0,05-0,12
const LOOK_SHADE_STEPS := 3            # passos para cada lado (-3..+3)
const LOOK_BOT_FANTASY_SKIN := 0.08    # chance de bot sortear pele de fantasia (senão natural)
const LOOK_BOT_SHADE_STEPS := 1        # bots sorteiam o tom em -1..+1
const START_PRESET_COINS := 999        # começo rápido (modo debug da criação): Moedas Lendárias para comprar o conjunto lendário
const LEGEND_COIN_PRICE := 500         # Relicária vende uma Moeda Lendária por isto em ouro
const SKILL_RESET_NPCS := ["elder", "high_priest"]   # quem reseta a árvore (Ancião Ravi; Alta Sacerdotisa no Bastião)
const SKILL_RESET_NPC := "elder"       # quem reseta a árvore de skills (Ancião Ravi, praça de Aldara)
const LEG_CAST_ICD := 1.0              # arma lendária que lança magia ao acertar: no máximo uma a cada isto (habilidade em área não dispara 10)
const SIGNATURE_BASIC_PCT := 10.0      # % no acerto do básico...
const SIGNATURE_BASIC_PER5 := 1.0      # ... +isto a cada 5 níveis
const SIGNATURE_SKILL_PCT := 6.0       # % por acerto de skill
const SIGNATURE_ICD := 1.5             # s entre disparos do mesmo personagem
const SIGNATURE_POWER := 0.6           # poder da magia disparada (x o da skill)
const SIGNATURE_BASIC_TRIM := 0.94     # o básico perde isto para o DPS total ficar parecido
const RAID_POWER := 1.5                 # invasores: HP/ATK/MATK x isto (centro do 2º mapa)
## Força da investida só neste mapa (vida/ATK/MATK dos invasores x isto, sobre RAID_POWER); comuns do campo não mudam.
## Kharzun (usuário 2026-11-13): o elenco 40+ ficou mais forte; a leva sem bots voltou a ~9/10 repelidas.
const RAID_MAP_POWER := {"field_kharzun": 0.85, "city_port": 1.2, "field_forest": 1.2}   # Posto: leva dividida em escalões (elf-siege-posto) precisa de corpo
## Vida a mais só (x, sobre RAID_MAP_POWER): invasor que aguenta aventureiro de nível 30+ sem bater mais na guarnição.
const RAID_MAP_HP := {"city_port": 1.4}
const RAID_SMART := 1.5                 # invasores: alcance de aggro x isto e skills isto vezes mais seguidas
const RAID_FLEE_HP := 0.25              # invasor sozinho abaixo disto recua para se juntar à leva
const CRYSTAL_ARRIVE := 2.4             # m na frente do cristal onde o G/renascer deixa você
const CRYSTAL_TRAVEL_NEAR := 8.0        # m do Cristal de Retorno para abrir a viagem (PortalSystem.crystal_travel)
const RECALL_NEAR := 12.0               # já está a isto do ponto de retorno: G não faz nada
const SUMMON_ASSIST_RANGE := 13.0       # invocação ajuda contra monstros a até isto do dono
const SUMMON_LEASH := 18.0              # m do dono: mais longe larga a briga e volta
const SUMMON_TELEPORT := 36.0           # m do dono: invocação mais longe que isto (presa, perdida) aparece ao lado dele
const SUMMON_RETHINK := 0.4             # s entre reescolhas de alvo da invocação
const PET_COMMAND_FOCUS := 4.0          # s que o companheiro segura o alvo mandado pelo dono
const SUMMON_ATK_REF := 12.0
const SUMMON_ATK_MIN := 0.6
const SUMMON_ATK_MAX := 2.5
## Ascensões (Ato II, GDD ato2-horda R6): nível mínimo; a missão `hx_asc_<classe>` libera (ProgressionSystem.has_ascension).
const ASC_MAX_LEVEL := 60                # teto da ascensão (Ato V, decisão do usuário 2026-12-03: opção A; pontos até aqui)
const ASC_ACT2_MAX_LEVEL := 45           # fim do Ato II: 3 pontos por nível até aqui e fim da curva F5 (asc_level_mult)
const ASC_POINTS_PER_LEVEL_LATE := 2      # pontos de ascensão por nível do 46 ao ASC_MAX_LEVEL (66 no 60 com a missão)
const ASC5_QUEST_POINTS := 3              # missão opcional hx5_asc_<classe> (WP10; ainda não existe: só a constante)
## Teia e barra de ascensão (R6, decisão do autor 2026-11-11): pontos próprios por nível do ASC_LEVEL ao ASC_MAX_LEVEL
## (inclusive) + bônus da missão hx_asc_<classe>; a barra ganha ASC_SLOTS vagas (7, 8, 9, 0) só para skills de ascensão.
## Orçamento no 35: 3 + 3 = 6 pontos (uma skill com entrada e 4 de maestria); no 45: 33 + 3 = 36.
const ASC_POINTS_PER_LEVEL := 3
const ASC_QUEST_POINTS := 3
const ASC_SLOTS := 4
const ASC_WEB_ENTRY_ATTR := 8             # atributo da build no nó de entrada de cada skill da teia de ascensão
## Supremas do nível 40 (GDD design/gdd/ultimates-lv40.md; UltimateSystem). Libera no ULT_LEVEL com a ascensão; a Carga
## Suprema (0..ULT_MAX) enche lutando e a Suprema da build principal sai na tecla R com ela cheia.
## 2026-11-19 (usuário: "diminua pela metade os requisitos"): ganhos, gotejar, teto de ritmo e teto por golpe x2, intervalo
## depois de soltar e espera do bot pela metade: a carga enche em ~25-30 s de luta de chefe em grupo (era ~53 s).
const ULT_LEVEL := 40
const ULT_MAX := 100.0
const ULT_GAIN_PER_POWER := 2.8          # pts por 1,0 de poder causado (antes de DEF/crítico)
const ULT_GAIN_HEAL := 2.0               # pts por "cura de poder 1,0" efetiva (régua: ATK mágico × cura do próprio lançador)
const ULT_GAIN_TAKEN := 0.8              # pts por 1% da vida máx. recebido (depois da DEF, antes de bloqueio/escudo/cúpula)
const ULT_TAKEN_HIT_CAP := 8.0           # teto por golpe recebido (antes do peso do papel)
const ULT_TRICKLE := 1.0               # pts/s enquanto em combate
const ULT_DOT_MULT := 0.6                # pulso de dano no tempo × isto
const ULT_SUMMON_MULT := 0.8             # dano das suas invocações × isto
const ULT_AOE_TARGETS := 3               # alvos que contam por ação (golpe/lançamento)
## Teto de ritmo (calibragem 2026-11-19, boss_probe --ult): dano/cura/apanhar enchem no máximo ULT_RATE_CAP pts/s, com
## um estoque de ULT_RATE_BURST para picos (abertura, golpe grande). Sem o teto, poder/s variava 1,5-10 pts/s entre as
## 24 builds (Raio 10, Sacerdote 1,5): com ele quem faz o papel enche em ~(ULT_MAX - BURST)/(CAP + TRICKLE) s.
const ULT_RATE_CAP := 2.6
const ULT_RATE_BURST := 20.0
## papel (ProgressionSystem.role_of) -> [dano, cura, apanhar]
const ULT_ROLE_WEIGHTS := {"tank": [0.6, 0.5, 1.6], "healer": [0.9, 1.7, 0.6], "dps": [1.0, 0.5, 0.5], "caster": [1.0, 0.5, 0.5], "ranged": [1.0, 0.5, 0.5]}
const ULT_COMBAT_WINDOW := 3.0           # s depois do último golpe/cura em que ainda está "em combate" (gotejar)
const ULT_DECAY_DELAY := 6.0             # s fora de combate antes de esvaziar
const ULT_DECAY_RATE := 8.0              # pts/s esvaziando
const ULT_MIN_GAP := 10.0                # s depois de soltar em que nada enche
const ULT_REFRESH_S := 1.0               # s entre reconferir liberação/papel (cache por entidade)
const ULT_CAST_SLOT := 100               # current_skill_slot de uma Suprema em andamento (não é vaga da barra)
## Bots (ramo da Suprema no BotBrain; UltimateSystem.bot_release)
const BOT_ULT_PACK := 3                  # inimigos na área para soltar "boss" sem chefe
const BOT_ULT_SAVE_ALLIES := 2           # aliados feridos na área para soltar "save"
const BOT_ULT_SAVE_HP := 55.0            # % de vida que conta como ferido
const BOT_ULT_TANK_HP := 35.0            # tanque do grupo abaixo disto: "save" solta
const BOT_ULT_SELF_HP := 40.0            # "self": a própria vida abaixo disto
const BOT_ULT_HOLD := 10.0               # bot do grupo do jogador segura a carga cheia esperando chefe
const BOT_ULT_STAGGER := 3.0             # dois bots do mesmo grupo não soltam "boss" a menos disto
const BOT_ULT_AREA := 8.0                # m: área que o bot considera para bando/aliados quando a skill não diz
const BOT_ULT_KEEP_HP := 35.0            # % de vida: acima disto o bot não dá dash na própria Suprema em andamento (mira, canal, saltos; o dash a cortaria)
## Mecânicas das Supremas (seção 9 do GDD). Números por Suprema: ULT_NUMBERS[<id>] (texto e catálogo leem daqui).
const STORM_WALK_TRIES := 3              # meteoro em ponto não andável: sorteia de novo até isto, senão pula
const HOP_GAP := 0.3                     # m entre quem salta (hop_strikes) e o alvo ao reaparecer
const INTERCEPT_BUFF := "intercept"      # buff da Proteção no paladino
const DOT_AMP_KIND := "dot_amp"          # debuff que multiplica os danos no tempo de um lançador no alvo
const ULT_SCALE_TIME := 0.3             # s da transição do boneco maior (Avatar da Fé, Colosso Primevo; EntityView)
const ULT_HOLD_S := 0.1                 # s que a Suprema segura a pose do impacto (6 quadros a 60 Hz; faixa 4-8). Só desenho (EntityView)
const WOUND_HOLD_RANGE := 30.0           # m: o Festim de Sangue segura as feridas do berserker nos inimigos até esta distância
## Força-alvo das Supremas de dano em alvo único (poder somado na duração ÷ golpe de poder 1,0; decisão do usuário 2026-11-19:
## +60% sobre o orçamento antigo de 10-14, ~1 por luta de chefe). Medida por _check_ultimate_b2_power (SimEntity.ult_dealt).
const ULT_POWER_BAND := [16.0, 22.0]
## Supremas de dano + utilidade: só a parte de dano, com faixa própria (giro, implosão, árvore que também cura)
const ULT_POWER_PART := {"nec_ult_soul_reaping": [7.0, 14.0], "nec_ult_void_eclipse": [7.0, 16.0]}
## Recalibragem +60% (decisão do usuário 2026-11-19; medido por _check_ultimate_b2_power, ef = poder em alvo único): Chuva 0,8/6->0,8/6,8
## (15->~20; a queimadura agora conta), Juízo 12->15,5 (~19), Martelos 0,42->0,73 (~20), Festim aspd 35->45, sangria 30->100, fecho 3->7 (~20),
## Veredito 5->11,5 (~18), Sete Ventos 1,3->2,7 (~19), Sol 2,5/0,55->4,0/1,4 (~19), Lua Rubra 1,3/4->0,8/2,5 (o lobo já dava ~25: CORTADA, ~18),
## Coração 1,5/0,9->2,0/1,2 (~17), Disparo 10->17 (~19), Lança 0,6/3,0/20->0,84/4,2/28 (~18), Toxina 3/2->6,5/3,8 (~18), Duelo fecho 1,25->0,9 x
## contador do Duelo (~21), Frota 1,6->2,0 (~19), Inverno 1,1->1,7 (~18), Olho 0,36->0,55 (~19), Ceifa 6,5->10,4 (giro ~10), Eclipse 4->7 (~9).
const ULT_NUMBERS := {
	# Elementalista Fogo: Chuva de Meteoros (presa no ponto do lançamento; decisão do usuário 2026-11-19)
	"ele_ult_meteor_rain": {"duration": 10.0, "every": 0.5, "radius": 8.0, "strike_radius": 2.0, "power": 0.8, "bias": 0.7,
		"warn": 0.3, "burn_dps": 6.8, "burn_time": 3.0},
	# --- onda B1: Paladino, Berserker, Bispo, Druida (GDD §3.5 1-12) ---
	# Paladino Guardião: Bastião da Aurora (provoca, escudo, Juramento cheio + Proteção)
	"pal_ult_dawn_bastion": {"radius": 8.0, "taunt": 4.0, "shield_pct": 35.0, "duration": 8.0, "pct": 30.0, "stop_below": 25.0},
	# Paladino Cruzado: Juízo da Alvorada (salto + 3 golpes 3,0/3,0/6,0; o último crítico e atordoa)
	"pal_ult_dawn_judgement": {"range": 8.0, "radius": 3.5, "power": 15.5, "weights": [0.25, 0.25, 0.5], "stun": 1.0, "iframe": 0.3},
	# Paladino Templário: Céu de Martelos (orbit no relógio de AURA_TICK 0,5 s: 0,73 x 20 passadas ~ 14,6 + Penitência num alvo parado)
	"pal_ult_hammer_sky": {"duration": 10.0, "radius": 4.0, "count": 8, "power": 0.73, "every": 0.5, "penance_pct": 15.0, "penance_time": 6.0},
	# Berserker Carniceiro: Festim de Sangue (fecha com a Sangria gigante, skill ber_ult_blood_feast_end)
	"ber_ult_blood_feast": {"duration": 10.0, "aspd_pct": 45.0, "lifesteal": 10.0, "bleed_dps": 100.0, "end_radius": 4.5, "end_power": 7.0,
		"end_heal_pct": 6.0, "end_heal_max": 5},
	# Berserker Executor: Veredito do Carrasco (2026-12-09, pedido do jogador: salta no ponto mirado, sem precisar de rachadura)
	# Salta até o cursor (`range` m, intocável no ar `iframe` s) e o pouso bate `power` em `land_radius` m; `delay` s depois desce
	# `count` golpes de `strike_power` saltando entre os inimigos a `radius` m do pouso (intocável, golpe `land` s depois de cada
	# salto). Rachadura vira bônus: cada golpe da sequência gasta as cargas do alvo (+SUNDER_CONSUME por carga, rachados primeiro);
	# abaixo de `below` da vida o pouso e os golpes valem x exec_mult (chefe x boss_mult). Conta: alvo único 10 + 4 x 1,8 = 17,2
	# (18,1 com 5 cargas; ~19-20 medido com crítico, ULT_POWER), perto dos 17,3 do golpe antigo com 5 cargas; bando de 8 no pouso
	# ~88 (antes 92-138 com os 8 rachados). Com 11 de pouso a medida dava 21,9, no teto da faixa 16-22.
	"ber_ult_headsman_verdict": {"range": 11.0, "land_radius": 4.0, "power": 10.0, "iframe": 0.35, "delay": 0.3, "radius": 6.0, "count": 4,
		"every": 0.4, "land": 0.2, "strike_power": 1.8, "below": 0.3, "exec_mult": 1.5, "boss_mult": 1.25},
	# Berserker Punhos: Sete Ventos (hop_strikes intocável, Fúria cheia no fim)
	"ber_ult_seven_winds": {"range": 8.0, "count": 7, "every": 0.2, "radius": 8.0, "power": 2.7, "fury": 5},
	# Bispo Sacerdote: Cúpula da Graça (cúpula parada; não soma com a Barreira Sagrada: vale a maior)
	"bis_ult_grace_dome": {"range": 9.0, "radius": 7.0, "duration": 8.0, "dr": 50.0, "heal": 1.5},
	# Bispo Iluminado: Sol do Julgamento (impacto + chão aceso; 30% do dano cura o aliado mais ferido)
	"bis_ult_judgement_sun": {"range": 10.0, "radius": 4.5, "power": 4.0, "stun": 1.0, "duration": 7.0, "pulse": 0.5, "pulse_power": 1.4, "mend": 0.3},
	# Bispo Clérigo de Batalha: Avatar da Fé (martelo + cura do grupo + 12 s de Avatar, boneco x1,25)
	"bis_ult_faith_avatar": {"radius": 3.5, "power": 3.0, "heal_radius": 8.0, "heal": 1.0, "duration": 12.0, "atk_pct": 30.0, "def_pct": 25.0,
		"cc_resist_pct": 50.0, "mend_pct": 40.0, "scale": 1.25},
	# Druida Urso: Colosso Primevo (vira urso; urso x1,5; +50% HP que entra cheio; ao acabar mantém a % de vida)
	"dru_ult_primal_colossus": {"radius": 8.0, "taunt": 4.0, "duration": 15.0, "hp_pct": 50.0, "def_pct": 40.0, "atk_pct": 30.0, "threat_pct": 100.0,
		"cc_resist_pct": 50.0, "scale": 1.5},
	# Druida Lobo: Garras da Lua Rubra (hop_strikes a cada 0,8 s; prefere quem não sangra)
	# 2026-11-23 (C5): poder 0,8 -> 1,15. O bot Lobo vestia pano (bug do _gear_scan) e o golpe de comparação saía fraco; de couro
	# a medida caiu para 13,3 (faixa 16-22).
	"dru_ult_blood_moon": {"count": 10, "every": 0.8, "radius": 10.0, "power": 1.15, "iframe": 0.15, "bleed_dps": 2.5, "bleed_time": 4.0},
	# Druida Xamã: Coração do Bosque Ancião (zona parada e intocável: Fogo Lunar em até 3 a 10 m + cura a 6 m)
	"dru_ult_elder_heart": {"range": 9.0, "radius": 6.0, "power": 2.0, "root": 2.0, "duration": 12.0, "pulse": 1.5, "foe_radius": 10.0, "foe_max": 3,
		"foe_power": 1.2, "heal": 0.35, "dot_dps": 5.0, "dot_time": 4.0},
	# --- Onda B2 (GDD ultimates-lv40 §3.5 13-24): Ranger, Assassino, Elementalista Gelo/Raio, Necromante ---
	# Calibragem 2026-11-19 (_check_ultimate_b2_power, poder efetivo em alvo único; régua Chuva de Meteoros = 15): Lança 0,7/3,5 -> 0,6/3,0
	# (15,8), Toxina 2,0/1,5 -> 3,0/2,0 (8,4), Inverno 0,9 -> 1,1 (8,8), Olho 0,5 -> 0,36 (19,9), Ceifa 4,5 -> 6,5 (o giro saía 3,7: o Ceifador tem BUILD_POWER baixo) e Eclipse 3,0 -> 4,0 (o giro/a
	# implosão; o resto delas é buff/utilidade).
	# Ranger Caçador: Laço Selvagem (revive o lince; 2º lince espiritual com spirit_mult da força)
	"ran_ult_wild_bond": {"duration": 12.0, "atk_pct": 35.0, "pet_cc_resist": 50.0, "pet_grow": 1.4, "spirit_mult": 0.7},
	# Ranger Atirador: Disparo do Fim (mira longa: exceção ao teto de 0,3 s; 1º alvo power, os outros power × rest)
	"ran_ult_end_shot": {"aim": 1.2, "range": 30.0, "power": 17.0, "rest": 0.6, "push": 2.0, "speed": 60.0, "width": 0.7},
	# Ranger Lanceiro: Lança Incansável (canal de estocadas em linha; no fim arremessa a lança)
	"ran_ult_endless_lance": {"channel": 2.4, "ticks": 12, "power": 0.84, "length": 6.0, "width": 1.5, "bleed_atk_pct": 28.0,
		"bleed_time": 4.0, "throw_power": 4.2, "throw_range": 12.0, "throw_root": 1.5, "throw_speed": 32.0},
	# Assassino Lâminas: Toxina Real (dot_amp: seus venenos ×mult; no fim detonam e se espalham)
	"ass_ult_royal_toxin": {"power": 6.5, "range": 3.0, "duration": 8.0, "mult": 2.0, "detonate": 3.8, "spread": 4.0},
	# Assassino Duelista: Duelo Supremo (guarda longa; fim = Golpe de Mestre com Ímpeto cheio × end_power × (1 + duel_per × contador do
	# Duelo); aparo +gain, golpe seu +hit_gain até hit_cap golpes, teto duel_cap: decisão do usuário 2026-11-19)
	"ass_ult_grand_duel": {"duration": 6.0, "arc": 140.0, "gain": 2, "gap": 0.5, "crit": 20.0, "end_power": 0.9,
		"hit_gain": 1, "hit_cap": 8, "duel_cap": 10, "duel_per": 0.06},
	# Assassino Corsário: Chamado da Frota (balas avisadas em areia; Bravata cheia)
	"ass_ult_fleet_call": {"duration": 6.0, "shots": 14, "radius": 6.0, "strike_radius": 2.0, "bias": 0.6, "warn": 0.4,
		"power": 2.0, "push": 1.0, "range": 12.0},
	# Elementalista Gelo: Inverno Eterno (pulsos ancorados; lentidão que acumula; congela no 3º pulso, uma vez por alvo)
	"ele_ult_eternal_winter": {"duration": 8.0, "every": 1.0, "radius": 6.0, "power": 1.7, "slow_step": 15.0, "slow_max": 45.0,
		"slow_time": 1.5, "freeze_hits": 3, "freeze": 2.0, "range": 9.0},
	# Elementalista Raio: Olho da Tempestade (segue o mago; raio em cadeia; +velocidade; zera o Passo Relampejante)
	"ele_ult_storm_eye": {"duration": 10.0, "every": 0.4, "radius": 9.0, "strike_radius": 1.2, "power": 0.55, "fresh": 0.8,
		"chain": 2, "chain_radius": 4.0, "falloff": 0.6, "stun_pct": 10.0, "stun": 0.4, "speed_pct": 25.0},
	# Necromante Invocador: Maré dos Mortos (esqueletos fora do limite que explodem ao sumir)
	"nec_ult_tide_of_dead": {"count": 6, "duration": 20.0, "buff_time": 15.0, "matk_pct": 40.0, "summon_aspd": 25.0,
		"blast_radius": 3.0, "blast_power": 1.0},
	# Necromante Ceifador: Ceifa das Almas (giro + cura por atingido + buff; Demoníaca ×demon, Fantasma avança)
	"nec_ult_soul_reaping": {"radius": 6.0, "power": 10.4, "heal_pct": 6.0, "heal_max": 5, "buff_time": 8.0, "atk_pct": 25.0,
		"matk_pct": 25.0, "lifesteal": 20.0, "demon": 1.2, "phantom_dash": 3.0},
	# Necromante Sombras: Eclipse do Vazio (disco: lentidão, cópia das maldições, dots ×amp; implosão no fim)
	"nec_ult_void_eclipse": {"duration": 8.0, "every": 0.5, "radius": 5.0, "slow": 40.0, "amp": 1.5, "power": 7.0, "range": 10.0,
		"curse_radius": 10.0},
}
## Elemental que evolui (Elementalista ascendido; GDD ato2-horda F6). ElementalSystem.
const ELEM_XP_RADIUS := 13.0             # m do mago: abate que dá XP aqui dentro alimenta o elemental (= SUMMON_ASSIST_RANGE)
const ELEM_XP_MAX := 400                 # teto do elem_xp
const ELEM_STAGE_XP := [0, 120, 400]     # Básico, Maior, Ancestral (acumulado)
const ELEM_STAGE_LEVEL := [0, 35, 40]    # nível do mago para o estágio (Ancestral só aos 40)
const ELEM_STAGE_FLAG := ["", "", "elem_ancestral"]     # portão da teia de ascensão por estágio (AscensionCatalog.NODES)
## HP/ATK/área por estágio; o ATK do estágio vale DEPOIS do limite SUMMON_ATK_MAX (senão some no 35+)
const ELEM_STAGE_MULT := [{"hp": 1.0, "atk": 1.0, "area": 1.0}, {"hp": 1.6, "atk": 1.2, "area": 1.15}, {"hp": 2.4, "atk": 2.0, "area": 1.3}]
const ELEM_STAGE_SCALE := [1.0, 1.25, 1.5]   # tamanho do corpo por estágio (só visual)
const ELEM_SWAP_CD := 20.0               # s: troca de forma (mantém estágio e % de vida); também a volta depois de morrer
const ELEM_DEATH_LOSS := 0.10            # parte do elem_xp perdida quando o elemental morre (o estágio nunca cai) (H)
const ELEM_SUMMON_MP := 30.0             # MP para chamar o elemental sem skill de invocação (Comando Elemental, quadro do HUD)
const ELEM_THINK := 0.25                # s entre pulsos do modo do elemental (por mapa)
const ELEM_FOCUS_HOLD := 1.0             # s que o elemental (modo atacar) segura o alvo do mago
const ELEM_PROTECT_TAUNT := 2.0          # s de provocação no que bate no mago (modo proteger)
const ELEM_PROTECT_DEF_PCT := 50.0       # +% DEF/MDEF do elemental no modo proteger
const ELEM_SUPPORT_EVERY := 3.0          # s entre pulsos do modo apoiar
const ELEM_SUPPORT_RANGE := 12.0         # m do elemental: o grupo que recebe o apoio
## apoio por forma (x ELEM_SUPPORT_STAGE do estágio): fogo = ataque, gelo = escudo (% do HP), raio = velocidade
const ELEM_SUPPORT := {"fire": {"atk_pct": 6.0, "matk_pct": 6.0}, "frost": {"shield_pct_hp": 4.0}, "storm": {"speed_pct": 8.0, "aspd_pct": 6.0}}
const ELEM_SUPPORT_STAGE := [1.0, 1.4, 2.0]
## Fusão (8 s): MATK do mago e o bônus do elemento da forma do elemental (x ELEM_SUPPORT_STAGE do estágio) (H)
const ELEM_FUSION_MATK_PCT := 8.0
const ELEM_FUSION_ELEMENT_PCT := 8.0
const ELEM_FUSION_TIME := 8.0
## Efeito que o golpe da Fusão leva, pela forma do elemental
const ELEM_FUSION_HIT := {"fire": {"dot": {"dps": 10, "duration": 4, "fire": true}}, "frost": {"slow": {"pct": 45, "duration": 3}}, "storm": {"stun": {"duration": 0.5}}}
## Peso F5 da Fusão por forma do elemental (golpe e buff): a mesma Fusão rende mais no raio (magia rápida, lutas curtas) que
## no gelo. boss_probe --tank_lock 2026-11-11 com peso 1,0 nas três: gelo x1,09, fogo x1,11, raio x1,19-1,20.
const ELEM_FUSION_FORM := {"fire": 0.85, "frost": 1.0, "storm": 0.4}
## Refino do 40 por elemento (Salamandra / Golem de Gelo / Silfo; portões elem_refine_<forma> da teia): o elemental NAQUELA forma
const ELEM_FORM_REFINE := {"atk": 0.15, "hp": 0.15}
const ELEM_FORM_REFINE_FLAG := "elem_refine_"        # + forma (fire, frost, storm)
## Ifrit (Ancestral de fogo) explode ao morrer: raio e poder (x MATK do elemental)
const ELEM_IFRIT_BLAST_RADIUS := 4.0
const ELEM_IFRIT_BLAST_POWER := 2.0
## Montaria (H): só fora de combate; atacar, usar skill, dash, bloquear ou levar dano desmonta
const MOUNT_SPEED_MULT := 1.7
const MOUNT_COMBAT_LOCK := 3.0            # s de "em combate" depois do último golpe/dano (bots não montam nisso; o jogador pode)
const MOUNT_CAST_TIME := 1.5              # s de conjuração para montar (H); dá para andar; agir ou levar golpe interrompe
const BOT_MOUNT_CHANCE := 0.04            # por pensamento, bot andando fora de combate monta
## Tipos de montaria (por personagem, `SimEntity.mount_kind`, salvo). Todas com a MESMA velocidade (Kharzun D5:
## o lobo atroz é visual, não poder). `quest` = missão que libera ("" = desde o começo); quem a entrega já sai montando
## o bicho novo e troca no tratador (MOUNT_KEEPER_NPCS). Modelo e pelagem: EntityView.MOUNT_LOOKS.
## `mvp` = Chefe de Mundo que dá o tipo (mvp-premios.md §3.4; MvpSystem): liberado pela coleção `mount_cosmetics`, não por missão.
const MOUNT_KINDS := {"horse": {"name": "Cavalo", "quest": "", "mvp": ""}, "dire_wolf": {"name": "Lobo Atroz", "quest": "hx_ov_hatch", "mvp": ""},
	"war_boar": {"name": "Javali de Guerra", "quest": "", "mvp": "ancestral_boar"},
	"forest_elk": {"name": "Alce do Bosque", "quest": "", "mvp": "ancient_elk"},
	"ruins_lizard": {"name": "Lagarto das Ruínas", "quest": "", "mvp": "ruins_basilisk"},
	"armored_rhino": {"name": "Rinoceronte Couraçado", "quest": "", "mvp": "war_rhino"},
	"iron_wolf": {"name": "Lobo de Ferro Couraçado", "quest": "", "mvp": "iron_wolf_king"},
	"porcelain_stag": {"name": "Gamo de Porcelana", "quest": "", "mvp": "porcelain_stag"},
	"bronze_steed": {"name": "Corcel de Bronze", "quest": "hx5_throne", "mvp": ""},     # Ato V (§15 #2, D13 b): 1ª vitória na raide do Trono Rubro
	"mirror_stag": {"name": "Cervo de Espelhos", "quest": "hx3_raid_echo", "mvp": ""},
	"amber_scarab": {"name": "Escaravelho de Âmbar", "quest": "hx4_raid_heart", "mvp": ""},     # Ato IV (2026-12-08): 3ª missão da Coletora na raide do Coração do Coro
	"ember_lion": {"name": "Leão de Brasa", "quest": "hx5_raid_throne", "mvp": ""},
	"black_mirror_stag": {"name": "Cervo de Vidro Negro", "quest": "", "mvp": "", "raid": "rift_heart"},
	"coral_scarab": {"name": "Escaravelho de Coral", "quest": "", "mvp": "", "raid": "hive_heart"},
	"veiled_ash_lion": {"name": "Leão de Cinza Velada", "quest": "", "mvp": "", "raid": "throne_heart"},     # M6 R3 (R-N3): 1ª vitória Heroica do Trono Rubro; recolor do ember_lion
	"concord_steed": {"name": "Corcel da Concórdia", "quest": "", "mvp": "", "ladder": true},
	"arena_steed": {"name": "Corcel da Arena", "quest": "", "mvp": "", "pvp": true},
	"frost_wyrmling": {"name": "Wyrm-Filhote de Geada", "quest": "tdg_frost_q3", "mvp": ""}}     # M6 (Escada Completa, P7 a): as 3 Heroicas vencidas; recolor do bronze_steed     # M5 (R-N3): 1ª vitória Heroica do final da R1; recolor do mirror_stag     # Ato V (2026-12-08): 3ª missão do Desertor na raide do Trono Rubro     # Ato III (2026-12-08): 3ª missão da Vigia na raide do Coração do Jardim     # Ato V (§15 #2, D13 b): 1ª vitória na raide do Trono Rubro
## Cores por tipo (índice 0 = pelagem padrão; cavalo/lobo: todas livres; tipo de MVP: a 0 vem com o tipo, as outras são prêmio)
const MOUNT_DYES := {
	"horse": [Color(0.55, 0.38, 0.24), Color(0.25, 0.18, 0.14), Color(0.9, 0.88, 0.84), Color(0.7, 0.45, 0.25), Color(0.5, 0.5, 0.52), Color(0.85, 0.7, 0.45), Color(0.36, 0.46, 0.5)],     # o 7º (= THEME_DG_DYE_COLOR) = Barco-Espectro, travado até o secreto da Viúva de Breu
	"dire_wolf": [Color(0.56, 0.56, 0.6), Color(0.68, 0.67, 0.66), Color(0.36, 0.36, 0.4), Color(0.82, 0.83, 0.86), Color(0.6, 0.57, 0.53)],
	"war_boar": [Color(0.45, 0.3, 0.2), Color(0.28, 0.2, 0.15), Color(0.62, 0.46, 0.3), Color(0.5, 0.36, 0.34)],
	"forest_elk": [Color(0.55, 0.4, 0.26), Color(0.4, 0.3, 0.2), Color(0.72, 0.6, 0.44), Color(0.5, 0.62, 0.66)],
	"ruins_lizard": [Color(0.42, 0.52, 0.32), Color(0.56, 0.5, 0.36), Color(0.36, 0.42, 0.46), Color(0.6, 0.36, 0.26)],
	"armored_rhino": [Color(0.5, 0.48, 0.46), Color(0.38, 0.34, 0.3), Color(0.62, 0.56, 0.46), Color(0.34, 0.36, 0.42)],
	"iron_wolf": [Color(0.4, 0.4, 0.44), Color(0.28, 0.28, 0.32), Color(0.6, 0.6, 0.64), Color(0.5, 0.42, 0.34)],
	"porcelain_stag": [Color(0.94, 0.92, 0.88), Color(0.86, 0.8, 0.86), Color(0.8, 0.86, 0.92), Color(0.9, 0.84, 0.72)],
	"amber_scarab": [Color(0.36, 0.42, 0.3), Color(0.22, 0.25, 0.21), Color(0.52, 0.42, 0.24), Color(0.5, 0.52, 0.42)],     # quitina oliva (= GLB), quitina da noite, resina seca, líquen claro
	"ember_lion": [Color(0.27, 0.225, 0.21), Color(0.72, 0.68, 0.62), Color(0.4, 0.22, 0.26), Color(0.3, 0.4, 0.38)],     # fuligem (= GLB), cinza claro, vinho-ameixa, verdete
	"mirror_stag": [Color(0.34, 0.31, 0.5), Color(0.5, 0.3, 0.42), Color(0.24, 0.38, 0.46), Color(0.5, 0.5, 0.56)],     # espelho prata-violeta (= GLB), vinho-rosado, azul-noite, prata fosca (nada de marfim: é o do Gamo de Porcelana)
	"coral_scarab": [Color(0.62, 0.42, 0.38), Color(0.2, 0.2, 0.18), Color(0.7, 0.5, 0.32), Color(0.5, 0.36, 0.4)],     # M6 (R-N3): coral-cérebro fosco sobre quitina escura (= recolor do amber_scarab), quitina da noite, filete âmbar, coral murcho
	"black_mirror_stag": [Color(0.12, 0.12, 0.16), Color(0.2, 0.18, 0.26), Color(0.16, 0.2, 0.24), Color(0.3, 0.3, 0.34)],     # vidro negro (filete de ouro e lágrima dourada no modelo), noite-violeta, azul-fundo, grafite
	"bronze_steed": [Color(0.64, 0.54, 0.31), Color(0.48, 0.45, 0.3), Color(0.78, 0.66, 0.38), Color(0.46, 0.44, 0.42)],     # bronze/latão (amarelo, não marrom), velho (verdete), latão polido, cinza de brasa
	"veiled_ash_lion": [Color(0.7, 0.68, 0.64), Color(0.24, 0.22, 0.21), Color(0.78, 0.58, 0.32), Color(0.5, 0.48, 0.46)],     # M6 R3: cinza claro (crina de fuligem, brasa âmbar baixa no modelo), fuligem, âmbar baixo, cinza de vela
	"arena_steed": [Color(0.42, 0.3, 0.22), Color(0.6, 0.5, 0.3), Color(0.3, 0.2, 0.2), Color(0.55, 0.55, 0.5)],     # Arena PvP: bronze-couro (recolor do bronze_steed)
	"concord_steed": [Color(0.2, 0.36, 0.3), Color(0.72, 0.62, 0.36), Color(0.16, 0.26, 0.24), Color(0.4, 0.46, 0.4)],     # M6 Escada: jade escuro com latão (P7), latão, jade fundo, verdete
	"frost_wyrmling": [Color(0.72, 0.84, 0.92), Color(0.86, 0.9, 0.95), Color(0.46, 0.58, 0.7), Color(0.6, 0.66, 0.74)],     # Masmorras Temáticas (secreto do Mosteiro): gelo azulado (recolor do lagarto até o modelo próprio), neve, gelo fundo, ardósia
}
## Armaduras de montaria (só aparência; mvp-premios.md §9.1): estilo -> nome. Servem em todo tipo que tem os nós barding_<estilo>_*.
const MOUNT_BARDINGS := {"barding_iron": "Barda de Ferro", "barding_war_boar": "Barda do Javali", "barding_forest_elk": "Barda do Alce",
	"barding_ruins_lizard": "Barda das Ruínas", "barding_armored_rhino": "Barda do Rinoceronte", "barding_iron_wolf": "Barda do Rei de Ferro",
	"barding_porcelain_stag": "Barda de Porcelana"}
const MOUNT_DEFAULT := "horse"
## Raides por dentro (pedido do jogador 2026-12-08): a Corte (ecos dos monstros do ato, MonstersCatalog.RAID_COURTS) guarda o corredor
## até o chefe; quem guarda a entrada dá 3 repetíveis (ouro + materiais do lendário do ato; a 3ª libera a montaria da raide).
const RAID_COURT_MODS := {"hp": 1.5, "atk": 1.2}     # × os mods do monstro de origem (já com os do ato), no nível da raide
const RAID_COURT_LEVELS := {"rift_heart": 50, "hive_heart": 55, "throne_heart": 60}
const RAID_COURT_XP := 1.3                            # × XP do monstro de origem
const RAID_COURT_RESPAWN_S := 900.0                   # a Corte limpa fica limpa durante a tentativa (× SPAWN_RESPAWN_MULT)
const MOUNT_KEEPER_NPCS := ["kharzun_wolf_keeper", "concordia_mount_keeper"]     # quem troca a montaria (Tratadora de Lobos, acampamento de Kharzun; Cavalariço da Concórdia, Ato V)
## Combate Montado (ascensão do Paladino, GDD ato2-horda F8): montado ele bate e usa skills `mountable`
const MOUNT_FIGHT_CLASSES := ["paladin"]
const ARCANE_SKILL := "pal_arcane_mode"
const ARCANE_BUFF := "arcane_wings"
const MOUNT_FIGHT_SPEED_MULT := 1.3      # velocidade montado em combate (fora de combate MOUNT_SPEED_MULT)
const MOUNT_REACH_BONUS := 0.8            # m a mais no alcance do básico montado
const MOUNT_CHARGE_DIST := 11.2           # m da Carga Montada (DASH_DISTANCE × 3,5); para em parede/água
const MOUNT_CHARGE_POWER := 1.6           # (H) × ATK, atropela todos na linha
const MOUNT_CHARGE_CD := 14.0             # (H) s
const MOUNT_LANCE_MULT := 1.3             # Lança Pesada (Cruzado 40, portão pal_long_lance): alcance da Carga Montada
const MOUNT_LANCE_FLAG := "pal_long_lance"
const MOUNT_TRAMPLE := {"radius": 3.5, "power": 0.9, "cd": 8.0, "slow_pct": 30, "slow_time": 2.0}     # Pisotear (H)
const MOUNT_CC_IMMUNE := 2.0              # (H) s imune a controle depois de cair do cavalo (atordoar/prender/gancho)
## Modo Arcano (asas de luz, F9b): liga/desliga; gasta MP por segundo e desliga com MP 0
const ARCANE_MP_PER_S := 3.0              # (H) MP/s ligado
const ARCANE_REGEN_MULT := 0.5            # (H) regeneração de MP com as asas (a MP acaba de verdade quando as skills gastam)
## (H) bônus das asas (def_pct vale DEF e MDEF). GDD F9b propõe +12% de dano; com +12% a ascensão saía no zero ou abaixo
## (o Modo Arcano ocupa 1 das 6 vagas: sem bônus, -13% de tempo no Cavaleiro da Morte); +20% só devolve o empate. Ver relatório.
const ARCANE_WINGS := {"atk_pct": 24, "matk_pct": 24, "def_pct": 15}
const ARCANE_CD := 20.0                   # s de recarga ao desligar (ou quando a MP acaba)
const ARCANE_BURST := {"radius": 4.0, "power": 0.8, "push": 2.0}         # rajada de penas ao ligar (m, × ATK, m de empurrão)
const ARCANE_TOGGLE_CD := 1.0             # s mínimos entre ligar e poder desligar
## bots (BotBrain): Carga a esta distância do alvo (linha livre); Modo Arcano em chefe, desligam abaixo disto de MP
const BOT_CHARGE_MIN := 6.0
const BOT_CHARGE_MAX := 11.0
const BOT_ARCANE_OFF_MP := 0.2
const BOT_ARCANE_ON_MP := 0.5             # bot só liga as asas com pelo menos isto de MP
const MOUNT_CHARGE_SKILL := "pal_mounted_charge"
const MOUNT_TRAMPLE_SKILL := "pal_trample"
const BOT_MOUNT_FIGHT_RANGE := 14.0       # bot ascendido monta ao ver o alvo a até isto (campo aberto)
## Refinos do Paladino (portões da teia de ascensão, AscensionCatalog.NODES["paladin"]; GDD R6.1)
const ARCANE_GUARD_FLAG := "pal_wing_guard"       # Guardião 40, Asas com Bloqueio: as asas dão +bloqueio (só com escudo)
const ARCANE_GUARD_BLOCK := 10.0                  # +% de chance de bloqueio nas asas
const ARCANE_WARD_FLAG := "pal_wing_ward"         # Templário 40, Asas Protetoras
const ARCANE_WARD_MP_MULT := 0.5                  # o Modo Arcano gasta metade da MP por segundo
const ARCANE_WARD := {"id": "arcane_ward", "radius": 6.0, "dr_pct": 10}     # redução de dano no grupo a 6 m (aura, renova a cada AURA_TICK)
const MOUNT_WALL_FLAG := "pal_mounted_wall"       # Guardião 45, Muralha a Cavalo: provoca e bloqueia montado
const MOUNT_WALL_SKILLS := ["pal_taunt"]          # skills que passam a sair montadas com a Muralha a Cavalo
const MOUNT_BANNER_FLAG := "pal_banner"           # Templário 45, Estandarte
const MOUNT_BANNER_MULT := 1.5                    # montado: raio das auras de grupo × isto
## Otimização: mapa sem o jogador simula a cada N ticks (passo N vezes maior)
const AWAY_MAP_EVERY := 4
## Tela de carregamento entre mapas (design/gdd/desempenho-fps.md B4): teto do estado "chegando" do jogador
## (ninguém mira, nada pega, não age) se a apresentação não avisar o fim da tela (Sim.arrival_done).
const ARRIVAL_MAX_S := 5.0
## Mapas congelados (design/gdd/desempenho-fps.md, Parte C; TierSystem): só roda o mapa do jogador e as exceções.
const TIER_DEMOTE_S := 30.0          # s fora antes de congelar (ir e voltar pela mesma porta não congela)
const TIER_REFRESH_S := 5.0          # recálculo de quem roda (além da troca de mapa do jogador)
const TIER_THAW_MAX_S := 120.0       # o mapa avança no máximo isso ao descongelar (decisão do usuário: "só um pouco")
const TIER_PUMP_PER_REFRESH := 1     # bots trazidos de mapa congelado vizinho por recálculo, se o do jogador está abaixo do normal
## Densidade de monstros (multiplica os spawners exportados do Blender, sem mexer nas zonas)
const SPAWN_COUNT_MULT := 1.6            # campos e vale da cidade
const SPAWN_COUNT_MULT_DUNGEON := 2.0    # dungeons: salões cheios para grupo (laço em MapsCatalog sobre os spawners do JSON)
const RAID_TRASH_MULT := 1.0             # alas de raide (R1/R2/R3, Normal e Heroica): bandos como o mapa foi feito (decisão do usuário 2026-12-10;
                                         # sem SPAWN_COUNT_MULT_DUNGEON nem RIFT_SPAWN_MULT)
const SPAWN_RESPAWN_MULT := 0.75         # renasce mais rápido
## Mapa que precisa de mais gente (por cima do SPAWN_COUNT_MULT; o raio do spawner cresce √mult: mesma densidade, mais área).
## Praia dos Caranguejos x2 (2026-11-24, pedido do usuário: "o mapa é muito vazio").
## Mata dos Zumbidos x2 (2026-11-25, pedido do usuário: "duplicar o número de monstros" no mapa opcional dos ursos e vespas).
## Faixas 10-20 e 20-30 x2 (2026-11-30, pedido do usuário: "aumentar os monstros do segundo mapa e dos submapas de 10-20 e
## de 20-30"; decisão: x2, todos os mapas das duas faixas; Catacumbas 8-13 fora). Chefe único (count 1) continua único.
const SPAWN_MAP_MULT := {"field_crab_beach": 2.0, "field_hollow": 2.0,
	"field_forest": 2.0, "dg_pedreira": 2.0, "dg_pedreira_coracao": 2.0, "dg_ninho": 2.0, "field_marsh": 2.0, "dg_viveiro": 2.0,
	"field_grove": 2.0, "elf_city": 2.0, "dg_coracao": 2.0,
	"field_ruins": 2.0, "fort_ghoul": 2.0, "fort_bones": 2.0, "fort_frost": 2.0, "field_oaths": 2.0, "dg_cripta": 2.0,
	"dg_archive": 2.0, "dg_covil_dragao": 2.0, "lich_citadel": 2.0}
## Caçadas repetíveis geradas (QuestsCatalog.hunts)
const HUNT_COUNT := 10
## Repetível de nível baixo (2026-11-24, pedido do usuário): personagem mais de QUEST_LOW_LEVEL_GAP níveis acima do nível
## da repetível = "nível baixo" (rótulo cinza e vai para o fim das listas; QuestSystem.is_low_level/by_relevance).
const QUEST_LOW_LEVEL_GAP := 3
const HUNT_XP_MULT := 1.6                # XP da quest = XP do monstro × quantidade × isto
const HUNT_GOLD_PER_LEVEL := 6.0
## Necromancer: maldições e canalização
const CURSE_WEAKEN_CAP := 50.0            # % máximo de dano a menos causado por maldições somadas
## Elementalista: bônus de dano por elemento (fogo/gelo/raio), teto por elemento
const ELEMENT_CAP := 60.0
const SET_FAVOR_BASE := 5.0               # conjunto que favorece uma combinação: % do 2º elemento com 4 peças
const SET_FAVOR_PER_TIER := 1.5
## Assassino: esquiva, veneno na lâmina e golpe pelas costas
const EVASION_CAP := 45.0                 # % máximo de esquiva
## Esquiva passiva da AGI (decisão do autor, 2026-11-12): esquiva = REF_PCT × (AGI / REF)^EXP, AGI na escala antiga (atributo / ATTR_SCALE).
## Build toda em AGI aos 45 (~140) ~10%; força com AGI de passagem (~25-40) ~1-2%; Carniceiro (~78) ~4,7%. Linear (expoente 1) dava 5,5% ao
## Carniceiro com o mesmo topo: a curva leve segura quem só tem AGI de passagem. Soma com a do Assassino/fusão sob EVASION_CAP.
const EVASION_AGI_REF := 140.0            # AGI (escala antiga) de uma build toda em AGI no 45
const EVASION_AGI_REF_PCT := 10.0         # % de esquiva nessa AGI
const EVASION_AGI_EXP := 1.25             # curva: > 1 = pouca esquiva com pouca AGI
## Lanceiro (decisão do autor, 2026-11-16, opção B): esquiva própria da build, ganha na teia (não de graça no nível 1).
## A curva da AGI acima não muda; só o Lanceiro ganha isto, somado sob EVASION_CAP.
const LANCEIRO_EVASION_PCT := 5.0
## Notável-assinatura da build: o 1º notável do setor da build na teia (TreeCatalog._class_tree) troca o bônus sorteado por
## este (mantém o atributo do círculo e o sorteio da teia). {build: [nome, {stats}]}; stats só de Stats.STAT_KEYS.
const BUILD_WEB_NOTABLES := {
	"lanceiro": ["Passo do Caçador", {"evasion": LANCEIRO_EVASION_PCT}],
}
## Notáveis de papel da classe (playtest 2026-11-18: "o assassino tinha 500 de vida e o paladino 4k"). Classes que não
## são tanque ganham notáveis de SOBREVIVÊNCIA; tanques (Guardião, Urso) ganham notáveis de DANO. Cada grupo troca os
## notáveis da teia do 30 mais perto do início no(s) ramo(s) `branch` ("*" = qualquer, "" = Geral, lista = um deles) pelos da lista (mantém o atributo do círculo
## e o sorteio da teia; TreeCatalog._role_notables). `bots` = builds cujo bot vai buscá-los (ProgressionSystem.bot_spend,
## caminho até BOT_ROLE_NOTE_PATH nós). Alvo do usuário: rota completa de sobrevivência = +25-35% de HP efetivo (com o HP
## base maior das classes) contra antes; tools/tests/hp_probe.tscn mede. Stats só de Stats.STAT_KEYS.
const ROLE_NOTABLES := {
	"assassin": [{"kind": "survival", "branch": "*", "bots": ["laminas", "duelista", "corsario"], "list": [
		["Véu de Sombras", {"evasion": 3.0, "hp_pct": 3}], ["Sangue no Fio", {"crit_leech": 8, "hp_pct": 2}],
		["Couro Curtido", {"dr_pct": 3, "hp_pct": 3}], ["Instinto de Fuga", {"hp_pct": 4, "cc_resist_pct": 10}]]}],
	"ranger": [{"kind": "survival", "branch": "*", "bots": ["cacador", "atirador", "lanceiro"], "list": [
		["Pele de Mateiro", {"hp_pct": 4, "dr_pct": 2}], ["Flecha Pesada", {"hit_slow": 20, "hp_pct": 2}],
		["Distância Segura", {"evasion": 2.5, "hp_pct": 3}], ["Vigor da Trilha", {"hp_pct": 3, "dr_pct": 2}]]}],
	"elementalist": [{"kind": "survival", "branch": "*", "bots": ["fogo", "gelo", "raio"], "list": [
		["Barreira de Mana", {"mana_guard": 15, "hp_pct": 2}], ["Escudo Arcano", {"dr_pct": 4, "hp_pct": 3}],
		["Corpo Elemental", {"hp_pct": 5}], ["Mente Blindada", {"cc_resist_pct": 15, "hp_pct": 2, "mp_pct": 5}]]}],
	"necromancer": [{"kind": "survival", "branch": "*", "bots": ["invocador", "ceifador", "pestilento"], "list": [
		["Armadura de Ossos", {"dr_pct": 4, "hp_pct": 2}], ["Dreno Sombrio", {"lifesteal": 3, "hp_pct": 2}],
		["Carne Morta", {"hp_pct": 5}], ["Pacto de Sangue", {"hp_pct": 3, "heal_taken_pct": 10}]]}],
	"berserker": [{"kind": "survival", "branch": "*", "bots": ["carniceiro", "executor", "punhos"], "list": [
		["Sede na Beira", {"low_leech": 6, "hp_pct": 3}], ["Couro de Batalha", {"dr_pct": 3, "hp_pct": 3}],
		["Sangue Quente", {"hp_pct": 4}], ["Teimosia", {"hp_pct": 3, "cc_resist_pct": 15}]]}],
	"bishop": [{"kind": "survival", "branch": "*", "bots": ["sacerdote", "inquisidor", "batalha"], "list": [
		["Cura de Si", {"heal_taken_pct": 15, "hp_pct": 2}], ["Égide da Fé", {"dr_pct": 3, "hp_pct": 3}],
		["Corpo Consagrado", {"hp_pct": 5}], ["Graça Protetora", {"dr_pct": 2, "hp_pct": 3}]]}],
	"druid": [{"kind": "survival", "branch": ["", "fera", "xama"], "bots": ["fera", "xama"], "list": [
		["Casca Viva", {"dr_pct": 3, "hp_pct": 3}], ["Seiva", {"heal_taken_pct": 15, "hp_pct": 2}],
		["Raízes do Corpo", {"hp_pct": 5}], ["Pelagem Densa", {"hp_pct": 3, "evasion": 2.0}]]},
		{"kind": "damage", "branch": "guardiao_verde", "bots": ["guardiao_verde"], "list": [
		["Casca Afiada", {"def_atk_pct": 10}], ["Espinhos de Carvalho", {"thorns": 15}],
		["Fúria do Urso", {"taunt_dmg_pct": 12}], ["Ira da Mata", {"crit": 4.0, "atk_pct": 3}]]}],
	"paladin": [{"kind": "damage", "branch": "guardiao", "bots": ["guardiao"], "list": [
		["Peso da Fé", {"def_atk_pct": 10}], ["Escudo Vingador", {"block_reflect": 40}],
		["Contra-Ataque", {"guard_crit": 15}], ["Julgamento", {"taunt_dmg_pct": 12}]]},
		# Cruzado e Templário não tinham grupo: o bot comprava 0 notáveis de papel (combat-plan C10, 2026-11-23)
		{"kind": "survival", "branch": ["", "cruzado", "templario"], "bots": ["cruzado", "templario"], "list": [
		["Fé Inabalável", {"hp_pct": 3, "cc_resist_pct": 15}], ["Couraça Bendita", {"dr_pct": 3, "hp_pct": 3}],
		["Vigor do Cruzado", {"hp_pct": 4}], ["Sangue Consagrado", {"heal_taken_pct": 15, "hp_pct": 2}]]}],
}
const BOT_ROLE_NOTE_PATH := 14           # nós no máximo que o bot anda até um notável de papel (mais longe: deixa)
const LOW_LEECH_HP := 0.35               # "low_leech" (Sede na Beira): roubo de vida a mais abaixo desta fração da vida
const HIT_SLOW_TIME := 2.0               # s de lentidão do "hit_slow" (Flecha Pesada), renova a cada golpe físico direto
const GUARD_CRIT_BUFF := "guard_crit"    # Contra-Ataque: bloqueou -> +"guard_crit"% de crítico por GUARD_CRIT_TIME
const GUARD_CRIT_TIME := 4.0
const MANA_GUARD_CAP := 30.0             # % máx do dano recebido que sai da mana ("mana_guard", Barreira de Mana)
const ROLE_LEECH_CAP := 20.0             # % máx de "crit_leech"/"low_leech" (cada um)
## Notáveis de base (2026-11-21, pedido do usuário): anel de 5 nós em volta do Início da teia, nível 1, 1 ponto cada,
## todos compráveis (TreeCatalog._core_ring; bots compram em ProgressionSystem.bot_spend). {classe: [[nome, {stats}]]};
## stats só de Stats.STAT_KEYS. Regras das chaves novas em Combat.core_* / WorldSim._deal_damage / _heal.
const CORE_NOTABLES := {
	"elementalist": [["Barreira de Mana", {"mana_guard": 10}], ["Mana em Carne", {"mp_to_hp": 8}],
		["Pele Arcana", {"hp_pct": 4, "dr_pct": 2}], ["Fluxo Vital", {"hp_pct": 5, "mp_pct": 5}], ["Reflexo Elemental", {"cc_resist_pct": 15}]],
	"necromancer": [["Escudo de Carne", {"summon_guard": 15}], ["Fúria dos Mortos", {"summon_frenzy": 25}],
		["Sangue em Ossos", {"leech_shield": 15}], ["Dreno Sombrio", {"lifesteal": 3}], ["Legião Robusta", {"pet_pct": 10}]],
	"ranger": [["Olho de Águia", {"crit": 3.0}], ["Corda Rápida", {"aspd_pct": 6}], ["Esquiva do Mateiro", {"evasion": 3.0}],
		["Couro de Trilha", {"hp_pct": 4, "dr_pct": 2}], ["Passo Leve", {"speed_pct": 4, "evasion": 1.5}]],
	"assassin": [["Ponto Fraco", {"crit": 3.0}], ["Mãos Rápidas", {"aspd_pct": 6}], ["Sombra Fugidia", {"evasion": 3.0}],
		["Pelas Costas", {"backstab": 10}], ["Sangue no Fio", {"crit_leech": 5}]],
	"paladin": [["Peso da Fé", {"def_atk_pct": 10}], ["Escudo dos Irmãos", {"ally_guard": 15}], ["Firme na Queda", {"low_dr": 15}],
		["Corpo Abençoado", {"hp_pct": 5}], ["Couraça Benta", {"def_pct": 5}]],
	"berserker": [["Fúria da Beira", {"low_hp_atk": 30}], ["Sangue que Sobra", {"leech_shield": 15}], ["Sede", {"lifesteal": 3}],
		["Ritmo de Guerra", {"aspd_pct": 5}], ["Couro Grosso", {"hp_pct": 4}]],
	"bishop": [["Graça Transbordante", {"overheal_share": 50}], ["Barreira da Fé", {"mana_guard": 10}], ["Mãos Santas", {"heal_pct": 6}],
		["Égide Leve", {"dr_pct": 3}], ["Corpo Consagrado", {"hp_pct": 4}]],
	"druid": [["Casca Viva", {"dr_pct": 3, "hp_pct": 3}], ["Seiva", {"heal_taken_pct": 15}], ["Laço da Mata", {"pet_pct": 10}],
		["Espinhos", {"thorns": 10}], ["Pelagem", {"evasion": 2.0}]],
}
const CORE_RING_R := 1.15                 # raio do anel em volta do Início (unidades da teia; folga: _check_tree_spacing)
const MATK_TO_HP_CAP := 50.0             # "matk_to_hp" (Vida da Fé, conjunto do Templário): +HP máximo = % do MATK (teto)
const LEGION_RAISE_RADIUS := 8.0         # Legião (arma do Invocador): morte de inimigo ou de morto-vivo seu a até N m levanta um esqueleto
const MP_TO_HP_CAP := 20.0                # "mp_to_hp" (Mana em Carne): +HP máximo = % do MP máximo (teto)
const SUMMON_GUARD_CAP := 40.0            # "summon_guard" (Escudo de Carne): % do dano recebido que vai para a invocação mais perto (era 30; inato do Necromante + nó)
## Escudo dos Mortos (pedido 2026-12-11: o Necromante alto morria em 3-4 golpes, DEF ~80-105 e 25-30% da vida por golpe):
## summon_guard inato da classe por nível (o maior degrau <= nível); soma com o nó Escudo de Carne e o equipamento até SUMMON_GUARD_CAP.
const NEC_SOUL_GUARD := {40: 10.0, 50: 20.0}
const NEC_SOUL_GUARD_CLASS := "necromancer"
const SUMMON_GUARD_RANGE := 12.0          # m até a invocação
const SUMMON_GUARD_STOP := 0.2            # invocação abaixo disto da vida não recebe mais (não some só por proteger)
const SUMMON_FRENZY_HP := 0.5             # "summon_frenzy" (Fúria dos Mortos): invocação abaixo disto da vida bate +% do stat
const LEECH_SHIELD_CAP := 30.0            # "leech_shield": roubo de vida que passa do máximo vira barreira até % da vida máxima
const LEECH_SHIELD_TIME := 8.0            # s que a barreira do roubo dura (renova a cada golpe que sobra)
const ALLY_GUARD_CAP := 30.0              # "ally_guard" (Escudo dos Irmãos): % do dano dos aliados do grupo que vai para você
const ALLY_GUARD_RANGE := 8.0             # m até o aliado
const ALLY_GUARD_STOP := 0.3              # abaixo disto da sua vida você para de receber o dano dos aliados
const LOW_DR_HP := 0.5                    # "low_dr" (Firme na Queda): abaixo disto da vida, -% do dano recebido
const LOW_DR_CAP := 30.0
const LOW_HP_ATK_FLOOR := 0.1             # "low_hp_atk" (Fúria da Beira): bônus cheio com a vida nisto; zero com a vida cheia (linear)
const LOW_HP_ATK_CAP := 50.0
const OVERHEAL_SHARE_CAP := 100.0         # "overheal_share" (Graça Transbordante): % da cura que passa do máximo que vai a outro aliado
const OVERHEAL_SHARE_RANGE := 10.0        # m até o aliado mais ferido
## Punhos de Fúria (Berserker de duas garras, FistSystem): esquivar dá Fúria do Punho e contra-ataca
const FIST_FURY_BUFF := "fist_fury"
const FIST_FURY_MAX := 5
const FIST_FURY_TIME := 8.0               # s sem esquivar até as cargas sumirem (renova a cada carga)
const FIST_FURY_ATK_PCT := 6.0            # +% ATK por carga
const FIST_FURY_ASPD_PCT := 5.0           # +% velocidade de ataque por carga
const FIST_COUNTER_PCT := 60.0            # contra-ataque ao esquivar: % do ATK (a arma lendária soma)
const FIST_COUNTER_RANGE := 3.2           # m: só devolve em quem está perto
## Berserker — Empunhadura de Titã (F7, TitanSystem): machado de 2 mãos também na mão secundária (Executor e Gêmeos);
## golpe duplo = a 2ª arma bate junto com TITAN_OFFHAND_MULT do dano; o básico fica (PEN − RELIEF × nós) mais lento.
## razão_dps = (1 + MULT) × (1 − (PEN − RELIEF × n)): 1,0875 (n = 0) .. 1,218 (n = 3)
const TITAN_OFFHAND_MULT := 0.45          # (H) dano da 2ª arma de 2 mãos (× ATK dela ÷ ATK da principal, no máx. 1)
const TITAN_ASPD_PEN := 0.25              # perda de velocidade do básico com as duas armas
const TITAN_WEB_RELIEF := 0.03            # quanto cada nó "titan_relief" da teia devolve
const TITAN_RELIEF_NODES := 3             # nós de alívio na teia (o 4º não conta)
const TITAN_OFFHAND_ATTR_MULT := 1.0      # atributos da 2ª arma de 2 mãos que contam (decisão do usuário 2026-12-07: inteiros; antes 0, o peso ia só no golpe duplo)
const TITAN_WEAPONS := ["axe2h"]          # o que vai na mão secundária com a Empunhadura de Titã
const TITAN_BUILDS := ["executor"]       # bots desta build empunham dois machados de 2 mãos ascendidos (os Gêmeos ficam com
                                          # as machadinhas: trocar o par de 1 mão pelo de 2 mãos não compensa sem a teia de Titã)
## Punhos de Fúria ascendidos: Garras de Titã (perfil de arma pesada nas duas garras)
const TITAN_CLAW_POWER := 1.35             # +135% no básico das garras (F5 no 45, alvo ~1,30 do usuário 2026-11-14: 1,2 x1,28, 1,35 x1,36±0,05; 2026-11-13: 0,9 dava x1,221 contra Kragmar). F5 2026-11-12 (--tank_lock, 80 lutas/braço): com 0,45 x0,978 (no Modo Gladiador a Fúria vira Glória: o Punhos perde a Fúria); com 0,9 x1,091±0,03
const TITAN_CLAW_ASPD_PEN := 0.10         # −10% de velocidade do básico (com 0,20 o boneco parava 0,18 s entre golpes e com 0,15 0,12 s: FLAG do combat_probe)
const TITAN_CLAW_PUSH := 0.7              # m de empurrão no golpe básico (chefe não é empurrado)
## Berserker — Modo Gladiador (F9b, GladiatorSystem): postura liga/desliga; Glória = cargas
const GLADIATOR_BUFF := "gladiator"
const GLORY_BUFF := "glory"
const GLORY_MAX := 5
const GLORY_STEP := 0.2                   # +power das Lâminas Elementais por Glória que você tem
const GLORY_TIME := 12.0                  # s sem ganhar Glória até ela esfriar (renova a cada ganho)
const GLORY_KEEP_FISTS := 6.0             # Punhos: ao sair da postura a Glória fica por isto (os outros zeram)
const GLORY_SHOUT_MAX := 3                # Brado da Arena: +1 Glória por inimigo provocado, até isto
const GLADIATOR_STANCE := {"atk_pct": 7, "def_pct": -5}     # a postura: +7% de dano, −5% de defesa (F5 2026-11-11: com +5% Executor x1,052 e Gêmeos x1,050, na beira de baixo) (GDD: +10/−10; boss_probe F5: a defesa a menos fazia o bot fugir e morrer)
const GLADIATOR_BLADE_POWER := 1.3        # (H) Lâminas Elementais
const GLADIATOR_FINALE_POWER := 3.5       # (H) Golpe Final com 5 de Glória
## Refinos do Berserker (portões da teia de ascensão, AscensionCatalog.NODES["berserker"]; GDD R6.1)
const TITAN_CYCLONE_SKILL := "ber_titan_cyclone"
const CYCLONE_LONG_FLAG := "ber_cyclone_long"     # Gêmeos 40, Giro dos Dois Machados
const TWIN_FURY_FLAG := "ber_twin_fury"         # Gêmeos 45, Fúria Gêmea (portão da teia de ascensão: o bot da build compra antes das maestrias)
const TWIN_FURY_ATK := 28                         # +% de dano da Fúria Gêmea (F5 no 45, alvo ~1,30 2026-11-14: 19 x1,23, 25 x1,28, 28 x1,30; era velocidade, mas o Gêmeos já bate no ATTACK_SPEED_CAP)
const CYCLONE_LONG_MULT := 1.5                   # Ciclone de Titã: giros e duração × isto (4 → 6 giros, 2 → 3 s)
const SECOND_AXE_FLAG := "ber_second_axe"         # Executor 40, Segundo Machado
const SECOND_AXE_BELOW := 0.2                     # alvo abaixo disto da vida: toda skill bate com as duas armas (golpe duplo)
const FURY_LIT_FLAG := "ber_fury_lit"             # Punhos 40, Fúria Acesa
const FURY_LIT_TIME := 6.0                        # s a mais no tempo da Fúria (e da Glória, na postura) ao lançar o Ciclone
const ARENA_FINALE_FLAG := "ber_arena_finale"     # Executor 45, Golpe Final da Arena
const ARENA_FINALE := {"power": 1.1, "stun": 1.0} # Golpe Final: poder × 1,1 e atordoa 1 s (chefe: 40%, como todo atordoar)
const ARENA_FINALE_ATK := 16                # Golpe Final da Arena (Executor 45): +% de dano do nó (F5 no 45, usuário 2026-11-14: build abaixo de 1,30 sobe; 12 x1,26, 16 x1,31, 20 x1,36)
const GLORY_KEEP_FLAG := "ber_glory_keep"         # Punhos 45, Glória que Não Esfria
const GLORY_KEEP_TIME := 6.0                      # s a mais até a Glória esfriar (e ao sair da postura)
const STORM_STUN_CHANCE := 15.0            # % de chance de skill de raio atordoar no golpe direto (a que já atordoa não rola)
const STORM_STUN_TIME := 0.5              # s (chefes: 40%, como todo atordoar)
const FROST_SHATTER_MULT := 1.3            # skill de gelo em alvo retardado/preso/atordoado: +30% de dano ("estilhaço")
const FROST_ASPD_SLOW := 25.0              # % de velocidade de ataque a menos sob lentidão de gelo (decisão 2026-11-19; Combat.frost_attack_mult)
const HIT_POISON_TIME := 4.0              # s do veneno que o golpe aplica (renova a cada golpe)
const BACKSTAB_ARC := -0.35               # cos do ângulo: atrás do alvo = dot(frente do alvo, alvo->atacante) abaixo disso
const BACKSTAB_CRIT := 25.0               # +crítico pelas costas
const LIFESTEAL_CAP := 20.0                 # % máximo de roubo de vida
const PARTY_PORTAL_FOLLOW := 60.0          # m: bots do grupo até esta distância do líder passam pelo portal com ele
const PARTY_CATCHUP_TIME := 15.0           # s em outro mapa que o líder (preso, ficou para trás): o bot reaparece ao lado dele
const ELITE_KILLS := 40                    # abates do mesmo monstro num mapa até surgir o Rei dele
const ELITE_HP_MULT := 5.0
## Monstro comum do mapa (spawner e escolta do bando; fora chefe, elite, investida/cerco, lacaio, boneco; MobSystem.is_field), 2026-11-25:
## só vida alongava a luta sem perigo (band_probe: ×2 = +60-90% de tempo, +1-4 pontos de vida perdida); dano dá o perigo, XP paga o tempo.
const FIELD_MOB_HP_MULT := 1.5
const FIELD_MOB_DMG_MULT := 1.25
const FIELD_MOB_XP_MULT := 1.5           # XP do abate acompanha a vida: o ritmo de nível fica o de antes
const ELITE_ATK_MULT := 2.0
const ELITE_DEF_MULT := 1.5
const ELITE_SCALE := 1.6
const ELITE_XP_MULT := 6
const ELITE_GOLD_MULT := 5
const ELITE_RADIUS_MULT := 1.3
const ELITE_LEASH_MIN := 25.0
const RECALL_TIME := 3.5                   # s de conjuração (G) para voltar à cidade; vale em combate; andar, agir ou levar dano interrompe
const BOT_RECALL_RETRY := 8.0              # bot com a volta interrompida anda para o portal e tenta de novo depois disto
const BOT_TRAVEL_LEG_S := 60.0             # bot viajando: prazo para chegar ao próximo portal; recomeça a cada mapa do caminho (era 60 s para a viagem toda)
## Faixa dos bots (playtest 2026-11-18: lv 40 na praça de Aldara). Medir: sim_probe -- --census (linhas BAND).
const BOT_BAND_SLACK := 2                  # níveis acima do teto da faixa do mapa que ainda contam "da faixa" (censo e checks)
const BOT_SQUARE_RADIUS := 12.0            # m do centro da vila: a praça (censo; hangout com gente demais aqui é evitado)
const BOT_HOME_STEP_UP := 2                # bot muda de povoado-casa (cristal) quando passa o piso da faixa do próximo por isto (lv 12 Posto, 22 Bastião, 32 Porto...)
const BOT_SQUARE_CAP := 4                  # bots à toa na praça: com isto ou mais lá, quem escolhe um ponto de encontro vai para um de fora
const BOT_HANGOUT_PICKS := 3               # pontos de encontro sorteados por escolha; fica o com menos gente a BOT_HANGOUT_CROWD_R
const BOT_HANGOUT_CROWD_R := 3.0           # m em volta do ponto de encontro que contam como "gente lá"
## IA dos bots no combate
const BOT_POTION_HP_MELEE := 0.45          # corpo a corpo bebe poção de vida abaixo disto (os outros: 0.35)
const BOT_FLEE_HP := 0.2                   # sem poção, abaixo disto recua por BOT_FLEE_TIME s
const BOT_FLEE_TIME := 2.5
const BOT_STICKY_RANGE := 16.0             # mantém o alvo atual enquanto ele estiver vivo e a até esta distância
## Bots presos (production/qa/bot-stuck-diagnosis-2026-11-17.md). Povoado murado = town_radius + portões no JSON (vila,
## fortes, cidade élfica, postos): sai/entra pelo portão; fora, linha que cortaria o muro contorna pelo anel.
const BOT_GATE_CROSS_PAD := 2.0            # m além do muro: linha que passa mais perto que isto do centro "corta" o povoado
const BOT_GATE_CROSS_HYST := 2.0           # m a mais para largar o contorno (sem isto ia e voltava entre anel e linha reta)
const BOT_GATE_RING_PAD := 6.0             # m além do muro: anel por onde o bot contorna o povoado
const BOT_GATE_RING_STEP := 30.0           # graus por ponto do anel (do ângulo do bot para o do destino)
const BOT_GATE_CLEAR := 3.5                # m além (ou aquém) do muro: até aqui o portão escolhido vale (sem ida e volta no vão)
const BOT_RING_FLIP_DEG := 40.0            # graus: contornando, só vira de sentido se o outro lado ficar isto mais curto (que ao escolher)
const BOT_RING_BLOCK_S := 2.5              # s sem avançar BOT_RING_PROGRESS_DEG no sentido escolhido até poder tentar o outro
const BOT_RING_PROGRESS_DEG := 3.0         # graus de anel que contam como avanço no contorno
const BOT_RING_HOLD_S := 0.3               # s: sem ponto livre, segura o ponto anterior e olha de novo
const BOT_CHASE_PROGRESS := 1.0            # m: chegar isto mais perto do alvo conta como progresso
const BOT_CHASE_STALL := 4.0               # s sem progresso indo ao alvo (ou ao ponto de caça): larga
const BOT_UNREACHABLE_IGNORE := 20.0       # s ignorando o monstro largado por inalcançável
const BOT_ROUTED_STALL_MULT := 3.0         # andando por rota (portão, anel, ponte) o prazo sem progresso é BOT_CHASE_STALL × isto
const BOT_ESCAPE_TIME := 2.5               # s andando para trás (±30°) ao desistir de um ponto: sai do bolsão (ruína em U, canto de muro)
const BOT_LINE_STEP := 1.0                 # m entre amostras do teste de linha (_pick_monster: monstro calmo atrás de muro/rio)
const BOT_LINE_RECHECK := 3.0              # s: monstro com a linha bloqueada fica fora da escolha por isto
const BOT_DOOR_WAIT := 3.0                 # m da porta só do jogador: seguidor espera aqui enquanto o líder está na casa
# chefes (MobSystem): mira, chuva de golpes, gancho, fúria por tempo, escudo dos lacaios
const BOSS_PICK_RANGE := 16.0               # m: quem o chefe escolhe como vítima de skill com mob_pick
const BOSS_HAZARD_DELAY := 1.3              # s do aviso no chão até o golpe da chuva (barrage sem delay)
const BOSS_BERSERK_MULT := 1.6              # dano do chefe que passou de berserk_after
## Chefe escala com quem luta contra ele (MobSystem.crowd_of: quem o atingiu a até BOSS_CROWD_RANGE m + o grupo dessas
## pessoas): dano × BOSS_CROWD_MULT[pessoas] (índice 0..PARTY_MAX). Grupo cheio com tanque e cura sente a luta (antes nem a
## 4× ninguém ficava abaixo de 35% de vida); solo e dupla não mudam. Medido com boss_probe (8 chefes de grupo × 6).
## Índices 6..RAID_HEROIC_SIZE (M4, GDD fim-de-jogo-60-masmorras-raides §5.3): só o grupo de raide de 10 (RaidGroupSystem) passa de
## PARTY_MAX; valores PROVISÓRIOS (+1,0 por pessoa, sem sonda de calibração: o usuário equilibra no playtest). 0..5 não mudam.
const BOSS_CROWD_MULT := [1.0, 1.0, 1.0, 2.0, 3.5, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
## Chefe que o grupo de 4+ sorteado vence demais (alvo 65-85%) com o contrato solo 20-40% / trio 75-100% certo: × a mais no
## dano a partir de BOSS_CROWD_EXTRA_FROM pessoas (MobSystem.crowd_mult). Calibrado com boss_probe --party=4 sorteado.
const BOSS_CROWD_EXTRA_FROM := 4
const BOSS_CROWD_EXTRA := {"spider_queen": 1.8, "elf_king": 1.3, "vessaline": 1.3}     # Vessaline (Ato III, D8): o grupo de 4 de 50 ascendido
## Chefe de raide (feito para 5): tabela própria no lugar de BOSS_CROWD_MULT (BOSS_CROWD_EXTRA não vale). O Durgash é medido
## para 5: com 4 bate MAIS (4,9) que com 5 (3,25), o grupo de 4 sofre e não vence antes do berserk (90 s × 20, MonsterDef); o de 5
## fica folgado. Calibrado com boss_probe --boss=boss_durgash --lvl=45 (completo de 5 >= 90%, 5 sorteados 60-80%, completo de 4
## <= ~20%; tabela em DESIGN.md, Chefes). Até o trio vale o comum.
## R1 em 3 alas (M5, §5.4): linhas até 10 (grupo de raide da Heroica). PROVISÓRIO: os 5 primeiros = chefe de raide de 5 (a Normal),
## 6..10 = +0,8 por pessoa (o usuário calibra no teste de jogo). O Eco estendeu a linha dele pela mesma conta do M4 (× BOSS_CROWD_MULT).
const R1_CROWD_ROW := [1.0, 1.0, 1.0, 2.0, 3.5, 4.0, 4.8, 5.6, 6.4, 7.2, 8.0]
const BOSS_CROWD_RAID := {"boss_durgash": [1.0, 1.0, 1.0, 2.0, 4.9, 3.25], "boss_sylvare_echo": [1.0, 1.0, 1.0, 2.0, 8.5, 4.55, 5.46, 6.37, 7.28, 8.19, 9.1], "boss_choir_heart": [1.0, 1.0, 1.0, 2.0, 8.5, 4.55],
	"boss_host_ceremony": R1_CROWD_ROW, "boss_host_dancer": R1_CROWD_ROW, "boss_host_maestro": R1_CROWD_ROW, "boss_thirst_matriarch": R1_CROWD_ROW,
	"boss_parade_alpha": R1_CROWD_ROW, "boss_mirror_bride": R1_CROWD_ROW, "boss_vessaline": R1_CROWD_ROW, "boss_vessaline_risen": R1_CROWD_ROW,
	"boss_r2_voice_link": R1_CROWD_ROW, "boss_r2_voice_shell": R1_CROWD_ROW, "boss_r2_voice_hunger": R1_CROWD_ROW, "boss_r2_root_maw": R1_CROWD_ROW,
	"boss_r2_first_taken": R1_CROWD_ROW, "boss_r2_comb_keeper": R1_CROWD_ROW, "boss_r2_choir": R1_CROWD_ROW, "boss_r2_chrysalis": R1_CROWD_ROW,
	"boss_r2_moth": R1_CROWD_ROW,
	"boss_r3_sworn_elf": R1_CROWD_ROW, "boss_r3_sworn_orc": R1_CROWD_ROW, "boss_r3_sworn_lum": R1_CROWD_ROW, "boss_r3_crowned_brute": R1_CROWD_ROW,
	"boss_r3_standard_bearer": R1_CROWD_ROW, "boss_r3_scales": R1_CROWD_ROW, "boss_r3_living_furnace": R1_CROWD_ROW, "boss_r3_executioner": R1_CROWD_ROW,
	"boss_r3_herald": R1_CROWD_ROW, "boss_r3_herald_risen": R1_CROWD_ROW}     # M6 R3: o Trono fica na BOSS_CROWD_MULT de hoje (recalibrar no teste de jogo, P8 a)     # Eco (Ato III D9): 5 completo 8/10 em 95 s; com 4 bate mais (alvo <= 10%); trio = comum (GDD §4.2)
## Casulo de Seda (Rainha Aranha com 4+, MonsterDef.crowd_skills; efeito "cocoon", MobSystem.cocoon): a vítima fica presa até o casulo
## cair ou COCOON_TIME s; esgotado o tempo, o casulo aperta COCOON_BURST × a vida máxima. GDD design/gdd/spider-queen-4p.md.
const COCOON_TIME := 7.0
const COCOON_BURST := 0.45
## Bot (não tanque, não curandeiro) quebra o casulo de um aliado a até isto (m).
const BOT_COCOON_RANGE := 16.0
const BOSS_CROWD_RANGE := 20.0
const BOSS_CROWD_CHECK := 1.0               # s entre recontagens
const BOSS_WARD_CHECK := 0.5                # s entre conferências dos lacaios vivos (ward)
const BOSS_FOLLOW := 5.0                    # m: skill de alvo de chefe (mob_pick) segue a vítima que andou até isto na preparação
const BOSS_PULL_GAP := 0.6                  # m entre o chefe e quem ele puxa
## Assinaturas dos chefes (GDD design/gdd/act2-boss-signatures.md; regras em BossSignatures). Intervalo, power e raio de
## cada uma ficam no dicionário de efeito da skill (catálogo); aqui os números globais (§7).
const BOSS_SIG_WARN_MIN := 1.5              # s: aviso mínimo de qualquer assinatura (check _check_boss_signatures)
const BOSS_SIG_REPEAT_WARN_MIN := 0.8       # s: aviso de cada golpe de uma sequência (repeat; GDD 3.6 pede 0,8 por bote)
const BOSS_SIG_OPEN_DELAY := 6.0            # s do começo da luta até a 1ª assinatura de quem a tem desde 100%
const BOSS_SIG_PHASE_DELAY := 4.0           # s da entrada na fase até a 1ª assinatura que chega com ela
const BOSS_MARK_TIME := 4.0                 # s da marca (segue a vítima) até cair (mark sem "time")
const BOSS_SOAK_MIN := 1                    # divisor mínimo da marca de dividir (soak)
const BOSS_CHANNEL_BREAK_PCT := 0.06        # dano aplicado no canal (× vida máxima) que quebra o canal
const BOSS_CHANNEL_STAGGER := 3.0           # s atordoado quando o canal quebra (não passa pelo corte de chefe)
const BOSS_CHANNEL_VULN := 25.0             # % de dano a mais que ele recebe depois da quebra
const BOSS_CHANNEL_VULN_TIME := 6.0
const BOSS_LINGER_TICK := 1.0               # s entre os tiques do chão que fica (linger)
const BOSS_INVERT_RANGE := 22.0             # m do chefe: quem está a até isto e fora das ilhas leva o golpe invertido
const KRAGMAR_TEMPER_STEP := 0.08           # dano × (1 + passo × acúmulos) do chefe dentro da poça (empower)
const KRAGMAR_TEMPER_MAX := 6
const KRAGMAR_TEMPER_EVERY := 2.0           # s dentro da poça por acúmulo de Têmpera (GDD 3.10)
const KRAGMAR_TEMPER_DECAY := 3.0           # s fora da poça para perder 1 acúmulo
const KRAGMAR_TEMPER_HEAL := 0.005          # vida máxima por segundo que ele cura dentro da poça (uma vez, mesmo com poças sobrepostas)
const GHAR_WALL_CUT := 0.9                  # corte do golpe vindo da frente com a Muralha de Escudos
const GHAR_WALL_ARC_DEG := 120.0            # arco frontal da Muralha
const GHAR_COUNTER_DELAY := 0.375          # s do fim da Muralha ao golpe do contragolpe (quadro 10 do clipe wall_counter do mob_ghar)
# modelos das assinaturas (só apresentação, game/fx/boss_sig_view.gd)
const GHAR_SIDE_SHIELDS := true             # Muralha: prop_ghar_shieldwall em volta do Ghar (o escudo da frente é o do modelo)
const GHAR_SHIELDWALL_SCALE := 1.0
const GRUKK_DRUM_GAP := 1.0                 # m do corpo do Grukk ao tambor plantado
const ULGRA_LANE_SINK := 0.0                # y do prop_ulgra_stampede (negativo afunda o pó para o aviso aparecer)
const SHAZKA_SMOKE_ALPHA := 0.55            # opacidade da fumaça sob as cópias
const TIDE_ISLAND_MIN := 2                  # ilhas mínimas da Maré Cheia (N = max(isto, ceil(crowd/2)))
const TROLL_COVER_MAX := 3                  # pedregulhos do Troll Rei ao mesmo tempo
const SHAZKA_DECOY_DMG := 0.3               # dano das cópias do Shazka (× o dele; Sombras Gêmeas, R-F)
const SHAZKA_DECOY_TINT := Color(0.2, 0.08, 0.32, 0.68)   # apresentação: roxo escuro + força da mistura na pele da cópia
const SHAZKA_DECOY_RIM := Color(0.68, 0.42, 1.0, 0.6)     # apresentação: borda da cópia (cor + força)
const SHAZKA_DECOY_RIM_MIX := 0.5           # apresentação: pele da cópia = TINT puxado para a cor da borda (o TINT puro, em sRGB, virava preto no toon)
const SHAZKA_DECOY_GLOW := 0.6             # apresentação: brilho próprio da pele da cópia (emission_amount); sem ele fica preta fora da luz. Sólida e sem sombra
## Revisão 2026-11-13 (m1/m2): padrões das assinaturas quando a skill não diz (o catálogo sempre diz; isto evita número
## solto no core) e números das manobras dos bots nas assinaturas.
const BOSS_CHANNEL_BREAK_RADIUS := 2.5       # m do efeito da quebra do canal (effects.boss_channel.break_radius)
const BOSS_SIG_DEFAULTS := {
	"avalanche": {"guarantee": 2, "near_min": 5.0, "near_max": 9.0, "radius": 18.0},
	"channel_done": {"radius": 20.0, "duration": 12.0, "atk_pct": 40.0, "heal_pct": 0.3},
	"wall": {"time": 6.0},
	"counter": {"base": 1.0, "step": 0.15, "cap": 2.5, "cone": 150.0, "range": 5.5},
	"decoys": {"count": 2, "spread": 2.6, "time": 10.0},
}
const BOT_SIG_DASH_DIST := 5.0               # m: longe disto do lugar da mecânica (ou da saída da faixa), o bot usa o dash
const BOT_SIG_WALL_MELEE := 1.2              # m atrás do Ghar (além dos raios) para quem bate de perto na Muralha
const BOT_SIG_WALL_RANGED := 6.0             # m máx. atrás do Ghar para quem atira (menor que BOT_RANGED_DIST)
const BOT_SIG_SPREAD_SCAN := 25.0            # m: aliados até isto contam para escolher o lado ao espalhar
const BOT_FRONT_ARC_MAX := 100.0             # graus: teto do meio-arco da frente do monstro que o bot evita
const BOT_GROUP_CENTROID := 16.0             # m do monstro: aliados até isto entram no centro do grupo
const BOT_SOFT_AIM := 2.0                    # m: mira de skill a até isto de quem é frágil conta como perigo para ele
## Revisão 2026-11-13 (m3): nós de ascensão retunados (F5 no 45), número aqui e `%d` na descrição (padrão TWIN_FURY_ATK)
const ASC_FIRE_LORD_PCT := 9                 # Senhor das Chamas (Elementalista fogo 45): +% de dano de fogo (era 6)
const ASC_FROST_LORD_PCT := 9                # Senhora do Inverno (Elementalista gelo 45): +% de dano de gelo (era 6)
const ASC_FROST_LORD_MATK := 15              # Senhora do Inverno: +% de MATK (F5 no 45, usuário 2026-11-14: o gelo já bate no ELEMENT_CAP, +% de gelo não movia a luta; 15 -> x1,30 com --elem_stage=2)
const ASC_CRU_WRATH_ATK := 5.5               # Ira Sagrada (Paladino Cruzado 45): +% de ATK (era 5)
const ASC_TEM_RUNE_INT := 10                 # Runa do Templo (Paladino Templário 40): +INT (era 16)
const ASC_TEM_DAWN_MATK := 3                 # Aurora do Templo (Paladino Templário 45): +% de MATK (era 5 + 2 ATK)
## F5 no 45 (usuário 2026-11-14, build abaixo de 1,30 sobe): o MATK não move o Templário (3 -> 12 deu a mesma luta, dígito a dígito); a subida vai no ATK
const ASC_TEM_DAWN_ATK := 26                # Aurora do Templo: +% de ATK (10 x1,27, 18 x1,27, 26 x1,32; 80/braço, tanque druida)
## Portões só para o bot comprar (como TWIN_FURY_FLAG): sem eles o nó de 5 pontos do 45 sobrava fora da teia gasta pelo bot
## (o F5 do Templário não mexia com o MATK/ATK do nó). Usuário 2026-11-14.
const TEM_DAWN_FLAG := "pal_tem_dawn"
const FROST_LORD_FLAG := "ele_frost_lord"
## Durgash — Machado do Trono (GDD act2-boss-signatures 3.11, F-S1): marca de dividir (mark soak) numa vítima que não é o tanque
const DURGASH_AXE_POWER := 2.0              # power TOTAL (× ATK do chefe, × fúria/berserk/reforço de raide), dividido por quem está dentro.
## Calibrado 2026-11-13 (boss_probe 40 lutas, 5 sorteados): 6,0/26 s/3,5 m -> 15%; 3,0/30/4 -> 35%; 2,5/34/4 -> 35%; 2,0/34/4 -> 60%
## (sem assinatura 65%); 1 morte pelo machado a cada ~16 usos. O degrau 2,0 -> 2,5 é íngreme: o golpe não mata, mas deixa o grupo baixo.
const DURGASH_AXE_RADIUS := 4.0             # m do círculo que segue a vítima
const DURGASH_AXE_TIME := 5.0               # s do círculo até o machado cair (aviso)
const DURGASH_AXE_EVERY := 34.0             # s entre machados (recarga da skill; o 1º sai BOSS_SIG_OPEN_DELAY depois do começo)
const DURGASH_AXE_HOVER := 3.2              # apresentação: altura (m) do prop_durgash_throneaxe sobre o círculo antes de cair
## Bots nas assinaturas (sempre perfeitos, decisão do usuário 2026-11-13)
const BOT_SIG_COVER_GAP := 0.8              # m atrás da pedra (além do raio dela) na Avalanche
const BOT_SIG_SPREAD_DIST := 8.0            # m: até onde o marcado anda para espalhar (16 direções, a isto e à metade)
const BOT_SIG_SPREAD_GAP := 1.0             # m de folga entre marcas (além do touch do Cânone / soma dos raios) e da marca aos aliados
const BOT_SIG_SPREAD_REPLAN := 0.4          # s: o marcado revê o ponto se outro marcado planejou perto dele (no máx. a cada isto)
const BOT_SIG_SOAK_RANGE := 15.0            # m: bot não tanque a até isto vai dividir a marca
const BOT_SIG_SOAK_MARGIN := 1.2            # s de folga: o bot parte para a marca de dividir quando o que falta mal dá para chegar + isto
const BOT_SIG_SOAK_PAD := 0.8               # m para dentro da borda do círculo de dividir (chegou = fica)
const BOT_SIG_SOAK_HELPERS := 2            # quantos (os mais perto, fora a vítima e o tanque) vão dividir; os outros seguem no estandarte/cura
const BOT_SIG_SOAK_VICTIM_HOLD := 2.5       # s: o marcado pelo Machado do Trono só para nos últimos isto (antes cura/bate normal)
const BOT_SIG_STUN_SAVE := 0.5              # guarda o atordoar quando o canal do chefe está a menos desta fração da recarga
const BOT_SIG_ISLAND_AVOID := 6.0           # m: quem não é tanque evita a ilha a menos disto do chefe (golpe em volta dele)
const BOT_SIG_HOLD := 0.5                   # m: chegou no lugar da mecânica (para de andar e luta dali)
const BOT_SIG_PAD := 0.3                    # m de folga ao sair de faixa/anel de assinatura (vãos de 3 m: a folga dos círculos fecharia o vão)
const BOT_SIG_REACT := 1.0                  # s: bot só sai de faixa/anel que cai até isto (antes, segue lutando)
const BOT_SIG_DRAG_DIST := 4.0             # m: Têmpera na Lava, quem o Kragmar mira leva ele ao ponto livre de poça a pelo menos isto
const BOT_SIG_LOOKAHEAD := 1.5              # s: faixa/anel que cai até isto depois do perigo atual conta para escolher o lado da fuga
const BOT_DODGE_MIN_RADIUS := 1.2          # telegrafia menor que isto (golpe curto) não dá para fugir: bloqueia ou aguenta (investida: sempre foge da linha)
const PARTY_SEEK_MAX := 3                  # /party: quantos bots do mapa oferecem grupo (um convite por vez)
const PARTY_SEEK_COOLDOWN := 20.0          # s entre dois /party
const STORAGE_SLOTS := 250                 # tipos de item no depósito (cada um empilha); era 48 (pedido do jogador 2026-12-08)
## Vagas compradas no Guarda-volumes (estilo baú do Diablo): cada compra soma STORAGE_EXPANSION_SLOTS; preço da N-ésima
## compra = STORAGE_EXPANSION_PRICES[N-1] (ouro); a lista diz quantas existem (250 -> 500).
const STORAGE_EXPANSION_SLOTS := 50
const STORAGE_EXPANSION_PRICES := [25000, 50000, 100000, 200000, 400000]
const NPC_WALK_SPEED := 1.9                # m/s dos moradores que passeiam
const NPC_WAIT_MIN := 3.0                  # s parado entre um passeio e outro
const NPC_WAIT_MAX := 10.0
## Barks (game/world/ambient_life.gd): fala curta sobre a cabeça do NPC quando o jogador passa perto (só apresentação)
const BARK_RANGE := 9.0                    # m do jogador
const BARK_SCAN := 0.25                    # s entre procuras
const BARK_CHANCE := 0.35                  # chance por procura de um NPC perto falar
const BARK_TIME := 3.4                     # s na tela
const BARK_COOLDOWN_MIN := 14.0            # s até o mesmo NPC falar de novo
const BARK_COOLDOWN_MAX := 30.0
const BARK_MAX_ACTIVE := 2                 # falas ao mesmo tempo
const AMBIENT_CULL := 70.0                 # m além do raio do bando: bichos de ambiente somem e param de animar
const NPC_TALK_HOLD := 1.5                 # s que o NPC fica parado depois da conversa
## Aprimoramento (ferreiro): +1 a +9, sem quebrar. Armadura: % de DEF/MDEF e dos atributos; arma: % de ATK/MATK e dos atributos.
const PLUS_MAX := 9
const PLUS_ARMOR_PCT := 0.05               # por nível: +5% DEF e MDEF da peça (+9 = +45%)
const PLUS_WEAPON_PCT := 0.06              # por nível: +6% ATK e MATK da arma (+9 = +54%)
const PLUS_ATTR_PCT := 0.06                # por nível: +6% dos atributos da peça (arredonda; mínimo +1 a cada 3 níveis)
const PLUS_GLOW_LOW := 5                   # +5: brilho leve
const PLUS_GLOW_HIGH := 9                  # +9: brilho forte
const PLUS_GOLD_BASE := 30                 # ouro = base × (tier+1) × nível^1.5
const PLUS_STAR_FROM := 6                  # +6 em diante pede Minério Estelar (Ruínas); antes, Minério de Ferro
## Bolsa: tipos de item diferentes que cabem (pilhas). Até BAG_SLOTS bolsas vestidas ao mesmo tempo (estilo WoW, repetidas
## valem), cada uma soma BAG_SIZES[tier] (Bolsa Ampliada I-IV = bag_t0..3, `consume.bag` = tier). 2026-11-21: era consumível
## em ordem (+8 cada, máx. 72); agora 4x IV = 40 + 48 = 88.
const BAG_BASE := 40
const BAG_SLOTS := 4
const BAG_SIZES := [6, 8, 10, 12]
const GATHER_RANGE := 2.4                  # m até o ponto de colheita (F)
const GATHER_TIME := 1.1                   # s colhendo (andar, atacar ou levar dano cancela)
const GATHER_RESPAWN := 75.0               # s até o ponto voltar
const STATION_RANGE := 6.0                 # m até o NPC de serviço (depósito) para usar
const CDR_CAP := 25.0                       # % máximo de recarga a menos em todas as skills (talentos de escolha)
const PICK_SWAP_TOWN_ONLY := true           # trocar a escolha de uma linha de talentos: só na cidade (de graça)
## Introdução dos sistemas (GDD design/gdd/introducao-de-sistemas.md §3.1): sistema -> nível em que o NPC chama.
## O sistema abre ao aceitar a tarefa do NPC (UnlockSystem); "ascension"/"ultimate" já têm missão própria (abrem pelo nível).
const UNLOCK_LEVELS := {"basics": 1, "web": 2, "shop": 4, "talents": 5, "party": 6, "ranks": 8, "sets": 10, "enhance": 12,
	"bags": 15, "evolutions": 20, "apex": 30, "ascension": 35, "ultimate": 40}
const UNLOCK_GRACE_LEVELS := 2              # pulou o NPC: o sistema abre sozinho N níveis depois (§5)
## Necromante nv 5 (pedido do jogador 2026-11-16): "Mortos sem Pressa" e "Podridão Lenta"
const NEC_TALENT_SUMMON_TIME := 2.0         # invocações com tempo duram x2 (as permanentes seguem permanentes)
const NEC_TALENT_DOT_TIME := 1.25           # dano no tempo (mágico) do necromante dura x1,25
const NEC_TALENT_DOT_DPS := 1.15            # ... e bate x1,15 por segundo (x1,44 no total por aplicação)
## Talentos de classe, auditoria aplicada 2026-11-16 (design/balance/class-talents-audit-2026-11-16.md): trocas das linhas 5-30
const CT_SKILL_POWER := 1.2                 # "+20% de dano" das trocas por skill de nível baixo (Golpe Ardente, Arco da Fé, Garras, Lança Leve...)
const CT_OPENER_POWER := 1.25               # Faísca Viva e Tiro de Abertura (skill de nível 1-2, a linha 5 inteira dela)
const CT_PIERCE_POWER := 1.15               # Lança Fria (o atravessar já vale muito em bando)
const CT_OPENER_CD := 0.8                   # Tiro de Abertura: recarga x0,8
const CT_LUNGE_CD := 0.75                   # Investida Firme (15): Estocada x0,75 (a linha 40 dá x0,7: juntas x0,525)
const CT_AREA_MULT := 1.3                   # Bastião Vivo (raio da aura e do pulso), Nova Radiante, Brasa Viva
const CT_SPLIT_RADIUS := 1.25               # Terra Partida: Racha-Terra mais largo
const CT_SPLIT_STUN := 0.5                  # ... e atordoa (s)
const CT_SPARK_TARGETS := 3                 # Faísca Viva: atravessa até 3
const CT_ANCHOR_ROOT := 2.5                 # Âncora Pesada: Flecha Âncora prende 2,5 s (era 1,5)
const CT_PREY_TIME := 1.5                   # Presa Escolhida: Marca do Predador dura x1,5
const CT_PREY_CD := 0.8                     # ... e recarrega x0,8
const CT_DOT_EXTRA_S := 2.0                 # Garras Afiadas / Lua Crescente / Bola Ardente: dano no tempo dura +2 s (CT_DOTS)
const CT_CURSE_EXTRA_S := 2.0               # Maldição Contagiosa: +2 s (CT_CURSES)
const CT_CURSE_MULT := 1.3                  # ... e 30% mais forte
## Dano no tempo trocado pelo talento (dicionário inteiro: o efeito do talento substitui o da skill).
## Talentos que SOMAM ao que a skill já tem (base + maestria + evolução; skill_mods "add", decisão 2026-11-17)
const CT_HOLY_MEND_ADD := 0.12              # Golpe Restaurador: +12% do dano vira cura (Golpe Sagrado já cura 15-35%)
const CT_WRATH_HAMMER_ADD_S := 3.0          # Golpe Ardente: a queimadura do Martelo da Ira dura +3 s (dobra)
const CT_HAMMERS_TIME_MULT := 1.5           # Martelos Incansáveis (templário 35): os Martelos Abençoados giram 50% mais tempo
const CT_SMITE_HAMMER_ADD_S := 0.4          # Castigo: o Martelo de Luz (já atordoa 0,6 s) atordoa +0,4 s
const CT_DOTS := {
	"dru_claw": {"dps": 4, "duration": 4 + CT_DOT_EXTRA_S},          # Garras Afiadas
	"dru_moonfire": {"dps": 5, "duration": 4 + CT_DOT_EXTRA_S},      # Lua Crescente
	"ele_fireball": {"dps": 5, "duration": 3 + CT_DOT_EXTRA_S},      # Bola Ardente
}
## Golpe Gêmeo (2026-11-25): veneno da 2ª estocada (dano no tempo sem fogo nem sangramento = ferida, o Eviscerar consome)
const TWIN_POISON := {"dps": 8, "duration": 5}
## Corte Cruzado (2026-11-25): sangramento do X (% do ATK por segundo; o mesmo atacante renova)
const CROSS_BLEED := {"atk_pct": 8, "duration": 4.0}
## Corte em X (assassino 10): o Corte Cruzado já sangra 8% do ATK/s por 4 s (2026-11-25); o talento SOMA (merge_add) -> 12%/s por 6 s
const CT_X_CUT_ADD := {"dot": {"atk_pct": 4.0, "duration": 2.0}}
const CT_CURSES := {   # Maldição Contagiosa: curse da skill x CT_CURSE_MULT e + CT_CURSE_EXTRA_S
	"nec_curse_doom": {"id": "doom", "duration": 10.0 + CT_CURSE_EXTRA_S, "taken_pct": 20 * CT_CURSE_MULT},
	"nec_curse_weakness": {"id": "weakness", "duration": 8.0 + CT_CURSE_EXTRA_S, "weaken_pct": 25 * CT_CURSE_MULT},
}
const CT_SCYTHE_HEAL := {"nec_reap": 0.3, "nec_death_spin": 0.2}    # Foice Sedenta: cura do dano em dobro (0,15 / 0,10)
const CT_FORM_HOWL := {"aspd_pct": 15}      # Uivo da Lua (form_stats): só na forma
const CT_CRUSADE_AURA := 0.6                # Aura de Cruzada (Paladino 20): força do Zelo em aura (era 0,35). Sobe porque o Cruzado perdeu
                                            # Lâmina da Fé (Zelo 50%) e Valor Eterno (Valor 40%), mortos até 18/22: death_knight solo 40/60 -> 7/40
const ATTACK_SPEED_CAP := 60.0              # % máximo de velocidade de ataque
const CHAIN_AFTER_IMPACT := 0.05            # depois do impacto, outra skill/ataque já pode sair (o quadro do golpe ainda aparece)
const HIT_STOP_FRAMES_BASIC := 2
## C8 (combat-plan 2026-11-23, decisão do usuário): skill PESADA = poder >= HEAVY_SKILL_POWER_MULT x o do básico da classe;
## começa em pelo menos HEAVY_SKILL_STARTUP_MIN s (antecipação que se lê de cima; o clipe se ajusta sozinho, EntityView.windup_timing).
## Teto do preparo fora das Supremas: SKILL_STARTUP_MAX. Exceção escrita (conteudo.md): invocação, área grande (raio >=
## BIG_AREA_RADIUS, ou golpe no chão com raio >= GROUND_AREA_RADIUS: o preparo é o aviso), canal e ascensão podem passar do teto até SKILL_STARTUP_EXCEPTION_MAX. Check _check_heavy_startup.
const HEAVY_SKILL_POWER_MULT := 2.0
const HEAVY_SKILL_STARTUP_MIN := 0.2
const SKILL_STARTUP_MAX := 0.3
const BOW_CHARGED_STARTUP := 0.28          # onda 3 da animação (B4): preparo do tiro carregado (Tiro Poderoso, Flecha Perfurante) = o atk_bow_charge puxa a corda a ~1,3x; a recuperação desconta, a duração não muda
const BIG_AREA_RADIUS := 4.0
const GROUND_AREA_RADIUS := 2.0
const SKILL_STARTUP_EXCEPTION_MAX := 0.6
const HIT_STOP_HEAVY_FRAMES := 6           # C2 (combat-plan 2026-11-23): piso do golpe pesado (físico com preparo >= CAST_HEAVY_STARTUP) e do finalizador
const HIT_STOP_CAP_FRAMES := 12            # teto de toda parada (quadros a 60 Hz), já com o stop_mult da família de arma; parada é sempre LOCAL
const HIT_STOP_CONTACT_M := 1.5           # onda 1 da animação: quem bateu só para junto se algum atingido está a até isto (m) da borda dele (contato); projétil/área longe = só a vítima
const DASH_DISTANCE := 3.8             # 2026-11-18 playtest: era 3,2 m / 0,18 s (+19%, mesma velocidade)
const DASH_TIME := 0.2
const DASH_IFRAMES := 0.2             # s invulnerável a golpe direto depois de sair o dash (o dash inteiro; dano no tempo continua)
const DASH_SKILL_STEP := 0.25          # investida anda em passos: para em parede e rio, não salta por cima
## Dash que atravessa objetos (Translocação do Elementalista): passa por pedra, árvore, pilar, caixa...; terreno não
## (rocha das masmorras = `hill`, borda = `cliff`, muro = `wall`, e os selos/portões da Fenda). Antes passava por tudo e
## parava dentro da rocha ou do outro lado da parede do salão (2026-12-14).
const DASH_GHOST_BLOCK_KINDS := ["hill", "cliff", "wall"]
const DASH_LAND_TRIES := 4             # passadas do empurrão na chegada (colisores encostados); sem sair, volta pela linha
const JUMP_VELOCITY := 6.2          # m/s para cima (Espaço): ~0,96 m de altura
const JUMP_GRAVITY := 20.0          # m/s²: ~0,62 s no ar
const DASH_COOLDOWN := 1.6
const DASH_CHARGE_WINDOW := 0.9       # com 2+ cargas: tempo entre um dash e o próximo
## Nós genéricos de dash na teia (2026-11-24, decisão do usuário): todas as classes, em anel na casa do dash
## (TalentsCatalog.dash_nodes, TreeCatalog). [id, nome, nível, mods de TalentDef].
const DASH_MAX_CHARGES := 3            # teto das cargas somadas ("charges" fixa o mínimo, "charges_add" soma)
const DASH_NODE_COST := 2              # pontos por nó, como as evoluções do dash
const DASH_NODES := [
	["dash_long", "Passada Longa", 10, {"distance_mult": 1.2}],
	["dash_breath", "Fôlego", 20, {"cooldown_mult": 0.75}],
	["dash_evade", "Esquiva Firme", 20, {"iframes": 0.15}],
	["dash_extra", "Passo Extra", 30, {"charges_add": 1}]]
const POTION_COOLDOWN := 4.0
# Auto-poção (GDD design/gdd/auto-pocao.md; só o jogador, por personagem, salvo no save)
const AUTO_POTION_HP_DEFAULT := 40          # % de vida de quem nunca mexeu
const AUTO_POTION_MP_DEFAULT := 20          # % de mana de quem nunca mexeu
const AUTO_POTION_PCT_MIN := 10             # limites do ajuste (- +)
const AUTO_POTION_PCT_MAX := 90
const AUTO_POTION_PCT_STEP := 5             # passo do (- +)
const AUTO_POTION_COMBAT_S := 5.0           # s depois do último dano (dado ou levado) que ainda contam como "em luta" (elixir)
const AUTO_POTION_HP_SLOT := 0              # vaga padrão de cada linha (0 = F1)
const AUTO_POTION_MP_SLOT := 1
const AUTO_POTION_ELX_SLOT := 2
const AGGRO_LOSE_TIME := 6.0
const CORPSE_TIME := 2.2                   # onda 1 da animação: o "die" do humanoide (1,21 s) termina e o corpo fica no chão antes de sumir (EntityView.corpse_fade_k)
const PACK_AGGRO_RADIUS := 6.0             # puxou um monstro: os iguais parados a até isto vêm junto (bando)
# ---- sentinelas do povoado e investidas (GuardBrain, RaidSystem) ----
const GUARD_AGGRO := 13.0                  # m: sentinela enxerga monstro
const GUARD_LEASH := 22.0                  # m: não se afasta mais que isto do posto (ou de onde a briga começou, na ronda)
const GUARD_RESPAWN := 65.0                # s até a sentinela caída voltar ao posto
const GUARD_REGEN_MULT := 3.0              # regenera mais rápido que personagem fora de combate
const GUARD_PATROL_PACE := 0.42            # fração da velocidade na ronda
const RAID_RECLAIM_MULT := 1.5           # cada fortaleza retomada (rota calada por `unless`) multiplica as levas dos fronts que sobram
const RAID_RECLAIM_EVERY := 0.8             # ... e as levas voltam 20% mais rápido
# ---- eventos de estrada (RoadEventSystem; GDD design/gdd/living-towns.md 4 e 7) ----
const EVENT_FIRST_S := 90.0               # s de presença no mapa até o 1º evento (+ sorteio de EVENT_JITTER_S)
const EVENT_EVERY_S := 240.0              # s entre eventos (+ sorteio): um a cada 4-7 min
const EVENT_JITTER_S := 180.0
const EVENT_RETRY_S := 30.0               # sem ponto válido: tenta de novo
const EVENT_NEAR_M := 35.0                # o ponto nasce a esta distância do jogador... (fora da tela, mas audível)
const EVENT_FAR_M := 70.0                 # ...até esta
const EVENT_POINT_CD_S := 600.0           # recarga do ponto
const EVENT_LIFETIME := 120.0             # s sem ninguém por perto até expirar
const EVENT_RESOLVE_S := 90.0             # s para resolver depois que alguém chega
const EVENT_ENGAGE_M := 30.0              # "chegou": personagem a esta distância do ponto
const EVENT_LEASH_M := 30.0               # monstro do evento não persegue além disto
const EVENT_MAX_MOBS := 4                 # teto de monstros por evento
const EVENT_MOB_SCALE := 0.8              # quanto a vida/ataque caem quando o nível do ponto é menor que o do monstro (0 = nada, 1 = proporcional)
const EVENT_XP_FRAC := 0.04               # XP do evento = fração do nível (acima de 0,06 vira farm)
const EVENT_COIN_BASE := 5
const EVENT_COIN_PER_LV := 2
const EVENT_BOT_GRACE := 25.0             # s em que o evento é só do jogador (bots esperam)
const EVENT_LEAVE_S := 12.0               # s que o NPC do evento leva indo embora antes de sumir
const RAID_WAVE_CAP := 50                   # teto de invasores por leva (FPS)
## Último front (as outras duas fortalezas retomadas): o cerco joga tudo nele. Leva x isto (além da fúria), teto
## próprio e um líder elite (RAIDS[..]["leader"]). Antes a Torre vinha com ~54 e era espalhada pelos reforços (2026-11-10).
const RAID_LAST_FRONT_MULT := 2.0
const RAID_WAVE_CAP_LAST := 80
## Reforços de cada fortaleza retomada no Bastião (WorldState): eram até 8 de 2.000-3.000 de vida por fortaleza.
const REINFORCE_MAX := 3
const RAID_SORTIE_COOLDOWN := 180.0         # s entre surtidas da catedral (MapDef.sortie)
const RAID_SORTIE_LINGER := 40.0            # s que a surtida leva para voltar e sumir depois da leva
const RAID_MUSTER := 12.0                  # s que a leva espera na garganta (trompas) antes de descer
const RAID_MARCH_PACE := 0.6               # fração da velocidade na marcha (na luta e no recuo, cheia)
# defesa do povoado (BotBrain._defend) e Bastião (RaidSystem._rally: aventureiros perto das muralhas na investida)
const RAID_DEFEND_RANGE := 90.0            # m do povoado: bot mais perto que isto pode largar a caça e defender
const RAID_DEFEND_CHANCE := 0.8            # por leva, cada bot no alcance decide uma vez
const RAID_DEFEND_LEASH := 20.0            # m além da muralha que o defensor persegue um invasor
const RAID_DEFEND_FALLBACK := 0.35         # vida: defensor recua para dentro, atrás das sentinelas...
const RAID_DEFEND_RETURN := 0.7            # ...e volta ao portão com esta vida
const RAID_RALLY_MARGIN := 8.0             # m além da muralha onde vale o Bastião
const RAID_RALLY_DEF_PCT := 40.0           # Bastião: +% defesa física e mágica
const RAID_RALLY_REGEN := 0.015            # Bastião: fração da vida máxima por segundo
# força da investida pelo nível do jogador no mapa: um passo por nível acima de RAID_SCALE_FROM, até RAID_SCALE_TO
# (cada passo: +1 nível e os % abaixo nos invasores; levas ganham reforço em MapsCatalog.RAIDS["scale_extra"])
const RAID_SCALE_FROM := 15
const RAID_SCALE_TO := 20
## Teto por mapa (no lugar de RAID_SCALE_TO): o Bastião (faixa 20-30) acompanha o jogador até o 30 (2026-11-21).
const RAID_SCALE_TO_MAP := {"field_ruins": 30, "city_semeadura": 15, "city_concordia": 15}   # Forte Semeadura (Ato IV): a Ninhada I já é 50, sem passo de força
## Mapas em que todas as rotas atacam juntas: relógio único (m["raid_sync"]) que só anda sem leva viva; ao zerar,
## todas as rotas que valem soltam a leva no mesmo tick (RaidSystem.update_raids). Intervalo x RAID_RECLAIM_EVERY^k.
## Vazio desde o Cerco Vivo do Bastião (design/gdd/bastiao-cerco-vivo.md R1: o field_ruins passou para o SiegeSystem).
const RAID_SYNC_MAPS := {}
## Teto de invasores por leva por mapa (no lugar de RAID_WAVE_CAP; o último front segue em RAID_WAVE_CAP_LAST).
const RAID_WAVE_CAP_MAP := {"field_ruins": 80, "city_concordia": 100}
const RAID_SCALE_HP_PCT := 8.0
const RAID_SCALE_ATK_PCT := 6.0
const RAID_SCALE_DEF_PCT := 6.0
const RAID_SCALE_XP_PCT := 8.0
const BOT_MED_POTION_LEVEL := 8            # bot daqui para cima usa e compra as poções (M) (35%)
const DORMANT_RANGE := 40.0                # monstro sem alvo e sem personagem a até isto dorme (não pensa/anda; custo da sim)
const PLAYER_RESPAWN_TIME := 3.0
const RESPAWN_SHARE := 0.5                 # renasce com metade da vida e da mana
const LEVEL_UP_RESTORE := 0.3              # subir de nível devolve 30% da vida e da mana
const REGEN_HP_PCT := 0.02                 # fora de combate: % da vida por segundo
const REGEN_MP_PCT := 0.015                # fora de combate: % da mana por segundo (+ REGEN_MP_FLAT)
const REGEN_MP_FLAT := 1.0
## Joias de mana (pedido do jogador 2026-11-16: "o Berserker fica sem mana"; tools/tests/mana_probe.tscn). Por tier de
## COMMON_TIER_LEVELS [1, 8, 16, 24, 32, 40, 48, 54, 58]; nos temas corpo a corpo (GearCatalog.THEMES). Amuleto: % da mana máxima a cada
## abate (Stats.mp_on_kill). Capa: % da mana máxima por s a mais só em combate (Stats.mp_regen_combat). Anéis ficam sem.
const MANA_ACC_THEMES := ["guerreiro", "cacador", "protetor", "bravo", "batedor"]
const MANA_KILL_PCT := [4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.0, 16.0]     # 48 = k45; 54: Ato IV; 58: Ato V
const MANA_KILL_PCT_K45 := 12.0
const MANA_COMBAT_REGEN := [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.4]
const MANA_COMBAT_REGEN_K45 := 1.0
## Sábio: a mana do tema fica no amuleto, regen em combate (% da mana máxima por s; base REGEN_MP_PCT 1,5). Spec acessórios F5.
const MANA_SAGE_THEMES := ["sabio", "clerigo", "arcano", "mistico"]
const MANA_SAGE_REGEN := [0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7]
const MANA_SAGE_REGEN_K45 := 0.5
## Acessórios (capa, amuleto, anel; spec production/qa/accessory-rework-spec-2026-11-17.md). Atributo = linear de hoje no nível
## ACC_CURVE_REF_LEVEL (t2) x GROWTH^((nível - REF) / STEP): ~+50% por tier, nenhum tier abaixo da fórmula linear antiga.
const ACC_CURVE_REF_LEVEL := 16.0          # F1/F2: nível onde a curva nova = a linear antiga (fixo por decisão)
const ACC_CURVE_GROWTH := 1.5              # F1/F2: x por passo (faixa segura 1,4-1,6)
const ACC_CURVE_STEP := 8.0                # F1/F2: níveis por passo (= distância entre tiers)
const ACC_RING_ATK := [0, 1, 2, 3, 4, 5, 6, 7, 8]   # (48 = k45; 54: Ato IV; 58: Ato V) F3: ATK plano (guerreiro/caçador) ou MATK (sábio) do anel por tier (spec; alavanca 3/3/4 desfeita 2026-11-17)
const ACC_RING_ATK_K45 := 6
const ACC_AMULET_HP_PCT := [1.0, 1.5, 2.0, 2.5, 3.0, 3.0, 3.0, 3.0, 3.0]   # F4: vida % do amuleto (todos os temas), por tier
const ACC_AMULET_HP_PCT_K45 := 3.0
const ACC_UNIQUE_MULT := 1.25              # F6: único = x a comum do mesmo slot e nível...
const ACC_UNIQUE_NEXT_CAP := 0.9           # ...limitado a x a comum do tier seguinte
## Acessórios lendários por build (spec production/qa/legendary-accessories-spec-2026-11-16.md, re-base da rev2 dos acessórios):
## Manto/Medalhão/Anel/Sinete nos níveis ACT2_SET_LEVELS; atributos/DEF pela curva F1/F2 x LEGENDARY_MULT; papéis e mana no valor k45.
## LEG_ACC_STEP = valor de cada stat por nível de LEG_ACC_LEVELS [35, 40, 45, 50, 55, 60] (50 = 45 + passo do 40->45, Ato III §6.4;
## 55 = 50 + passo do 45->50, Ato IV §6.4; 60 = 55 + passo do 50->55, Ato V §6.4; tetos CRIT_DMG_CAP etc. valem na soma);
## LEG_ACC_BUILDS = stat de cada peça por build.
const LEG_ACC_PIECES := ["cape", "amulet", "ring", "signet"]
const LEG_ACC_LEVELS := [35, 40, 45, 50, 55, 60]     # níveis dos acessórios lendários (55: Ato IV §8.3; 60: Ato V §8.3; a malha/cor do Ato II segue ACT2_SET_LEVELS)
const LEG_ACC_STEP := {
	"atk_pct": [1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "matk_pct": [1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "aspd_pct": [2.5, 3.0, 4.0, 5.0, 6.0, 7.0], "crit": [1.5, 2.0, 2.5, 3.0, 3.5, 4.0],
	"crit_dmg_pct": [5.0, 6.5, 8.0, 9.5, 11.0, 12.5], "lifesteal": [1.0, 1.5, 2.0, 2.5, 3.0, 3.5], "hp_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0], "def_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
	"dr_pct": [2.0, 2.5, 3.0, 3.5, 4.0, 4.5], "block": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0], "evasion": [1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "threat_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0],
	"heal_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0], "buff_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0], "radiance": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0], "pet_pct": [5.0, 6.5, 8.0, 9.5, 11.0, 12.5],
	"fire_pct": [2.5, 3.0, 4.0, 5.0, 6.0, 7.0], "frost_pct": [2.5, 3.0, 4.0, 5.0, 6.0, 7.0], "storm_pct": [2.5, 3.0, 4.0, 5.0, 6.0, 7.0], "backstab": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
	"cdr": [1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "speed_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0], "dot_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0], "cc_resist_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0],
	"mp_cost_pct": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0], "summon_time_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0],
}
const LEG_ACC_BUILDS := {
	"guardiao": {"cape": "dr_pct", "amulet": "threat_pct", "ring": "block", "signet": "cc_resist_pct"},
	"cruzado": {"cape": "cc_resist_pct", "amulet": "atk_pct", "ring": "crit_dmg_pct", "signet": "mp_cost_pct"},
	"templario": {"cape": "block", "amulet": "atk_pct", "ring": "crit", "signet": "crit_dmg_pct"},
	"carniceiro": {"cape": "lifesteal", "amulet": "aspd_pct", "ring": "crit", "signet": "mp_cost_pct"},
	"executor": {"cape": "hp_pct", "amulet": "atk_pct", "ring": "crit_dmg_pct", "signet": "cc_resist_pct"},
	"punhos": {"cape": "evasion", "amulet": "aspd_pct", "ring": "crit", "signet": "lifesteal"},
	"sacerdote": {"cape": "mp_cost_pct", "amulet": "heal_pct", "ring": "buff_pct", "signet": "radiance"},
	"inquisidor": {"cape": "mp_cost_pct", "amulet": "matk_pct", "ring": "radiance", "signet": "crit_dmg_pct"},
	"batalha": {"cape": "block", "amulet": "atk_pct", "ring": "heal_pct", "signet": "buff_pct"},
	"guardiao_verde": {"cape": "dr_pct", "amulet": "threat_pct", "ring": "hp_pct", "signet": "cc_resist_pct"},
	"fera": {"cape": "lifesteal", "amulet": "atk_pct", "ring": "aspd_pct", "signet": "dot_pct"},
	"xama": {"cape": "mp_cost_pct", "amulet": "pet_pct", "ring": "summon_time_pct", "signet": "buff_pct"},
	"cacador": {"cape": "evasion", "amulet": "pet_pct", "ring": "atk_pct", "signet": "crit"},
	"atirador": {"cape": "speed_pct", "amulet": "atk_pct", "ring": "crit_dmg_pct", "signet": "cdr"},
	"lanceiro": {"cape": "hp_pct", "amulet": "atk_pct", "ring": "dot_pct", "signet": "evasion"},
	"laminas": {"cape": "evasion", "amulet": "backstab", "ring": "dot_pct", "signet": "crit_dmg_pct"},
	"duelista": {"cape": "def_pct", "amulet": "atk_pct", "ring": "crit", "signet": "crit_dmg_pct"},
	"corsario": {"cape": "def_pct", "amulet": "crit", "ring": "crit_dmg_pct", "signet": "cdr"},
	"fogo": {"cape": "mp_cost_pct", "amulet": "fire_pct", "ring": "dot_pct", "signet": "crit_dmg_pct"},
	"gelo": {"cape": "hp_pct", "amulet": "frost_pct", "ring": "matk_pct", "signet": "mp_cost_pct"},
	"raio": {"cape": "mp_cost_pct", "amulet": "storm_pct", "ring": "crit", "signet": "crit_dmg_pct"},
	"invocador": {"cape": "mp_cost_pct", "amulet": "pet_pct", "ring": "summon_time_pct", "signet": "matk_pct"},
	"ceifador": {"cape": "lifesteal", "amulet": "matk_pct", "ring": "crit_dmg_pct", "signet": "cc_resist_pct"},
	"pestilento": {"cape": "mp_cost_pct", "amulet": "dot_pct", "ring": "matk_pct", "signet": "cdr"},
}
const LEG_ACC_BUILD_MULT := {}            # ajuste fino por build (sem entrada = 1,0); F-LA1: G_acc > 0,08 = baixar
const LEG_ACC_DROP_SHARE := 0.25          # chance do lendário sorteado no 35/40/45/50/55 ser um acessório (como SHIELD_LEGENDARY_SHARE)
## Stats novos dos acessórios lendários (spec §3): tetos.
const CRIT_DMG_CAP := 40.0                # % a mais no multiplicador do crítico (CRIT_MULT 1,5 -> até 1,9)
const DOT_PCT_CAP := 60.0                 # % a mais de dano no tempo que você aplica
const CC_RESIST_CAP := 50.0               # % a menos de duração de atordoar/prender/lentidão em você
const CC_DR_WINDOW := 8.0                 # C7 (combat-plan 2026-11-23): retorno decrescente de controle nos MONSTROS (CcDrSystem):
const CC_DR_MULTS := [1.0, 0.5, 0.25]     # 1ª/2ª/3ª lentidão, raiz ou atordoar em CC_DR_WINDOW s; depois imune CC_DR_WINDOW s
const MP_COST_CAP := 30.0                 # % a menos de custo de mana das skills
const SUMMON_TIME_CAP := 60.0             # % a mais de duração das invocações com tempo
const HIT_FLASH_TIME := 0.12               # piscada branca de quem apanha
const NOTICE_CD := 3.0                     # aviso repetido (bolsa cheia ao pisar no baú) espera isto
const ENTITY_RADIUS := 0.45

# --- equipamento gerado (data/catalog/gear_catalog.gd) ---
# poder de item escala com o nível: fator = (nível + OFFSET) / (REF + OFFSET); nível REF = valores-base da tabela
const GEAR_REF_LEVEL := 24.0
const GEAR_LEVEL_OFFSET := 4.0
const GEAR_ATTR_PRIMARY_PER_LEVEL := 0.62     # pontos do atributo principal por nível (peça de peso 1)
const GEAR_ATTR_SECONDARY_PER_LEVEL := 0.3
const COMMON_TIER_LEVELS := [1, 8, 16, 24, 32, 40, 48, 54, 58]     # 32 e 40: Ato II (GDD F10); 48: Ato III (§6.3); 54: Ato IV (§6.3, "de Quitina-Ferro"); 58: Ato V (§6.3, "de Bronze Jurado")
## Preços e números dos catálogos (antes soltos em gear/items/skills_catalog, game_data e stats; mesmos valores)
const STARTER_WEAPON_PRICES := [40, 220, 700, 1800]     # armas comuns escritas à mão, por tier (COMMON_TIER_LEVELS)
const STARTER_ARMOR_PRICES := [30, 180, 600, 1500]
const GEAR_PRICE_BASE := 20.0                # equipamento gerado: (base + nível² x isto) x peso da peça x mult
const GEAR_PRICE_PER_LV2 := 2.5
const LEGEND_MATK_FROM_ATK := 0.9            # arma lendária de build mágica: MATK no mínimo isto x ATK
const PLUS_PRICE_PCT := 0.25                 # cada +N do aprimoramento: +25% no preço
const MASTERY_POWER_PER_LV := 0.12           # maestria padrão por nível: +12% poder, -4% MP, -5% recarga
const MASTERY_MP_PER_LV := 0.04
const MASTERY_CD_PER_LV := 0.05
const ATK_BASE := 4.0                        # ATK e MATK de todo personagem: base + nível x isto
const ATK_PER_LEVEL := 0.8
const PATK_PER_FOR_RANGED := 0.3             # arco/rifle: FOR ajuda o ATK físico só isto por ponto (antiga escala)
const PATK_FOR_DAGGER_SHARE := 0.6           # adaga e garra: a FOR vale isto do normal (a AGI pesa mais)
const LEG_FRENZY_TIME := 4.0                 # s das cargas do Frenesi (arma lendária dos Gêmeos)
const LEG_DOT_TIME := 3.0                    # s do sangramento/veneno das armas lendárias (Fera, Lâminas)
const OFFHAND_WEAPON_ATK_MULT := 0.6          # empunhando duas: a 2ª arma soma 60% do ATK (atributos inteiros)

# --- lendários: um conjunto por classe a cada 5 níveis ---
const GEAR_DROP_CHANCE := 0.02                # calça/capa/amuleto/anel comum, por monstro morto
const GEAR_DROP_CHANCE_BOSS := 0.5
const GEAR_SHOP_TIERS := 2                    # mercador vende esses tiers; os de cima só caem de monstro
const LEGENDARY_LEVELS := [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]     # 35, 40 e 45: Ato II (GDD F10); 50: Ato III (§6.3, tier 9, 10 moedas); 55: Ato IV (§6.3, tier 10, 11 moedas); 60: Ato V (§6.3, tier 11, 12 moedas)
const LEGENDARY_MULT := 1.2                   # ATK/DEF/atributos vs. item comum do mesmo nível
const LEGENDARY_DROP_CHANCE := 0.01           # por monstro morto (1 em 100); cada membro do grupo rola o seu
const LEGENDARY_DROP_CHANCE_BOSS := 0.4
## Arma lendária: efeito próprio da build (`legend` da build + LEGEND_NUMBERS acima); aqui só os limites comuns
const LEG_THORNS_RANGE := 4.0
## Armas lendárias com papel (Paladino e Clérigo de Batalha; GearCatalog.WEAPON_ROLES): espada/montante ataca, maça/martelo
## defende, escudo do conjunto dá utilidade. Números [base, por tier] como LEGEND_NUMBERS.
const LEG_SWORD_ATK_MULT := 1.08            # espada/montante do conjunto: ATK x isto (sem MATK)
const LEG_HAMMER_ATK_MULT := 1.25           # martelo de ataque do Templário (maça, papel "offense"): 38 x 1,25 = 47,5 = a espada de ataque (44 x 1,08)
const LEG_MACE_DEF_PER_ATK := 0.4           # maça/martelo do conjunto: DEF = ATK dela x isto (MATK 0)
const LEG_BATTLE_MACE_ATK_MULT := 1.1       # maça do Clérigo de Batalha: troca o MATK por ATK x isto (e DEF)
const LEG_ROLE_NUMBERS := {
	"bulwark": {"pct": [3, 0.6], "icd": 4.0, "time": 5.0},     # Baluarte (maça): golpe dá barreira de pct% da vida máx.; 1 a cada icd s; dura time s
	"determination": {"max": 5, "dmg": [2, 0.1], "heal": [3, 0.15], "icd": 2.0, "time": 6.0},   # Determinação (escudo): por carga +dmg% dano, +heal% cura recebida
}
const LEG_BULWARK_BUFF := "legend_bulwark"
const LEG_DETERMINATION_BUFF := "legend_determination"
const LEG_RIPOSTE_RANGE := 4.0             # contra-ataque só em quem bate de perto
const LEG_CHAIN_RANGE := 6.0               # salto do básico (corrente) até o próximo inimigo
const LEG_WARD_TIME := 6.0
const MEND_SELF_MULT := 0.4               # Clérigo de Batalha: golpe que cura (mend) rende só isto quando o mais ferido é você
const LEG_SHOT_ICD := 1.2                  # Bala na Agulha (Corsário): no máximo um tiro de graça a cada isto
## Bravata (Corsário): cargas em você ("combo_gain" das skills, até MAX, somem em TIME s sem ganhar outra);
## "combo_spend" (Tiro Entre os Olhos) gasta todas de uma vez
const BRAVADO_BUFF := "bravado"
const BRAVADO_MAX := 5
const BRAVADO_TIME := 12.0
const LEG_PENANCE_TIME := 5.0              # Penitência (Templário): cargas no alvo somem sem golpe por este tempo
const LEG_WOUND_TIME := 5.0                 # Ferida Aberta (Lanceiro): feridas no alvo somem juntas sem golpe por este tempo
## Lendários do 50 (design/gdd/ato3-lendarios-50.md, onda 0): toda peça do conjunto de build do 50 tem efeito próprio
## (ItemDef.piece_fx, de GearCatalog.LEG50 + LEG50_NUMBERS; regras em PieceEffects). Cada peça vale sozinha; efeito que cita
## skill só age se o personagem a tem. Números SÓ aqui: LEG50_NUMBERS[<build>][<peça>] = {x, y, icd, n} (n = max_hits do on_trigger hit:<skill>; no GDD "LEG50_<BUILD>_<PEÇA>").
## Orçamento F-L50a: armadura 0,01-0,03, arma 0,02-0,04, mão sec. 0,01-0,02, soma <= LEG50_GAIN_MAX (boss_probe --l50_off=all).
const LEG50_LEVEL := 50
## Ato IV (§8.3, opção (a) aprovada 2026-11-27): o conjunto de build do 55 veste a malha do 50 (kit extra _a3) numa 5ª cor da
## escada, "quitina e âmbar": osso-esverdeado, destaque âmbar fosco, brilho verde-musgo (nada de roxo, D14). Peças do 55 levam
## os mesmos efeitos de peça do 50 (LEG50/LEG50_NUMBERS). Por build ("<classe>_<build>"): [cor, destaque, brilho].
const ACT4_SET_LEVEL := 55
## Ato V (§8.3; decisão do usuário 2026-12-03: malha própria por build no 60, WP7/WP11). Até a malha existir o conjunto do 60 é só
## dado e veste o visual do 55 (GearCatalog.act4_of aceita nível >= ACT4_SET_LEVEL): a malha do 50 na cor "quitina e âmbar".
const ACT5_SET_LEVEL := 60
const ACT4_COLORS := {
	"paladin_guardiao": [Color(0.8, 0.84, 0.68), Color(0.7, 0.5, 0.22), Color(0.55, 0.78, 0.34)],
	"paladin_cruzado": [Color(0.82, 0.85, 0.7), Color(0.74, 0.54, 0.24), Color(0.6, 0.82, 0.36)],
	"paladin_templario": [Color(0.78, 0.82, 0.66), Color(0.66, 0.44, 0.18), Color(0.58, 0.8, 0.3)],
	"berserker_carniceiro": [Color(0.74, 0.78, 0.62), Color(0.62, 0.4, 0.18), Color(0.52, 0.74, 0.3)],
	"berserker_executor": [Color(0.78, 0.82, 0.66), Color(0.66, 0.46, 0.2), Color(0.55, 0.78, 0.32)],
	"berserker_punhos": [Color(0.76, 0.8, 0.64), Color(0.7, 0.5, 0.22), Color(0.58, 0.8, 0.34)],
	"bishop_sacerdote": [Color(0.84, 0.87, 0.74), Color(0.76, 0.58, 0.3), Color(0.62, 0.84, 0.42)],
	"bishop_inquisidor": [Color(0.8, 0.84, 0.7), Color(0.72, 0.52, 0.24), Color(0.6, 0.82, 0.38)],
	"bishop_batalha": [Color(0.8, 0.83, 0.68), Color(0.7, 0.5, 0.22), Color(0.56, 0.8, 0.34)],
	"druid_guardiao_verde": [Color(0.74, 0.8, 0.6), Color(0.62, 0.42, 0.18), Color(0.5, 0.76, 0.3)],
	"druid_fera": [Color(0.76, 0.8, 0.62), Color(0.68, 0.46, 0.2), Color(0.54, 0.78, 0.32)],
	"druid_xama": [Color(0.8, 0.84, 0.68), Color(0.72, 0.52, 0.26), Color(0.6, 0.82, 0.38)],
	"ranger_cacador": [Color(0.78, 0.82, 0.64), Color(0.7, 0.5, 0.22), Color(0.56, 0.8, 0.34)],
	"ranger_atirador": [Color(0.76, 0.8, 0.64), Color(0.66, 0.44, 0.2), Color(0.54, 0.78, 0.32)],
	"ranger_lanceiro": [Color(0.78, 0.81, 0.64), Color(0.7, 0.48, 0.2), Color(0.56, 0.78, 0.3)],
	"assassin_laminas": [Color(0.72, 0.77, 0.6), Color(0.62, 0.42, 0.18), Color(0.5, 0.76, 0.28)],
	"assassin_duelista": [Color(0.78, 0.82, 0.66), Color(0.7, 0.5, 0.22), Color(0.56, 0.8, 0.34)],
	"assassin_corsario": [Color(0.76, 0.8, 0.64), Color(0.68, 0.46, 0.2), Color(0.54, 0.78, 0.32)],
	"elementalist_fogo": [Color(0.8, 0.83, 0.66), Color(0.76, 0.52, 0.2), Color(0.6, 0.8, 0.32)],
	"elementalist_gelo": [Color(0.82, 0.86, 0.72), Color(0.72, 0.54, 0.28), Color(0.6, 0.84, 0.42)],
	"elementalist_raio": [Color(0.8, 0.84, 0.68), Color(0.74, 0.54, 0.24), Color(0.62, 0.84, 0.36)],
	"necromancer_invocador": [Color(0.74, 0.78, 0.62), Color(0.64, 0.44, 0.2), Color(0.52, 0.76, 0.3)],
	"necromancer_ceifador": [Color(0.72, 0.76, 0.6), Color(0.62, 0.4, 0.18), Color(0.5, 0.74, 0.28)],
	"necromancer_pestilento": [Color(0.74, 0.79, 0.6), Color(0.64, 0.44, 0.2), Color(0.54, 0.78, 0.3)],
}
const LEG50_GAIN_MAX := 0.12
const LEG50_CHARGE_BONUS := 1                 # luvas de Cargas com o nó da teia já comprado: +1 carga...
const LEG50_CHARGE_CAP := 4                   # ... até isto (sem o nó: SKILL_CHARGE_MAX)
const LEG50_MANA_GUARD_CAP_ADD := 10.0        # teto da Barreira de Mana sobe no máximo isto (30 -> 40)
const LEG50_MANA_EFF_CAP := 0.5               # 1 MP da Barreira absorve no máximo 1 + isto de dano
const LEG50_ALLY_RANGE := 8.0                 # alcance dos efeitos de grupo das peças
const LEG50_TRIGGER_ICD := 6.0                # recarga padrão de on_trigger sem "icd"
const LEG50_BOT_TRIGGER_BIAS := 1.25          # bot: peso a mais da skill que dispara um efeito de peça vestida
const LEG50_FOE_RANGE := 4.0                  # despertares que saltam para o inimigo mais perto (Lanceiro, Praga)
const LEG50_STUN_SPLASH := 3.0                # Julgamento Desperto: raio do atordoar em volta do alvo...
const LEG50_STUN_SPLASH_MAX := 2              # ... em até tantos inimigos comuns (chefe nunca)
const LEG50_WAVE_RADIUS := 3.0                # Baluarte Desperto (Cruzado): raio da onda quando a barreira quebra
const LEG50_FIST_SPLASH := 2.0                # Punho Vingativo Desperto: raio do contra-ataque em volta
const LEG50_LOW_HP := 0.35                    # Égide Desperta: aliado abaixo disto da vida ganha a Égide maior
const LEG50_PENANCE_MIN := 3                  # Penitência nunca explode com menos cargas que isto
const LEG50_ZONE_RADIUS := 2.5                # chão deixado por despertar/peça sem raio próprio
const LEG50_CAST_RANGE := 12.0                # gatilho que lança skill no inimigo mais perto: alcance da busca
const LEG50_NUMBERS := {
	"guardiao": {"head": {"x": 2}, "body": {"x": 6.0}, "legs": {"x": 5.0}, "boots": {"x": 2.0, "icd": 4.0},
		"weapon": {"x": 1}, "weapon2": {"x": 50.0}, "offhand": {"x": 3.0, "icd": 12.0}},
	"cruzado": {"head": {"x": 5.0}, "body": {"x": 10.0}, "legs": {"x": 5.0}, "boots": {"x": 5.0, "y": 3.0, "icd": 4.0},
		"weapon": {"x": 0.6}, "weapon2": {"x": 60.0}},
	"templario": {"head": {"x": 1}, "body": {"x": 1}, "legs": {"x": 4.0}, "boots": {"x": 1, "icd": 0.0},
		"weapon": {"x": 4.0}, "weapon2": {"x": 1}, "offhand": {"x": 2.0}},
	"carniceiro": {"head": {"x": 1}, "body": {"x": 6.0}, "legs": {"x": 6.0}, "boots": {"x": 5, "icd": 6.0},
		"weapon": {"x": 10.0, "y": 40.0}, "offhand": {"x": 3.0}},
	"executor": {"head": {"x": 3.0}, "body": {"x": 5.0}, "legs": {"x": 1}, "boots": {"icd": 15.0}, "weapon": {"x": 1}},
	"punhos": {"head": {"x": 2.0, "y": 1.0, "icd": 3.0}, "body": {"x": 3.0}, "legs": {"x": 15.0}, "boots": {"x": 1, "icd": 4.0},
		"weapon": {"x": 40.0}, "offhand": {"x": 3.0}},
	"sacerdote": {"head": {"x": 8.0}, "body": {"x": 1}, "legs": {"x": 0.4}, "boots": {"icd": 6.0}, "weapon": {"x": 100.0}, "offhand": {"x": 2.0}},
	"inquisidor": {"head": {"x": 4.0, "y": 4.0}, "legs": {"x": 8.0}, "gloves": {"x": 5.0}, "boots": {"x": 12.0}, "weapon": {"x": 25.0}},
	"batalha": {"head": {"x": 3.0}, "body": {"x": 3.0}, "legs": {"x": 4.0}, "boots": {"x": 0.25, "y": 4.0}, "weapon": {"x": 8.0},
		"offhand": {"x": 4.0, "icd": 12.0}},
	"guardiao_verde": {"head": {"x": 5.0}, "body": {"x": 6.0}, "legs": {"x": 15.0}, "boots": {"x": 5.0, "icd": 0.0}, "weapon": {"x": 1}},
	"fera": {"head": {"x": 6.0}, "body": {"x": 15.0}, "legs": {"x": 5.0}, "boots": {"icd": 4.0}, "weapon": {"x": 2}, "offhand": {"x": 3.0}},
	"xama": {"head": {"x": 6.0}, "body": {"x": 15.0}, "legs": {"x": 8.0}, "boots": {"x": 0.25, "y": 5.0}, "weapon": {"x": 40.0}},
	"cacador": {"head": {"x": 3.0}, "body": {"x": 6.0}, "legs": {"x": 10.0}, "boots": {"x": 60.0, "icd": 8.0}, "weapon": {"x": 15.0}},
	"atirador": {"head": {"x": 5.0}, "body": {"x": 1}, "legs": {"x": 8.0}, "boots": {"x": 2.0, "icd": 0.0}, "weapon": {"x": 1.0}},
	"lanceiro": {"head": {"x": 1}, "body": {"x": 2.0}, "legs": {"x": 10.0}, "boots": {"icd": 0.0}, "weapon": {"x": 50.0}},
	"laminas": {"head": {"x": 6.0}, "body": {"x": 6.0}, "legs": {"x": 3.0}, "boots": {"x": 10.0, "icd": 0.0}, "weapon": {"x": 2.0},
		"offhand": {"x": 4.0}},
	"duelista": {"head": {"x": 1}, "body": {"x": 4.0}, "legs": {"x": 0.25}, "boots": {"x": 1.5, "icd": 0.0}, "weapon": {"x": 20.0},
		"offhand": {"x": 1}},
	"corsario": {"head": {"x": 1}, "body": {"x": 4.0}, "legs": {"x": 6.0}, "boots": {"x": 1}, "weapon": {"x": 5.0, "y": 0.3},
		"offhand": {"x": 40.0, "icd": 0.0}},
	"fogo": {"head": {"x": 6.0, "y": 5.0}, "body": {"x": 4.0}, "legs": {"x": 15.0}, "boots": {"x": 1}, "weapon": {"x": 2.0}},
	"gelo": {"head": {"x": 0.25}, "body": {"x": 5.0}, "legs": {"x": 10.0}, "boots": {"x": 60.0, "icd": 0.0}, "weapon": {"x": 4.0, "y": 25.0}},
	"raio": {"head": {"x": 4.0, "y": 0.3}, "body": {"x": 3.0}, "legs": {"x": 4.0}, "boots": {"x": 1.0, "icd": 0.0}, "weapon": {"x": 1}},
	"invocador": {"head": {"x": 6.0}, "body": {"x": 5.0}, "legs": {"x": 12.0}, "boots": {"x": 12.0, "icd": 0.0}, "weapon": {"x": 3.0, "y": 25.0}},
	"ceifador": {"head": {"x": 5.0}, "body": {"x": 5.0}, "legs": {"x": 5.0}, "boots": {"x": 1.0, "icd": 0.0, "n": 5.0}, "weapon": {"x": 3.0}},     # botas: n = até 5 inimigos distintos por Giro
	"pestilento": {"head": {"x": 6.0}, "body": {"x": 2.0}, "legs": {"x": 5.0}, "boots": {"x": 20.0}, "weapon": {"icd": 0.0}},
}
const PLUS_ELF_LEVEL := 20                  # lendário deste nível (Glória) aprimora com materiais élficos
const PLUS_ELF_GOLD_MULT := 0.6
const PLUS_DAWN_LEVEL := 25                 # lendário 25+ (Bastião da Aurora) aprimora com Prata Consagrada e Fragmento da Aurora
const PLUS_DAWN_GOLD_MULT := 0.6
const PLUS_HORDE_LEVEL := 35                # lendário 35 (Ato II, 30-35; decisão do jogador 2026-12-07): Insígnia da Horda até +5 e Presa de Troll do +6 (filhote 35)
const PLUS_HORDE_GOLD_MULT := 0.6           # (antes caía na Prata/Fragmento da Aurora, que só caem nos mapas 21-30)
const PLUS_HORDE_BADGE := "horde_badge"
const PLUS_HORDE_STEEL := "troll_tusk"          # o Aço Negro Orc só cai de orc 37+
const PLUS_KHARZUN_LEVEL := 40              # lendário 40+ (Monte Kharzun, D11): Aço Anão até +5 e Brasa de Kharzun do +6 em diante
const PLUS_KHARZUN_GOLD_MULT := 0.6
const PLUS_KHARZUN_STEEL := "dwarf_steel"
const PLUS_KHARZUN_EMBER := "kharzun_ember_core"
## Lendários 50/55/60 aprimoram com os materiais dos monstros do próprio ato, em qualquer ferreiro (decisão do jogador
## 2026-12-08: "só caem a fita e a porcelana"). Do maior nível para o menor: a 1ª linha com level <= nível da peça vale.
## low = +1..+5, high = +6..+9; ouro × PLUS_ACT_GOLD_MULT. O Aço Anão/Brasa fica só para o 40/45 (PLUS_KHARZUN_*).
const PLUS_ACT_MATS := [
	{"level": 60, "low": "votive_bronze", "high": "votive_ember"},         # Ato V, Votivos
	{"level": 55, "low": "living_chitin", "high": "synapse_gland"},        # Ato IV, Enxame
	{"level": 50, "low": "festim_ribbon", "high": "weeping_porcelain"},    # Ato III, Lumeria
]
const PLUS_ACT_GOLD_MULT := 0.6
## Telas da forja e do refino (GDD design/gdd/forja-e-refino-ui.md §7/§9): só apresentação.
const CRAFT_BAND_BELOW := 10                 # "Minha faixa": receitas de nível (seu nível - N) até o seu
const CRAFT_BATCH_MAX := 20                  # teto do "Criar xN"
const SOURCES_SHOWN := 4                     # fontes no ⓘ "de onde vem"
const REFINE_CONFIRM_GOLD := 1000            # "Até +N" com total >= isto pede confirmação
const KHARZUN_JEWEL_LEVEL := 45              # joias/capas de Kharzun (receita com troféu de chefe)
const KHARZUN_JEWEL_MULT := 1.1               # sobre a peça comum do mesmo nível: o troféu pesa
const KHARZUN_JEWEL_GOLD := 1500              # ouro da receita (tier 40 cobra 720)
## Joias e capas 50 de Lumeria (Ato III §8, WP11): receita com troféu de chefe do Excesso (RecipesCatalog.lumeria_recipes).
const LUMERIA_JEWEL_LEVEL := 50
const LUMERIA_JEWEL_MULT := 1.1               # sobre a peça comum do mesmo nível (como o k45): o troféu pesa
## Joias e capas 55 "da Semeadura" (Ato IV §8.2; as peças e receitas são do WP11): sobre a comum do mesmo nível. Faixa 1,0-1,2.
const SEMEADURA_JEWEL_MULT := 1.1
const SEMEADURA_JEWEL_LEVEL := 55            # GearCatalog.semeadura_jewels (`<peça>_<tema>_s55`); papéis/mana do tier comum 54
const SEMEADURA_JEWEL_GOLD := 3000            # ouro da receita (tier 54 cobra 1280, l50 2400)
const SEMEADURA_JEWEL_CHITIN := 10            # Quitinas Vivas por receita (§8.2)
const SEMEADURA_JEWEL_GLAND := 6              # Glândulas de Sinapse por receita (§8.2)
## Troféus de chance (§8.4, (H)): chefes de campo (Foice da Debulhadora / Seda da Avó) e o Lobo do Coro (Chefe de Mundo).
## Os troféus dos chefes de masmorra e do 55 caem sempre (100%). Faixa segura 0,2-0,5.
const SWARM_FIELD_TROPHY_CHANCE := 0.35
const SWARM_LOBE_TROPHY_CHANCE := 0.25
## Joias e capas 60 "da Concórdia" (Ato V §8.2/§8.4, WP11): `<peça>_<tema>_c60`, só por receita com Bronze Jurado + Brasa de
## Juramento + troféu dos chefes do Tributo (RecipesCatalog.concordia_recipes). Papéis/mana do tier comum 58. Mult. faixa 1,0-1,2.
const CONCORDIA_JEWEL_LEVEL := 60
const CONCORDIA_JEWEL_MULT := 1.1
const CONCORDIA_JEWEL_GOLD := 3600            # ouro da receita (tier 58 cobra 1620, s55 3000)
const CONCORDIA_JEWEL_BRONZE := 10            # Bronzes Jurados por receita
const CONCORDIA_JEWEL_EMBER := 6              # Brasas de Juramento por receita
## Troféus de chance do Ato V (§8.4, (H)): chefes de campo (Bandeira de Hargo / Corrente Partida) e a Corneta do Arauto (Chefe de
## Mundo). Masmorras, o Campeão Eterno e a raide soltam o deles sempre (100%). Faixa segura 0,2-0,5.
const VOTIVE_FIELD_TROPHY_CHANCE := 0.35
const VOTIVE_HERALD_TROPHY_CHANCE := 0.25
const LUMERIA_JEWEL_GOLD := 2400              # ouro da receita (tier 48 cobra 980, k45 1500)
const LUMERIA_JEWEL_RIBBON := 10              # Fitas do Festim por receita
const LUMERIA_JEWEL_PORCELAIN := 6            # Porcelanas Chorosas por receita
## Vinho Claro (alquimia, cadeia da Destiladora; GDD ato3 §5): poção forte de MP
const CLEAR_WINE_MANA_PCT := 0.6
## Balin (Lumeria) vende os materiais do lendário 40+ com frete (2026-12-08: no 45 o jogador chega sem eles): × preço do item
const SHOP_FREIGHT_MULT := {"dwarf_steel": 5.0, "kharzun_ember_core": 5.0}
const PLUS_KHARZUN_SMITHS := ["dwarf_smith", "lumeria_dwarf_smith"]   # só os Ferreiros Anões (Thrain no Kharzun, Balin em Lumeria, D13) aprimoram o lendário 40+
const LEGENDARY_COINS_BOSS := 2              # chefe (e Rei) solta 2 moedas lendárias; monstro comum, 1
## O lendário cai como Moeda Lendária; a Relicária troca: peça do tier i (LEGENDARY_LEVELS) custa i+1 moedas
const LEGENDARY_START_MAP := "city_aldara"     # primeiro mapa: o 1º conjunto (tier de LEGENDARY_LEVELS[0]) cai mais
const LEGENDARY_START_MAP_CHANCE := 0.04       # por monstro comum (1 em 25) no primeiro mapa, só no 1º tier
const LEGENDARY_LEVEL_SLACK := 2              # monstro nível N dropa o tier mais alto <= N + slack
# bônus de conjunto (tier = índice em LEGENDARY_LEVELS). Atributos lineares no tier; os percentuais (4 e 5 peças,
# "favor") usam set_pct_tier: acima de SET_PCT_FULL_TIERS crescem SET_PCT_LATE_RATE por tier (GDD Ato II F10)
const SET_PCT_FULL_TIERS := 5
const SET_PCT_LATE_RATE := 0.5
const SET_2PC_ATTR_BASE := 1                  # 2 peças: +atributo secundário
const SET_2PC_ATTR_PER_TIER := 1
const SET_3PC_ATTR_BASE := 2                  # 3 peças: +atributo principal (ex.: INT +2)
const SET_3PC_ATTR_PER_TIER := 1
const SET_4PC_SKILL_DMG_BASE := 20.0          # 4 peças: skill assinatura +20% (ex.: Bola de Fogo)
const SET_4PC_SKILL_DMG_PER_TIER := 4.0
const SET_5PC_STAT_PCT_BASE := 6.0            # 5 peças: +% no stat da classe
const SET_5PC_STAT_PCT_PER_TIER := 2.0
const SET_5PC_CDR_BASE := 10.0                # 5 peças: -% de recarga de outra skill
const SET_5PC_CDR_PER_TIER := 2.0
## Conjuntos híbridos (GDD Ato II R7.1; Fusões: design/gdd/ato2-proposals-2026-11-11.md §1). Um por par de builds da
## classe (A+B, B+C, C+A) em cada nível abaixo; o índice do tier segue LEGENDARY_LEVELS (35 = 6, 40 = 7, 45 = 8: legend_tier).
## Nível acima do MAX_LEVEL fica nos dados mas não cai nem aparece na Relicária (ItemSystem.relic_levels).
const HYBRID_LEVELS := [35, 40, 45]          # Ato III D6: híbridos e Ápice NÃO vão ao 50 (parte 2 decide)
## Ato IV §8.3: híbridos voltam no 55 (o mesmo laço, numeral "IV"), Ápice não. Lista à parte para o Ápice e as tabelas do
## Ato II (cor por nível de ACT2_SET_LEVELS) não mudarem.
const HYBRID_LATE_LEVELS := [55]
## Níveis com a malha do Ato II (GearCatalog.ACT2_VISUALS: "colors"/"accents"/"glows" na ordem desta lista) e com acessórios
## lendários (Manto/Medalhão/Anel/Sinete). 50 = Ato III parte 1 (D6: só conjunto da build e acessórios, sem híbrido/Ápice).
const ACT2_SET_LEVELS := [35, 40, 45, 50]
const HYBRID_4PC_SHARE := 0.5                 # 4 peças: a skill de A e a de B, cada uma com esta fração do bônus de 4 peças
## Fusão (5 peças do híbrido, no lugar do 5 peças normal). Números F-FUS1: valor(i) = v35 + passo × (i − 6).
## Orçamento F-FUS2: |G_fus − G_5n| ≤ FUSION_TOL e G_fus ≤ FUSION_GAIN_MAX (G medido com boss_probe --set).
const FUSION_TOL := 0.02
const FUSION_GAIN_MAX := 0.12
const FUSION_AMBUSH_MAX := 2.0                # Ápice das Lâminas: teto da facada "furtiva"
const FUSION_POST_RADIUS := 5.0               # Ápice do Atirador: aliados a isto da torreta regeneram
const FUSION_AURORA_TIME := 4.0               # Ápice Iluminado: s da Aurora depois de cada magia sagrada
const FUSION_FRENZY_MAX := 5                  # Ápice do Carniceiro: cargas do Frenesi da Tormenta
const FUSION_COUNTER_ICD := 1.0               # Ápice dos Punhos: recarga do contra-ataque por crítico
const FUSION_GHOST_TIME := 3.0                # Ápice das Lâminas: s que a próxima facada fica "furtiva"
const FUSION_BRAVADO_ICD := 1.0               # Ápice do Corsário: crítico com espada dá Bravata no máximo a cada isto
const FUSION_BLOCK_ICD := 1.0                 # P3: Penitência no atacante ao bloquear
const FUSION_OATH_FROM_PEN := 2               # P3: a Penitência que explode dá isto de Juramento
const FUSION_GRACE_HITS := 3                  # Bi3: a cada isto de golpes de maça a Graça dispara
const FUSION_WARD_TIME := 4.0
const FUSION_MOON_TIME := 4.0                 # Ápice do Xamã: s da marca do Fogo Lunar
const FUSION_BURST_RADIUS := 2.5              # P3: área da explosão da Penitência sem a arma do Templário
const FUSION_BARK_RANGE := 12.0               # Ápice do Urso: alcance da Casca no aliado mais ferido
const FUSION_AGONY_POWER := 0.5               # N3: Agonia das invocações a esta fração
const FUSION_CURSE_MAX := 3                   # N2/N3: maldições que contam
const FUSION_PLAGUE_TIME := 6.0               # N2: s da Praga Menor (golpe de foice)
const FUSION_PLAGUE_MAX := 3                  # N2: cargas da Praga Menor
const FUSION_SHOCK_TIME := 2.0                # E2/E3: alvo "eletrificado" por isto depois de um golpe de raio
const FUSION_SPREAD_RANGE := 4.0              # E3: queimadura espalha para inimigos a esta distância
const FUSION_SPREAD_MAX := 3
const FUSION_VAPOR_SLOW := 30.0               # E1: vapor deixa 30% mais lento por 2 s
const FUSION_MINION_MEND_RANGE := 13.0        # N1
const FUSION_FOCUS_TIME := 6.0                # Ápice do Duelista: s do Foco da Cadência cheia
const FUSION_JUMP_RANGE := 5.0                # E2: salto extra do raio
const FUSION_VAPOR_RADIUS := 2.0              # E1
const FUSION_VAPOR_TIME := 2.0
const FUSION_VAPOR_ICD := 2.0               # E1: s entre Vapores disparados por FOGO em alvo retardado (o de gelo não tem recarga)
const FUSION_STATE_MAX := 64                  # chaves de estado da Fusão por personagem antes de limpar as vencidas
## [v35, passo] por Fusão (id "<build A>+<build B>"; as 8 que ficaram: P3, Bi3, Elementalista, Necromante); número solto = fixo.
const FUSION_NUMBERS := {
	"templario+guardiao": {"pen_pct": [80.0, 6.0]},
	"batalha+sacerdote": {"ward": [6.0, 0.6]},
	"fogo+gelo": {"quench": [670.0, 30.0]},
	"gelo+raio": {"super": [10.0, 1.0]},
	"raio+fogo": {"spread": [60.0, 5.0], "plasma": [15.0, 1.5]},
	"invocador+ceifador": {"reap": [3.0, 0.3], "mend": [20.0, 2.0]},
	"ceifador+pestilento": {"curse_dmg": [3.2, 0.32], "curse_ls": [2.0, 0.2], "ce": [60.0, 5.0]},
	"pestilento+invocador": {"agony_icd": [8.0, -0.5], "minion_curse": [5.0, 0.5]},
}

## Conjuntos Ápice (design/gdd/apice-sets.md): um por build nas classes de armas diferentes (e Cruzado, Iluminado), 35/40/45.
## O 5 peças é o efeito Ápice (FusionEffects, id "apice_<build>"). Números F-AP1 = F-FUS1: valor(i) = v35 + passo × (i − 6).
## Orçamento F-AP2 = o das Fusões: |G_ap − min(G_5n, APEX_GAIN_MAX)| ≤ APEX_TOL (boss_probe --set=a4|a5|b5).
const APEX_TOL := FUSION_TOL
const APEX_GAIN_MAX := FUSION_GAIN_MAX
const APEX_JUDGED_TIME := 4.0                 # Cruzado: s do Julgado (alvo leva +judged% do seu dano)
const APEX_JUDGE_STUN := 0.8                  # Cruzado sem a arma do Julgamento: o Ápice rola o próprio (s de atordoar)
const APEX_JUDGE_ICD := 6.0                   # ... com a mesma recarga da arma
const APEX_MOON_JUMP_RANGE := 6.0             # Xamã: Fogo Lunar em alvo marcado salta para o inimigo mais perto a isto
const APEX_CADENCE_MAX := 5                   # Duelista: Cadência cheia vira Foco do Duelista
const APEX_CADENCE_TIME := 12.0
const APEX_CADENCE_ICD := 1.0                 # Duelista: crítico dá Cadência no máximo a cada isto
const APEX_TEMPEST_TIME := 4.0                # Carniceiro: s do Frenesi da Tormenta
const APEX_EXEC_BASE := 30.0                  # Executor: limiar de execução base (% da vida) + exec_up
const APEX_POISON_TIME := 4.0                 # Lâminas: s do Veneno Letal da facada furtiva
const APEX_BOT_HOLD_BRAVADO := 4              # Corsário (bot): com isto de Bravata segura o Tiro Entre os Olhos até a salva sair
## [v35, passo] por build; número solto = fixo. Chaves lidas em FusionEffects.
const APEX_NUMBERS := {
	"carniceiro": {"frenzy": [1.2, 0.15], "throw": [8.0, 0.8]},
	"executor": {"heavy": [11.0, 1.1], "exec_up": [5.0, 1.0], "exec_dmg": [20.0, 2.0]},
	"punhos": {"counter": [35.0, 3.0], "eva": [4.0, 0.5]},
	"cruzado": {"judged": [10.4, 1.0], "stun_ch": [7.8, 0.75]},
	"inquisidor": {"aurora": [16.0, 1.6]},
	"guardiao_verde": {"bark_icd": [16.0, -1.0]},
	"fera": {"hunt": [13.0, 1.3]},
	"xama": {"moon": [12.0, 1.2], "jump": [65.0, 6.5]},
	"cacador": {"mark": [5.0, 0.5], "pet": [15.0, 1.5]},
	"atirador": {"t2_pwr": [60.0, 5.0], "trap": 1, "regen": [0.5, 0.05]},
	"lanceiro": {"pct": [2.0, 0.4], "max": 5, "bleed": [6.0, 1.0]},
	"laminas": {"ghost_icd": [5.0, -0.25], "poison": [8.0, 0.8]},
	"duelista": {"focus": [60.0, 5.0]},
	"corsario": {"shot": [45.0, 4.0]},
}

## Índice do tier lendário de um nível (LEGENDARY_LEVELS; acima do último segue de 5 em 5: 45 = 8).
static func legend_tier(level: int) -> int:
	var i := LEGENDARY_LEVELS.find(level)
	if i >= 0:
		return i
	return LEGENDARY_LEVELS.size() - 1 + int(ceil(float(level - int(LEGENDARY_LEVELS[-1])) / 5.0))

# --- bots ---
const BOT_CHAT_MIN := 25.0
const BOT_CHAT_MAX := 90.0
const BOT_CHAT_PLACE := 0.5                # conversa solta: chance de falar do lugar (senão da classe/build)
## Bot druida entra na forma (Lobo/Urso) quando há inimigo a BOT_FORM_RANGE m; antes nunca se transformava e lutava
## como humano com as skills da forma (Lobo e Urso 0/40 solo). Formas do Necromante seguem fora (têm hora certa).
const BOT_AUTO_FORMS := ["wolf", "bear", "ent", "alpha", "bird"]     # as ancestrais (ascensão) entram pela mesma regra
const BOT_FORM_RANGE := 12.0
const BOT_FORM_SCORE := 9.0                # acima de qualquer golpe: a forma vem primeiro
## Abertura furtiva do bot (Sumir): só fora de combate, com o alvo ainda sem mirá-lo e a até BOT_STEALTH_RANGE m (no meio
## da luta, um chefe solo perderia o alvo e resetaria; testado e tirado: deixava o Rei Lich voltar a 100%). Na sombra
## contorna até as costas por até BOT_STEALTH_CIRCLE s (costas contra a parede = inalcançável) e depois golpeia de onde der.
const BOT_STEALTH_RANGE := 10.0
const BOT_STEALTH_SCORE := 8.0
const BOT_STEALTH_CIRCLE := 1.5
const BOT_STEALTH_BACK_GAP := 0.6           # m atrás do alvo (além dos raios)
const BOT_CHAT_VICTORY := 0.45            # depois do Lich, na cidade/Bastião: chance de a conversa ser comemoração
const BOT_CHAT_SITUATION := 0.6            # chefe vivo por perto ou investida no mapa: chance de falar disso
const BOT_CHAT_BOSS_RANGE := 30.0          # m: chefe vivo até aqui conta como "perto"
const BOT_CHAT_RECENT := 4                 # falas recentes que o bot evita repetir
# grupo com o jogador (BotChat.update): os bots falam com ele no canal do grupo
const PARTY_CHAT_MIN := 35.0               # s entre duas falas soltas do grupo (um bot por vez)
const PARTY_CHAT_MAX := 75.0
const PARTY_CHAT_GAP := 4.0                # s mínimos entre duas falas de bot no grupo
const PARTY_REACT_CD := 25.0               # s até o grupo reagir de novo ao mesmo tipo de evento
const PARTY_REACT_DELAY := Vector2(0.8, 2.2)   # s de "digitação" antes da reação
const PARTY_CHAT_LOW_HP := 0.3             # jogador abaixo disto: o grupo avisa
const PARTY_CHAT_SCAN := 1.0               # s entre olhadas do grupo (vida, chefe, colheita, investida)

# --- grupo (party) ---
const THREAT_SWITCH := 1.1                 # monstro troca de alvo quando outro passa 110% da ameaça do alvo atual
const TAUNT_DURATION := 4.0                # s presos em quem provocou (chefes: metade)
const TAUNT_THREAT_LEAD := 1.5             # provocar deixa a ameaça de quem provocou em × isto a maior da tabela (antes THREAT_SWITCH, 1.1:
                                           # o dps ficava a 91% do tanque, acima de BOT_THREAT_HOLD, e segurava as skills)
const DR_CAP := 40.0                       # % máx de redução de dano por buff/aura (Stats.dr_pct)
const AURA_TICK := 0.5                     # s entre renovações da aura do tanque nos aliados (AuraSystem)
const AURA_PULSE_EVERY := 1.0             # s entre pulsos de dano da aura do tanque (AuraSystem.pulse)
const AURA_KEEP := 1.3                     # s que o buff da aura dura no aliado sem renovar (saiu do raio = some logo)
const BOT_LOOT_SHOUT_GAP := 60.0           # s entre dois "DROPOU MOEDA LENDÁRIA" de bots no mesmo mapa
const BOT_LOOT_SHOUT_GAP_WORLD := 150.0    # s entre dois desses gritos no MUNDO (canal global; bot do grupo do jogador só respeita o do mapa)
const LOOT_LOCK_TIME := 20.0               # s em que só o dono pega o item; depois fica livre
const PORTAL_NOTICE_CD := 4.0              # s entre avisos de portal bloqueado
const PORTAL_ARRIVE_GAP := 1.0             # m mínimos entre a chegada e a borda de qualquer portal do mapa (check)
const ASSAULT_ROUTE_STEP := 1.0            # m entre amostras ao conferir que a rota de uma leva é andável em linha reta (check)
## Leva da Aurora que sobe junto com o jogador às fortalezas (Ossos, Torre): apoio, não limpeza. Antes 10 soldados a cada
## 45 s com 1.800-3.200 de vida contra mortos de 260-420: limpavam os postos sozinhos (2026-11-10, "não tem nem graça").
const ASSAULT_FORT_MAX := 4
const ASSAULT_FORT_EVERY := 90.0
const ASSAULT_FORT_POWER := 0.5            # vida e ataque dos soldados dessas levas (WorldState.assault_def)
## Sentinelas do Posto da Caravana (Estepes 35-40): os soldados da Aurora (nv 26-27) com vida e ataque x isto (veteranos
## mais bem armados). Regra: o povoado segura as levas sozinho em >= 75% (raid_probe --map=field_steppe --bots=0).
const STEPPE_GUARD_POWER := 2.5
## Guarnição de Porto Esperança (Ato II, 30-35; muro e besteiros do C1): vida e ataque x isto. Regra: o porto segura o cerco (C0)
## e a muralha (C1) sozinho em >= 75% (raid_probe --map=city_port --bots=0 --level=32 --raid_level=32, 40 levas).
## Cerco Vivo (2026-11-17, cadência Intenso; reserva + lanceiros do portão correm para a brecha). Retune do playtest ("invasores fracos"):
## invasores x RAID_MAP_POWER["city_port"] 1,2 e leva de 7 com líder e arqueiro; guarnição 1,4 de vida/ataque e mais PORT_GUARD_HP só de vida.
## Medido: 19-20/20 por rota, luta mediana 34-55 s, 1-3 sentinelas mortas por leva; relógio de 30 min C0 83-92% (raid_probe --siege_run=1800).
const PORT_GUARD_POWER := 1.4
const PORT_GUARD_HP := 1.8               # vida a mais só (x, sobre PORT_GUARD_POWER): a guarnição aguenta a leva sem matá-la depressa

# --- Cerco Vivo (SiegeSystem; design/gdd/act2-siege-life.md §7). Cadência "Intenso" (decisão do usuário 2026-11-17):
# leva a cada ~90 s (o `every` da rota no catálogo), assédio na mesma proporção (80 x 90/150 = 48 s). Chaves = pressão 0-3.
const SIEGE_EVERY_MULT := {3: 0.8, 2: 1.0, 1: 2.0}   # x o `every` da rota (F1)
const SIEGE_SIZE_MULT := {3: 1.2, 2: 1.0, 1: 0.6}    # x invasores por leva (F2): menores e mais frequentes
const SIEGE_BIG_NTH := {3: 2, 2: 3, 1: 99}           # leva grande (grupo com every_nth) a cada N levas do mapa
const SIEGE_QUIET_MIN := 30.0             # s de calmaria depois de uma leva repelida (assédio espera a metade)
const SIEGE_FIRST_WAVE := 45.0            # s até a 1ª leva ao entrar no mapa / carregar
const SIEGE_FIRST_HARASS := 25.0          # s até o 1º assédio
const SIEGE_HARASS_EVERY := 48.0          # s entre assédios em p = 2
const SIEGE_HARASS_JITTER := 10.0         # ± s
const SIEGE_HARASS_MULT := {3: 0.75, 2: 1.0}
const SIEGE_HARASS_SHOOTERS := 2          # atiradores por salva
const SIEGE_HARASS_CIRCLES := 3           # círculos avisados por salva
const SIEGE_HARASS_RADIUS := 3.0          # m
const SIEGE_HARASS_DMG_PCT := 12.0        # % da vida máxima por círculo (teto 2 círculos por alvo por salva)
const SIEGE_HARASS_WARN := 1.2            # s de aviso no chão
const SIEGE_HARASS_SPREAD := 10.0         # m em volta da brecha
const SIEGE_HARASS_WINDUP := 8.0          # s do atirador aparecer até a salva (janela para caçá-lo e cancelar)
const SIEGE_HARASS_LIFE := 25.0           # s até os atiradores recuarem
const SIEGE_SAFE_RADIUS := 8.0            # m sem círculo em volta de cristal, chegada, portal e NPC de serviço
const SIEGE_HORN_DELAY := 6.0             # s em luta até o batedor tocar a trompa
const SIEGE_HORN_HASTEN := 20.0           # s que cada trompa adianta a próxima leva
const SIEGE_HORN_MAX := 2                 # trompas que contam por leva
const SIEGE_MORALE_TIME := 180.0          # s do buff Colônia de Pé (renova, não acumula)
const SIEGE_MORALE_XP_PCT := 10.0         # +% de XP de abate no mapa defendido
const SIEGE_FIRE_SPOTS := 3               # focos de Chamas (apresentação)
const SIEGE_BOT_DEFENDERS := 1            # bots fora do grupo do jogador que largam o que fazem para defender cada leva (o resto fica: a guarnição segura, ajudar pesa)
const SIEGE_GUARD_REPEL := 0.75           # meta das sondas: guarnição sozinha repele esta fração (raid_probe --bots=0)
const SIEGE_XP_SHARE := 0.8               # meta das sondas: XP/min do cerco <= isto x a caça da faixa
## Cerco por mapa (design/gdd/elf-siege-posto.md §7): troca os SIEGE_* acima só no mapa da chave (nome em minúsculas, sem SIEGE_;
## SiegeSystem.num). Porto sem entrada = valores de cima. Posto (nível 14-19): primeira leva mais tarde, assédio mais raro e mais fraco.
## Tabelas por pressão (S1 do design/gdd/bastiao-cerco-vivo.md; SiegeSystem.ptab): `every_mult`/`size_mult`/`big_nth`/`harass_mult`
## trocam SIEGE_EVERY_MULT/SIZE_MULT/BIG_NTH/HARASS_MULT inteiras no mapa. Bastião: pressão 1-4, tamanho x1,0 sempre (D4),
## frequência sobe a cada forte retomado (F1: 150 / 115 / 90 s); assédio 10% entre o Posto (8) e o Porto (12).
## Investida da Concórdia: × a leva (4 Lâminas + 2 Cães = 81; a grande + Porta-Estandartes = 95). Teto em RAID_WAVE_CAP_MAP.
const CONCORDIA_WAVE_MULT := 13.5
const SIEGE_MAP := {
	# Forte Semeadura (Ato IV, S0): pressão fixa 1 (Fustigar), leva inteira (sem o x0,6 da patrulha), uma a cada ~2 min, sem assédio
	"city_semeadura": {"first_wave": 40.0, "every_mult": {1: 1.0}, "size_mult": {1: 1.0}, "big_nth": {1: 2}},
	# Acampamento da Concórdia (Ato V, S0): o mesmo ritmo do Forte (um trecho, pressão 1); leva × CONCORDIA_WAVE_MULT (pedido 2026-12-11:
	# um exército, 80+ por investida em vez de 6-7)
	"city_concordia": {"first_wave": 40.0, "every_mult": {1: 1.0}, "size_mult": {1: CONCORDIA_WAVE_MULT}, "big_nth": {1: 2}},
	"field_forest": {"first_wave": 60.0, "first_harass": 40.0, "harass_every": 60.0, "harass_dmg_pct": 8.0, "harass_shooters": 2},
	"field_ruins": {"first_wave": 60.0, "first_harass": 40.0, "harass_every": 55.0, "harass_dmg_pct": 10.0, "harass_shooters": 3,
		"every_mult": {1: 2.0, 2: 1.0, 3: 0.77, 4: 0.6}, "size_mult": {1: 0.6, 2: 1.0, 3: 1.0, 4: 1.0},
		"big_nth": {1: 99, 2: 3, 3: 3, 4: 2}, "harass_mult": {2: 1.0, 3: 0.75}},
}
## Escalões da leva (só mapas com entrada; elf-siege-posto R6/F6): o grupo `order[<monstro>]` nasce `gap` s depois do anterior,
## espalhado num arco de `arc` m perpendicular à 1ª perna da rota; cada invasor marcha numa vaga lateral de até ±`lane` m (só se
## o ponto deslocado é andável) e junta `muster` s contados do próprio nascimento (no lugar de RAID_MUSTER). Monstro fora de
## `order` = escalão 1. Sem entrada: a leva inteira nasce no mesmo tick num disco de 3,5 m (como sempre).
const SIEGE_STAGGER := {
	"field_forest": {"gap": 4.0, "arc": 12.0, "lane": 3.0, "muster": 4.0,
		"order": {"elf_lynx": 0, "elf_raider": 1, "elf_raider_archer": 2, "elf_raider_mage": 2, "griffin_raider": 3}},
	# Bastião (bastiao-cerco-vivo R8): rápidos, linha, pesados, atrás/elite
	"field_ruins": {"gap": 5.0, "arc": 14.0, "lane": 3.0, "muster": 4.0,
		"order": {"larva": 0, "rot_wolf": 0, "tower_bat": 0, "rot_zombie": 1, "skeleton": 1, "cultist": 1, "rot_ghoul": 2, "skel_guard": 2, "ghost": 2,
			"skel_archer": 3, "citadel_adept": 3, "rot_bear": 3, "citadel_knight": 3, "citadel_horror": 3}},
	# Concórdia (exército de 80+, 2026-12-11): cães na frente, a fila de Lâminas, os estandartes atrás
	"city_concordia": {"gap": 4.0, "arc": 18.0, "lane": 4.0, "muster": 4.0,
		"order": {"ember_hound_g1": 0, "votive_blade_g1": 1, "votive_bearer_g1": 2}},
}
## Guarnição do Acampamento Avançado (Kharzun 40-45): vida e ataque dos soldados da Aurora x isto. Regra: o acampamento segura
## o Contra-ataque (K0, Canil + Cidadela) sozinho em >= 75% (raid_probe --map=field_kharzun --bots=0).
const KHARZUN_GUARD_POWER := 3.6
## Procissão dos Lúcidos (Ato III, hx3_veil_open): soldados da leva aliada que sobe ao Palco Grande x isto. Abaixo da guarnição
## de propósito: a procissão é escoltada, não limpa a avenida sozinha (MapsCatalog.PROCESSION).
const ACT3_PROCESSION_POWER := 2.4
const PARTY_MAX := 5                       # membros por grupo
const PARTY_NEARBY_RANGE := 40.0          # m: janela P lista quem dá para convidar até esta distância
const PARTY_SHARE_RANGE := 45.0            # m: membros vivos no mesmo mapa e dentro disto dividem XP e quests de abate
const PARTY_XP_BONUS := 0.15               # +15% de XP total por membro extra que divide o abate
const PARTY_LEVEL_GAP := 15                # diferença máx. de nível para dividir XP (e para bots aceitarem convite)
const PARTY_INVITE_TIME := 30.0            # s até o convite expirar
const PARTY_FOLLOW_DIST := 3.5             # bots seguidores ficam a esta distância do líder
## Seguidor bot a mais de PARTY_CATCHUP_FAR m do líder, fora de luta: anda no passo do líder × PARTY_CATCHUP_SPEED
## (PartySystem.follow_speed); sem linha até o líder anda pela trilha dele (migalhas a cada PARTY_TRAIL_STEP m, até PARTY_TRAIL_MAX).
const PARTY_CATCHUP_FAR := 6.0
const PARTY_CATCHUP_SPEED := 1.15
const PARTY_TRAIL_STEP := 1.5
const PARTY_TRAIL_MAX := 80
const PARTY_ASSIST_RANGE := 14.0           # bots atacam o que bate no grupo dentro deste raio do líder
## 2026-11-19 (usuário: o tanque precisa ser mais proativo): chefe/elite preso em alguém do grupo ou em que o líder bateu
## vale até este raio do líder (antes 14 m: o líder atirador ficava sozinho e o grupo esperava ele chegar perto)
const PARTY_BIG_ASSIST_RANGE := 22.0
const BOT_TANK_PULL_BOSS := 20.0           # tanque seguidor abre no chefe a até isto do líder (a pé, fora da vila)
const BOT_TANK_PULL_ELITE := 12.0          # ... e na elite a até isto (elite de campo: só a que está no caminho)
const BOT_TANK_PULL_HP := 0.6              # abaixo disto de vida o tanque não abre luta nova
## Tanque com o chefe passado BOT_LEASH_HOLD × leash_range da casa: nenhum passo para fora, puxão BOT_LEASH_PULL para dentro
## (BotBrain._hold_leash; o chefe que passa da coleira volta com a vida cheia).
const BOT_LEASH_HOLD := 0.6
const BOT_LEASH_PULL := 0.6
## Masmorra grande do 60, dificuldade Normal (decisão do usuário 2026-12-08, depois do M0; GDD fim-de-jogo-60-masmorras-raides §4):
## vida dos monstros × isto por entidade (bando ×15, chefe ×20) e ataque × `atk` (RiftSystem.diff_hp_mult/diff_atk_mult).
## Calibração 2026-12-08 (decisão do usuário: "×5 HP, 26 bandos", alvo 25–35 min): com ×3/×4 e ATK ×1 a Arena Eterna saía em 9,7 min
## (dungeon_probe, 5 bots no lendário 60); ×12/×16 = 20 min; ×15/×20 + ATK ×1,25 = 24 min com 22 bandos (bando ~27 s, chefe ~2 min).
const DG60_NORMAL := {"pack_hp": 15.0, "boss_hp": 20.0, "atk": 1.25}
## Bots em masmorra grande do 60 (BotDungeon, GDD fim-de-jogo-60-masmorras-raides §7, M0): grupo sem jogador anda a rota
## dos salões e puxa UM objetivo (bando ou chefe) por vez, na ordem da rota; ninguém pisa no aggro de outro bando quieto.
const BOT_DG_PULL_DIST := 13.0             # m do centro do bando onde o grupo para antes de puxar (aggro 7 + raio do bando)
const BOT_DG_REST_HP := 0.8                # vida mínima de cada membro vivo para o tanque puxar o próximo
const BOT_DG_REST_MP := 0.5                # mana mínima de quem cura para puxar
const BOT_DG_REST_MAX_S := 40.0            # s no máximo esperando vida/mana no ponto (depois puxa assim mesmo)
const BOT_DG_GATHER_R := 9.0               # m: membros vivos a até isto do ponto de espera antes de puxar
const BOT_DG_GATHER_MAX_S := 90.0          # s no máximo esperando o grupo chegar (quem renasceu na entrada volta andando)
const BOT_DG_STAGE_HOLD := 1.5             # m do ponto de espera = chegou
const BOT_DG_LOOK := 26.0                  # m: bando visível (linha livre) a até isto sai da rota e vai ao ponto de espera
const BOT_DG_HALL_REACH := 4.0             # m do centro do salão da rota = passou por ele (ou 40% do raio do salão, o maior)
const BOT_DG_AGGRO_PAD := 2.5              # m além do aggro de um monstro quieto de outro objetivo que nenhum bot pisa (folga do passeio dele em volta da casa)
const BOT_DG_GUARD_LOOK := 1.0             # m: passo à frente que a guarda confere (o movimento repete entre pensamentos)
const BOT_DG_FALLBACK_S := 6.0             # s no máximo que o tanque recua até o grupo depois de puxar o bando
const BOT_DG_OPEN_S := 1.5                 # s que o dano espera o tanque segurar o bando puxado antes de bater
const BOT_DG_ASSIST_R := 24.0              # m: o líder entra na briga de monstro preso em alguém do grupo a até isto
const BOT_DG_CATCHUP_R := 12.0             # m: seguidor mais longe que isto do líder e sem linha até ele anda pela rota dos salões
## Rede de segurança (GDD masmorras-raides §13): seguidor longe do líder (> CATCHUP_R) que não chega BOT_DG_STUCK_MOVE m mais perto dele em
## BOT_DG_STUCK_S s vai para perto do líder (com as invocações). Sonda 2026-12-08: um Elementalista preso 30 min num canto
## esticou uma Normal de 29 para 54 min.
const BOT_DG_STUCK_S := 10.0
const BOT_DG_STUCK_MOVE := 1.5
const BOT_DG_STUCK_LEAD_MOVE := 8.0      # líder andou mais que isto desde a marca = trilha (segue), não bolsão
const BOT_DG_BODY_PAD := 0.15             # m além do raio do bot no teste de linha livre (o corpo passa, não uma linha fina)
const BOT_DG_NODE_TRIES := 4               # nós mais perto testados para entrar/sair do grafo de salões e corredores
const BOT_DG_NODE_REACH := 2.0             # m de um ponto do caminho = chegou nele
const BOT_DG_NODE_FREE_R := 8.0           # m: até onde se procura chão andável em volta do centro de salão dentro de colisor (pilar do hub)
const BOT_DG_NODE_FREE_BODY := 0.8        # m: raio do corpo no teste de "centro andável" do salão
const BOT_DG_NODE_FREE_PAD := 1.0         # m além do chão andável mais perto: folga da linha até o centro bloqueado (e "chegou" nele)
const BOT_DG_REPLAN_S := 3.0               # s até refazer o caminho pelo grafo
const BOT_DG_REPLAN_MOVE := 3.0            # m que o destino anda antes de refazer o caminho
const BOT_DG_GRID_CELL := 1.0              # m: casa da grade fina do contorno (quina entre corredor e salão)
const BOT_DG_DETOUR_PAD := 6.0             # m em volta da caixa bot->ponto que a busca do contorno pode usar
const BOT_DG_DETOUR_CELLS := 3000          # casas no máximo da janela do contorno (maior = não busca: segue reto)
const BOT_DG_DETOUR_S := 1.0               # s entre duas buscas de contorno do mesmo bot
const BOT_DG_EVENT_EDGE := 4.0             # m além do raio do salão do evento em que o líder para e espera o grupo (as portas ficam a ~5 m)
const BOT_DG_EVENT_TOGETHER := 3.0         # m: todo membro vivo a até isto do líder antes de entrar no salão do evento
const BOT_DG_EVENT_SLACK := 0.8            # m além do raio do salão do evento onde o líder espera (logo antes de disparar)
const BOT_DG_ESCORT_KEEP := 4.0            # m: sem atacante, o bot volta para perto do Ferreiro Anão (evento da escolta, M3)
const BOT_DG_MIRROR_PAD := 0.8             # m além de DG60_EVENT_MIRROR_R que o passo de um bot não entra num espelho errado
const BOT_DG_PULL_GIVEUP_S := 25.0         # s puxando sem o bando acordar (caminho ruim): desiste e tenta de novo do ponto
const BOT_PARTY_ACCEPT := 0.8              # chance de um bot aceitar um convite válido
const BOT_PARTY_FORM_CHANCE := 0.35        # bot que sai para caçar chama outros bots da vila
const BOT_INVITE_PLAYER_CHANCE := 0.12     # ... ou chama o jogador, se ele estiver por perto e sem grupo
## Bot líder do grupo do jogador (BotLeaderSystem, 2026-11-23): completa o grupo e conta o plano no canal do grupo.
const BOT_LEADER_RECRUIT_RANGE := 45.0     # m: bots livres até aqui do líder entram na escolha
const BOT_LEADER_LEVEL_GAP := 5            # níveis de diferença máx. de quem o líder chama (faixa do grupo)
const BOT_LEADER_LEVEL_WEIGHT := 3.0       # nota do candidato: m de distância que cada nível de diferença vale
const BOT_LEADER_ROLE_BONUS := 60.0        # nota: papel que falta vale isto em m (o 1º que falta vale o dobro)
const BOT_LEADER_ROLE_PATIENCE := 25.0     # s recrutando na vila só com o papel que falta; depois chama qualquer um
const BOT_LEADER_INVITE_CD := 6.0          # s entre dois convites do líder (um por vez: espera a resposta)
const BOT_LEADER_DECLINE_MEMORY := 90.0    # s sem chamar de novo quem recusou
const BOT_LEADER_FILL_MAX_S := 75.0        # s segurando a saída na vila para encher; depois sai com quem tem
const BOT_LEADER_SCAN := 1.0               # s entre olhadas (ninguém para chamar, chefe à vista)
const BOT_LEADER_WAIT_DIST := 28.0         # m: jogador mais longe que isto no mesmo mapa = o líder espera
const BOT_LEADER_WAIT_RESUME := 12.0       # m: ... até ele chegar a isto
const BOT_LEADER_WAIT_MAX_S := 45.0        # s esperando; depois vai na frente
const BOT_LEADER_SAY_GAP := 5.0            # s mínimos entre duas falas do plano
const BOT_LEADER_SAY_REPEAT := 40.0        # s até repetir o mesmo tipo de fala (convite: por pessoa; chefe: por chefe)
const BOT_LEADER_SAY_STALE := 15.0         # s: fala que esperou a vez mais que isto some
const BOT_LEADER_SAY_QUEUE := 2            # falas esperando a vez (cheia: a mais velha sai)
## IA de grupo (BotBrain; papel = role da build: tank, healer, dps, caster, ranged). Contra chefe/elite preso no tanque:
## quem bate de perto vai para as costas/flancos (fora de ±BOT_FRONT_ARC_DEG da frente), quem luta de longe fica a
## BOT_RANGED_DIST m num flanco de trás; quem cura fica a até BOT_HEALER_LEASH m do tanque.
const BOT_FRONT_ARC_DEG := 70.0
const BOT_FRONT_RANGE := 9.0               # m (além dos raios): na frente do chefe e mais perto que isto = sai
const BOT_RANGED_DIST := 8.0
const BOT_RANGED_MIN := 4.0                # m: quem luta de longe e está mais perto que isto do chefe volta para o seu lugar
const BOT_BACK_SPREAD := 0.55              # rad: quem bate de perto se espalha nas costas (por id)
const BOT_RANGED_SPREAD := 1.0             # rad a partir das costas: flanco de quem luta de longe
const BOT_HEALER_LEASH := 10.0
const BOT_PLACE_GIVEUP := 2.5              # s tentando chegar ao lugar do papel sem conseguir: desiste ...
const BOT_PLACE_COOL := 4.0                # ... e luta de onde está por isto
## Ameaça: com o tanque segurando o chefe, quem passa BOT_THREAT_HOLD × a ameaça do tanque só usa o básico; acima
## de BOT_THREAT_STOP para de bater até o tanque abrir distância (troca de alvo = THREAT_SWITCH).
const BOT_THREAT_HOLD := 0.85
const BOT_THREAT_STOP := 1.0
## Tanque bot: provoca de novo o chefe/elite que segura quando alguém do grupo chega a isto × a ameaça dele (antes de
## BOT_THREAT_HOLD; a provocação o deixa em TAUNT_THREAT_LEAD × o maior).
const BOT_TANK_RETAUNT := 0.75
## Ameaça prevista (BotBrain._skill_threat × isto): com o chefe preso no tanque, a skill cujo golpe (+ dano no tempo) passaria
## BOT_THREAT_HOLD × a ameaça do tanque espera (as menores seguem). A estimativa não vê variação nem bônus de talento: folga.
## Antes o Meteoro/Executar saíam a 0,6-0,8 da ameaça do tanque e passavam dele de uma vez (maioria das perdas no meio da luta).
const BOT_THREAT_PREDICT := 1.2
## Básico previsto (BotBrain._skill_threat com crit_hit, BotBrain._signature_threat): evento do básico com chance a partir disto
## (%) conta como certo — o crítico (CRIT_MULT × (1 + DMG_VARIANCE) em vez do crítico médio) e a magia-assinatura que ele
## lança junto (fora da recarga dela): o básico sai muitas vezes e acaba saindo. Antes o básico do Executor (+ Golpe Avassalador
## de assinatura) passava o tanque na abertura do Besteiro (~6 em 40 lutas). 101 desliga.
const BOT_THREAT_CRIT_CHANCE := 5.0
## Abertura (BotBrain._opener): com tanque no grupo, o chefe/elite (ou o que está a BOT_OPENER_AOE_RANGE m do alvo) só leva
## skill depois de BOT_OPENER_TIME s preso no tanque (com ameaça dele); até lá o resto só usa o básico (e buff em si), e só abaixo
## de BOT_OPENER_RATIO × a ameaça do tanque. Tanque que não pega em BOT_OPENER_WAIT s: luta normal. O tanque NÃO abre com a
## provocação (12 s de recarga: gasta na abertura, faltava para tirar o chefe do dps que estoura logo depois).
## Antes o Fogo tirava o chefe do tanque nos 5 s de abertura em quase toda luta do Ato II (13-28 perdas em 20) e morria.
const BOT_OPENER_TIME := 3.0
const BOT_OPENER_RATIO := 0.5
const BOT_OPENER_AOE_RANGE := 6.0
const BOT_OPENER_WAIT := 6.0
## Cura: o tanque é curado abaixo de BOT_HEAL_TANK_HP, os outros abaixo de BOT_HEAL_HP; o tanque vem primeiro, menos quando
## alguém está quase morrendo (BOT_HEAL_CRIT_HP) e o tanque está fora de perigo (BOT_HEAL_TANK_SAFE).
const BOT_HEAL_TANK_HP := 0.75
const BOT_HEAL_HP := 0.6
const BOT_HEAL_CRIT_HP := 0.4             # alguém abaixo disto passa na frente do tanque ...
const BOT_HEAL_TANK_SAFE := 0.5            # ... se o tanque estiver acima disto
const BOT_HEAL_RANGE := 16.0               # m: membros mais longe que isto não entram na conta
## Lacaio batendo em quem cura/luta de longe a até BOT_PEEL_RANGE m dele: um dps de perto larga o chefe e vai nele.
const BOT_PEEL_RANGE := 10.0
## Raide (WP8, design/gdd/kharzun-fase3-plan.md §4): chefe com `ward` ligado por lacaio vivo (estandartes do Durgash, aprendizes
## do Shazka): quem não é tanque nem cura vai no lacaio dele a até BOT_WARD_RANGE m (estandarte primeiro, o mais perto).
const BOT_WARD_RANGE := 24.0
## Proteger quem cura: chefe a até BOT_GUARD_SOFT m de quem cura (ou mirando nele) = o tanque provoca de novo; quem cura
## sai para longe do chefe que não o tem por alvo até BOT_HEALER_EVADE m (fora do alcance do Golpe de Misericórdia).
const BOT_GUARD_SOFT := 5.0
const BOT_HEALER_EVADE := 5.0
## Frente do chefe: além de BOT_FRONT_ARC_DEG, metade do cone mais largo dele + isto (talho de 150° do Durgash = 87°).
const BOT_FRONT_ARC_PAD := 12.0
const BOT_RANGED_SPREAD_STEP := 0.35      # rad: 3º/4º de longe no mesmo flanco ficam mais para o lado (um círculo da chuva não pega dois)
## Tanque de raide (4+ no grupo): o grupo na frente do chefe = o tanque dá a volta para virar o chefe de costas para eles.
const BOT_TANK_TURN_MIN := 4
const BOT_DODGE_PAD := 1.0                 # m de folga ao sair de círculo/área telegrafada (antes 0.5)

## Ascensão do Ranger (RangerAscension). (H) = calibrado na fase 1 (boss_probe --comp, F5: razão 1,06-1,10).
## F5: peso da ascensão por build (padrão 1,0) — multiplica a força das mecânicas dela (torreta, salto, queimadura/arco do Brado)
const ASC_BUILD_POWER := {"lanceiro": 3.5, "atirador": 11.5, "laminas": 1.03, "duelista": 1.0, "corsario": 0.85,
	"guardiao_verde": 1.0, "fera": 1.6, "xama": 1.0, "cacador": 3.0}       # assassino, F5 2026-11-12 (--tank_lock, 80/braço): Lâminas 1,3 x1,144 / 1,0 x1,118 / 0,9 x1,084 / 0,8 x1,038; Duelista 0,7 x1,045 / 0,85 x1,059 / 0,92 x1,082 / 1,15 x1,155; Corsário 1,0 x1,076
## F5 no 45 na sala real do Kragmar (2026-11-13, 80/braço): Lanceiro 3,3->2,35 x1,172; Atirador 6,5->4,0 x1,197; Caçador 0,7->0,82 x1,175;
## Corsário 0,45->0,33 x1,201; Duelista 0,73->0,46 x1,222; Lâminas 0,9->0,51 x1,213; Fera 1,0->0,74 x1,218 (o fator do 35 abaixo compensa: o 35 não muda).
## Alvo novo do 45 = ~1,30 (usuário 2026-11-14: quem estava abaixo sobe, nada é cortado; tanque druida neutro, 80/braço, 2 sementes):
## Lanceiro 3,5 x1,37; Atirador 11,5 x1,33; Caçador 3,0 x1,32; Lâminas 1,03 x1,33; Duelista 1,0 x1,30; Corsário 0,85 x1,33; Fera 1,6 x1,32
## (Fera com tanque Guardião; o peso só mexe na matilha: 0,94-1,15 davam ~1,24). O produto peso × fator no 35 não mudou.
## F5 aos 35 (usuário 2026-11-13): o peso acima é o do 45; aos 35 ele vale × ASC_POWER_35_MULT[build], e o fator vai
## em linha reta até 1,0 no ASC_MAX_LEVEL (asc_level_mult). Build sem entrada = 1,0. "punhos" multiplica TITAN_CLAW_POWER.
## Medido 2026-11-13 (Agitador-Mor, nv 35, --tank_lock, 80/braço, razão base/asc): Lanceiro x1,078, Atirador x1,089, Caçador x1,097,
## Corsário x1,068, Duelista x1,077, Lâminas x1,099, Punhos x1,087 (sem o fator: 1,322 / 1,172 / 1,116 / 1,014 / 1,046 / 1,032 / 1,043).
const ASC_POWER_35_MULT := {"lanceiro": 0.0943, "atirador": 0.1696, "cacador": 0.1399, "laminas": 1.0497, "duelista": 1.0212, "corsario": 1.2175, "punhos": 0.9481, "fera": 0.6248}

## Fator de nível do peso F5 da build: ASC_POWER_35_MULT no ASC_LEVEL (e abaixo), 1,0 no ASC_MAX_LEVEL (e acima).
static func asc_level_mult(build: String, level: int) -> float:
	if level >= ASC_ACT2_MAX_LEVEL:
		return 1.0                          # exato: o 45 fica como estava
	var t := clampf(float(level - ASC_LEVEL) / float(ASC_ACT2_MAX_LEVEL - ASC_LEVEL), 0.0, 1.0)
	return lerpf(float(ASC_POWER_35_MULT.get(build, 1.0)), 1.0, t)

## Peso F5 da ascensão da build no nível do dono (ASC_BUILD_POWER × asc_level_mult). Único caminho das ascensões.
static func asc_power(build: String, level: int) -> float:
	return float(ASC_BUILD_POWER.get(build, 1.0)) * asc_level_mult(build, level)

## Ascensão do Assassino — Sombras Gêmeas (ShadowSystem; GDD R6.1). (H) = hipótese, calibrar com boss_probe --comp.
## O clone repete os golpes diretos do dono (skill, básico, projétil) com SHADOW_SHARE% do dano, um instante depois;
## monstros o ignoram (não é hostil a ninguém), o dano e a ameaça são do dono; some no fim do tempo ou se o dono morrer.
const SHADOW_SKILL := "ass_twin_shadow"
const SHADOW_BUFF := "twin_shadow"        # buff no dono enquanto o clone vive (HUD e visual)
const SHADOW_TIME := 6.0                  # s de clone (H)
const SHADOW_CD := 30.0                   # s de recarga (H)
const SHADOW_SHARE := 50.0                # % do dano do golpe que o clone repete (H; F5 × ASC_BUILD_POWER da build)
const SHADOW_ECHO_MAX := 0.3              # s no máximo entre o golpe do dono e o do clone (o preparo da skill, limitado)
const SHADOW_SIDE := 1.1                  # m ao lado do dono
const SHADOW_SNAP := 5.0                  # m: mais longe que isto do lugar dele, o clone aparece lá
const SHADOW_STEALTH_TIME := 3.0          # s do clone que sai da furtividade junto (refino Lâminas 40) (H)
const SHADOW_TIME_NODE := 1.0             # s a mais por nó "shadow_time" da teia de ascensão
const SHADOW_SHARE_NODE := 5.0            # pontos de % a mais por nó "shadow_share"
## Execução: dano enorme em alvo abaixo de EXECUTION_BELOW da vida; acima, golpe fraco. Chefe: vale igual (o dano dele já
## é cortado por ward/fase; a regra é o limiar, AC-31).
const EXECUTION_SKILL := "ass_execution"
const EXECUTION_BELOW := 0.25             # fração da vida do alvo
const EXECUTION_POWER := 3.0              # poder abaixo do limiar (H)
const EXECUTION_WEAK := 0.8               # poder acima do limiar
const EXECUTION_CD := 10.0
const EXECUTION_NODE_PCT := 10.0          # % a mais de dano da Execução por nó "execute_pct"
## Contra-Ataque em Cadeia (refino Duelista 40): cada esquiva prepara a próxima Execução sem recarga (1 carga).
const CHAIN_COUNTER_BUFF := "exec_ready"
const CHAIN_COUNTER_TIME := 8.0           # s que a carga espera (H)
## Canhão de Mão (refino Corsário 40): tiro pesado em linha que empurra (chefe não é empurrado).
const HAND_CANNON_POWER := 2.6            # (H)
const HAND_CANNON_CD := 12.0
const HAND_CANNON_RANGE := 9.0
const HAND_CANNON_PUSH := 3.0             # m de empurrão
## Bots: Sombra Gêmea ao abrir a luta (alvo a até BOT_SHADOW_RANGE m) e sempre que recarrega; Execução só abaixo do limiar.
const BOT_SHADOW_SCORE := 5.0
const BOT_SHADOW_RANGE := 4.0
const BOT_EXECUTION_SCORE := 6.0
## Torreta de campo (Atirador): fica parada onde foi posta e atira sozinha no inimigo mais perto.
const TURRET_MONSTER := "ranger_turret"   # MonsterDef da torreta (alcance/cadência do tiro)
const TURRET_MAX := 1                     # torretas vivas por ranger (stat `turret_max` soma; a mais antiga some)
const TURRET_TIME := 15.0                 # s de vida útil (H)
## Refino 40/45 da torreta (decisão do autor 2026-11-11; só dado, a linha de talento chega com o nível 40):
## +4 s de vida útil e -20% de recarga (não é torreta dupla; a 2ª torreta vem de conjunto híbrido via stat `turret_max`)
const TURRET_REFINE_TIME := 4.0
const TURRET_REFINE_CD_PCT := 20.0
const TURRET_REFINE_FLAGS := ["ran_turret_firm", "ran_turret_vet"]      # portões da teia de ascensão (40 e 45)
const TURRET_HP_SHARE := 0.45             # vida = vida máx. do dono x isto (H)
const TURRET_ATK_SHARE := 0.55            # ATK = ATK do dono x isto (H; F5)
const TURRET_SHOT_CD := 1.4               # s entre tiros (tiro pesado: a DEF do alvo não engole)
const TURRET_DEF_SHARE := 0.6             # DEF = DEF do dono x isto
const TURRET_RANGE := 11.0                # m: alcance do tiro (o inimigo mais perto dentro disto)
const TURRET_AREA := 4.0                  # m em volta da torreta que efeitos podem ler (RangerAscension.near_turret; conjuntos futuros)
const BOT_TURRET_SCORE := 4.0             # bot: nota da torreta (sem torreta viva, luta perto) — abre a luta com ela
const BOT_TURRET_REACH := 18.0            # m do alvo: o bot monta a torreta a até isto (o atirador luta longe)
const BOT_TURRET_GAP := 3.0               # m: o bot põe a torreta a isto do tanque, do lado de cá do chefe
const BOT_JUMP_MIN := 6.0                 # m: o bot só salta (fora da esquiva) para fechar distância a partir disto
const BOT_JUMP_GAP := 0.3                 # m: o bot cai do salto a isto da borda do alvo (no centro da queda)
## Lanceiro Dracônico: Salto Dracônico (F9b) e Brados Elementais
const DRAGON_JUMP_AIR := 1.2              # s fora do chão (intocável; o chefe perde o alvo)
const DRAGON_JUMP_POWER := 2.2            # poder no centro da queda (raio DRAGON_JUMP_INNER)
const DRAGON_JUMP_EDGE := 1.0             # poder na borda (até o raio da skill)
const DRAGON_JUMP_INNER := 1.5            # m do centro
const DRAGON_JUMP_HEIGHT := 9.0           # m de altura do salto (só desenho: a sim é plana)
const UNTOUCHABLE_MAX := 0.25             # combat_probe: dash + salto não deixam o lanceiro intocável mais que isto da luta
const SHOUT_TIME := 12.0                  # s do Brado
const SHOUT_CD := 20.0                    # s de recarga de cada Brado
const SHOUT_BUFF := 10.0                  # % do bônus do grupo (fogo, velocidade) e da perda de velocidade de ataque (geada)
const SHOUT_ALLY_RADIUS := 10.0           # m: grupo que recebe o Brado
const SHOUT_FROST_RADIUS := 6.0           # m: inimigos que a Geada deixa mais lentos para atacar
const SHOUT_TAUNT_RADIUS := 4.0           # m: o grito provoca os monstros perto
const SHOUT_TAUNT_TIME := 1.0             # s de provocação do grito
const SHOUT_BURN_PCT := 60.0              # Chamas: a lança queima (% do ATK por segundo)
const SHOUT_BURN_TIME := 3.0
const SHOUT_CHILL_PCT := 25.0             # Geada: a lança deixa lento (%)
const SHOUT_CHILL_TIME := 1.5
const SHOUT_ARC_PCT := 35.0               # Trovão: o golpe salta para 1 vizinho com isto do dano
const SHOUT_ARC_RANGE := 4.0              # m do alvo até o vizinho
## Refinos do Lanceiro (portões da teia de ascensão; GDD R6.1)
const DRAGON_JUMP_SKILL := "ran_dragon_jump"
const DOUBLE_JUMP_FLAG := "ran_double_jump"       # 40, Salto Duplo
const DOUBLE_JUMP_WINDOW := 1.0                   # s depois do pouso para o 2º salto (sem recarga); a recarga começa depois
const DOUBLE_JUMP_CD_MULT := 2.0                  # recarga depois do 2º salto × isto (combat_probe --asc --level=45: com 1,0 o lanceiro ficava intocável 30% da luta, com 1,5 24-26%; máx 25%)
const SHOUT_COMBO_FLAG := "ran_shout_combo"       # 45, Brado Combinado
const SHOUT_COMBO_TIME := 8.0                     # s com dois Brados ativos (o anterior fica até isto)
const SHOUT_COMBO_CD := 40.0                      # s de recarga do combinado
const SHOUT_COMBO_KEY := "shout_combo"            # chave da recarga em SimEntity.cooldowns (não é skill)

## Ascensão do Necromante: Senhor dos Mortos (NecroAscension; GDD ato2-horda R6.1, AC-30b). (H) = hipótese a calibrar.
## De graça com a ascensão: invocações temporárias duram mais e cabe +1 por tipo.
const LORD_SUMMON_TIME_MULT := 1.5        # duração das invocações temporárias (AC-30b)
const LORD_SUMMON_EXTRA := 1              # vagas a mais por tipo de invocação (AC-30b)
## Pacto dos Mortos (o "Pacto Sombrio" do GDD): buff nas invocações que estão perto ao lançar
const LORD_PACT_RADIUS := 15.0            # m do necromante (AC-30b)
const LORD_PACT_TIME := 12.0              # s
const LORD_PACT_CD := 20.0                # s de recarga
const LORD_PACT_DMG_PCT := 25.0           # dano das invocações (AC-30b)
const LORD_PACT_SPEED_PCT := 20.0         # velocidade de movimento das invocações
const LORD_PACT_LEECH_PCT := 10.0         # do dano delas cura o necromante
## Miasma: nuvem no chão; quem está dentro causa menos dano e anda mais devagar (soma com as maldições, teto CURSE_WEAKEN_CAP)
const LORD_MIASMA_RADIUS := 4.0           # m
const LORD_MIASMA_TIME := 8.0             # s de nuvem
const LORD_MIASMA_CD := 16.0
const LORD_MIASMA_WEAKEN_PCT := 20.0      # dano a menos de quem está dentro (AC-30b)
const LORD_MIASMA_SLOW_PCT := 15.0
const LORD_MIASMA_PULSE := 0.5            # s entre pulsos da nuvem (ritmo do AuraSystem)
const LORD_MIASMA_KEEP := 1.3             # s que o efeito dura em quem saiu da nuvem (= AURA_KEEP)
## Marca da Cova: monstro comum (não chefe/elite) que morre marcado levanta como esqueleto aliado
const LORD_GRAVE_RADIUS := 3.5
const LORD_GRAVE_MARK_TIME := 10.0        # s de marca
const LORD_GRAVE_RAISE_TIME := 15.0       # s do esqueleto erguido (AC-30b; não leva o x1,5)
const LORD_GRAVE_CD := 24.0
const LORD_GRAVE_MAX := 4                 # esqueletos da Marca vivos por necromante (H; segura o nº de entidades)
const LORD_GRAVE_MONSTER := "skeleton_minion"
const LORD_GRAVE_SKILL := "nec_asc_grave_mark"
## Forma de Lich (45): liga por LORD_LICH_TIME s
const LORD_LICH_TIME := 15.0
const LORD_LICH_CD := 60.0
const LORD_LICH_MATK_PCT := 30.0          # magias mais fortes na forma
const LORD_LICH_SPREAD := 4.0             # m do amaldiçoado: a maldição lançada na forma passa para quem está aqui
const LORD_LICH_SUMMON_EXTRA := 1         # vagas a mais por tipo enquanto dura (ao sair, o excesso some da mais antiga) (H)
## Refinos 40/45 (nós da teia de ascensão, AscensionCatalog.NODES; todos (H))
const LORD_ARMY_EXTRA := 1                # Exército (Invocador): +1 invocação por tipo
const LORD_ARMY_HP_SHARE := 0.2           # ... e as invocações ganham isto da vida do mago
const LORD_COMMAND_FOCUS := 4.0           # Foice que Comanda (Ceifador): s que as invocações seguram o alvo do golpe (= PET_COMMAND_FOCUS)
const LORD_COMMAND_EVERY := 0.5           # s entre ordens (golpe em área não manda uma ordem por atingido)
const LORD_WIDE_MULT := 1.5               # Miasma Largo (Sombras): raio do Miasma e da Marca da Cova
const LORD_BOND_TIME := 3.0               # Vínculo Sombrio: s a mais de Pacto
const LORD_FOG_TIME := 2.0                # Névoa Espessa: s a mais de Miasma
const LORD_DEEP_GRAVE_TIME := 5.0         # Cova Funda: s a mais do esqueleto erguido
const LORD_BLOOD_PACT_MULT := 2.0         # Pacto de Sangue (Invocador): roubo de vida do Pacto x isto
const LORD_LICH_REAPER_TIME := 5.0        # Ceifa do Lich (Ceifador): s a mais de Forma de Lich
const LORD_LICH_PLAGUE_MULT := 1.5        # Praga do Lich (Sombras): alcance do espalhar das maldições
## Bots (NecroAscension.bot_score)
const BOT_LORD_SCORE := 5.0               # nota do Pacto/Miasma/Marca na hora certa (acima dos golpes comuns)
const BOT_LORD_PACT_MIN := 2              # invocações vivas a LORD_PACT_RADIUS para valer o Pacto
const BOT_LORD_PACK := 3                  # inimigos juntos para Miasma / Forma de Lich fora de chefe
const BOT_LORD_GRAVE_PACK := 2            # monstros comuns na área para a Marca da Cova
const BOT_LORD_GRAVE_HP := 0.5            # ... e algum deles com a vida abaixo disto

## Ascensão do Bispo: Coro Celeste (ChoirSystem; GDD Ato II R6.1 + F9). (H) = hipótese calibrada na fase 1
## (ascensão de utilidade: F5 = queda relativa de mortes por luta sob `boss_probe --comp --dmg=6`, alvo 6-10% aos 35).
## Barreira Sagrada: cúpula que anda com o Bispo
const BARRIER_TIME := 8.0                 # s de cúpula
const BARRIER_RADIUS := 5.0               # m
const BARRIER_CD := 30.0                  # s de recarga
const BARRIER_RANGE := 6.0                # m: até onde o Bispo pode pôr o centro da cúpula
const BARRIER_DR := 30.0                  # % a menos de dano em aliado dentro (duas cúpulas não somam)
const BARRIER_LAG := 2.0                  # m/s: a cúpula anda isto mais devagar que o Bispo (Barreira em Marcha: 0)
const BARRIER_HOLD := 3.0                 # s depois de lançar em que ninguém dentro cai abaixo de 1 de vida (nó dos 45)
const BARRIER_BURN_POWER := 0.4           # Barreira que Fere (Iluminado): poder mágico por segundo em inimigo dentro
const BARRIER_BURN_EVERY := 1.0           # s entre as queimaduras da cúpula
const BARRIER_MARCH_SHIELD := 10.0        # Barreira em Marcha (Batalha): escudo (% do HP) em quem está dentro ao lançar
const BARRIER_MARCH_SHIELD_TIME := 6.0    # s desse escudo
## Anjo Guardião: voa atrás do Bispo e cura o grupo (tanque primeiro, como os bots)
const ANGEL_MONSTER := "choir_angel"      # MonsterDef do anjo (só nome/cor: vida e cura vêm do Bispo)
const ANGEL_TIME := 30.0                  # s
const ANGEL_CD := 40.0                    # s de recarga
const ANGEL_HEAL := 0.6                   # poder da cura (pela WILL do Bispo: Combat.calc_heal) (H)
const ANGEL_HEAL_EVERY := 1.5             # s entre as curas
const ANGEL_RANGE := 12.0                 # m do anjo: quem ele alcança
const ANGEL_HEAL_BELOW := 0.95            # só cura quem está abaixo disto da vida
const ANGEL_TANK_BELOW := 0.7             # tanque abaixo disto passa na frente do mais ferido (ordem dos bots)
const ANGEL_PARTING_HEAL := 1.5           # Luz de Partida: poder da cura em área quando o tempo do anjo acaba
const ANGEL_PARTING_RADIUS := 8.0         # m da Luz de Partida
const ANGEL_STRONG_PCT := 50.0            # Anjo Forte (Sacerdote 40): % a mais de cura
const ANGEL_MAX := 1                      # anjos vivos (Dois Anjos, Sacerdote 45: +1)
const ANGEL_FOLLOW_DIST := 1.6            # m atrás do Bispo
const ANGEL_FLY_SPEED := 9.0              # m/s (voa por cima de tudo; passou de SUMMON_LEASH, aparece ao lado)
const ANGEL_HOVER := 1.9                  # m de altura (só desenho)
## Bênçãos de grupo (renovam pelo id, não somam com elas mesmas) (H)
const BLESS_RADIUS := 12.0                # m
const BLESS_TIME := 20.0                  # s
const BLESS_CD := 25.0                    # s de recarga
const BLESS_WINGS := {"speed_pct": 15.0, "aspd_pct": 15.0}        # Asas da Aurora
const BLESS_AEGIS := {"def_pct": 12.0}                            # Égide Coral (DEF e MDEF)
const BLESS_AEGIS_HEAL := 4.0             # Égide Coral: % do HP máximo curado por golpe recebido
const BLESS_AEGIS_HEAL_ICD := 1.0         # s entre essas curas no mesmo aliado (chuva de golpes não vira cura infinita) (H)
## Retorno: ressurreição em combate (45), uma por aliado por luta (H)
const RES_LEVEL := 45
const RES_HP_PCT := 0.35                  # volta com isto da vida (e da mana)
const RES_CAST := 2.5                     # s de conjuração
const RES_RANGE := 15.0                   # m
const RES_CD := 120.0                     # s de recarga
const RES_PICK_RADIUS := 4.0              # m do ponto mirado: o caído mais perto dentro disto (senão o mais perto do Bispo)
const RES_HOLD_PAD := 1.0                 # s a mais que o caído espera o Retorno antes de renascer na cidade
const RES_BATTLE_SHIELD := 20.0           # Retorno Blindado (Batalha 45): escudo (% do HP) em quem volta
const RES_BATTLE_SHIELD_TIME := 6.0       # s desse escudo
## Bots do Coro (BotBrain)
const BOT_BARRIER_HURT := 0.5             # barreira: 2+ membros abaixo disto da vida...
const BOT_BARRIER_HURT_N := 2
const BOT_BARRIER_NEAR := 12.0            # ...ou chuva/golpe avisado de chefe a até isto de alguém do grupo
const BOT_BARRIER_STAY := 0.8             # bot do grupo fica a até isto do raio da cúpula (por dentro)
const BOT_ANGEL_HURT := 0.7               # fora de chefe: anjo só com alguém do grupo abaixo disto

## Ascensão do Druida (DruidAscension): Forma Ancestral — a 3ª forma de cada build. (H) = calibrado na fase 1
## (boss_probe --comp; F5: Lobo Alfa e Pássaro Arcano razão 1,06-1,10; Ent = queda de mortes a --dmg=6).
## Bônus de cada forma em FORM_STATS (ent, alpha, bird); arma exigida em FORM_REQUIRES.
const ANC_FORM_BASE := {"ent": "bear", "alpha": "wolf"}      # a ancestral vale pela forma de base (Espreitar como Lobo Alfa; variantes que ela não tem)
const ANC_FORM_BUILD := {"ent": "guardiao_verde", "alpha": "fera", "bird": "xama"}
const ANC_ROOTS_POWER := 2.4              # Raízes Ancestrais (Ent): dano em volta (H). 1,3 -> 2,4 (C6 2026-11-23: skill_audit 41% -> 62%)
const ANC_ROOTS_RADIUS := 6.0             # m
const ANC_ROOTS_ROOT := 2.5               # s presos
const ANC_ROOTS_TAUNT := 4.0              # s provocados (chefes: metade, MobSystem.taunt)
const ANC_GROVE_DR := 9.0                 # Bosque Protetor (Ent): % a menos de dano no grupo (H; utilidade do F5; 2026-11-12: 15 -> 9, mortes -19,8% -> alvo -6 a -10%)
const ANC_GROVE_TIME := 8.0
const ANC_GROVE_RADIUS := 8.0
const ANC_PACK_MONSTER := "pack_wolf"     # MonsterDef do lobo da matilha (Lobo Alfa)
const ANC_PACK_COUNT := 2                 # lobos por chamado (também o máximo vivo)
const ANC_PACK_TIME := 20.0               # s (F5 2026-11-11: 15 -> 20; recarga da skill 30 s)
const ANC_PACK_HP_SHARE := 0.4            # vida = vida máx. do dono x isto
const ANC_PACK_ATK_SHARE := 0.9           # ATK = ATK do dono x isto (F5 2026-11-11: 0,4 dava x1,02-1,04 em grupo; 144 lutas por braço)
const ANC_PACK_DEF_SHARE := 0.6
const ANC_HOWL_SPEED := 15.0              # Uivo do Alfa: % de velocidade do grupo
const ANC_HOWL_ASPD := 10.0               # e % de velocidade de ataque
const ANC_HOWL_TIME := 8.0
const ANC_HOWL_RADIUS := 10.0
const ANC_BOLT_POWER := 2.6               # Relâmpago Arcano (Pássaro): raio no ponto mirado (H; F5)
const ANC_BOLT_CHAIN := {"count": 2, "radius": 5.0, "falloff": 0.5}
const ANC_FLOCK_POWER := 1.1              # Revoada de Luz: cura do grupo (x MATK, como as outras curas)
const ANC_FLOCK_SPEED := 10.0             # e % de velocidade
const ANC_FLOCK_TIME := 6.0
const ANC_FLOCK_RADIUS := 8.0
const ANC_FEATHER_HEAL := 0.7             # Chuva de Penas de Luz (variante da Chuva Estelar): cura quem está embaixo (x MATK)
const ANC_GUST_PUSH := 4.0                # m: Rajada de Vento (variante do Ciclone) empurra para longe do centro
const ANC_BIRD_LIFT := 1.1                # m: altura do voo do Pássaro Arcano (só desenho: a sim é plana)
## Refinos 40 e 45 (nós da teia de ascensão com portão de nível): na forma ancestral, as variantes e as skills da forma
## ganham força e duração por refino comprado (1 ou 2).
const ANC_REFINE_FLAGS := {"ent": ["anc_ent", "anc_ent_2"], "alpha": ["anc_alpha", "anc_alpha_2"], "bird": ["anc_bird", "anc_bird_2"]}
const ANC_REFINE_POWER := 0.06            # + poder por refino (F5: 0,06 por tier)
## Peso próprio de um refino (flag -> + poder), no lugar de ANC_REFINE_POWER. F5 no 45 (usuário 2026-11-14: build abaixo de 1,30 sobe):
## o 2º refino do Pássaro (Ave do Trovão, 45) carrega a subida do Xamã; o 35 e o 40 não mudam.
const ANC_BIRD_ELDER_POWER := 0.21        # Ave do Trovão (Xamã 45): + poder do 2º refino (0,06 x1,24, 0,30 x1,33, 0,21 x1,31)
const ANC_REFINE_POWER_NODE := {"anc_bird_2": ANC_BIRD_ELDER_POWER}
const ANC_REFINE_TIME := 0.2              # + duração (prender, atordoar, lentidão, provocar, buff, matilha) por refino

## Ascensão do Caçador — Falcoeiro: Olhos do Céu (FalconSystem; design/gdd/ato2-proposals-2026-11-11.md §2 opção A).
## O falcão é intocável (estado no dono, sem entidade): mergulha sozinho no alvo do caçador e marca a Presa.
const FALCON_DIVE_CD := 6.0               # s entre mergulhos automáticos
const FALCON_DIVE_POWER := 0.8            # poder do mergulho automático (ATK do caçador; peso ASC_BUILD_POWER["cacador"])
const FALCON_RANGE := 14.0                # m do caçador: até onde o falcão mergulha e alcance do Mergulho (x ARCHER_RANGE_MULT, como toda skill de arco)
const FALCON_PREY_ID := "falcon_prey"     # maldição Presa (marca: entra no teto MARK_TAKEN_CAP)
const FALCON_TAKEN := 3.0                 # % de dano a mais que a Presa recebe de todos (H; F5 ~1,06 no grupo)
const FALCON_PREY_TIME := 8.0             # s da Presa
const FALCON_STOOP_POWER := 1.6           # skill Mergulho: poder
const FALCON_STOOP_CD := 12.0             # skill Mergulho: recarga
const FALCON_STOOP_STUN := 0.6            # skill Mergulho: atordoa (em chefe vale a regra de controle: x0,4)
const FALCON_EYES_TIME := 10.0            # Olhos do Céu: duração
const FALCON_EYES_CD := 30.0              # Olhos do Céu: recarga
const FALCON_EYES_RADIUS := 15.0          # m: grupo que recebe
const FALCON_EYES_CRIT := 4.0             # crítico a mais contra alvo com Presa (stat `prey_crit`)
const FALCON_EYES_SPEED := 10.0           # % de velocidade de movimento
const FALCON_ROYAL_RANGE := 8.0           # refino 40 (Falcão Real): a Presa de quem morre passa ao inimigo mais perto a isto
const FALCON_FLOCK := 3                   # refino 45 (Revoada): falcões/alvos de Olhos do Céu
const FALCON_WEB_PCT := 15.0              # % de dano do mergulho por nó "falcon_pct" da teia de ascensão
const FALCON_FLAG_ROYAL := "falcon_royal" # portões da teia de ascensão (AscensionCatalog.NODES)
const FALCON_FLAG_FLOCK := "falcon_flock"
const FALCON_HOVER := 3.2                 # m acima do caçador (só desenho: a sim é plana)
const FALCON_DIVE_SHOW := 0.7             # s que o desenho leva no mergulho (ida e volta)
## Teto do "dano recebido" somado das MARCAS num alvo (várias fontes/caçadores): Marca do Predador (Lanceiro), Presa,
## arma lendária `mark` (Marca do Caçador). As outras maldições (Necromante, Assassino, Paladino) somam por fora, como antes.
const MARK_TAKEN_CAP := 25.0
const MARK_CURSES := ["predator", "legend_mark", "falcon_prey", "sunder"]

## --- Preenchimento de skills (GDD design/gdd/skills-fill-2026-11-19.md): as 4 mecânicas novas ---
## M1 "zone" (TrapSystem.place_zone): chão que fica `duration` s e pulsa a cada `pulse` s: inimigos dentro levam
## foe_power x ATK/MATK (sem crítico; a AGI esquiva) e o `dot` da skill renova; aliados dentro (você incluso) recebem
## ally_heal x a cura (Combat.calc_heal) e o ally_buff por pulse + ZONE_BUFF_LINGER s; foe_slow = % de lentidão no pulso.
## Uma zona por (lançador, skill): lançar de novo apaga a antiga; some com o dono morto ou fora do mapa.
const ZONE_BUFF_LINGER := 0.5
const HALLOWED_ZONE := {"id": "hallowed", "duration": 6.0, "pulse": 1.0, "foe_power": 0.25, "ally_heal": 0.0,
	"ally_buff": {"id": "hallowed", "def_pct": 10}}          # Chão Sagrado (Templário)
const FAITH_BANNER_ZONE := {"id": "faith_banner", "duration": 8.0, "pulse": 1.0, "foe_power": 0.2, "ally_heal": 0.25,
	"foe_slow": 20.0}                                        # Estandarte da Fé (Clérigo de Batalha)
## M2 "sunder" (SunderSystem): cada acerto põe/renova o debuff SUNDER_ID no alvo (um por alvo, de qualquer Executor):
## +taken_per % de dano recebido por carga até `max` (é MARCA: teto MARK_TAKEN_CAP). Skill com "sunder_consume": antes do
## golpe lê as cargas, power x (1 + per x cargas) e zera. Chefe acumula normal (não é controle).
const SUNDER_ID := "sunder"
const SUNDER := {"add": 1, "taken_per": 4.0, "max": 5, "duration": 8.0}     # Fender Armadura
const SUNDER_CONSUME := {"per": 0.10}                      # Golpe Avassalador, Executar, Decapitar
## M3 "seed" (SeedSystem): debuff "seed_<lançador>" no alvo; ao fim de `delay` s OU na morte do alvo explode em `radius` m:
## power x MATK em até max_targets inimigos (o alvo, se vivo, incluso) e, com spread_dot, a queimadura da skill neles
## (pelo teto de cópias por skill). A explosão não planta semente. Relançar renova; dono morto/fora do mapa: some sem explodir.
const EMBER_SEED := {"delay": 4.0, "radius": 3.0, "power": 1.4, "spread_dot": true, "max_targets": 6}     # Semente Ígnea
## M4 "sacrifice" (SummonRites): até `max` invocações SUAS a pick_radius m do ponto (as mais perto primeiro), fora as de
## SACRIFICE_EXCLUDE, explodem em blast_radius: power x (1 - hp_weight + hp_weight x % de vida dela) x MATK, e morrem sem
## XP/saque. Sem nenhuma elegível a skill é recusada antes de gastar MP.
const DARK_OFFERING := {"pick_radius": 6.0, "max": 4, "blast_radius": 3.0, "hp_weight": 0.5}     # Oferenda Sombria
const SACRIFICE_EXCLUDE := ["skeleton_king", "lich_servant", "companion", "spirit_wolf", "treant", "ranger_turret", "fire_elemental", "frost_elemental", "storm_elemental"]
## Onda 2 (GDD skills-fill §8). Ferida/veneno (WoundSystem.is_wound) = dano no tempo SEU que não é queimadura nem o
## sangramento por % do ATK do Lanceiro. Eviscerar ("combust" kind poison): os venenos saem, o que faltava explode
## x detonate e o golpe ganha `per` de poder por veneno consumido (até `max`).
const EVISCERATE_POISON := {"kind": "poison", "detonate": 1.25, "per": 0.10, "max": 5}
## Sangria (Carniceiro): cura `pct`% da vida máx. por inimigo atingido que sangrava (ferida sua), até `max` alvos.
const WOUND_WHIRL := {"pct": 5.0, "max": 4}
const WOUND_WHIRL_TALENT_PCT := 7.0       # talento Redemoinho Sedento (Berserker 25) na Sangria
## Presas Gêmeas: +add s nas feridas suas em cada atingido, sem passar de `cap` s restantes.
const WOUND_EXTEND := {"add": 2.0, "cap": 8.0}
## Aparar do Duelista (RiposteSystem, Guarda do Duelista): janela RIPOSTE_WINDOW s; golpe direto de quem está a até
## RIPOSTE_RANGE m, dentro do arco da guarda, sai 0 (chefe: -RIPOSTE_BOSS_CUT) e devolve RIPOSTE_COUNTER_PCT% do ATK
## (até RIPOSTE_MAX_COUNTERS por janela). Cada aparada dá 1 Ímpeto (+crítico por carga); o Golpe de Mestre gasta todos.
const RIPOSTE_BUFF := "duel_guard"
const RIPOSTE_WINDOW := 1.0
const RIPOSTE_CD := 8.0
const RIPOSTE_RANGE := 4.0
const RIPOSTE_BOSS_CUT := 0.6
const RIPOSTE_COUNTER_PCT := 80.0
const RIPOSTE_MAX_COUNTERS := 2
const RIPOSTE_MOMENTUM_BUFF := "impeto"
const RIPOSTE_MOMENTUM_MAX := 3
const RIPOSTE_MOMENTUM_CRIT := 5.0
const RIPOSTE_MOMENTUM_TIME := 10.0
const RIPOSTE_SPEND_PCT := 20.0           # Golpe de Mestre: +% de poder por carga de Ímpeto gasta
const BOT_RIPOSTE_SCORE := 6.0            # bot: Guarda quando o inimigo colado prepara um golpe nele
const BOT_RIPOSTE_CROWD := 2              # ... ou com tantos inimigos em cima dele
## Bots: finalizador que gasta a rachadura espera o Fender (pronto) até BOT_SUNDER_MIN cargas (ou alvo abaixo de
## BOT_SUNDER_LOW_HP); Oferenda só com BOT_SACRIFICE_MIN mortos-vivos perto do alvo; skills de "vida baixa" (fração da vida).
const BOT_SUNDER_MIN := 3
const BOT_SUNDER_LOW_HP := 0.25
const BOT_SACRIFICE_MIN := 3
const BOT_LOW_HP_SKILLS := {"ran_field_dressing": 0.45}
const BOT_LOW_HP_SCORE := 3.0
const BOT_FALCON_CALL_SCORE := 5.0        # bot: chama o falcão antes de tudo (uma vez; fica até o dono cair)
const BOT_FALCON_DIVE_SCORE := 3.6        # bot: Mergulho sempre que sai da recarga (no alvo do tanque)
const BOT_FALCON_EYES_SCORE := 3.2        # bot: Olhos do Céu em chefe (abertura e a cada recarga) e quando aparece barragem

## Pontos da teia ganhos ao chegar no nível `level`.
static func points_at(level: int) -> int:
	return MASTERY_POINTS_PER_LEVEL + (1 if level in MASTERY_BONUS_LEVELS else 0)

## XP exigida para subir do nível `level` = curva base × XP_LEVEL_MULT (o que a barra mostra e o que sobe de nível).
static func xp_for_level(level: int) -> int:
	return int(round(xp_base_for_level(level) * XP_LEVEL_MULT * (XP_LATE_MULT if level >= XP_LATE_FROM else 1.0)))

## Curva base (tempo de jogo planejado, GDD F1): calibra as RECOMPENSAS (XP das quests por faixa, eventos de estrada).
static func xp_base_for_level(level: int) -> int:
	if level >= MAX_LEVEL:
		return 0
	var mob_xp := XP_MOB_BASE + XP_MOB_PER_LEVEL * level
	return int(round(level_minutes(level) * XP_KILLS_PER_MIN * mob_xp / (1.0 - XP_QUEST_SHARE)) / 10.0) * 10

## XP de um monstro comum do nível (base da curva e da experiência do elemental, F6).
static func mob_xp(level: int) -> float:
	return XP_MOB_BASE + XP_MOB_PER_LEVEL * level

## Minutos de jogo planejados no nível (o teste do orçamento de XP usa). Do XP_ACT2_FROM em diante cresce
## XP_MIN_PER_LEVEL_ACT2 por nível a partir do valor do Ato I nesse nível (GDD Ato II F1).
static func level_minutes(level: int) -> float:
	if level < XP_ACT2_FROM:
		return XP_MIN_BASE + XP_MIN_PER_LEVEL * (level - 1)
	return XP_MIN_BASE + XP_MIN_PER_LEVEL * (XP_ACT2_FROM - 1) + XP_MIN_PER_LEVEL_ACT2 * (level - XP_ACT2_FROM)

## XP total exigida para atravessar a faixa [de, até).
static func band_xp(from_lv: int, to_lv: int) -> int:
	var t := 0
	for lv in range(from_lv, to_lv):
		t += xp_for_level(lv)
	return t

## A mesma faixa na curva base (recompensas: QuestsCatalog.scale_xp).
static func band_xp_base(from_lv: int, to_lv: int) -> int:
	var t := 0
	for lv in range(from_lv, to_lv):
		t += xp_base_for_level(lv)
	return t

## Tier efetivo dos bônus percentuais de conjunto: i_ef = min(i, 5) + 0,5 × max(0, i − 5) (GDD Ato II F10).
static func set_pct_tier(tier: int) -> float:
	return float(mini(tier, SET_PCT_FULL_TIERS)) + SET_PCT_LATE_RATE * float(maxi(0, tier - SET_PCT_FULL_TIERS))

static func mastery_cost(current_level: int) -> int:
	return current_level + 1

## Ato III — monstros (design/gdd/ato3-excesso-45-50.md §3/§6.2; WP3). Números pela F2 (horde_stat, sem teto até 50);
## o "demônio" (Bailarinos, Galgos, Coro, Reflexos) ganha este mod_unidade por cima do mod de cada monstro (D7):
## vida ×0,8, ATK ×1,15 e intervalo do golpe básico ×0,8. Sem esquiva de monstro (D4 = b): "esquivo" = bote, recuo, furtividade.
const ACT3_DEMON_MODS := {"hp": 0.8, "atk": 1.15, "cooldown": 0.8}
const ACT3_MOD_FLOOR := 0.6                # mod_unidade final nunca abaixo disto (faixa do check F2: 0,6-2,0)
const ACT3_REVELER_COOLDOWN := 0.8         # Folião Mascarado: básico rápido (intervalo × isto, além do fator 40+)
const ACT3_FACTION := "feast"              # facção do Excesso (aura festim)
## Decisão de calibragem (WP3, 2026-11-21; band_probe --from=45 --to=50 --trials=16): com a F2 pura os bots 45-49 matavam
## comum/bruto em 1,0-2,2 s com 3-8% de vida perdida ("trivial" em 10 de 12). Mesmo remédio do HORDE_LATE_40: a vida do papel
## ganha este fator do 45 em diante (elites pelo mod_unidade; chefes calibrados no boss_probe, WP8). Faixa segura 1,5-2,5.
## `atk` (decisão do usuário 2026-11-23; GDD §6.2): com a vida ×2 a caçada ficou lenta o bastante, mas o bot perdia 3-15% da vida
## (alvo AC3-07: 14-22%). O ATK do papel ganha este fator do 45 em diante (horde_stat "atk"); elite entra (só ATK, a vida dela é
## do mod_unidade); chefe NUNCA (boss_probe, WP8). Lacaios de chefe não têm stat_role: não mudam. Faixa segura 1,0-2,5 (check).
## O `atk` daqui multiplica o do HORDE_LATE_40 (horde_late): total 45+ = comum 1,8×0,89 ≈ 1,6, bruto 2,0×0,75 = 1,5, elite 2,0×1,05 = 2,1
## (os números medidos no 1º passe); por isso fica < 1 no comum/bruto. O check confere o total (1,0-2,5).
const ACT3_LATE_45_LEVEL := 45
const ACT3_LATE_45 := {"comum": {"hp": 2.0, "atk": 0.89}, "bruto": {"hp": 2.0, "atk": 0.75}, "elite": {"atk": 1.05}}

## Ato III — chefes de mundo (design/gdd/ato3-excesso-45-50.md §4, D11; WP8a): afinados para TRIO (faixa "grupo" do
## boss_probe --bands), renascem a cada WORLD_BOSS_RESPAWN_S (spawner do mapa). Números das assinaturas só aqui.
const WORLD_BOSS_RESPAWN_S := 600.0
## Dona Vindima — Prensa (sair do centro): puxa quem está a até PRESS_PULL_R m e, PRESS_DELAY s depois, esmaga um círculo
## de PRESS_RADIUS m em volta dela (R-A circle, on_self). Quem correu para fora leva 0.
const ACT3_PRESS_POWER := 2.2
const ACT3_PRESS_EVERY := 28.0
const ACT3_PRESS_RADIUS := 6.0
const ACT3_PRESS_DELAY := 1.5
const ACT3_PRESS_PULL_R := 14.0
## A Prima-Donna — Ária em Três Tempos (ritmo): 3 anéis em volta dela, perto (0-W), meio (W-2W), longe (2W-3W), um a cada
## ARIA_STAGGER s depois de ARIA_DELAY (R-A ring com stagger, o mesmo molde das Ondas da Montanha).
const ACT3_ARIA_POWER := 1.4
const ACT3_ARIA_EVERY := 26.0
const ACT3_ARIA_WIDTH := 4.0
const ACT3_ARIA_DELAY := 1.5
const ACT3_ARIA_STAGGER := 1.2

## Ato III — chefes da história e da raide (§4.1/§4.2, D8/D9; WP8b). Vessaline (rift_garden, Pavilhão, grupo de 4):
## Cortejo de Lâminas = CORTEGE_COUNT faixas encadeadas (BossSignatures.place_cortege), cada uma de CORTEGE_LEN m × CORTEGE_W m
## numa vítima sorteada (nunca o tanque); todas aparecem juntas, a 1ª cai em CORTEGE_DELAY s e as outras a cada
## CORTEGE_STAGGER s; ela investe pela faixa que caiu e a cauda deixa a faixa CORTEGE_LINGER s (tique CORTEGE_TICK).
## O GDD pede 1,4 s; 1,5 = o mínimo de aviso de assinatura (BOSS_SIG_WARN_MIN).
const ACT3_CORTEGE_POWER := 1.6
const ACT3_CORTEGE_EVERY := 24.0
const ACT3_CORTEGE_COUNT := 4
const ACT3_CORTEGE_LEN := 10.0
const ACT3_CORTEGE_W := 2.0
const ACT3_CORTEGE_DELAY := 1.5
const ACT3_CORTEGE_STAGGER := 0.7
const ACT3_CORTEGE_LINGER := 3.0
const ACT3_CORTEGE_TICK := 0.2               # power de cada tique (BOSS_LINGER_TICK s) na faixa que ficou
## Palco Seguro (F3) e as ilhas do Eco (F3): ilhas FIXAS na arena (offsets da casa do chefe, do boss_hint do JSON), raio
## STAGE_ISLAND_R; quem está fora de todas leva STAGE_POWER.
const ACT3_STAGE_POWER := 1.8
const ACT3_STAGE_EVERY := 30.0
const ACT3_STAGE_DELAY := 3.0
const ACT3_STAGE_ISLAND_R := 4.0
## O Eco de Amarante (rift_heart, raide de 5): Brinde Dividido = marca que alterna dividir (soak, dourado) e espalhar (spread,
## roxo) a cada THIRST_EVERY s; entre BOTH_HP (vida) as duas juntas (F2). Pedestais dos Sentidos: Paladar cura
## TASTE_PCT da vida do Eco por segundo (o matk do pedestal sai disto em _act3_adds), Audição bate em todos a cada NOTE_EVERY s.
const ACT3_THIRST_EVERY := 20.0
const ACT3_THIRST_SOAK_POWER := 2.0
const ACT3_THIRST_SPREAD_POWER := 1.0
const ACT3_THIRST_RADIUS := 4.0
const ACT3_THIRST_TIME := 4.0
const ACT3_THIRST_BOTH_HP := [0.4, 0.7]
const ACT3_TASTE_PCT := 0.004               # GDD pedia 1%/s: igual ao dano da raide inteira (lutas de 250+ s na sonda); 0,4%/s = ~1/3
const ACT3_NOTE_EVERY := 6.0

## ---- Ato III, chefes das masmorras (WP8b; GDD ato3-excesso-45-50 §4.1/4.2; grupo de 4) ----
## Varo — O Banquete (R-C): canal BANQUET_TIME s a cada BANQUET_EVERY s; no fim cura BANQUET_HEAL da vida e +BANQUET_ATK % de
## ATK por BANQUET_BUFF_S s nele e nos lacaios; quebrado (BOSS_CHANNEL_BREAK_PCT ou atordoar) = +BANQUET_VULN % de dano por BANQUET_VULN_S s.
const ACT3_BANQUET_EVERY := 35.0
const ACT3_BANQUET_TIME := 4.0
const ACT3_BANQUET_HEAL := 0.06
const ACT3_BANQUET_ATK := 25.0
const ACT3_BANQUET_BUFF_S := 12.0
const ACT3_BANQUET_VULN := 15.0
const ACT3_BANQUET_VULN_S := 6.0

# ======== Ato IV — chefes do Enxame (design/gdd/ato4-enxame-50-55.md §4, §9.2; WP8). Números das assinaturas só aqui (K) ========
## Arena de biomassa dos chefes que são nó (MonsterDef.creep_node): raio da biomassa em volta do ponto de nascer.
const ACT4_THRESHER_CREEP_R := 8.0          # Debulhadora: nó-mãe; o miolo da arena vira biomassa, a borda fica limpa
const ACT4_GRANNY_CREEP_R := 8.0            # Avó-Casulo: idem
const ACT4_CHOIR_CREEP_R := 18.0            # Coro Faminto: a cratera inteira (arena 18 m)
const ACT4_FIELD_NODE_CREEP_R := 10.0       # Nó da Debulhadora (F2): o pedaço da arena que limpa quando ele cai
const ACT4_BROOD_NODE_CREEP_R := 14.0       # Nós de canto da Rainha (F2): o salão vira biomassa
const ACT4_CHAMBER_NODE_CREEP_R := 22.0     # Nós de Câmara da Mãe-Ninho (F3, nó-mãe): enchem a sala em ~8-12 s
## Debulhadora — Raiz Que Sobe (R-A circle + on_creep): só em quem pisa na biomassa
const ACT4_ROOT_EVERY := 26.0
const ACT4_ROOT_R := 3.0
const ACT4_ROOT_WARN := 1.6
const ACT4_ROOT_POWER := 2.0
## Avó-Casulo — Eclosão: ovos parados (vida = HATCH_EGG_HP_PCT da vida dela); cada ovo vivo choca 1 Couraça em HATCH_S s
const ACT4_HATCH_EVERY := 30.0
const ACT4_HATCH_EGGS := 4
const ACT4_HATCH_EGGS_F3 := 6
const ACT4_HATCH_S := 10.0
const ACT4_HATCH_EGG_HP_PCT := 0.02
const ACT4_HATCH_RING := 5.0                # m do anel dos ovos em volta dela
const ACT4_HATCH_CLIP_S := 0.45             # o ovo abre (clipe hatch, quadro ~13) este tanto antes de chocar
## Rainha-Ninhada — Ovo Pesado (R-B soak): power total; com >= NEED dividindo quebra limpo, senão choca Roedores e bate inteiro
const ACT4_EGG_EVERY := 24.0
const ACT4_EGG_POWER := 2.0
const ACT4_EGG_NEED := 3
const ACT4_EGG_RADIUS := 3.0
const ACT4_EGG_TIME := 4.0
const ACT4_EGG_FAIL_ADDS := 3
## Válvula-Mor — Maré Ácida (R-A invertido: 4 ilhas que trocam de lugar a cada maré) e Digerir (R-C)
const ACT4_TIDE_EVERY := 30.0
const ACT4_TIDE_EVERY_F3 := 20.0
const ACT4_TIDE_DELAY := 3.0
const ACT4_TIDE_POWER := 1.5
const ACT4_DIGEST_EVERY := 32.0
const ACT4_DIGEST_TIME := 4.0
const ACT4_DIGEST_HEAL := 0.06
const ACT4_DIGEST_VULN := 15.0
const ACT4_DIGEST_VULN_S := 6.0
const ACT4_DIGEST_ACID_S := 20.0            # s em que "o ácido sobe" depois de um Digerir completo
const ACT4_DIGEST_LINGER_MULT := 2.0        # × no tempo que o ácido fica no chão nesse meio
## Mãe-Ninho — Pulso do Coração (creep_all): toda casa com biomassa bate; puxão curto para o centro
const ACT4_PULSE_EVERY := 24.0
const ACT4_PULSE_EVERY_F4 := 16.0
const ACT4_PULSE_WARN := 2.0
const ACT4_PULSE_POWER := 2.4
const ACT4_PULSE_DRAG := 2.0                # m arrastados para o centro
## Coro Faminto — Uníssono Faminto: os lobos vivos canalizam juntos; cada canal que termina dá fúria ao enxame e um anel
const ACT4_UNISON_EVERY := 30.0
const ACT4_UNISON_EVERY_F3 := 22.0
const ACT4_UNISON_TIME := 4.0
const ACT4_UNISON_ATK := 20.0               # % de ATK por canal completo (acumula até UNISON_MAX)
const ACT4_UNISON_MAX := 3
const ACT4_UNISON_BUFF_S := 15.0
const ACT4_UNISON_RING_R := 30.0
const ACT4_UNISON_RING_POWER := 0.8
const ACT4_LOBE_HP_PCT := 0.04              # vida de cada lobo × a do Coro
## Coração do Coro (raide) — Maré Viva (meia arena liga, a outra limpa; creep_all na metade que ligou) e os pedestais
const ACT4_LIVE_TIDE_EVERY := 22.0
const ACT4_LIVE_TIDE_WARN := 2.0
const ACT4_LIVE_TIDE_POWER := 2.0
const ACT4_PEDESTAL_HP_PCT := 0.00995      # × vida do Coração (era 0,035 com vida 2,7; com 9,5 na R2 Normal fica a MESMA vida absoluta: Heroica igual)
const ACT4_PEDESTAL_FOME_PCT := 0.01        # Fome: cura do chefe por s (× vida dele; vira matk do pedestal, check)
const ACT4_PEDESTAL_ECO_EVERY := 6.0
const ACT4_PEDESTAL_ECO_POWER := 0.8
const ACT4_PEDESTAL_CASCA_DR := 30.0        # Casca: % de dano cortado no chefe
const ACT4_PEDESTAL_ELO_ATK := 20.0
const ACT4_HEART_SOAK_POWER := 3.0          # marca dupla (F3): dividir
const ACT4_HEART_SPREAD_POWER := 1.4        # ... espalhar
## Condessa — Olhar Que Julga (R-E): a cada GAZE_EVERY s sobem os Espelhos de Pé (cobertura de MIRROR_R m nos pontos do
## boss_hint) e GAZE_WARN s depois o raio bate GAZE_POWER em todos a até GAZE_RADIUS m sem espelho entre si e ela.
## Espelho que protegeu racha e fica MIRROR_CRACKED_S s no chão só como desenho.
const ACT3_GAZE_EVERY := 30.0
const ACT3_GAZE_WARN := 3.0
const ACT3_GAZE_POWER := 2.4
const ACT3_GAZE_RADIUS := 30.0
const ACT3_MIRROR_R := 2.5
const ACT3_MIRROR_CRACKED_S := 6.0
## Ressoa — Cânone (R-B spread): CANON_COUNT marcas em vítimas sorteadas, raio CANON_RADIUS, caem em CANON_TIME s; marcas
## com centros a <= CANON_TOUCH m dobram (× CANON_TOUCH_MULT) as duas.
const ACT3_CANON_EVERY := 24.0
const ACT3_CANON_POWER := 1.0
const ACT3_CANON_COUNT := 3
const ACT3_CANON_RADIUS := 2.0
const ACT3_CANON_TIME := 4.0
const ACT3_CANON_TOUCH := 4.0
const ACT3_CANON_TOUCH_MULT := 2.0

# ---- Faixa da Aurora 20-30, conquista B (GDD dawn-band-refactor-proposal §5 B; D5/D7, 2026-11-25) ----
## XP_QUEST_SHARE_BAND[20] 0,65 -> 0,78 (decisão D7 extra): a faixa sobe de ~39% para ~45% de XP de missão.
const DAWN_ECHO_HP := 0.75          # eco do chefe: vida x (repetível, grupo menor que na retomada)
const DAWN_ECHO_ATK := 1.05         # ataque x (nível 2-3 acima do original, menos o Morvath)
const DAWN_ECHO_XP := 0.5           # XP x (repetível: metade da primeira vez)
const DAWN_ECHO_RESPAWN := 600.0    # s até o eco voltar ao fundo do forte (antes de SPAWN_RESPAWN_MULT)

# ---- Poções de Caça (design/gdd/pocoes-de-caca.md §4/§7) ----
const XP_PCT_CAP := 60.0            # teto de +% de XP de abate somando todas as fontes (poção, Colônia de Pé, cartas)
const DROP_PCT_CAP := 100.0         # teto de +% de chance de saque (equipamento, Moeda Lendária, cartas; ouro e material não)
const HUNT_POTION_TIME := 1800.0    # s de jogo (30 min); não estica com buff_duration, morrer não tira
const HUNT_POTION_CD := 6.0         # s de recarga do atalho depois de tomar
## Grau (Menor, Comum, Maior) -> [nível para fazer, ouro da receita, +% XP do Saber, +% saque da Fortuna, preço de venda]
const HUNT_POTION_GRADES := [[5, 30, 15.0, 20.0, 20], [20, 150, 25.0, 35.0, 80], [35, 400, 35.0, 50.0, 200]]
const BOT_HUNT_POTION_CHANCE := 0.2 # chance de um bot tomar uma ao chegar no mapa de caça (paga o ouro da receita)

# --- Cartas de Monstro (GDD design/gdd/cartas.md §4/§7; lista do Ato I em cartas-ato1.md) ---
const CARD_SLOTS := ["weapon", "offhand", "head", "chest", "boots", "accessory"]     # encaixes do personagem (ordem da janela C)
const CARD_CHANCE_COMMON := 1.0 / 250.0    # carta comum por abate (D3: ~2-3 cartas/h a ~700 abates/h medidos; usuário 2026-11-26)
const CARD_CHANCE_CORE := 1.0 / 2000.0     # núcleo de monstro comum (mesma escala do comum)
const CARD_CHANCE_BOSS := 1.0 / 12.0       # núcleo de chefe
const CARD_CHANCE_ECHO := 1.0 / 24.0       # Eco de chefe: a carta do chefe original
const CARD_ELITE_MULT := 10.0              # Rei (elite_of) da base
const CARD_CORE_MAX := 2                   # núcleos encaixados ao mesmo tempo (D8)
const CARD_TIER_LEVELS := [10, 20, 30, 37, 45, 49, 55] # nível do monstro <= 10 = T1, <= 20 = T2, <= 30 = T3, <= 37 = T4, <= 45 = T5 (Ato II), <= 49 = T6 (Ato III), <= 55 = T7 (Ato IV; cartas-ato4.md, opção B), acima = T8 (Ato V: o lixo começa no 56, decisão 2026-12-03; o GDD do Ato V chama esta faixa de "T7")
const CARD_ELITE_ROLE_MULT := 10.0         # núcleo de monstro elite (MonsterDef.stat_role "elite", Ato II; usuário 2026-11-27: x10, medir em grupo antes de subir)
const CARD_FAMILY_DEF_CAP := 25.0          # teto do -% de dano recebido de uma família
const CARD_POISON_ATK_PCT := 15.0          # proc_poison: dps = % do maior entre ATK/MATK
const CARD_POISON_S := 4.0
const CARD_SLOW_PCT := 25.0                # proc_slow
const CARD_SLOW_S := 2.0
const CARD_STUN_S := 0.8                   # proc_stun (núcleo)
const CARD_PRICE_COMMON := 30              # preço da carta (o mercador paga a fração de venda de sempre)
const CARD_PRICE_CORE := 120
const CARD_LOOT_TIME := 120.0              # s que o baú da carta fica no chão
const CARD_LOCK_TIME := 110.0              # s presa ao dono (regra do lendário)
## Efeito comum -> [T1, ..., T8] (T6 = Ato III; T7 = Ato IV: T6 + k×(T3 − T2), cartas-ato4.md; T8 = Ato V: T7 + o mesmo passo, ato5 §6.6; T4/T5 = Ato II, cartas-ato2.md: T3 + k×passo, k = 1 ou 0,5 nos efeitos com teto/controle;
## ranged_def/regen_cut T1-T3 só completam a tabela)
const CARD_COMMON := {
	"family_dmg": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0], "family_def": [5.0, 7.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0], "ranged_def": [5.0, 7.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0], "proc_poison": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0],
	"proc_slow": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0], "regen_cut": [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5], "crit": [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5], "thorns": [4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0],
	"block": [2.0, 3.0, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5], "cc_resist_pct": [8.0, 10.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0], "mp_regen_combat": [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9], "xp_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
	"hp_pct": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0], "def_pct": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0], "heal_taken_pct": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0], "speed_pct": [3.0, 4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5],
	"dash_pct": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0], "evasion": [1.0, 1.5, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25], "gold_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0], "mp_on_kill": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
	"lifesteal": [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25]}
## Efeito de núcleo -> [T1, ..., T8] (mesma regra; storm_pct e leader_dmg entram no Ato II; crit_dmg_pct T8 fica em 40 = CRIT_DMG_CAP)
const CARD_CORE := {
	"dr_pct": [6.0, 8.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0], "kill_heal": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0], "proc_stun": [3.0, 4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5], "hp_pct": [5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0, 19.0],
	"def_pct": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0], "atk_pct": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0], "matk_pct": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0], "lifesteal": [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
	"cdr": [4.0, 6.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0], "crit": [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0], "crit_dmg_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 40.0], "aspd_pct": [5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0, 19.0],
	"dot_pct": [8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0, 36.0], "low_dr": [10.0, 15.0, 20.0, 22.5, 25.0, 27.5, 30.0, 32.5], "low_leech": [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0], "cc_resist_pct": [20.0, 25.0, 30.0, 32.5, 35.0, 37.5, 40.0, 42.5],
	"heal_pct": [5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0, 19.0], "heal_taken_pct": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0], "buff_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0], "summon_time_pct": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0],
	"pet_pct": [8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0, 36.0], "mp_cost_pct": [6.0, 9.0, 12.0, 13.5, 15.0, 16.5, 18.0, 19.5], "mp_regen_combat": [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0], "frost_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0],
	"fire_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0], "storm_pct": [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0], "thorns": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0], "block": [4.0, 6.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0],
	"speed_pct": [6.0, 8.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0], "evasion": [3.0, 4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5], "threat_pct": [15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0], "backstab": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0],
	"gold_pct": [15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0], "leader_dmg": [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0]}
## Combos (D7): grupo -> [bônus com 2 do grupo, bônus a mais com as 3]. Chaves de Stats.STAT_KEYS ou ganchos das cartas
## (family_dmg/family_def = {família: %}).
const CARD_GROUP_BONUS := {
	"aldara_fields": [{"hp_pct": 2.0}, {"mp_pct": 5.0}],
	"crab_beach": [{"def_pct": 3.0}, {"thorns": 6.0}],
	"hollow_swarm": [{"crit": 1.0}, {"dot_pct": 8.0}],
	"bears": [{"hp_pct": 3.0}, {"low_dr": 8.0}],
	"wolf_pack": [{"speed_pct": 3.0}, {"aspd_pct": 5.0}],
	"catacomb_dead": [{"family_dmg": {"undead": 4.0}}, {"cc_resist_pct": 10.0}],
	"wraiths": [{"evasion": 1.0}, {"mp_cost_pct": 6.0}],
	"quarry_golems": [{"def_pct": 3.0}, {"dr_pct": 3.0}],
	"road_gang": [{"gold_pct": 5.0}, {"backstab": 8.0}],
	"outlaws": [{"atk_pct": 2.0, "matk_pct": 2.0}, {"crit_dmg_pct": 8.0}],
	"spiders": [{"dot_pct": 5.0}, {"hit_slow": 15.0}],
	"woken_grove": [{"heal_taken_pct": 5.0}, {"hp_pct": 4.0}],
	"elf_beasts": [{"pet_pct": 8.0}, {"dash_pct": 10.0}],
	"marsh": [{"lifesteal": 0.5}, {"heal_pct": 5.0}],
	"grove_circle": [{"summon_time_pct": 10.0}, {"heal_pct": 5.0}],
	"elf_scouts": [{"family_def": {"elf": 4.0}}, {"atk_pct": 3.0, "matk_pct": 3.0}],
	"tree_guard": [{"crit": 1.0}, {"dr_pct": 3.0}],
	"ghouls": [{"lifesteal": 0.5}, {"low_leech": 4.0}],
	"rot": [{"hp_pct": 3.0}, {"dot_pct": 10.0}],
	"bone_legion": [{"def_pct": 3.0}, {"block": 3.0}],
	"masterless": [{"cdr": 3.0}, {"crit_dmg_pct": 10.0}],
	"lich_cult": [{"matk_pct": 3.0}, {"mp_cost_pct": 8.0}],
	"gravediggers": [{"gold_pct": 8.0}, {"xp_pct": 5.0}],
	"oathsworn": [{"evasion": 1.5}, {"dr_pct": 3.0}],
	"velthar_archive": [{"cdr": 3.0}, {"atk_pct": 3.0, "matk_pct": 3.0}],
	# Ato II (cartas-ato2.md): bônus de 2 ≈ uma comum de T4-T5, de 3 ≈ duas
	"goblin_caves": [{"aspd_pct": 5.0}, {"atk_pct": 3.0, "matk_pct": 3.0}],
	"riders": [{"speed_pct": 4.0}, {"dash_pct": 10.0, "cc_resist_pct": 10.0}],
	"broken_coast": [{"heal_taken_pct": 6.0}, {"hp_pct": 4.0, "mp_pct": 6.0}],
	"trolls": [{"hp_pct": 5.0}, {"kill_heal": 3.0}],
	"horde_archers": [{"crit": 2.0}, {"crit_dmg_pct": 14.0}],
	"kharzun_slopes": [{"lifesteal": 0.75}, {"dot_pct": 14.0}],
	# Ato III (cartas-ato3.md, G32-G35): bônus de 2 ≈ uma comum de T6, de 3 ≈ duas
	"revelers": [{"xp_pct": 7.0}, {"cc_resist_pct": 10.0, "mp_pct": 7.0}],
	"parade": [{"speed_pct": 4.0}, {"aspd_pct": 6.0, "evasion": 1.5}],
	"senses": [{"heal_taken_pct": 7.0}, {"cdr": 3.0, "mp_cost_pct": 6.0}],
	"veiled": [{"lifesteal": 1.0}, {"low_leech": 6.0, "heal_taken_pct": 6.0}],
	# Ato IV (cartas-ato4.md, opção P, G36-G41: as 3 ninhadas de uma família): bônus de 2 ≈ uma comum de T7, de 3 ≈ duas
	"gnawers": [{"hp_pct": 6.0}, {"def_pct": 4.0, "thorns": 10.0}],
	"leapers": [{"evasion": 1.5}, {"dash_pct": 12.0, "crit_dmg_pct": 12.0}],
	"sporecasters": [{"mp_pct": 7.0}, {"dot_pct": 16.0, "matk_pct": 3.0}],
	"carapaces": [{"def_pct": 5.0}, {"low_dr": 10.0, "thorns": 8.0}],
	"root_maws": [{"hp_pct": 5.0}, {"kill_heal": 3.0, "lifesteal": 0.75}],
	"taken_fields": [{"xp_pct": 7.0}, {"atk_pct": 3.0, "matk_pct": 3.0}],
	# Ato V (ato5 §6.6, WP3): Votivos; bônus de 2 ≈ uma comum de T8, de 3 ≈ duas
	"votive_line": [{"def_pct": 6.0}, {"low_dr": 10.0, "family_def": {"votive": 8.0}}],
	"rubro_pack": [{"speed_pct": 5.0}, {"aspd_pct": 7.0, "crit": 2.0}],
	"bronze_forges": [{"hp_pct": 6.0}, {"cc_resist_pct": 10.0, "heal_taken_pct": 7.0}],
	# Masmorras Temáticas (2 grupos por masmorra): bônus na faixa do ato da masmorra (T3 Ato I .. T8 Ato V), como os grupos de campo
	"tdg_frost_a": [{"hp_pct": 3.0}, {"cc_resist_pct": 10.0}], "tdg_frost_b": [{"mp_pct": 5.0}, {"hit_slow": 15.0}],
	"tdg_ship_a": [{"crit": 2.0}, {"heal_taken_pct": 6.0, "thorns": 10.0}], "tdg_ship_b": [{"speed_pct": 4.0}, {"gold_pct": 10.0, "dash_pct": 10.0}],
	"tdg_library_a": [{"mp_pct": 7.0}, {"cdr": 3.0, "matk_pct": 3.0}], "tdg_library_b": [{"evasion": 1.5}, {"dot_pct": 14.0, "def_pct": 4.0}],
	"tdg_temple_a": [{"heal_taken_pct": 7.0}, {"hp_pct": 4.0, "speed_pct": 4.0}], "tdg_temple_b": [{"xp_pct": 7.0}, {"dot_pct": 16.0, "cc_resist_pct": 10.0}],
	"tdg_deep_a": [{"def_pct": 6.0}, {"atk_pct": 3.0, "matk_pct": 3.0, "gold_pct": 10.0}], "tdg_deep_b": [{"hp_pct": 6.0}, {"low_dr": 10.0, "speed_pct": 5.0}]}

# --- Bots com Memória: elenco, rival, guilda, socorro (design/gdd/bots-com-memoria.md; RosterSystem/GuildSystem) ---
const ROSTER_SIZE := 10                  # bots do elenco por save (§9.1)
const ROSTER_MAX := 28                   # teto do elenco (§5): 10 + rival + recrutas da guilda (GUILD_RECRUIT_EVERY)
const ROSTER_MEMORY_MAX := 8             # lembranças por bot (a mais velha sai)
const ROSTER_UPDATE_S := 1.0             # s entre passadas do RosterSystem (relógio social)
const ROSTER_LEVEL_SPREAD := 3           # elenco sorteado no nível do jogador ±3
## Peso de cada lembrança na afinidade (-100..100). "corrida" = o rival perdeu a corrida de chefe para você (respeito).
const BOT_MEMORY_WEIGHT := {"salvou": 15, "grupo": 10, "ajudou_pedido": 20, "abandonou": -15, "perdeu_saque": -5, "corrida": 10, "presente": 5, "guerra": 10}
const AFFINITY_MAX := 100
const AFFINITY_TIERS := [[-30, "Hostil"], [0, "Frio"], [30, "Conhecido"], [60, "Amigo"], [101, "Leal"]]     # abaixo do número = rótulo
const ROSTER_SAVE_HP := 0.25             # "salvou": curou (ou matou o algoz) com o bot abaixo de 25% da vida
const ROSTER_SAVE_CD := 120.0            # s entre duas lembranças "salvou" do mesmo bot
const ROSTER_GROUP_CD := 300.0           # s entre duas lembranças "grupo" do mesmo bot
const ROSTER_LOOT_CD := 300.0            # s entre duas "perdeu_saque" do mesmo bot
const ROSTER_GREET_RANGE := 8.0          # m: bot do elenco cumprimenta o jogador que chega perto
const ROSTER_GREET_CD := 600.0           # s entre dois cumprimentos do mesmo bot
const BOT_CAST_LINE_GAP := 60.0          # s: no máximo 1 fala a cada N s por bot do elenco (§3.1)
const RIVAL_PARTY_TALK_MIN := 70.0       # s: rival no seu grupo provoca no canal do grupo a cada MIN..MAX s (RosterSystem._rival_party_talk)
const RIVAL_PARTY_TALK_MAX := 140.0
const ROSTER_CHAT_GAP := 10.0            # s entre duas falas soltas de qualquer bot do elenco (o elenco todo; avisos importantes passam)
const ROSTER_TALK := {"calmo": 0.6, "brincalhao": 1.0, "competitivo": 0.85, "timido": 0.4, "heroico": 0.8}     # chance de falar quando pode
const ROSTER_AMBIENT_OWN := 0.35         # conversa solta do bot do elenco: chance de usar a fala da personalidade
const ROSTER_TRIBUTE_HIGH_BAND := 3     # Ato V (WP12): bot do elenco no mapa comenta o Tributo ao subir para esta faixa (75) ou acima
# Rival (§3.3, §9.2/9.5): outra classe por tabela fixa, nível do jogador ±1 o jogo todo
const RIVAL_CLASS := {"paladin": "berserker", "berserker": "paladin", "bishop": "necromancer", "necromancer": "bishop",
	"druid": "elementalist", "elementalist": "druid", "ranger": "assassin", "assassin": "ranger"}
const RIVAL_STEP_MIN := 8.0              # min de jogo entre sorteios do desvio do rival (-1, 0, +1)
const RIVAL_DEV_WEIGHTS := [1, 2, 3]     # pesos do desvio -1, 0, +1 (o rival tende a estar à frente)
const RIVAL_BOSS_NEWS_CHANCE := 0.5      # ao subir de nível: chance de contar que matou um chefe que você ainda não matou
const RIVAL_BOSS_BAND := 4               # chefe da notícia: nível do rival - N .. nível do rival
const RIVAL_RACE_TIME := 1800.0          # s: prazo da corrida de chefe
const RIVAL_RACE_RIVAL := Vector2(600.0, 1500.0)     # s até o rival matar o chefe (sorteio)
const RIVAL_RACE_FAIL := 0.25            # chance do rival não conseguir no prazo (corrida acaba empatada)
const RIVAL_TITLE := "Vencedor de %s"    # título por ganhar a corrida
# Guilda (§3.4, §9.3/9.6)
const GUILD_LEVEL := 15                  # convite da guilda do elenco
const GUILD_SIZE_MIN := 4                # bots que formam a guilda (maior afinidade)
const GUILD_SIZE_MAX := 6
const GUILD_MEMBERS_MAX := 20            # bots na guilda do jogador (entram depois com afinidade alta ou como recrutas)
const GUILD_JOIN_AFFINITY := 40          # bot do elenco fora de guilda com isso entra na sua
# Guilda que cresce (decisão 2026-12-01): a cada GUILD_RECRUIT_EVERY níveis do jogador depois do GUILD_LEVEL entra 1 recruta
# (bot novo do elenco, nível do jogador ±GUILD_RECRUIT_SPREAD); 15 → 60 = 15 recrutas, teto GUILD_MEMBERS_MAX.
const GUILD_RECRUIT_EVERY := 3
const GUILD_RECRUIT_SPREAD := 2
# Passo da guilda (playtest 2026-12-03): membro da guilda do jogador (fora o rival) nunca fica mais de GUILD_FLOOR_BEHIND
# níveis atrás (piso: sobe para nível do jogador - GUILD_FLOOR_BEHIND, como quem nasceu ali); a partir de GUILD_CATCHUP_FROM
# atrás ganha XP de abate × (1 + (atraso - GUILD_CATCHUP_FROM + 1) × GUILD_CATCHUP_PER_LV), teto GUILD_CATCHUP_MAX, e anda
# sozinho GUILD_CATCHUP_TRICKLE nível/min por nível de atraso (teto GUILD_CATCHUP_TRICKLE_MAX), em grupo ou não, com ou sem corpo.
const GUILD_FLOOR_BEHIND := 8
const GUILD_CATCHUP_FROM := 5
const GUILD_CATCHUP_PER_LV := 0.5
const GUILD_CATCHUP_MAX := 3.0
const GUILD_CATCHUP_TRICKLE := 0.04          # nível/min por nível de atraso a partir do GUILD_CATCHUP_FROM (5 atrás: 25 min/nível)
const GUILD_CATCHUP_TRICKLE_MAX := 0.2       # nível/min no máximo (8 atrás: 1 nível a cada 5 min)
const GUILD_NPC_ROLES := ["guild", "board"]     # fundar a guilda: perto de um NPC desses (o quadro serve até haver o registrador)
const GUILD_NPC_RANGE := 6.0
const GUILD_NAME_LEN := Vector2i(3, 24)
const GUILD_REPLY_CHANCE := 0.6          # jogador fala na guilda: chance de um membro responder
const GUILD_REPLY_DELAY := Vector2(1.5, 4.0)
const BOT_GUILD_COUNT := 4               # guildas de bots no mundo (adversárias da GvG)
const BOT_GUILD_MEMBERS := Vector2i(6, 10)
const BOT_GUILD_LEVEL_SPREAD := 3        # membros no nível do jogador ±3 quando a guilda nasce
# Pedido de socorro (§3.5)
const BOT_HELP_EVERY := 15.0             # min de jogo (média) entre pedidos
const BOT_HELP_WINDOW := 120.0           # s que a marca fica no minimapa
const BOT_HELP_ARRIVE_RANGE := 12.0      # m do bot = chegou
const BOT_HELP_GOLD_PER_LV := 12         # prêmio: ouro × nível do jogador
const BOT_HELP_POTION := "potion_hp_m"
const BOT_HELP_POTIONS := 2
const BOT_HELP_LOW_HP := 0.5             # "vida baixa" para escolher quem pede
# Comemorar (§3.6)
const BOT_CELEBRATE_MAX := 2             # bots do elenco que reagem a uma conquista
const BOT_CELEBRATE_RANGE := 20.0        # m: bot de fora do elenco perto também comemora
const BOT_CELEBRATE_STRANGER := 0.5

# ---------------------------------------------------------------------------
# Campo de Caça da Guilda (design/gdd/arena-da-guilda.md; ArenaSystem). Levas sem fim até o grupo cair.
const ARENA_CHARGES_MAX := 3             # entradas guardadas (D2)
const ARENA_CHARGE_MIN := 60.0           # min de jogo por entrada (1 por hora)
const ARENA_CHARGES_START := 1           # save sem o campo / personagem novo começa com 1 entrada
const ARENA_LEVEL := 15                  # nível mínimo (a guilda chega no 15)
const ARENA_MAX_BOTS := 4                # você + até 4 bots da guilda
const ARENA_WAVE_BASE := 4               # tamanho da leva N = BASE + PER × N (§4)
const ARENA_WAVE_PER := 2
const ARENA_WAVE_CAP := 30               # vivos ao mesmo tempo (o resto espera no portão)
const ARENA_HP_STEP := 0.08              # vida × (1 + STEP × (N − 1))
const ARENA_DMG_STEP := 0.05             # dano × (1 + STEP × (N − 1))
const ARENA_HP_MULT := 2.2               # ajuste fino geral da vida dos monstros da arena (sonda arena_probe)
const ARENA_DMG_MULT := 0.9              # idem, dano
## Ajuste por faixa do nível do grupo, por cima dos globais: limite de cima da faixa -> [vida, dano] (sonda arena_probe;
## design/gdd/arena-da-guilda.md §10). Os monstros de campo de cada faixa não pesam igual contra bots com o equipamento do nível.
const ARENA_BAND_MULT := {10: [1.7, 1.1], 20: [1.7, 1.1], 30: [2.4, 1.0], 40: [1.4, 0.75], 50: [1.4, 0.75]}
const ARENA_HEALERS_MAX := 4             # Curandeiros: só os 4 primeiros da leva curam
const ARENA_STALL_S := 60.0              # s sem abate numa leva: os que sobram vão ao centro sem escudo/cura (a leva sempre termina)
const ARENA_STALL_MAX := 2               # idas ao centro seguidas sem abate até decidir: com até ARENA_STALL_LEFT de pé eles somem
const ARENA_STALL_LEFT := 3              # sem saque e a leva acaba; com mais, o grupo não dá conta e a corrida acaba (cai)
const ARENA_BREAK_S := 10.0              # pausa entre levas ("Próxima" corta)
const ARENA_FIRST_BREAK_S := 6.0         # da entrada até a leva 1
const ARENA_GOLD_MULT := 3               # ouro × 3 do ouro normal do monstro (D3)
const ARENA_XP_MULT := 0.5               # metade do XP (§9.1)
const ARENA_ELITE_EVERY := 5             # Rei do monstro no meio da leva
const ARENA_BOSS_EVERY := 10             # chefe de campo da faixa (sem saque de chefe)
const ARENA_MOD_FROM := 15               # modificador sorteado por leva daqui em diante
const ARENA_BAND_SPREAD := 4             # monstros comuns de nível do grupo ± isto (zonas da faixa)
const ARENA_BOSS_SPREAD := 6             # chefes de campo de nível do grupo ± isto
const ARENA_AGGRO := 45.0                # m: a arena inteira (monstro da leva sempre acha o grupo)
const ARENA_LEASH := 80.0
const ARENA_RELEASE_S := 0.5             # s entre dois monstros saindo do mesmo portão
const ARENA_STUCK_S := 12.0              # monstro longe do grupo e sem apanhar por isto volta ao centro (§5)
const ARENA_STUCK_DIST := 9.0            # m do membro vivo mais perto que conta como "longe"
const ARENA_REVIVE_SHARE := 0.5          # mortos voltam na pausa com 50% da vida (§3.6)
const ARENA_EXIT_RADIUS := 1.5           # m do ponto de saída TRIG_exit (só vale na pausa)
const ARENA_CONSUMABLE_CHANCE := 0.12    # por abate: um consumível
## [item, peso, nível mínimo do grupo]; Poção de Caça à parte (rara)
const ARENA_CONSUMABLES := [["potion_hp_s", 30, 0], ["potion_mp_s", 20, 0], ["potion_hp_m", 30, 8], ["potion_mp_m", 20, 8],
	["elixir_might", 6, 0], ["elixir_stone", 6, 0]]
const ARENA_HUNT_POTION_CHANCE := 0.004  # por abate: Poção de Caça (grau do nível, tipo sorteado)
## Modificadores da leva (a partir de ARENA_MOD_FROM): nome no topo + efeito
const ARENA_MODS := {
	"rapidos": {"label": "Rápidos", "speed": 1.3},
	"enfurecidos": {"label": "Enfurecidos", "dmg": 1.3},
	"escudados": {"label": "Escudados", "shield": 0.3},       # escudo de 30% da vida ao nascer
	"curandeiros": {"label": "Curandeiros", "heal": 0.015},   # 1,5% da vida por s (só quem está ferido)
}
const ARENA_CHAT_CHANCE := 0.7           # bot comenta o fim da corrida no chat da guilda

# Banco da Guilda (design/gdd/banco-da-guilda.md §7; GuildBankSystem). Relógio = relógio social (só com o jogo aberto).
const GBANK_TICK := 10.0                 # min de jogo entre pulsos de depósito dos bots
const GBANK_FIRST_PULSE := 60.0          # s até o 1º pulso (boas-vindas) depois de entrar na guilda
const GBANK_WELCOME := Vector2i(3, 5)    # itens de boas-vindas no 1º pulso (guilda nova / save antigo)
const GBANK_SLOTS := 60                  # teto de itens livres que os BOTS puseram (reservado de encomenda não conta)
## Vagas do jogador no banco, à parte das dos bots (2026-12-08: com as 60 vagas cheias de itens do jogador, tudo o que
## um bot punha saía no mesmo instante e parecia que os bots só tiravam).
const GBANK_PLAYER_SLOTS := 120
const GBANK_EVICT_WINDOW := 10           # cheio: sai o mais barato entre os N mais velhos
const GBANK_LOG_MAX := 40
const GBANK_DEPOSIT_WEIGHTS := [0.4, 0.4, 0.2]     # cada bot no pulso deposita 0 / 1 / 2 coisas
const GBANK_KIND_WEIGHTS := {"gear": 30.0, "card": 18.0, "material": 32.0, "consumable": 15.0, "scroll": 5.0}
const GBANK_GOLD_PER_BOT := 3            # ouro por pulso = isto × nível do bot
const GBANK_BOT_TAKE_CHANCE := 0.15      # por bot e pulso: tira do banco algo da build dele
const GBANK_BOT_TAKE_SPAN := 8           # bot só pega equipamento de até N níveis abaixo do dele
const GBANK_CHAT_CHANCE := 0.25          # depósito aparece no chat da guilda
const GBANK_REF_DROP := 2                # R = max(F, nível do jogador) - isto (§4)
## [F, [comum, raro, lendário]] (§4); entre linhas interpola. Lendário só com GBANK_LEGEND_RANK (senão vira raro).
const GBANK_RARITY_BY_F := [[15, [70.0, 28.0, 2.0]], [40, [45.0, 50.0, 5.0]]]
const GBANK_LEGEND_RANK := "oficial"
const GBANK_LEGEND_MAX_LEVEL := 50       # conjuntos deste nível em diante (e Ápices) nunca entram
const GBANK_CORE_CARD_CHANCE := 0.12     # carta depositada é de núcleo
const GBANK_MAT_COUNT := Vector2i(3, 8)
const GBANK_CONS_COUNT := Vector2i(2, 5)
## [nível mínimo, item] dos consumíveis que os bots deixam
const GBANK_CONSUMABLES := [[1, "potion_hp_s"], [1, "potion_mp_s"], [8, "potion_hp_m"], [8, "potion_mp_m"], [12, "elixir_might"],
	[12, "elixir_stone"], [46, "clear_wine"]]
const GBANK_SCROLLS := ["refine_scroll"]     # pergaminhos (mvp-premios.md); id que ainda não existe é pulado
# Retiradas e patentes (§3.4, §3.6)
const GBANK_TAKE_CAP_H := 2.0            # retiradas/ouro guardam no máximo 2 h
const GBANK_STACK_TAKE := 20             # pilha tirada = 1 retirada, até isto de unidades
const GBANK_RANKS := [
	{"id": "recruta", "name": "Recruta", "contrib": 0, "takes": 5, "gold": 500, "missions": 0},
	{"id": "membro", "name": "Membro", "contrib": 300, "takes": 6, "gold": 1500, "missions": 0},
	{"id": "veterano", "name": "Veterano", "contrib": 1000, "takes": 8, "gold": 4000, "missions": 1},
	{"id": "oficial", "name": "Oficial", "contrib": 3000, "takes": 10, "gold": 10000, "missions": 2},
	{"id": "braco_direito", "name": "Braço-Direito", "contrib": 8000, "takes": 12, "gold": 25000, "missions": 3},
]
const GBANK_REQUEST_RANK := "membro"     # pedidos dos bots
const GBANK_MISSION_RANK := "veterano"   # encomendas
# Contribuição (§3.5, §4): preço × taxa (× mult no lendário), com mínimos
const GBANK_CONTRIB_RATE := 0.05
const GBANK_CONTRIB_LEGEND_MULT := 4.0   # lendário do 30 (~2700 de preço) = ~545
const GBANK_CONTRIB_MIN := {"legend": 400, "core_card": 250, "card": 20}
const GBANK_CONTRIB_GOLD := 0.05         # ouro posto no cofre: Contribuição por moeda
const GBANK_USER_BONUS := 1.5            # um bot da guilda usa o item: +50%
const GBANK_USER_SLACK := 3              # "usa" = classe dele e nível da peça até o dele + isto
const GBANK_GIFT_MEMORY_CD := 60.0       # min entre lembranças "presente" do mesmo bot
# Encomendas (§3.7, §4, §9.3-9.4)
const GBANK_MISSION_TIMES := [30, 60, 120]     # min de jogo: curta / média / longa
const GBANK_MISSION_BOTS := 3
const GBANK_MISSION_FEE := 100           # taxa = isto × horas × bots × max(1, nível/10)
const GBANK_MAT_PER_BOT_H := 6.0         # material por bot-hora no nível da faixa (2 bots do 32, 1 h, Minério Estelar ~12)
const GBANK_MISSION_LEVEL_CAP := 1.5     # teto do fator nível dos bots / nível do material
## Encomenda de qualquer material (2026-12-08): material raro rende menos. Fator = unidades por abate do monstro que o solta
## ÷ GBANK_MAT_REF_DROP, entre GBANK_MAT_RARE_MIN e 1 (Brasa de Kharzun 0,08/abate -> 0,15; Minério de Ferro comum -> 1).
const GBANK_MAT_REF_DROP := 0.5
const GBANK_MAT_RARE_MIN := 0.15
const GBANK_CARD_CHANCE_PER_H := 0.35    # chance de carta por bot = min(MAX, horas × isto × fator de nível)
const GBANK_CARD_CHANCE_MAX := 0.9
const GBANK_CARD_FACTOR := Vector2(0.3, 1.5)     # fator de nível (bots / monstro), limites
const GBANK_CARD_MISS_MATS := 5.0        # carta não achada: materiais do monstro por hora (+ metade da taxa)
# Pedidos dos bots (§3.8)
const GBANK_REQUEST_REFRESH := 60.0      # min de jogo entre quadros novos
const GBANK_REQUESTS := Vector2i(3, 5)
const GBANK_REQUEST_MATS := Vector2i(5, 15)
const GBANK_REQUEST_BOSS_BAND := 4       # chefe do pedido de abate: nível do jogador ± isto
const GBANK_REQUEST_GOLD_PER_LV := 15
const GBANK_REQUEST_CONTRIB := {"material": 60, "card": 90, "kill": 120}
const GBANK_REQUEST_ITEM_N := 3          # consumível de presente do bot
# Bots põem o que acharam de verdade (2026-12-04, pedido do jogador: "tiram muito e põem quase nada"; GuildBankSystem.bot_stash):
# na loja da vila, antes de vender, o membro da guilda tira da PRÓPRIA bolsa/ouro (nada nasce do nada).
const GUILD_BANK_ROLL_DEPOSITS := false  # false = o pulso não sorteia mais itens/ouro do nada (só as boas-vindas); true = regra antiga (A/B)
const GUILD_BANK_STASH_CD := 240.0       # s de relógio social entre duas idas ao banco do mesmo bot
const GUILD_BANK_STASH_CARDS := 3        # cartas por ida (ele venderia as cartas: não encaixa)
const GUILD_BANK_STASH_MAT_SHARE := 0.5  # parte de cada pilha de material que vai para o banco (o resto ele vende)
const GUILD_BANK_STASH_CONS_KEEP := 6    # consumível: fica com isto de cada um; o que passa vai para o banco
const GUILD_BANK_STASH_GEAR := 1         # peças por ida (as que ele não veste: bot só veste o equipamento do nível)
const GUILD_BANK_STACK_CAP := 60         # teto por pilha de material/consumível dos bots no banco (passou: ele vende)
const GUILD_BANK_STASH_GOLD_PCT := 0.10  # ouro: parte do que passa da reserva
const GUILD_BANK_STASH_GOLD_KEEP_LV := 100     # reserva do bot = isto × nível
const GUILD_BANK_STASH_GOLD_MAX_LV := 5        # no máximo isto × nível por ida (sonda 2026-12-04: 15 dava ~30 mil/h com 6 membros)
const GUILD_BANK_GOLD_CAP_LV := 1500     # cofre: bots param de pôr ouro acima disto × nível do jogador (o jogador pode pôr sempre)
const GUILD_BANK_TAKE_CREDIT := 3        # bot tira 1 peça a cada 3 depósitos dele (crédito); tirada = peça que ele veste na hora
const GUILD_BANK_AWAY_KILLS_PER_MIN := 2.0     # membro num mapa congelado (TierSystem) "caça longe" a cada pulso: abates/min rolados nas tabelas de saque da zona da faixa dele (para a BOLSA dele; ~120/h, o jogador mede ~700/h)
const WORLD_BOSS_HP_MOD_MAX := 30.0      # teto do mod_unidade de vida dos chefes de mundo do Ato II/III (luta aberta de 8-15; momentos-do-mundo §10)

## Prêmios de MVP (design/gdd/mvp-premios.md; MvpSystem). Faixa = índice pelo começo da faixa do chefe (MonstersCatalog.WORLD_BOSSES):
## 0 = 1-10, 1 = 10-20, 2 = 20-30, 3 = 30-40, 4 = 40-45 e 45-50.
const MVP_BAND_STARTS := [1, 10, 20, 30, 40, 50, 55, 45]     # índice = baú mvp_chest_N; o 45 (Gamo de Porcelana) entrou por último em 2026-12-08 (vale o maior início <= faixa)
const MVP_COINS := [4, 6, 6, 8, 10, 12, 14, 10]            # Insígnias de Caçada por luta (§4); dobradas a pedido do usuário 2026-12-07
const MVP_SCROLL_CHANCE := 0.25                     # Pergaminho de Refino (15-35%)
const MVP_SUPER_SCROLL_CHANCE := 0.08               # Pergaminho Superior (5-12%), só da faixa MVP_SUPER_MIN_BAND em diante
const MVP_SUPER_MIN_BAND := 4
const MVP_COSMETIC_CHANCE := 0.05                   # cosmético de montaria do chefe (3-10%)
const MVP_CARD_CHANCE := 0.02                       # Carta de MVP (1-3%): carta de núcleo do chefe, se existir
const MVP_DUP_COINS := 12                           # já tem tudo do chefe: vira insígnias (dobrado 2026-12-07)
const MVP_SCROLL := "refine_scroll"                 # +0..+4 -> +5 (o mesmo id de GBANK_SCROLLS)
const MVP_SUPER_SCROLL := "refine_scroll_superior"  # +5..+6 -> +7
const MVP_SCROLL_TARGET := 5
const MVP_SUPER_TARGET := 7
## Baú do MVP: 3 pacotes por faixa, cada um ~1-2 passos de refino (§3.2). {"items": {id: n}, "gold": n}
const MVP_CHEST := [
	[{"items": {"iron_ore": 5}, "gold": 0}, {"items": {"star_ore": 2}, "gold": 0}, {"items": {"iron_ore": 2}, "gold": 300}],
	[{"items": {"iron_ore": 8}, "gold": 0}, {"items": {"star_ore": 3}, "gold": 0}, {"items": {"elf_steel": 3}, "gold": 0}],
	[{"items": {"star_ore": 3}, "gold": 0}, {"items": {"holy_silver": 3}, "gold": 0}, {"items": {"dawn_shard": 2}, "gold": 0}],
	[{"items": {"horde_badge": 6}, "gold": 0}, {"items": {"troll_tusk": 3}, "gold": 0}, {"items": {"horde_badge": 3}, "gold": 450}],     # 30-40 (Rinoceronte): materiais do lendário 35 (PLUS_HORDE_*; relato do jogador 2026-12-07)
	[{"items": {"dwarf_steel": 5}, "gold": 0}, {"items": {"kharzun_ember_core": 2}, "gold": 0}, {"items": {"star_ore": 4}, "gold": 600}],
	[{"items": {"living_chitin": 8}, "gold": 0}, {"items": {"synapse_gland": 3}, "gold": 0}, {"items": {"living_chitin": 4}, "gold": 900}],     # Ato IV (Coro Faminto)
	[{"items": {"votive_bronze": 8}, "gold": 0}, {"items": {"votive_ember": 3}, "gold": 0}, {"items": {"votive_bronze": 4}, "gold": 1100}],     # Ato V (Arauto do Tributo)
	[{"items": {"festim_ribbon": 8}, "gold": 0}, {"items": {"weeping_porcelain": 3}, "gold": 0}, {"items": {"festim_ribbon": 4}, "gold": 750}],     # 45-50 (Gamo de Porcelana): materiais do lendário 50 (PLUS_ACT_MATS, 2026-12-08)
]
## Loja do Intendente das Caçadas (§3.6): preços em insígnias
const MVP_SHOP_SCROLL := 12
const MVP_SHOP_SUPER := 40
const MVP_SHOP_SUPER_LEVEL := 40
const MVP_SHOP_DYE := 15
const MVP_SHOP_BARDING := 30
const MVP_SHOP_MOUNT := 60
## Barda genérica (serve em todo tipo): quais chefes a dão além da barda temática deles ("1-2 por chefe", §3.4)
const MVP_GENERIC_BARDING := {"barding_iron": ["ancestral_boar", "war_rhino"]}
const MVP_MOUNT_FIGHTS := 5                         # lutas contra o chefe antes de o tipo dele ficar à venda
## Bots (§3.7): compram pergaminho com as insígnias e usam na peça vestida mais fraca; vitrine = parte dos bots já
## nasce com o bicho de um MVP da faixa deles (sorteio fixo pelo id, sem gastar o rng da sim)
const BOT_MVP_SHOWCASE := 0.08

# ======== Momentos do Mundo (design/gdd/momentos-do-mundo.md §3-§4, §9; WorldBossSystem/ChainSystem) ========
## Chefe de Mundo: próximo = EVERY × (ROLL.x + ROLL.y × sorteio) min de jogo, só com o jogador no ato da faixa
## (ato pelo topo da faixa/mapa: até ACT_TOPS[0] = Ato I, até ACT_TOPS[1] = Ato II, depois Ato III). Um vivo por vez.
const WORLD_BOSS_EVERY := 40.0                 # min (§9.1; faixa segura 25-60)
const WORLD_BOSS_ROLL := Vector2(0.8, 0.4)     # §4: × (0,8 + 0,4 × rng)
const WORLD_BOSS_WARN_S := 120.0               # aviso no chat de todos os mapas antes de nascer
const WORLD_BOSS_LIFE := 15.0                  # min vivo sem morrer: some com fala de despedida
const WORLD_BOSS_HOLD_S := 30.0                # outro chefe vivo / cerco ou investida no mapa: tenta de novo a cada isto
const WORLD_BOSS_ACT_TOPS := [30, 45, 50, 55] # Ato V (ato5 AC5-26): 56+ = ato 5. Ato IV (D15): 51+ = ato 4 (decisão do usuário 2026-12-01: com 55 os atos III e IV dividiriam o relógio)
## Participação (§4): ganha se dano+cura >= SHARE_MIN × vida do chefe / participantes (quem fez algum dano ou cura)
const WORLD_BOSS_SHARE_MIN := 0.25             # 0,1-0,4: 0,25 = um quarto da parte justa
const WORLD_BOSS_SHARE_RANGE := 40.0           # cura conta se o curado está a até isto do chefe
const WORLD_BOSS_XP_MULT := 1.0                # XP igual para todos = MonsterDef.xp × isto (regra de nível de sempre)
## Bots (§3.1): da faixa (± SLACK níveis), no mapa do chefe ou a 1 portal; brigam a ENGAGE m; "chegou" = ARRIVE m (sonda)
const WORLD_BOSS_BOT_SLACK := 3
const WORLD_BOSS_BOT_ENGAGE := 24.0
const WORLD_BOSS_ARRIVE_M := 18.0
const WORLD_BOSS_BOT_SHOUT := 0.2              # chance de um bot que vai gritar no chat
## Cadeias (§3.2, §4): um passo a cada TICK min com chance STEP_CHANCE (só com o jogador no mapa, um passo por zona);
## a marca dura MARK_MIN min de jogo; depois dela, COOLDOWN_MIN min sem passo novo.
const CHAIN_TICK := 3.0                        # min
const CHAIN_STEP_CHANCE := 0.35
const CHAIN_FIRST_MIN := 4.0                   # min no mapa até o 1º sorteio
const CHAIN_MARK_MIN := 15.0
const CHAIN_COOLDOWN_MIN := 10.0
const CHAIN_FAIR_DISCOUNT := 0.15              # Feira: lojas do mapa (e casas dele) -15%
const CHAIN_CAMP_BANDITS := 5                  # Acampamento Bandido: bandidos além do mandachuva
const CHAIN_CAMP_RADIUS := 5.0
const CHAIN_CAMP_OFFSET := 9.0                 # o acampamento fica a isto da estrada (do ponto onde a caravana caiu)

# --- Guerra de Guildas: inteligência dos bots (GvgBrain, design/gdd/guerra-de-guildas.md §3.6) ---
const GVG_AI_CHAT_GAP := 6.0                 # s entre falas comuns de um lado (resposta, "ouvido do campo"); plano/gatilho passa
const GVG_AI_CHAT_MIN := 1.5                 # s mínimos entre quaisquer duas falas do mesmo lado (nem plano fura isto)
const GVG_AI_OVERHEAR := 0.5                 # chance do plano/troca do inimigo vazar no canal "war"
const GVG_AI_ACKS := 2                       # respostas no máximo depois de cada anúncio do comandante
const GVG_AI_PLAN_MIN_S := 20.0              # s mínimos num plano antes de outro gatilho trocar (portão caído não espera)
const GVG_AI_GATE_LOW := 0.30                # portão principal do defensor abaixo disto = gatilho "gate_low"
const GVG_AI_FIVE_MIN := 300.0               # s restantes do gatilho "five_min"
const GVG_AI_HALF_DEAD := 0.5                # fração do lado morta = gatilho "half_dead"
const GVG_AI_ENGAGE := 9.0                   # m: inimigo a isto de mim entra na briga (fora da caça)
const GVG_AI_HUNT := 26.0                    # m do ponto do plano: a Ponta caça canhoneiros/curas até aqui
const GVG_AI_LEASH := 14.0                   # m do ponto do plano: além disto larga a briga e volta
const GVG_AI_RAM_LEASH := 5.0                # m do aríete: o Muro de escolta só briga até aqui (fica empurrando)
const GVG_AI_RAM_SPREAD := 0.6               # m de espalhamento em volta da vaga do aríete (fica no raio de empurrar)
const GVG_AI_RAM_SLOT := 2.0                 # m do centro do aríete onde o Muro anda com ele
const GVG_AI_BLOCKED_NEAR := 4.0             # m: alvo mais perto que isto se ataca direto (sem conferir o muro no caminho)
const GVG_AI_HOLD_R := 2.5                   # m: chegou no ponto (espalhado por vaga)
const GVG_AI_LOW_HP := 0.30                  # vida (fração) sem poção pronta: recua para a cura / o renascer
const GVG_AI_BACK_HP := 0.75                 # vida para voltar ao plano depois de recuar
const GVG_AI_SCOUTS_MAX := 3                 # Batedores no máximo por lado (o resto vira Ponta)
const GVG_AI_ARTY_MAX := 4                   # Artilharia no máximo por lado (o resto dos de longe também atira, como Ponta de longe)
const GVG_AI_CANNON_RANGE := 45.0            # m: alcance que o bot considera para mirar do canhão (o da sim manda)
const GVG_AI_CANNON_USE_R := 1.8             # m do canhão para operar (se a sim não disser outro)
const GVG_AI_CANNON_WARN := 1.2              # s do tiro ao impacto (se a sim não disser outro): o bot mira à frente do aríete
const GVG_AI_CANNON_CLUSTER := 4.0           # m: inimigos juntos no portão contam como alvo de canhão
const GVG_AI_CANNON_SAFE := 3.5              # m: não atira onde há aliado a menos disto
const GVG_AI_CANNON_PEEL := 3.0              # m: inimigo batendo em mim a isto = larga o canhão e briga
## Plano -> personalidade da guilda -> peso no sorteio (começo e gatilhos; GvgCatalog.pick).
const GVG_AI_PLAN_WEIGHTS := {
	"martelo": {"agressiva": 4.0, "defensiva": 1.0, "astuta": 1.0, "equilibrada": 2.0},
	"pinca": {"agressiva": 2.0, "defensiva": 1.0, "astuta": 4.0, "equilibrada": 2.0},
	"bateria": {"agressiva": 1.0, "defensiva": 2.0, "astuta": 3.0, "equilibrada": 2.0},
	"cerco_lento": {"agressiva": 0.5, "defensiva": 4.0, "astuta": 2.0, "equilibrada": 2.0},
	"muralha": {"agressiva": 1.0, "defensiva": 4.0, "astuta": 2.0, "equilibrada": 3.0},
	"surtida": {"agressiva": 4.0, "defensiva": 0.5, "astuta": 2.0, "equilibrada": 1.5},
	"recuo": {"agressiva": 0.3, "defensiva": 1.5, "astuta": 1.5, "equilibrada": 1.0},
}

# ---------------------------------------------------------------------------
# Guerra de Guildas — simulação (design/gdd/guerra-de-guildas.md §3/§4/§7; GvgSystem). Números da IA: GVG_AI_* acima.
const GVG_SIDE_SIZE := 12                    # combatentes por lado (jogador + guilda + recrutas)
const GVG_TIME_MIN := 20.0                   # min de luta: o defensor vence se o Cristal chegar de pé
const GVG_PREP_S := 30.0                     # s de preparação (no mapa, perto do renascer; relógio parado)
const GVG_PREP_RADIUS := 9.0                 # m do renascer que cada um pode andar na preparação
const GVG_LEVEL_SPREAD := 1                  # bots no nível do jogador ± isto
const GVG_MIN_LEVEL := 10                    # guerra a partir deste nível do jogador
const GVG_RESPAWN_S := 15.0                  # s do 1º renascer
const GVG_RESPAWN_STEP := 5.0                # +s a cada morte do mesmo boneco
const GVG_RESPAWN_MAX := 35.0                # teto
const GVG_RESPAWN_SPREAD := 2.5              # m de espalhamento em volta do ponto de renascer
## Portão: vida = GVG_GATE_HP × nível (lateral × GVG_SIDE_GATE_MULT). Golpe comum (sem área) faz GVG_GATE_PLAIN_MULT.
const GVG_GATE_HP := 3600.0                  # usuário 2026-11-27: x2 (gvg_probe: portão caía em ~4,5 min, atacante vencia 90%)
const GVG_SIDE_GATE_MULT := 0.5
const GVG_GATE_PLAIN_MULT := 0.1
const GVG_GATE_AREA_MULT := 0.5              # skill de área no portão (× o dano); usuário 2026-11-27: reduzir (1 assassino derrubava o lateral em ~60 s); a sonda calibra
const GVG_AREA_RADIUS := 2.0                 # m: skill com raio >= isto (chão, em volta de si, cone) conta como área no portão
const GVG_GATE_DEPTH := 1.0                  # m: meia-espessura da barreira do portão (quem não é do castelo não passa)
## Aríete: vida = GVG_RAM_HP × nível; anda com >= GVG_RAM_PUSHERS aliados a GVG_RAM_PUSH_R m; bate GVG_RAM_HIT × nível a
## cada GVG_RAM_HIT_S s (com pelo menos 1 aliado perto). Um aríete sozinho derruba o portão principal em ~4 min (GATE_HP/RAM_HIT = 80 golpes).
const GVG_RAM_HP := 5200.0                 # usuário 2026-11-27: 10x (com 520 o aríete nunca chegava a bater no portão)
const GVG_RAM_DEF := 3.0                   # DEF e MDEF do aríete = × nível (90 no 30, acima de um chefe do 30); usuário 2026-11-27: "mais defesa"
const GVG_RAM_HIT := 45.0                    # x2 junto com o portão: aríete sozinho continua ~4 min (80 golpes)
const GVG_RAM_HIT_S := 3.0
const GVG_RAM_PUSHERS := 2                    # usuário 2026-11-27: 3 -> 2 (aríetes ficavam parados)
const GVG_RAM_PUSH_R := 5.0
const GVG_RAM_SPEED := 1.3                   # m/s empurrado
const GVG_RAM_REACH := 3.2                   # m do centro do portão em que o aríete bate
const GVG_RAM_STUCK_S := 6.0                 # s sem andar empurrado = volta ao último ponto da estrada
const GVG_RAM_RADIUS := 1.6
## Canhão: dano = GVG_CANNON_POWER × ATK de referência (média dos combatentes no começo), raio GVG_CANNON_RADIUS, aviso
## GVG_CANNON_WARN s, recarga GVG_CANNON_CD s; × GVG_CANNON_SIEGE_MULT só em portão (usuário 2026-11-27: aríete leva o dano comum). Opera quem está a GVG_CANNON_USE_R m.
const GVG_CANNON_POWER := 2.2
const GVG_CANNON_RADIUS := 3.0
const GVG_CANNON_WARN := 1.2
const GVG_CANNON_CD := 6.0
const GVG_CANNON_SIEGE_MULT := 3.0
const GVG_CANNON_USE_R := 2.5
const GVG_CANNON_RANGE := 45.0               # m: mira mais longe é puxada para isto
const GVG_CANNON_MIN := 5.0                  # m: mira mais perto é empurrada para isto
## Cristal do Trono: vida = GVG_CRYSTAL_HP × nível; regenera GVG_CRYSTAL_REGEN da vida por s sem atacante a GVG_CRYSTAL_SAFE_R m.
const GVG_CRYSTAL_HP := 16000.0            # gvg_probe 2026-11-27: com 2600-3400 o lado inteiro quebrava o cristal em ~20 s depois do portão (vitórias de 5-8 min); ~100 s de foco
const GVG_CRYSTAL_REGEN := 0.004
const GVG_CRYSTAL_SAFE_R := 14.0
const GVG_CRYSTAL_EVENT_STEP := 0.02         # aviso gvg_crystal_hit a cada 2% perdidos (e no máx. 1 por s)
const GVG_HILL_R := 10.0                     # m do centro do morro: quem tem gente sozinho aqui toma o morro
## Ordens: os bots obedecem por GVG_ORDER_HOLD_S s (o jogador no comando: até outra ordem).
const GVG_ORDER_HOLD_S := 30.0
## Prêmios (§3.7): vitória = ouro (× nível) + insígnias; derrota = metade das insígnias, sem ouro. Afinidade "guerra" só na vitória.
const GVG_REWARD_GOLD := 60
const GVG_REWARD_INSIGNIAS := 30
const GVG_REWARD_LOSS_SHARE := 0.5
const GVG_REWARD_ATTACK_BONUS := 1.2         # atacar e vencer vale × isto (é mais difícil)
## Loja de guerra (Intendente das Caçadas, aba "Guerra"): id -> {name, price, kind banner|crest|title|mount_dye, color?}
const GVG_SHOP := {
	"banner_crimson": {"name": "Estandarte Carmesim do Castelo", "price": 40, "kind": "banner", "color": Color(0.7, 0.16, 0.16)},
	"banner_azure": {"name": "Estandarte Anil do Castelo", "price": 40, "kind": "banner", "color": Color(0.2, 0.32, 0.7)},
	"banner_gold": {"name": "Estandarte Dourado do Castelo", "price": 70, "kind": "banner", "color": Color(0.85, 0.66, 0.2)},
	"crest_lion": {"name": "Brasão do Leão (castelo)", "price": 60, "kind": "crest"},
	"crest_tower": {"name": "Brasão da Torre (castelo)", "price": 60, "kind": "crest"},
	"title_breaker": {"name": "Título: Quebra-Portões", "price": 90, "kind": "title", "title": "Quebra-Portões"},
	"title_warden": {"name": "Título: Guardião do Trono", "price": 90, "kind": "title", "title": "Guardião do Trono"},
	"dye_war_red": {"name": "Cor de Guerra da Guilda: Vermelho", "price": 50, "kind": "mount_dye", "color": Color(0.55, 0.16, 0.14)},
	"dye_war_blue": {"name": "Cor de Guerra da Guilda: Azul", "price": 50, "kind": "mount_dye", "color": Color(0.16, 0.24, 0.5)},
	"dye_war_black": {"name": "Cor de Guerra da Guilda: Negro", "price": 80, "kind": "mount_dye", "color": Color(0.12, 0.12, 0.14)},
}
const GVG_END_S := 8.0                       # s do fim (trégua com o resumo) antes de todos voltarem
const GVG_COMMANDER_S := 1.0                 # s entre duas chamadas do comandante (GvgBrain.commander_tick)
## Caminho no campo da guerra (GvgSystem.waypoint): grade de células, folga do corpo, quantos campos guardar, refazer a cada s.
const GVG_NAV_CELL := 1.0
const GVG_NAV_RADIUS := 0.45
const GVG_NAV_FIELDS := 96                   # campos de distância guardados (LRU; ~107 KB cada na grade 206x130)
const GVG_NAV_BUILDS_PER_TICK := 1          # BFS por passo (~10 ms cada): o resto espera na fila (desempenho, não jogo)
const GVG_NAV_QUEUE := 32                   # pedidos de campo na fila (além disto o bot pede de novo depois)
const GVG_NAV_SNAP := 6                     # células: destinos no mesmo bloco dividem o campo (se o ponto do bloco vê o destino)
const GVG_NAV_REPATH_S := 0.5
const GVG_NAV_LOOKAHEAD := 24                # células à frente no caminho que o bot tenta ver em linha reta

# ---- Casa de Leilões (design/gdd/casa-de-leiloes.md §4/§7; AuctionSystem) ----
const MERCHANT_SELL_PCT := 0.5               # o mercador paga esta fração do preço (CraftSystem.sell_price); o piso do leilão lê daqui
const AUCTION_LIST_FEE := 0.01               # taxa de anúncio por 24 h de prazo: max(1, total × isto × h / 24)
const AUCTION_CUT := 0.05                    # comissão na venda
const AUCTION_DURATIONS_H := [2, 8, 24]      # prazos (h de jogo)
const AUCTION_TICK_S := 120.0                # pulso do mercado (s de jogo)
const AUCTION_BOT_LISTINGS := [6, 10]        # anúncios novos de bots por pulso (sonda: [3, 6] dava 2 novos na faixa por visita de 10 min; alvo >= 5)
const AUCTION_BAND_MAX := 20                 # anúncios de bots por faixa (XP_BANDS)
const AUCTION_BAND_MIN_WEIGHT := 0.08        # peso mínimo de uma faixa sem bot vivo (as outras: fração dos bots vivos); 0,15 tirava vitrine das faixas com gente
const AUCTION_BOT_KIND_WEIGHTS := {"material": 55, "equipment": 20, "card": 15, "potion": 10}
const AUCTION_BOT_LOT := [1, 5]              # rolagens da tabela de saque num lote de material
const AUCTION_BOT_POTION_LOT := [1, 5]       # unidades num lote de poção
const AUCTION_BOT_LISTING_S := [900.0, 3600.0]      # quanto um anúncio de bot fica (sonda: 30-120 min dava 4 novos na faixa por visita de 10 min; alvo >= 5)
const AUCTION_BOT_CHURN := 0.05              # por pulso: anúncio de bot "vendido" para outro bot (a média anda); 0,08 sumia com a vitrine antes da visita
const AUCTION_BOT_BUY_CHANCE := 0.2          # por pulso: chance de um bot olhar um anúncio do jogador (compra se ≤ teto); 0,12 dava ~35 min no ref
## humor do vendedor por personalidade do elenco (pede caro / vende barato); "" = fora do elenco
const AUCTION_MOODS := {"competitivo": [0.15, 0.35], "calmo": [-0.05, 0.10], "brincalhao": [-0.15, 0.25], "timido": [-0.25, -0.05],
	"heroico": [-0.10, 0.05], "": [-0.20, 0.25]}
const AUCTION_BUY_MOOD := [-0.20, 0.10]      # humor do comprador (bot compra se preço ≤ ref × (1 + humor))
const AUCTION_BOT_ASK_MAX := 1.6             # teto do que um bot pede (× ref)
const AUCTION_FLOOR_OVER_SELL := 1.25        # piso dos bots: max(ceil(venda_loja × isto), venda_loja + 1)
const AUCTION_SHOP_PAY_MAX := 0.80           # bot paga no máximo isto do preço de loja (fecha mercador→bot, mesmo na Feira)
const AUCTION_CRAFT_PAY_MAX := 1.0           # bot paga no máximo o custo mínimo de fabricar × isto
const AUCTION_PLUS_RECOVER := 0.7            # do ouro gasto no aprimoramento, o quanto entra no ref/teto da cópia +N
const AUCTION_FLOOD_STEP := 0.04             # cada venda recente do mesmo item para bot baixa o teto em 4%
const AUCTION_FLOOD_MAX := 10                # até 10 vendas (−40%)
const AUCTION_FLOOD_HALF_S := 1800.0         # a contagem cai pela metade a cada 30 min
## torneira: ouro/h que os bots pagam ao jogador por nível (balde de 1 h). Calibrado (auction_probe -- --hunt, 2026-11-27) para ~30% da
## caça (§10 P1): 4 bots caçando dão ~750 ouro/h por nível (L8 6,5k, L20 13,4k, L33 25,7k; ouro + venda ao mercador) -> 0,3 × 750 ≈ 220.
## Faixa segura 150-300 (§7); 220 confirmado pelo usuário 2026-11-27.
const AUCTION_BOT_BUDGET_PER_LV := 220
const AUCTION_PLAYER_LISTINGS := 12          # anúncios ativos do jogador
const AUCTION_PLAYER_PRICE_MAX := 10.0       # preço por unidade até ref × isto
const AUCTION_MAIL_MAX := 60                 # caixa cheia bloqueia só a compra
const AUCTION_HISTORY_N := 10                # negócios guardados por item (média e setinha)
const AUCTION_TREND_PCT := 0.05              # setinha se a média dos 3 últimos sai mais que isso da média
const AUCTION_ROSTER_SHARE := 0.35           # parte da vitrine assinada pelo elenco
const AUCTION_CHAT_CHANCE := 0.15            # fala de leilão por negócio de bot (passa pelo ritmo do elenco)
const AUCTION_CARD_DEMAND_DIV := 10.0        # procura = clamp((vendidas − anunciadas) / isto, MIN, MAX)
const AUCTION_CARD_DEMAND := [-0.5, 1.0]
const AUCTION_NPC_ROLE := "auction"          # papel do Leiloeiro (Aldara, Porto Esperança, Lumeria)
const AUCTION_CHAT_GAP := 90.0               # s de mercado entre duas falas de leilão (além do ritmo do elenco)

# --- Ato V: ascensão 46-60, passivos de COMPORTAMENTO (production/act5-ascension-60-behaviours.md; Asc60Catalog, AscBehaviours) ---
## Por build 3 passivos (níveis ASC5_LEVELS, custo ASC5_BUILD_COST) e por classe 3 gerais (ASC5_GENERAL_LEVEL, custo ASC5_GENERAL_COST).
## Um dicionário de números por passivo (o texto da teia lê daqui). `below` = fração da vida; `power` = % do lançamento;
## `icd` = s entre dois disparos; `every` = s entre dois lançamentos automáticos.
const ASC5_LEVELS := [50, 55, 60]
const ASC5_BUILD_COST := [4, 5, 6]
const ASC5_GENERAL_COST := 7
const ASC5_GENERAL_LEVEL := 50
const ASC5_AUTO_RANGE := 12.0              # lançamento automático "foe": inimigo mais perto a até isto
const ASC5_ALLY_RANGE := 15.0              # lançamento automático "ally_low": aliado a até isto
const ASC5_BOT_HOLD_BELOW := 0.25          # bot com auto_cast uses_cd: só lança a skill na mão abaixo disto (emergência)
const ASC5_BOT_EXEC_BELOW := 0.25          # bot com reset no abate (kill:<skill>): prefere a skill em alvo abaixo disto
const ASC5_BOT_EXEC_BIAS := 1.6           # peso a mais nessa hora (e no Bote/Corte com o passivo, alvo batendo no bot)
# Paladino
const ASC5_PAL_SWIFT_GRACE := {"below": 0.5, "startup": 0.0, "mp_mult": 0.0}
const ASC5_PAL_VIGIL_HANDS := {"below": 0.3, "radius": 15.0}
const ASC5_PAL_MARKED_VERDICT := {"pct": 8.0, "time": 4.0, "icd": 8.0}
const ASC5_PAL_TAUNTING_THROW := {"taunt": 2.0}
const ASC5_PAL_WALL_ANSWER := {"power": 50.0, "icd": 4.0}
const ASC5_PAL_BASTION_CALL := {"every": 8.0, "radius": 8.0}
const ASC5_PAL_WAVE_CHAIN := {"power": 40.0}
const ASC5_PAL_LUNGE_CHAIN := {"icd": 6.0}
const ASC5_PAL_STEADY_VALOR := {"immune": 0.6}          # s de imunidade a controle renovados enquanto o Valor dura (CC_RESIST_CAP é 50)
const ASC5_PAL_BOUNCING_WRATH := {"pct": 40.0}
const ASC5_PAL_DAWN_GROUND := {"time": 4.0, "pulse": 1.0, "power": 0.25, "heal": 0.15}
const ASC5_PAL_FALLING_WRATH := {"every": 3.0, "power": 60.0}
# Berserker
const ASC5_BER_LAST_FURY := {"below": 0.35}
const ASC5_BER_LANDING_CLEAVE := {"power": 80.0}
const ASC5_BER_CLEAVE_WINGS := {"s": 1.0, "max_hits": 4}
const ASC5_BER_BOUNCING_AXE := {"count": 2, "power": 0.6}
const ASC5_BER_RED_TRAIL := {}                          # o dot é o do ber_rend
const ASC5_BER_STORM_FEEDS := {"s": 1.0, "cap": 4.0}    # abate pela Tempestade estica a Fúria ativa (a Tempestade não é buff)
const ASC5_BER_RUNNING_CRACK := {"add": 1}
const ASC5_BER_FULL_CRACK := {"icd": 6.0}
const ASC5_BER_ROLLING_HEADS := {"power": 70.0, "radius": 6.0}
const ASC5_BER_TIGER_SLIP := {"evasion": 100.0, "time": 1.5}
const ASC5_BER_STANCE_BURST := {"power": 40.0, "icd": 3.0}
const ASC5_BER_HUNDRED_PULL := {"radius": 5.0}
# Bispo
const ASC5_BIS_URGENT_HEAL := {"below": 0.35, "radius": 15.0}
const ASC5_BIS_WANDERING_RENEW := {"every": 8.0, "power": 60.0, "below": 0.9}
const ASC5_BIS_CLEANSING_NOVA := {"icd": 4.0}
const ASC5_BIS_ANGEL_COVER := {"below": 0.4, "icd": 12.0, "shield": 15.0}
const ASC5_BIS_CALLED_MIRACLE := {"n": 3, "below": 0.5, "radius": 15.0}
const ASC5_BIS_MEND_GROUND := {"time": 5.0, "pulse": 1.0, "power": 0.25}
const ASC5_BIS_ABSOLVING_HAMMER := {"pct": 0.4}
const ASC5_BIS_EXORCISM_CHAIN := {"power": 70.0, "radius": 6.0}
const ASC5_BIS_JUDGED_FIRE := {"bonus": 20.0}
const ASC5_BIS_LEAP_SHELTER := {"pct": 8.0}
const ASC5_BIS_HYMN_GUARD := {"pct": 2.0, "icd": 1.5}
const ASC5_BIS_DIVINE_RESET := {}
# Druida
const ASC5_DRU_SHIFT_BLOOM := {"icd": 10.0}
const ASC5_DRU_THORN_SNARE := {"root": 0.6}
const ASC5_DRU_ROOT_SPREAD := {"radius": 6.0, "icd": 6.0}
const ASC5_DRU_OAK_THORNS := {"thorns": 25.0}
const ASC5_DRU_STAMPEDE_TAUNT := {"taunt": 3.0}
const ASC5_DRU_MOUNTAIN_WAKES := {"n": 4, "radius": 6.0}
const ASC5_DRU_OPEN_CLAWS := {"s": 1.0, "cap": 4.0}
const ASC5_DRU_FRENZY_WOLF := {"count": 1, "time": 8.0}
const ASC5_DRU_RAMPAGE_HOPS := {"hops": 4, "radius": 8.0}
const ASC5_DRU_SWARM_HOPS := {"targets": 2, "radius": 5.0}
const ASC5_DRU_GROVE_ANSWER := {"every": 6.0, "below": 0.5, "power": 70.0}
const ASC5_DRU_BIRD_QUICK := {"startup": 0.0}
# Ranger
const ASC5_RAN_ANCHOR_RETREAT := {"power": 60.0, "radius": 12.0}
const ASC5_RAN_QUICK_DRESSING := {"below": 0.4}
const ASC5_RAN_PLANTED_SHOT := {"still_s": 1.0}
const ASC5_RAN_FROST_FIELD := {"radius": 3.0, "time": 4.0, "slow": 30.0}
const ASC5_RAN_NET_VOLLEY := {"power": 50.0}
const ASC5_RAN_PAIRED_HUNT := {"power": 50.0, "icd": 8.0}
const ASC5_RAN_CHAIN_MINES := {"radius": 5.0}
const ASC5_RAN_SPOTTER_TURRET := {"every": 8.0}
const ASC5_RAN_UNBLINKING := {"startup": 0.0, "s": 2.0}
const ASC5_RAN_PINNING_JAVELIN := {"root": 0.6}
const ASC5_RAN_IMPALE_DRAG := {"gap": 0.4}
const ASC5_RAN_LANDING_SHOUT := {}
# Assassino
const ASC5_ASS_BACK_STEP := {"icd": 6.0}
const ASC5_ASS_SHADOW_PARRY := {}
const ASC5_ASS_LAST_SHADOW := {"below": 0.3, "stealth": 1.5}
const ASC5_ASS_POISON_FAN := {}                          # o veneno é o do ass_poison
const ASC5_ASS_EVIS_SPREAD := {"min": 3, "n": 2, "radius": 4.0}
const ASC5_ASS_VANISH_DANCE := {"power": 60.0, "icd": 10.0}
const ASC5_ASS_CROSS_GUARD := {"window": 1.0}
const ASC5_ASS_WHIRL_PARRY := {}
const ASC5_WHIRL_RANGED := 3.5             # Turbilhão que Apara: golpe de quem está além disto conta como projétil
const ASC5_ASS_MASTER_ECHO := {"momentum": 3, "time": 2.0}
const ASC5_ASS_LOADED_DICE := {}
const ASC5_ASS_BOARDING_SHOT := {"power": 100.0}
const ASC5_ASS_FLAG_SALVO := {"every": 4.0, "power": 40.0}
# Elementalista
const ASC5_ELE_GUARDING := {"below": 0.35, "time": 6.0, "icd": 30.0}
const ASC5_ELE_PRISM_BLINK := {}
const ASC5_ELE_FLARE_LEAP := {"pct": 60.0}
const ASC5_ELE_COMBUST_SEED := {}                        # números da Semente Ígnea (EMBER_SEED)
const ASC5_ELE_METEOR_GROUND := {"time": 4.0, "pulse": 1.0, "power": 0.2}
const ASC5_ELE_FIRE_ELEMENTAL := {"every": 6.0, "power": 40.0}
const ASC5_ELE_SHATTER_NOVA := {"power": 40.0}
const ASC5_ELE_SHARED_ARMOR := {"strength": 0.5, "radius": 15.0}
const ASC5_ELE_ICE_RING := {"time": 4.0, "root": 1.0}
const ASC5_ELE_STATIC_STEP := {"power": 60.0}
const ASC5_ELE_OVERLOAD_ARC := {"max_targets": 3}
const ASC5_ELE_CALLED_THUNDER := {"every": 3.0, "power": 50.0, "window": 6.0}   # por `window` s depois do Senhor da Tempestade (não é buff)
# Necromante
const ASC5_NEC_DESPERATE_DRAIN := {"below": 0.4, "heal": 0.4}
const ASC5_NEC_BONE_WALL_RISE := {"n": 2, "time": 6.0}
const ASC5_NEC_MINION_SHIELD := {"radius": 10.0, "hp": 0.2, "cd": 90.0}
const ASC5_NEC_USEFUL_CORPSE := {"time": 8.0, "max": 3}
const ASC5_NEC_KING_COMMAND := {"every": 8.0, "radius": 6.0}
const ASC5_NEC_LICH_CURSES := {"every": 8.0}
const ASC5_NEC_SOUL_SEED := {"time": 5.0, "power": 0.4, "radius": 3.0}
const ASC5_NEC_DEMON_REACH := {"dist": 5.0}
const ASC5_NEC_ENDLESS_GRIM := {"icd": 10.0}
const ASC5_NEC_FLAY_ROT := {}                            # o dot é o do nec_rot
const ASC5_NEC_SOUL_MEND := {"pct": 0.3}
const ASC5_NEC_ENDLESS_PLAGUE := {"dots": 3, "power": 60.0, "icd": 4.0}

# --- Maestria do 60 (Paragon; GDD design/gdd/fim-de-jogo-60.md §7, pacote E1) ---
## No 60 o XP vai para a Maestria. Nível n -> n+1 custa xp_for_level(59) × PARAGON_XP_MULT × (1 + PARAGON_XP_GROWTH × n)
## (ParagonSystem.xp_for). Ex.: n = 0 -> metade de um nível 59; n = 100 -> × 3 disso. Cada nível dá 1 ponto; sem teto.
const PARAGON_XP_MULT := 0.5
const PARAGON_XP_GROWTH := 0.02
const PARAGON_ATTR := 5                  # atributo por ponto na aba Atributos (escala de hoje: 5 = meio ponto antigo; sem teto)
const PARAGON_CAP := 50                  # pontos máximos por stat fora da aba Atributos
const PARAGON_SHIFT_STEP := 10           # Shift + "+" na janela põe até 10 pontos de uma vez
## Valor de UM ponto por stat (chaves de Stats.STAT_KEYS ou attr_*; formato de buff). %: em pontos percentuais.
const PARAGON_STEP := {
	"attr_FOR": PARAGON_ATTR, "attr_AGI": PARAGON_ATTR, "attr_INT": PARAGON_ATTR, "attr_VIT": PARAGON_ATTR, "attr_WILL": PARAGON_ATTR,
	"atk_pct": 0.5, "matk_pct": 0.5, "crit": 0.1, "crit_dmg_pct": 1.0, "aspd_pct": 0.2, "aoe_pct": 0.5,
	"def_pct": 0.5, "hp_pct": 0.5, "dr_pct": 0.1, "cc_resist_pct": 1.0, "block": 0.1,
	"speed_pct": 0.2, "mp_regen_pct": 1.0, "mp_cost_pct": 0.2, "gold_find_pct": 1.0, "cdr": 0.1,
}
## Bots no 60 (D9): ordem de gasto por papel (ProgressionSystem.role_of), um ponto por vez em rodízio; stat no teto sai
## da roda. "main" = o atributo da build (`attr` do _b), sem teto: recebe o que sobra.
const PARAGON_BOT_ORDER := {
	"tank": ["def_pct", "hp_pct", "dr_pct", "block", "cc_resist_pct", "main"],
	"healer": ["attr_WILL", "mp_regen_pct", "mp_cost_pct", "cdr", "hp_pct", "main"],
	"dps": ["atk_pct", "crit", "crit_dmg_pct", "aspd_pct", "aoe_pct", "main"],
	"caster": ["matk_pct", "crit", "crit_dmg_pct", "cdr", "aoe_pct", "main"],
	"ranged": ["atk_pct", "crit", "crit_dmg_pct", "aspd_pct", "main"],
}

# --- Fendas do 60 (GDD design/gdd/fim-de-jogo-60.md §3/§4/§9, pacote E2; RiftSystem) ---
## L = nível da Fenda (1, 2, 3...; sem teto). Cada monstro da Fenda vira o "eco" do nível 60 (F2 do papel no 60, Balance.horde_stat)
## e ganha por entidade (SimEntity.rift_hp_mult/rift_atk_mult; o MonsterDef não muda):
##   HP(L)  = HP_base(60)  × RIFT_HP_BASE  × RIFT_HP_GROWTH^(L−1)   (L10: ×5,3; L20: ×25)
##   ATK(L) = ATK_base(60) × RIFT_ATK_BASE × RIFT_ATK_GROWTH^(L−1)  (L10: ×2,2; L20: ×4,8)
## L1 = o mesmo × do votivo (VOTIVE_UNIT_MOD). Calibração (E6): nível 1 em 8–12 min com 5 bots no lendário 60.
## Calibração E6 (tools/tests/rift_probe.tscn, production/qa/rift-calibration.md): o GDD §3 propunha 1,3 / 1,17 / 1,1 / 1,08;
## com 5 bots no lendário do 60 o nível 1 saía em 2,5-3 min (alvo 8-12) e o 10 passava de 40 min. Desvio aprovado (meta = tempos do GDD).
const RIFT_HP_BASE := 14.0
const RIFT_HP_GROWTH := 1.035
const RIFT_ATK_BASE := 1.1
const RIFT_ATK_GROWTH := 1.025
## Densidade (calibração E6, rift_probe): spawner de monstro comum na Fenda nasce com count × isto (chefes no número do mapa).
const RIFT_SPAWN_MULT := 2.0
## Fúria por tempo dos chefes no eco (berserk_after × isto; 0 = nunca). D5 (sem relógio): 0. Com 1 o Eco de Amarante (120 s, ×20)
## e o Durgash (×5) viravam luta sem fim no rift_probe (Lumeria 0/4 vitórias, 30+ mortes).
const RIFT_BERSERK_TIME_MULT := 0.0
## Vida do eco × isto para chefes de RAIDE (feitos para 8+) e os lacaios que seguram o escudo deles (rift_probe: o Eco de Amarante
## com 4 Sentidos levava 5-25 min com 5 bots contra 1-2 min dos outros Guardiões).
## Chefe (is_boss) do eco: vida × isto por cima do RIFT_HP (o bando cai em área; o chefe só no alvo único: sem isto o Guardião
## levava 6 min de 12 no nível 1).
const RIFT_BOSS_HP := 0.5
const RIFT_ECHO_HP := {"boss_sylvare_echo": 0.4, "sense_sight": 0.4, "sense_hearing": 0.4, "sense_smell": 0.4, "sense_taste": 0.4,
	"boss_durgash": 0.4, "banner_wolf": 0.4, "banner_stone": 0.4, "banner_forge": 0.4}     # Durgash: 3 Estandartes com escudo; com a vida cheia a luta parava (25-30 min, 2/3 derrotas)
## Marcas da Fenda por vitória (Guardião caiu): RIFT_COINS_BASE + RIFT_COINS_PER_LEVEL × L (8 + 2L) + RIFT_QUEST_COINS por missão de
## dentro feita (missões = pacote E4; hoje 0). Ex.: L10 com 3 missões = 8 + 20 + 9 = 37.
const RIFT_COINS_BASE := 8
const RIFT_COINS_PER_LEVEL := 2
const RIFT_QUEST_COINS := 3
const RIFT_QUESTS_FOR_BONUS := 3            # missões de dentro feitas que abrem L+2 em vez de L+1 (E4)
## XP de abate na Fenda × (1 + RIFT_XP_MULT_PER_LEVEL × L) (no 60 vai para a Maestria). L10 = ×2.
const RIFT_XP_MULT_PER_LEVEL := 0.1
const RIFT_LEVEL := 60                      # nível do eco (e o nível pedido para entrar)
const RIFT_NPC_ROLE := "rift"               # papel da Pedra das Fendas (NpcServices "rift")
const RIFT_STONE_NEAR := 6.0                # m da Pedra para abrir uma Fenda (a janela fecha longe)
const RIFT_MARK_MAX := 9999                 # pilha da Marca da Fenda

# --- Sets Ancestrais (GDD fim-de-jogo-60 §6, D3/D6/D10, pacote E5; GearCatalog.ancestral_sets, AncestralSystem) ---
## Raridade 5 (ItemDef.RARITY_ANCESTRAL), jade. Um conjunto por build: 5 peças + arma(s), nível ANCESTRAL_LEVEL, stats × ANCESTRAL_MULT
## (o lendário é × LEGENDARY_MULT 1,2). Bônus: 2 = +main% na stat da build; 4 = mod na skill-assinatura ("sig", formato de
## skill_mods: set/effects/add/mult); 5 = poder de skill (dano e cura) × ANCESTRAL_5PC_MULT + gancho "hook" (FusionEffects,
## id ancestral_<build>): kill_heal {pct} | crit_refund {sec, icd} | hurt_shield {pct, icd} | sig_burst {pct, radius} | sig_mend {pct, radius}.
const ANCESTRAL_LEVEL := 60
const ANCESTRAL_MULT := 1.4
const ANCESTRAL_5PC_MULT := 1.25
const ANCESTRAL_PRICE_ARMOR := 60           # Marcas por peça de armadura
const ANCESTRAL_PRICE_WEAPON := 120         # Marcas por arma (e 2ª arma / mão secundária)
const ANCESTRAL_PLUS_MARKS := [10, 15, 20, 30, 40, 55, 70, 90, 120]     # Marcas do +1..+9 (D10; 450 no total)
const ANCESTRAL_VENDOR_ROLE := "rift_vendor"  # papel do Mestre das Fendas (NpcServices "rift_vendor")
const ANCESTRAL_VENDOR_NEAR := 6.0          # m do Mestre para comprar/aprimorar
const ANCESTRAL_MARK := "rift_mark"
## Chave da Fenda (§4): abre direto, numa Fenda, um nível até (maior nível aberto em OUTRA Fenda) − RIFT_KEY_GAP; gasta 1 chave.
const RIFT_KEY_PRICE := 40                  # Marcas (proposta E5; o GDD não deu o preço)
const RIFT_KEY_GAP := 5
## Guardião (§3): no nível 1..RIFT_ACT5_DROP_UNTIL solta sempre 1 peça do Ato V (lendário 60) da build do jogador; a partir de
## RIFT_ANCESTRAL_DROP_FROM, RIFT_ANCESTRAL_DROP_PCT % de uma peça Ancestral da build.
const RIFT_ACT5_DROP_UNTIL := 4
const RIFT_ANCESTRAL_DROP_FROM := 10
const RIFT_ANCESTRAL_DROP_PCT := 5.0
## Por build: main = % da stat da build (2 peças); sig = mod da assinatura (4); hook + números (5).
const ANCESTRAL_NUMBERS := {
	"guardiao": {"main": 10.0, "sig": {"effects": {"stun": {"duration": 0.5}}}, "hook": "hurt_shield", "pct": 8.0, "icd": 10.0},
	"cruzado": {"main": 10.0, "sig": {"mult": {"radius": 1.5}}, "hook": "crit_refund", "sec": 1.0, "icd": 1.0},
	"templario": {"main": 10.0, "sig": {"mult": {"radius": 1.3}}, "hook": "sig_burst", "pct": 60.0, "radius": 3.0},
	"carniceiro": {"main": 8.0, "sig": {"effects": {"dot": {"dps": 8.0, "duration": 4.0}}}, "hook": "crit_refund", "sec": 1.0, "icd": 1.0},
	"executor": {"main": 10.0, "sig": {"add": {"stun": {"duration": 0.5}}}, "hook": "kill_heal", "pct": 6.0},
	"punhos": {"main": 8.0, "sig": {"mult": {"radius": 1.4}}, "hook": "sig_burst", "pct": 50.0, "radius": 3.0},
	"sacerdote": {"main": 10.0, "sig": {"mult": {"cooldown": 0.7}}, "hook": "sig_mend", "pct": 4.0, "radius": 8.0},
	"inquisidor": {"main": 10.0, "sig": {"add": {"stun": {"duration": 0.4}}}, "hook": "sig_burst", "pct": 60.0, "radius": 3.0},
	"batalha": {"main": 10.0, "sig": {"mult": {"radius": 1.4}}, "hook": "sig_mend", "pct": 3.0, "radius": 8.0},
	"guardiao_verde": {"main": 10.0, "sig": {"add": {"slow": {"pct": 20.0}}}, "hook": "hurt_shield", "pct": 8.0, "icd": 10.0},
	"fera": {"main": 10.0, "sig": {"add": {"dot": {"duration": 2.0}}}, "hook": "kill_heal", "pct": 5.0},
	"xama": {"main": 10.0, "sig": {"add": {"dot": {"duration": 2.0}}}, "hook": "crit_refund", "sec": 0.8, "icd": 1.0},
	"cacador": {"main": 10.0, "sig": {"effects": {"root": {"duration": 1.0}}}, "hook": "crit_refund", "sec": 1.0, "icd": 1.0},
	"atirador": {"main": 10.0, "sig": {"mult": {"cooldown": 0.7}}, "hook": "sig_burst", "pct": 70.0, "radius": 3.0},
	"lanceiro": {"main": 10.0, "sig": {"mult": {"cooldown": 0.75}}, "hook": "kill_heal", "pct": 5.0},
	"laminas": {"main": 8.0, "sig": {"add": {"dot": {"duration": 3.0}}}, "hook": "kill_heal", "pct": 5.0},
	"duelista": {"main": 10.0, "sig": {"add": {"dot": {"duration": 2.0}}}, "hook": "crit_refund", "sec": 1.0, "icd": 1.0},
	"corsario": {"main": 10.0, "sig": {"effects": {"slow": {"pct": 30.0, "duration": 2.0}}}, "hook": "sig_burst", "pct": 60.0, "radius": 3.0},
	"fogo": {"main": 10.0, "sig": {"mult": {"cooldown": 0.7}}, "hook": "sig_burst", "pct": 60.0, "radius": 3.0},
	"gelo": {"main": 10.0, "sig": {"add": {"slow": {"pct": 15.0}}}, "hook": "hurt_shield", "pct": 8.0, "icd": 10.0},
	"raio": {"main": 10.0, "sig": {"set": {"max_targets": 6}}, "hook": "crit_refund", "sec": 0.8, "icd": 1.0},
	"invocador": {"main": 10.0, "sig": {"mult": {"power": 1.3}}, "hook": "kill_heal", "pct": 5.0},
	"ceifador": {"main": 10.0, "sig": {"add": {"heal_pct_of_dmg": 0.2}}, "hook": "hurt_shield", "pct": 8.0, "icd": 10.0},
	"pestilento": {"main": 10.0, "sig": {"mult": {"cooldown": 0.7}}, "hook": "sig_burst", "pct": 50.0, "radius": 3.0},
}
## Missões de dentro e selo do Guardião (E4, GDD §2): o eco na entrada dá RIFT_QUESTS_DRAWN das 4 da Fenda (sorteio da sim).
const RIFT_QUESTS_DRAWN := 3
const RIFT_SEAL_QUESTS := 2                 # missões feitas (+ o 1º chefe morto) que abrem o salão do Guardião
const RIFT_ECHO_ROLE := "rift_echo"         # papel do eco de NPC na entrada (npc_ui mostra as missões)
const RIFT_ECHO_NEAR := 10.0                # m do eco em que o jogador recebe as missões
const RIFT_ECHO_GAP := 3.0                  # m da entrada até o eco (para o lado)
const RIFT_REACH_NEAR := 4.0                # m de um ponto de "ache/limpe" para contar
const RIFT_COLLECT_DROP := 0.5              # chance por abate (fora chefes) de uma peça da missão "junte N"
const RIFT_KILL_SPAWN_R := 3.0              # m em volta do ponto em que nascem os alvos das missões "mate"
const RIFT_SEAL_RING_R := 12.0              # mapa provisório: raio do anel do selo em volta do salão do Guardião
const RIFT_SEAL_SEGMENTS := 24              # caixas do anel do selo
const RIFT_BOSS_HALL_MIN := 20.0            # mapa provisório: o salão do 1º chefe fica a 20 m+ do Guardião
## Masmorra grande do 60 (M1; GDD fim-de-jogo-60-masmorras-raides §3/§4/§6): Fenda com bloco "dungeon" no JSON = Normal/Heroica/Mítica.
## Heroica = Normal (DG60_NORMAL) × isto por entidade (vida/ataque); a Mítica da masmorra grande sai daqui (RiftSystem.diff_hp_mult).
## 2026-12-08: com a Normal em ×15/×20 + ATK ×1,25, a Heroica ×1,6/×1,3 perdeu 2/2 (80 mortes; a Investida do Hargo leva 175% da vida
## de quem está atrás) e ×1,4/×1,1 também (44 mortes, Hargo 20-40 min). A Heroica fica dura pela vida e pelas mecânicas heroicas.
const DG60_HEROIC := {"hp": 1.4, "atk": 1.0}
const DG60_DIFFICULTIES := ["normal", "heroic", "mythic"]
## Saque (§6): chance de cada chefe (fora o final, que sempre solta) dar 1 peça do lendário 60 da build; `+N` sorteado em [min, max].
const DG60_BOSS_DROP := {"normal": 0.5, "heroic": 0.6}
const DG60_LOOT_PLUS := {"normal": [0, 1], "heroic": [3, 3]}
## Escada de raides do 60 (M4, GDD fim-de-jogo-60-masmorras-raides §5/§6; RaidLadderSystem + RaidGroupSystem). A Heroica de cada raide
## é instância (InstanceSystem, perfil "raid") para o grupo de raide de RAID_HEROIC_SIZE (o grupo do jogador + um 2º grupo de bots).
const RAID_HEROIC_LEVEL := 60                # nível pedido para abrir a Heroica (e o nível do eco dos monstros)
const RAID_HEROIC_SIZE := 10                 # grupo de raide (dois grupos de PARTY_MAX)
## Escala por entidade na Heroica (× o eco do 60): PROVISÓRIO, sem calibração (decisão do usuário 2026-12-08: equilibra no playtest).
## `berserk` = × no berserk_after do chefe (1 = a fúria por tempo de sempre: corrida de dano é mecânica de raide).
const RAID60_HEROIC := {"pack_hp": 20.0, "boss_hp": 30.0, "atk": 1.4, "berserk": 1.0}
const RAID60_DOOR_NEAR := 12.0               # m do portal de entrada da raide (no mapa de fora) para abrir a janela da porta
const RAID60_LEVEL_GAP := 5                  # 2º grupo: bots a até isto de nível do jogador (elenco/guilda e bots da faixa)
## 1ª vitória por chefe × dificuldade (§5.2): 1 peça garantida da build. Normal = lendário da build no nível da raide;
## Heroica = Ancestral da build com +N por raide (§6: R1 +3, R2 +4, R3 +5).
const RAID60_FIRST_KILL := {"normal": "legendary", "heroic": "ancestral"}
const RAID60_LOOT_PLUS := {"rift_heart": 3, "hive_heart": 4, "throne_heart": 5}
## R1 Coração da Fenda em 3 alas (M5, GDD fim-de-jogo-60-masmorras-raides §5.4). TODOS PROVISÓRIOS (o usuário calibra no teste de jogo).
## Vida/ataque = unit_mods da F2 "chefe" no 50 (Normal); a Heroica = eco do 60 × RAID60_HEROIC.
const R1_COUNCIL_HP := 5.52                   # cada um dos 3 (vida do conselho somada = 3×)
const R1_COUNCIL_ATK := 0.85
const R1_COUNCIL_BERSERK_S := 240.0
const R1_COUNCIL_TOAST_HEAL := 0.05          # Brinde de Honra completo: cura × vida do conselho (+ ATK R1_COUNCIL_TOAST_ATK por R1_COUNCIL_TOAST_S)
const R1_COUNCIL_TOAST_ATK := 20.0
const R1_COUNCIL_TOAST_S := 20.0
const R1_COUNCIL_TOAST_TIME := 4.0           # s de canal do Brinde
const R1_COUNCIL_LINK_M := 8.0               # Heroica: membros a até isto um do outro ganham o Laço (council_link)
const R1_COUNCIL_LINK_WARD := 0.5            # ... corte de dano enquanto o laço vale
const R1_COUNCIL_AOE_SPLIT := 0.5            # Heroica (P3 b): golpe em área que pega 2+ membros rende × isto em cada
const R1_COUNCIL_CHECK_S := 0.5              # s entre as conferências do laço
const R1_MATRIARCH_HP := 11.5
const R1_MATRIARCH_ATK := 1.2
const R1_MATRIARCH_BERSERK_S := 150.0
const R1_MATRIARCH_BERSERK_MULT := 6.0
const R1_MATRIARCH_DRAIN := 0.3              # Beijo da Sede: cura × o dano do golpe
const R1_MATRIARCH_FONT_EVERY_S := 25.0      # Heroica: Fontes Sedentas (canal parado, P4)
const R1_MATRIARCH_FONT_S := 4.0
const R1_MATRIARCH_FONT := {"heal": 0.05, "atk": 20.0, "buff_s": 600.0, "vuln": 15.0, "vuln_s": 6.0}     # "até o fim" = 600 s
const R1_ALPHA_HP := 10.0
const R1_ALPHA_ATK := 0.95
const R1_ALPHA_WARD := 0.6
const R1_ALPHA_WARD_EACH := 0.2              # Heroica: cada cão vivo vale isto (ward_each)
const R1_ALPHA_HOWL_ATK := 30.0              # Uivo: % ATK dos cães por R1_ALPHA_HOWL_S
const R1_ALPHA_HOWL_S := 10.0
const R1_BRIDE_HP := 7.8
const R1_BRIDE_ATK := 0.9
const R1_BRIDE_ISLAND_EVERY := 28.0
const R1_BRIDE_ISLAND_EVERY_FAST := 20.0     # a partir de 30%
const R1_BRIDE_ISLAND_DELAY := 3.5
const R1_BRIDE_ISLAND_R := 4.0
const R1_BRIDE_ISLAND_POWER := 1.8
const R1_VESS_HP := 12.0
const R1_VESS_ATK := 0.95
const R1_VESS_HOLD_MAX_S := 45.0
const R1_VESS_BUD_HEAL := 0.03               # cada veil_bud vivo no fim do hold cura × a vida máxima
const R1_VESS_SHARD_LINGER := 6.0            # Heroica: o Vidro deixa poça cortante por isto
const R1_VESS_GLASS_POWER := 0.9
const R1_VESS_MARK := "r1_estufa_partida"    # marca de mundo do chão partido da Estufa
const R1_VESS_MARK_S := 1800.0               # prazo da marca (o reset/morte a desliga antes)
const R1_ECHO_CROWN_NEED := 3
const R1_ECHO_CROWN_POWER := 2.2
## Heroica com bots (2026-12-10): o eco do 60 dá a MESMA vida a todo chefe, então o Conselho (3 membros, uma vida só) ficava com 3×.
## × a vida de cada membro: o Conselho = 1,44× um chefe da Heroica (a razão Conselho/Matriarca da Normal, 7,2/5,0).
const R1_COUNCIL_HEROIC_HP := 0.48
## Eco na Heroica: fúria (×20) aos 120 s era parede (a luta com 10 bots passa de 5 min) -> enlouquece aos R1_ECHO_HEROIC_BERSERK_S.
const R1_ECHO_HEROIC_BERSERK_S := 480.0
## Eco na Normal (2026-12-14): ficou de fora da calibragem do 8d1b82b (vida 4,5, ATK 1,6, fúria ×20 aos 120 s) e perdia 11/12
## lutas de 5 em 25-99 s. Mesmo molde dos outros chefes do R1: mais vida, menos ATK, fúria no teto da raide. As cópias
## (echo_decoy) leem os mesmos números (mesma vida do Eco).
const R1_ECHO_HP := 8.5
const R1_ECHO_ATK := 0.75
const R1_ECHO_BERSERK_S := 300.0
## Os 4 pedestais-sentido (vida absoluta 32600) e o Paladar (matk) ficaram como estavam: medem pela vida do Eco de ANTES
## (mod de vida 4,5), a mesma ideia do ACT4_PEDESTAL_HP_PCT no Coração.
const R1_ECHO_ADDS_REF_HP := 4.5
const R1_PACKS := {"w1": 10, "w2": 10, "w3": 8}
## R2/R3 Heroica com bots (2026-12-11, o molde do R1): a Normal não muda.
## Corrida de dano (fúria ×6 aos 150 s) que 10 bots não fecham: a Boca e o Coroado levam ~230 s na Heroica.
const R2_MAW_HEROIC_BERSERK_S := 300.0
const R3_BRUTE_HEROIC_BERSERK_S := 300.0
## Coração do Coro na Heroica: fúria ×20 aos 120 s era parede (como o Eco do R1).
const R2_HEART_HEROIC_BERSERK_S := 480.0
## Coração do Coro na Normal (2026-12-14): com vida 9,5 a luta leva ~100 s; a fúria ×20 aos 120 s matava o grupo mais lento
## (as derrotas da sonda eram isso, não a marca dupla). 300 s = o teto dos outros chefes da R2.
const R2_HEART_BERSERK_S := 300.0
## Pedestais-sinapse do Coração na Heroica: × a vida do eco (o eco do 60 os deixa com 4,7% da vida do chefe; 10 bots, divididos nos 4 e
## longe da Maré, levavam 1,5-2 min em cada enquanto a Fome curava o Coração de volta a 100%).
const R2_PEDESTAL_HEROIC_HP := 0.3
## Chefe de raide (e os lacaios dele: pedestais do Coração) não regenera na biomassa (decisão 2026-12-11, todas as dificuldades):
## 1%/s da vida máx. passava do dano de 10 bots.
const CREEP_RAID_BOSS_REGEN := false
const CREEP_WORLD_BOSS_REGEN := false       # Chefe de Mundo (e lacaios) também não regenera na biomassa (Coro Faminto)
## Chegada de missão (REACH) em lugar de masmorra: vale até a porta (portal a até PLACE_DOOR_MAX m do lugar) + PLACE_DOOR_PAD m.
const PLACE_DOOR_MAX := 25.0
const PLACE_DOOR_PAD := 4.0
## Pontos da raide sem o JSON novo (boss_hint) ainda: offsets [dx, dz] da casa do chefe. O JSON (MapDef.boss_points) sempre vence.
const R1_HINT_FALLBACK := {
	"council": [[0.0, 9.0], [7.79, -4.5], [-7.79, -4.5]],
	"fonts": [[8.49, 8.49], [-8.49, 8.49], [-8.49, -8.49], [8.49, -8.49]],
	"kennels": [[-10.0, 6.0], [-10.0, -6.0], [10.0, 6.0], [10.0, -6.0]],
	"islands": [[0.0, 0.0], [11.0, 0.0], [-11.0, 0.0], [0.0, 11.0], [0.0, -11.0]],
	"vess_retreat": [[0.0, -14.0]],
	"buds": [[10.0, 0.0], [0.0, 10.0], [-10.0, 0.0], [0.0, -10.0]],
	"boss_vessaline:islands": [[7.07, 7.07], [-7.07, 7.07], [-7.07, -7.07], [7.07, -7.07]],
}
const BOT_COUNCIL_RANGE := 40.0             # Heroica: tanque bot cuida do Conselho em luta a até isto (BotDungeon.council_hold)
const BOT_COUNCIL_HOLD_SLACK := 2.5          # ... e segura o membro a até isto do ponto dele
const R1_HEROIC_TITLE := "Quem Fechou o Baile"   # os 6 chefes na Heroica numa mesma "vida" do progresso salvo (R-N3)
## R2 Coração da Colmeia em 3 alas (M6, GDD design/gdd/m6-r2-r3-proposta.md §1 + decisões 2026-12-10). TODOS PROVISÓRIOS
## (o usuário calibra no teste de jogo). Vida/ataque = unit_mods da F2 "chefe" no 55 (Normal); a Heroica = eco do 60 × RAID60_HEROIC.
const R2_VOICE_HP := 5.72                     # cada uma das 3 Vozes (vida do conselho somada = 3×)
const R2_VOICE_ATK := 0.7
const R2_VOICE_BERSERK_S := 240.0
const R2_VOICE_SHELL_DR := 30.0              # Couraça Partilhada: % de dano cortado no conselho
const R2_VOICE_SHELL_S := 8.0
const R2_VOICE_GULP_DRAIN := 0.3             # Gole: cura × o dano do golpe
const R2_VOICE_UNISON_TIME := 4.0            # Uníssono das Vozes: s de canal; completo = +ATK no conselho
const R2_VOICE_UNISON_ATK := 20.0
const R2_VOICE_UNISON_S := 15.0
const R2_VOICE_NODE_EVERY_S := 20.0          # Heroica (Chão que Escuta): cada Voz planta um voice_node onde está
const R2_VOICE_NODE_MAX := 3                 # ... teto por Voz
const R2_VOICE_NODE_CREEP_R := 6.0
const R2_VOICE_RING_POWER := 1.6             # Pulso do Elo (anéis)
const R2_MAW_HP := 12.1
const R2_MAW_ATK := 1.0
const R2_MAW_BERSERK_S := 150.0
const R2_MAW_BERSERK_MULT := 6.0
## Heroica (2026-12-11): × a vida de cada Voz = a razão Voz/Boca da Normal (o conselho = 1,42× um chefe da Heroica, como o R1).
const R2_VOICE_HEROIC_HP := R2_VOICE_HP / R2_MAW_HP
const R2_MAW_CREEP_R := 9.0                  # nó-mãe da Boca: a biomassa cresce do centro e come a arena
const R2_MAW_SPIT_EVERY := 30.0              # cospe R2_MAW_SPIT_COUNT gnawer_spawn
const R2_MAW_SPIT_COUNT := 3
const R2_MAW_SWALLOW_EVERY := 20.0           # Heroica: Engolir (puxa o mais longe e prende)
const R2_MAW_SWALLOW_ROOT_S := 2.0
const R2_MAW_SWALLOW_POWER := 1.4
const R2_TAKEN_HP := 9.9
const R2_TAKEN_ATK := 1.15
const R2_TAKEN_WARD := 0.6
const R2_TAKEN_WARD_EACH := 0.2              # Heroica (Arado): cada boi vivo vale isto (ward_each)
const R2_TAKEN_OX_HP := 9000
const R2_TAKEN_SOW_LINGER := 4.0             # Semeadura: os círculos de esporo ficam isto
const R2_COMB_HP := 10.0
const R2_COMB_ATK := 1.15
const R2_COMB_ISLAND_EVERY := 26.0           # Mel que Queima
const R2_COMB_ISLAND_EVERY_FAST := 18.0      # a partir de 30%
const R2_COMB_ISLAND_DELAY := 3.5
const R2_COMB_ISLAND_R := 4.0
const R2_COMB_ISLAND_POWER := 1.8
const R2_COMB_CREEP_R := 20.0                # a sala dos favos tem biomassa (o Mel acende nela)
const R2_CHOIR_HP := 6.3                     # Coro da raide (o de campo é 8,5 para 8)
const R2_CHOIR_ATK := 0.75
const R2_CHOIR_UNISON_EVERY_HEROIC := 16.0   # Heroica (P5 a): Uníssono a cada 16 s
const R2_CHRYS_HP := 11.0
const R2_CHRYS_ATK := 1.05
const R2_CHRYS_HOLD_MAX_S := 45.0
const R2_CHRYS_NODE_HEAL := 0.03             # cada chrysalis_node vivo no fim do hold cura × a vida máxima
const R2_CHRYS_NODE_CREEP_R := 12.0
const R2_CHRYS_MARK := "r2_casulo_aberto"    # marca de mundo da casca aberta (cacos com colisor baixo)
const R2_CHRYS_MARK_S := 1800.0
const R2_MOTH_DUST_LINGER := 6.0             # Heroica: o Pó das Asas deixa poça
const R2_MOTH_DUST_POWER := 1.6
const R2_HEART_PULSE_EVERY := 18.0           # O Último Batimento (25%, também na Normal; P8 a)
const R2_HEART_PULSE_WARN := 2.0
const R2_HEART_PULSE_POWER := 2.4
const R2_HEART_PULSE_DRAG := 2.0
const R2_PACKS := {"w1": 10, "w2": 10, "w3": 8}
## Crisálida sem o salão novo no JSON (r2_hall_ready falso): nasce no corredor de hoje do hive_heart, antes da arena.
const R2_CHRYS_FALLBACK_AT := [0.0, 28.0]
## Pontos da raide sem o JSON novo (boss_hint) ainda: offsets [dx, dz] da casa do chefe. O JSON (MapDef.boss_points) sempre vence.
const R2_HINT_FALLBACK := {
	"council": [[0.0, 9.0], [7.79, -4.5], [-7.79, -4.5]],
	"pens": [[-12.0, 9.0], [12.0, 9.0], [-12.0, -9.0], [12.0, -9.0]],
	"combs": [[0.0, 0.0], [11.0, 0.0], [-11.0, 0.0], [0.0, 11.0], [0.0, -11.0]],
	"lobes": [[0.0, -10.08], [8.73, 5.04], [-8.73, 5.04]],
	"roots": [[6.0, 5.0], [-6.0, 5.0], [6.0, -5.0], [-6.0, -5.0]],
	"maw_nodes": [[5.0, 0.0], [-5.0, 0.0]],
}
const R2_HEROIC_TITLE := "Quem Calou o Coro"     # os 7 chefes na Heroica numa mesma "vida" do progresso salvo (R-N3)
## R3 O Trono Rubro em 3 alas (M6, GDD design/gdd/m6-r2-r3-proposta.md §2 + decisões 2026-12-10). TODOS PROVISÓRIOS
## (o usuário calibra no teste de jogo). Vida/ataque = unit_mods da F2 "chefe" no 60 (Normal); a Heroica = eco do 60 × RAID60_HEROIC.
## Normal calibrada 2026-12-14 (boss_probe --party=5, alvo 90-150 s / 80-95% vitórias): com 2,6/5,5/4,8/5,0 os chefes das alas 1-2
## caíam em 36-64 s. A Heroica não lê estes números (eco do 60), então o teto do mod de vida deles é R3_BOSS_HP_MOD_MAX.
const R3_BOSS_HP_MOD_MAX := 16.0             # teto do mod_unidade de vida dos chefes das raides R1/R2/R3 na Normal (o check F2 usa)
const R3_SWORN_HP := 5.4                     # cada um dos 3 Juramentados (vida do conselho somada = 3×); era 2,6 (46,6 s)
const R3_SWORN_ATK := 0.85                   # era 1,4 (com a vida nova: 2/8, 4,1 mortes)
const R3_SWORN_BERSERK_S := 240.0
const R3_SWORN_LINK_M := 8.0                 # Heroica (Juramento Mútuo = Laço do R-N1): membros a até isto um do outro
const R3_SWORN_LINK_WARD := 0.5              # ... corte de dano enquanto o laço vale
const R3_SWORN_AOE_SPLIT := 0.5              # ... golpe em área que pega 2+ membros rende × isto em cada
const R3_SWORN_VOLLEY_POWER := 1.6           # Saraivada de Aelira (3 faixas)
const R3_SWORN_CHAINS_POWER := 1.5           # Correntes do Clã de Grusk (espalhar ×3, roxo)
const R3_BRUTE_HP := 9.5                     # era 5,5 (63,7 s)
const R3_BRUTE_ATK := 1.15                   # era 1,6 (cada queda ainda soma R3_BRUTE_DEATH_ATK)
const R3_BRUTE_BERSERK_S := 150.0            # corrida de dano (P10 a)
const R3_BRUTE_BERSERK_MULT := 6.0
const R3_BRUTE_DEATH_ATK := 15.0             # % de ATK por queda na arena (tribute_arena death_atk): morrer encurta a luta
const R3_BRUTE_SMASH_POWER := 2.4            # Pancada (tanque; Heroica = repeat 2, troca de tanque no 2º golpe)
const R3_BEARER_HP := 10.5                   # era 4,8 (48,6 s)
const R3_BEARER_ATK := 1.5
const R3_BEARER_WARD := 0.6                  # estandartes fincados seguram o escudo (ward_of sworn_standard)
const R3_BEARER_WARD_EACH := 0.2             # Heroica (Estandartes em Linha): cada estandarte vivo vale isto (ward_each)
## Bandeira Faminta da Porta-Estandarte (molde Hargo, sem Tributo de mapa: tribute_arena.hunger, TributeSystem): Lâmina dela morta a até
## `radius` m cura `heal_pct`% e dá +`atk_pct`% de ATK (até `atk_max` acúmulos)
const R3_BEARER_HUNGER := {"radius": 8.0, "heal_pct": 3.0, "atk_pct": 5.0, "atk_max": 6, "of": "sworn_blade"}
const R3_STANDARD_HP := 1.4                  # sworn_standard: × vida do bruto 60 (F2); número fixo, sem stat_role (molde do veil_bud do R1)
const R3_ALTAR_HP := 1.6                     # offering_altar (idem)
const R3_OBJECT_DEF := 0.5                   # DEF/MDEF dos dois (× bruto 60)
const R3_SCALES_HP := 13.5                   # era 5,0 (36,4 s)
const R3_SCALES_ATK := 1.3                   # era 1,5
const R3_SCALES_EVERY := 24.0                # Pesagem: duas marcas de dividir ao mesmo tempo
const R3_SCALES_EVERY_FAST := 16.0           # a partir de 25%
const R3_SCALES_NEED_NORMAL := 2             # Normal = 5 (3 + 2 erraria com 3)
const R3_SCALES_NEED_HEROIC := 3             # Heroica = 10 em dois grupos de 5
const R3_SCALES_POWER := 2.4
const R3_SCALES_MARK_R := 4.0
const R3_SCALES_MARK_TIME := 5.0
const R3_SCALES_LINE_POWER := 1.5            # Fiel da Balança (faixa do chefe ao prato mais cheio)
const R3_SCALES_PAN_R := 4.5                 # pratos (ilhas)
const R3_SCALES_PAN_EVERY := 12.0            # Heroica (Prato Único): entre as Pesagens, fora de um prato queima
const R3_SCALES_PAN_DELAY := 3.5
const R3_SCALES_PAN_POWER := 1.2
const R3_FURNACE_HP := 13.0                  # era 5,0 (42,4 s)
const R3_FURNACE_ATK := 1.15                 # era 1,5
const R3_FURNACE_REMELT_EVERY := 30.0        # Refundir (canal "INTERROMPAM!")
const R3_FURNACE_REMELT_EVERY_FAST := 20.0   # a partir de 60%
const R3_FURNACE_REMELT_TIME := 4.0
const R3_FURNACE_REMELT_HEAL := 0.05         # canal completo: cura × vida (+ 2 molten_drop)
const R3_FURNACE_SLAG_LINGER := 5.0          # poças da Escória
const R3_FURNACE_SPOUT_EVERY := 30.0         # Heroica (Bicas Abertas): uma bica derrama até o centro
const R3_FURNACE_SPOUT_LINGER := 8.0
const R3_FURNACE_SPOUT_POWER := 1.4
const R3_EXEC_HP := 13.0                     # era 5,0 (37,2 s)
const R3_EXEC_ATK := 1.35                    # era 1,6
const R3_EXEC_DEATH_ATK := 10.0              # % de ATK por desafiado que cai (molde Lanista)
const R3_EXEC_DEATH_ATK_HEROIC := 20.0       # Heroica (Fila do Cadafalso)
const R3_EXEC_DUEL_EVERY_HEROIC := 14.0
const R3_HERALD_HP := 6.0
const R3_HERALD_ATK := 1.25                  # era 1,4 (13/18, 3 mortes: a Colheita cura com elas)
const R3_HERALD_HOLD_MAX_S := 45.0
const R3_HERALD_ALTAR_HEAL := 0.03           # cada offering_altar vivo no fim do hold cura × a vida máxima
## Colheita do Arauto Desperto na raide (sem Tributo de mapa: tribute_arena.hunger com `all`): morte a até `radius` m cura `heal_pct`%.
## Nunca no hold (MobSystem.holding) nem pelos lacaios dele (o grupo mata os altares sem curá-lo).
const R3_HERALD_REAP := {"radius": 30.0, "heal_pct": 2.0, "atk_pct": 0.0, "atk_max": 0, "all": true}
const R3_HERALD_TRENCH_POWER := 1.15         # Brasa nas Valas (faixas); era 1,4 (matava de um golpe quem tem ~1300 de vida na Normal)
const R3_HERALD_TRENCH_POWER_HEROIC := 1.4   # Heroica (Cinza que Fica, a versão que fica): o número de antes
const R3_HERALD_LINGER := 6.0                # Heroica (Cinza que Fica): as faixas das valas ficam
const R3_HERALD_MARK := "r3_oferendas_rachado"
const R3_HERALD_MARK_S := 1800.0
const R3_THRONE_PRICE_HP := 0.25             # O Preço dos Cinco (também na Normal; P8 a): entre a Maré (40%) e a F4 (ACT5_THRONE_F4)
const R3_THRONE_PRICE_WARD := 0.3            # ward_each por eco vivo
const R3_THRONE_PRICE_ECHOES := 2
const R3_THRONE_DUEL_EVERY_HEROIC := 20.0    # Heroica (O Último Duelo): Desafio a cada 20 s a partir de 40%
const R3_PACKS := {"w1": 11, "w2": 10, "w3": 8}
## Arauto sem o Salão das Oferendas no JSON (r3_hall_ready falso): nasce no corredor de hoje do throne_heart, antes da arena.
const R3_HERALD_FALLBACK_AT := [0.0, 28.0]
## Pontos da raide sem o JSON novo (boss_hint) ainda: offsets [dx, dz] da casa do chefe. O JSON (MapDef.boss_points) sempre vence.
const R3_HINT_FALLBACK := {
	"council": [[0.0, 9.0], [7.79, -4.5], [-7.79, -4.5]],
	"standards": [[10.0, 6.0], [-10.0, 6.0], [10.0, -6.0], [-10.0, -6.0]],
	"pans": [[-6.0, 0.0], [6.0, 0.0]],
	"pans_alt": [[0.0, -6.0], [0.0, 6.0]],
	"spouts": [[12.0, 0.0], [0.0, 12.0], [-12.0, 0.0], [0.0, -12.0]],
	"gates": [[-10.54, -12.04], [10.54, 12.04]],
	"altars": [[4.0, 0.0], [0.0, 7.0], [-4.0, 0.0], [0.0, -7.0]],     # o provisório é o corredor (± 7 m de largura)
	"trenches": [[4.5, 5.0], [-4.5, 5.0], [4.5, -5.0], [-4.5, -5.0]],
	"herald_retreat": [[0.0, -8.0]],
	"boss_red_throne:quarters": [[8.49, -8.49], [8.49, 8.49], [-8.49, 8.49], [-8.49, -8.49]],
}
const R3_HEROIC_TITLE := "Quem Não Pagou o Preço"     # os 8 chefes na Heroica numa mesma "vida" do progresso salvo (R-N3)
## Escada Completa (M6, P7 a): as 3 Heroicas vencidas = feito (título) + montaria `ladder` (MountSystem). RaidLadderSystem._ladder_feat.
const LADDER_FEAT_TITLE := "Da Escada Inteira"
## Laço do Conselho (R-N1) por grupo: [m, corte, área]; sem linha = os números do R1 (Balance.R1_COUNCIL_LINK_*).
const COUNCIL_LINK_BY_GROUP := {"sworn": [R3_SWORN_LINK_M, R3_SWORN_LINK_WARD, R3_SWORN_AOE_SPLIT]}
## Cofre da Concórdia (§6, D10 a; VaultSystem): Heroica/Mítica vencida (e ala de raide, M4/M5) = 1 marca; a cada VAULT_EVERY o jogador
## escolhe 1 de VAULT_CHOICES peças da build no maior +N das marcas. +N da marca Mítica por nível: [L mínimo, +N] (§6: +3, +4 de L10, +5 de L15);
## Heroica = DG60_LOOT_PLUS["heroic"][1]; Mítica L >= RIFT_ANCESTRAL_DROP_FROM dá peça Ancestral.
const VAULT_EVERY := 8
const VAULT_CHOICES := 3
const VAULT_MYTHIC_PLUS := [[1, 3], [10, 4], [15, 5]]
## O Torneio (evento da Arena Eterna, §3.3): ondas de duelistas no salão do evento; portas fechadas enquanto dura.
const DG60_EVENT_WAVES := 3
const DG60_EVENT_WAVE_SIZE := [2, 3, 4]     # monstros votivos por onda (a última ganha o eco de elite a mais)
const DG60_EVENT_POOL := ["votive_blade_g2", "votive_headsman_g1", "ember_hound_g2"]     # sorteio (rng da sim) por duelista
const DG60_EVENT_ELITE := "votive_echo_death_knight"   # eco de campeão da última onda
const DG60_EVENT_SPOT_R := 1.5             # m em volta do ponto da arquibancada onde o duelista nasce
const DG60_EVENT_WAVE_GAP := 2.0           # s entre uma onda morta e a próxima entrar
## Eventos das outras masmorras grandes (M3, §3.3; DungeonEventSystem). Todo monstro de evento entra na escala da dificuldade
## (RiftSystem.prepare) e já briga com o membro vivo mais perto; leva viva no teto DG60_EVENT_MAX_ALIVE (a leva espera).
const DG60_EVENT_MAX_ALIVE := 8
## Velas Negras (Vel'Thar, `candles`): F na vela (canal de GATHER_TIME s, o golpe não corta) acende; levas de mortos dos `spots`
## a cada DG60_EVENT_CANDLE_EVERY s enquanto houver vela apagada. Pronto = todas acesas e a última leva morta.
const DG60_EVENT_CANDLE_POOL := ["skeleton", "ghoul", "wraith", "skel_archer", "rot_ghoul"]
const DG60_EVENT_CANDLE_WAVE := 3           # mortos por leva
const DG60_EVENT_CANDLE_EVERY := 14.0       # s entre levas
## O Anão Ferreiro (Kharzun, `escort`): NPC que anda a `route` (só com alguém do grupo a até ESCORT_NEAR m); levas dos `spots`
## vão nele. Morreu = recomeça do início (levas somem, portas como estão). Pronto = chegou ao fim.
const DG60_EVENT_ESCORT_FIGHTER := "guard_knight"     # atributos (eco do 60) do ferreiro
const DG60_EVENT_ESCORT_HP := 4.0           # vida = isto × a vida máxima média do grupo vivo na hora em que ele nasce
const DG60_EVENT_ESCORT_SPEED := 2.4        # m/s andando
const DG60_EVENT_ESCORT_NEAR := 9.0         # m: alguém do grupo a até isto e ele anda
const DG60_EVENT_ESCORT_POOL := ["orc_warrior", "wolf_raider", "goblin_assassin", "orc_archer"]
const DG60_EVENT_ESCORT_WAVE := 3
const DG60_EVENT_ESCORT_EVERY := 14.0
## A Dança dos Espelhos (Lumeria, `mirrors`): os 5 espelhos acendem um por vez numa ordem do rng da sim; alguém do grupo pisa (a
## até MIRROR_R m) no aceso em MIRROR_WINDOW s. Errado (outro espelho ainda não pisado) ou o tempo acabou = leva de castigo e a
## sequência recomeça (nova ordem). Pronto = MIRROR_SEQS sequências e a leva morta. Cada sequência começa com MIRROR_WAVE convidados.
const DG60_EVENT_MIRROR_SEQS := 3
const DG60_EVENT_MIRROR_R := 1.6
const DG60_EVENT_MIRROR_WINDOW := 9.0
const DG60_EVENT_MIRROR_GAP := 0.8          # s entre um espelho pisado e o próximo acender
const DG60_EVENT_MIRROR_RESTART := 3.0      # s depois de um erro até a sequência nova
const DG60_EVENT_MIRROR_POOL := ["veil_dancer", "seductress", "masked_reveler", "flayer"]
const DG60_EVENT_MIRROR_WAVE := 2
const DG60_EVENT_MIRROR_PUNISH := 3         # convidados da leva de castigo
## Queimar a Biomassa (Colmeia, `nodes`): 3 Nós da Colmeia vivos nos `nodes` (cospem Roedores; a biomassa recua quando caem, CreepSystem)
## e levas do enxame dos `spots` a cada NODE_EVERY s. Pronto = os 3 nós mortos.
const DG60_EVENT_NODE_ID := "hive_node"
const DG60_EVENT_NODE_POOL := ["gnawer_b2", "leaper_b2"]
const DG60_EVENT_NODE_WAVE := 2
const DG60_EVENT_NODE_EVERY := 20.0
## Chefes da Arena Eterna (§3.4): números das mecânicas novas (só na instância; o MonsterDef do catálogo não muda).
const DG60_HARGO_ASH_POWER := 1.1          # Cinza da Bandeira: círculos sob o grupo
const DG60_HARGO_CHAINS_POWER := 1.4       # Correntes da Bandeira (Heroica): espalhar
const DG60_LANISTA_NET_POWER := 1.2        # Rede da Arena: anéis
const DG60_LANISTA_WARD := 0.6             # Heroica: Lanista Protegido (corte de dano) enquanto um Carrasco vive
const DG60_LANISTA_WARD_HP := 0.55         # ... a partir desta vida
const DG60_HOUND_SOAK_POWER := 2.2         # Presa Dividida: golpe total dividido por quem está no círculo
const DG60_HOUND_LEASH_POWER := 1.0        # Trela de Ferro (Heroica): puxa o mais longe
const DG60_FOUNDER_WARD := 0.6             # Fundidora Protegida enquanto um Bruto Moldado vive
const DG60_FOUNDER_WARD_HP := 0.5          # ... a partir desta vida
const DG60_FOUNDER_RAIN_POWER := 0.8       # Chuva de Bronze (Heroica): poças que ficam
const DG60_CHAMP_MARK_SOAK := 2.4          # Glória Dividida: juntar (dourado) / espalhar
const DG60_CHAMP_MARK_SPREAD := 1.2
const DG60_CHAMP_DUEL_POWER := 0.6         # O Último Duelo (Heroica): quem entra no anel sangra
## Masmorras grandes do 60, as outras quatro (M3, GDD fim-de-jogo-60-masmorras-raides §3.5): 1 mecânica nova + 1 heroica por chefe,
## só nos ecos da instância (MapsCatalog.rift_boss_mods). Poder = × ATK do eco (Normal ×1,25); marca "dividir" = total dividido por quem
## está dentro (BOSS_SOAK_MIN). Sem golpe único acima de ~1,4 em quem fica parado no lugar certo: a ameaça é ficar no lugar errado.
## Comuns: anéis que pulsam (pisada dupla, o lugar seguro muda), duelo, caçada e marca "precisa de N".
const DG60_PULSE_RINGS := {"count": 2, "width": 2.5, "inner": 3.0, "spacing": 5.0, "delay": 1.8, "stagger": 0.5, "pulses": 2, "pulse_gap": 1.4, "pulse_shift": 2.5}
const DG60_HUNT_EVERY := 26.0              # Caçada das masmorras (gap = ACT5_HUNT_GAP, que os bots já seguem)
const DG60_HUNT_POWER := 1.2
const DG60_DUEL_EVERY := 32.0              # Duelo das masmorras (anel ACT5_DUEL_R por ACT5_DUEL_TIME; preparo 1,5 s)
const DG60_DUEL_POWER := 0.5               # tique em quem entra no anel
const DG60_NEED_POWER := 1.8               # marca "precisa de N" (Filactéria, Lingote): com N dentro divide; sem, cai inteiro + lacaios
const DG60_NEED_N := 3
const DG60_SOAK_POWER := 2.2               # marcas de dividir comuns (Fôlego, Virote, Brinde)
const DG60_SPREAD_POWER := 1.2             # marcas de espalhar comuns
const DG60_ALT_SOAK := 2.2                 # marca alternada (dourado juntar / roxo espalhar)
const DG60_ALT_SPREAD := 1.1
## Cripta de Vel'Thar
const DG60_VT_CAPTAIN_LINES := 1.1         # Muralha de Lanças (3 faixas paralelas)
const DG60_VT_WIDOW_RINGS := 1.0           # Lamento em Ondas (2 anéis + lentidão)
const DG60_VT_VARGO_LINGER := 4.0          # Sangria: a marca deixa sangue no chão por N s (tique 0,15)
const DG60_VT_VARGO_FEAST := {"time": 4.0, "heal": 0.05, "atk": 20.0, "buff_s": 12.0, "vuln": 15.0, "vuln_s": 6.0}   # Banquete de Sangue (canal)
const DG60_VT_CRYPT_PRESS := {"power": 1.4, "radius": 6.0, "delay": 2.0, "pull_r": 14.0}     # Abraço da Cripta (puxa e esmaga em volta)
const DG60_VT_LICH_WINTER := 1.2           # Inverno Eterno (anéis que pulsam + lentidão de gelo)
## Forja de Kharzun
const DG60_KZ_CROSSBOW_LINES := 1.0        # Saraivada em Fileiras
const DG60_KZ_CROSSBOW_SWAP_HP := 0.98     # ... entra (e o Virote Perfurante sai) com 2% da vida tirada: logo no começo
const DG60_KZ_ULGRA_RINGS := 1.0           # Cerco dos Ginetes
const DG60_KZ_KRAGMAR_CRACKS := 1.0        # Fendas de Lava (faixas que ficam 5 s)
const DG60_KZ_GHAR_CHAIN := 0.8            # Corrente do Senhor da Guerra (puxa o mais longe)
const DG60_KZ_DURGASH_QUAKE := 1.2         # Terremoto do Trono (anéis que pulsam)
## Baile Sem Fim (Lumeria)
const DG60_LU_VARO_WARD := 0.6             # Convidados de Honra: Varo Protegido enquanto um convidado vive
const DG60_LU_VARO_WARD_HP := 0.5
const DG60_LU_PRIMA_LIGHTS := 1.1          # Holofotes (faixas)
## Prima-Donna na Heroica do Baile: × vida do eco (ajuste fino, sem mudar mecânica). O escudo do Coro (50% enquanto um Corista vive)
## com os Coristas da Heroica (×1,4) deixava a luta 2,5× a da Normal (750-800 s contra 300 s; os outros chefes ~1,3×) e o Baile
## Heroico estourava a hora antes do Eco (dungeon_probe 2026-12-14: 1/3).
const DG60_LU_PRIMA_HEROIC_HP := 0.6
const DG60_LU_COUNTESS_WALTZ := 1.2        # Valsa Refletida (cortejo de 3 faixas encadeadas)
const DG60_LU_RESSOA_CRESCENDO := 1.2      # Crescendo (anéis que pulsam)
const DG60_LU_ECHO_HALL := 1.0             # Corredor de Espelhos (faixas que ficam 3 s)
const DG60_LU_ECHO_PRESS := {"power": 1.4, "radius": 6.0, "delay": 2.0, "pull_r": 14.0}      # Gole Final
## Colmeia Profunda
const DG60_HV_THRESHER_FURROWS := 1.1      # Sulcos (faixas)
const DG60_HV_GRANNY_SILK := 1.1           # Fios de Seda (espalhar + raiz 1 s)
const DG60_HV_GRANNY_WEB := 1.0            # Teia que se Fecha (anéis + raiz)
const DG60_HV_VALVE_RINGS := 1.1           # Contração (anéis a 6-9 e 12-15 m: o corpo a corpo fica seguro)
const DG60_HV_VALVE_BUBBLES := 1.0         # Bolhas Ácidas (espalhar ×3, ácido que fica 5 s)
const DG60_HV_QUEEN_JELLY := 0.9           # Geleia Real (círculos que ficam 5 s)
const DG60_HV_QUEEN_BUZZ := 1.2            # Zumbido da Ninhada (anéis que pulsam)
const DG60_HV_MOTHER_ROOTS := 1.1          # Raízes em Fileira (faixas + raiz 1 s)
## Afixos da Mítica (M2, GDD fim-de-jogo-60-masmorras-raides §4, D4 a; AffixSystem). Sorteio FIXO por nível (sem rng): L ímpar
## Fortificado, L par Tirânico; de MYTHIC_AFFIX_LEVELS[i] em diante entra mais 1 da MYTHIC_AFFIX_POOL (ordem pelo nível, determinística).
const MYTHIC_AFFIX_LEVELS := [4, 7, 10]
const MYTHIC_AFFIX_POOL := ["volcanic", "sanguine", "inspiring", "explosive", "tribute"]
const MYTHIC_AFFIX_FORTIFIED := {"hp": 1.3, "atk": 1.15}      # bandos (tudo que não é chefe)
const MYTHIC_AFFIX_TYRANNICAL := {"hp": 1.4, "atk": 1.15}     # chefes
## Vulcânico: a cada `every` s, quem do grupo está a mais de `far` m de todo monstro na briga (e a até `fight` m de um) ganha um
## círculo avisado nos pés (cai em `delay` s; golpe = `power` × ATK do monstro mais perto; não esquivável). `fx` = efeito de fogo.
const MYTHIC_AFFIX_VOLCANIC := {"every": 7.0, "far": 7.0, "fight": 30.0, "radius": 2.4, "delay": 1.6, "power": 0.9, "fx": "mob_lava_crack"}
## Sanguinário: monstro (não chefe, não orbe) morto deixa uma poça de `radius` m por `duration` s; a cada `pulse` s cura os monstros
## dentro em `heal_pct` % da vida máxima. Teto `max` poças vivas. `pad` = m além da borda até onde o tanque arrasta o bando.
const MYTHIC_AFFIX_SANGUINE := {"radius": 3.0, "duration": 16.0, "pulse": 1.0, "heal_pct": 5.0, "max": 10, "pad": 3.5}
## Inspirador: 1 monstro por bando (o 1º vivo do bando com >= 2) dá imunidade a controle aos vizinhos a `radius` m (nunca a chefe).
const MYTHIC_AFFIX_INSPIRING := {"radius": 8.0, "keep": 1.5, "pulse": 0.5}
## Explosivo: a cada `every` s de briga nasce um orbe (`monster`, 1 de vida) perto de um monstro na briga; com `fuse` s ainda vivo
## estoura: `hp_pct` % da vida máxima em todo personagem a até `radius` m. Teto `max` orbes. Bots DPS a até `bot_range` m trocam para ele.
const MYTHIC_AFFIX_EXPLOSIVE := {"every": 9.0, "fuse": 6.0, "hp_pct": 25.0, "radius": 40.0, "max": 3, "spread": 4.0, "monster": "mythic_orb",
	"bot_range": 26.0, "fx": "mob_lava_crack"}
## Tributo: cada morte de alguém do grupo = +`atk_pct` % de ataque em todos os monstros até o fim da corrida (soma).
## Teto `max_pct` (2026-12-08): sem ele a Mítica L10 da Arena virou espiral (161 mortes = monstros +805% de ataque, dungeon_probe).
const MYTHIC_AFFIX_TRIBUTE := {"atk_pct": 5.0, "max_pct": 50.0}

# ---------------------------------------------------------------------------
# Mineração / Lapidação / Gemas (GDD profissoes.md §3.2-§3.4, §7; agente de gemas 2026-12-11; números provisórios)
## Veios (pontos `ore` da colheita): tier pela faixa do mapa (level_range.x >= `level`). `prof` = nível de Mineração para
## tirar pedra bruta e o bônus do veio rico (abaixo dele o veio dá só o minério: as missões de coleta continuam abertas).
## `ore` = minério dos veios novos (os pontos antigos mantêm o item deles); `name` = nome do veio; `key` = modelo prop_vein_<key>.glb.
const MINE_TIERS := [   # prof = nível de Mineração do veio (teto 60, decisão 2026-12-11)
	{"level": 1, "prof": 1, "ore": "copper_ore", "name": "Cobre", "key": "copper"},
	{"level": 10, "prof": 9, "ore": "iron_ore", "name": "Ferro", "key": "iron"},
	{"level": 20, "prof": 18, "ore": "silver_ore", "name": "Prata", "key": "silver"},
	{"level": 30, "prof": 28, "ore": "mithril_ore", "name": "Mitril", "key": "mithril"},
	{"level": 45, "prof": 42, "ore": "adamantite_ore", "name": "Adamantina", "key": "adamantite"},
	{"level": 50, "prof": 51, "ore": "aurora_ore", "name": "Aurorita", "key": "aurora"},
	{"level": 55, "prof": 60, "ore": "votive_bronze", "name": "Bronze Jurado", "key": "bronze"},
]
const MINE_TIME := 2.5                  # s minerando (barra; andar/atacar/apanhar cancela)
const MINE_RESPAWN := 120.0             # s até o veio voltar
const MINE_GEM_CHANCE := 0.08           # pedra bruta por veio minerado (AC4: ~1 a cada 12)
const MINE_RICH_CHANCE := 0.12          # veio rico (sorteio fixo por mapa, brilha)
const MINE_RICH_MULT := 3.0             # rico: × minério e × chance de pedra bruta
const MINE_PICK_SPEED := [0.0, 0.15, 0.3, 0.45]     # picareta 1..4 na bolsa: −% do tempo de minerar (a melhor que tem e pode usar)
const MINE_PICK_PROF := [1, 20, 40, 60]             # nível de Mineração para usar a picareta 1..4
const MINE_PICK_PRICE := [60, 400, 2000, 8000]      # ouro (o Lapidário vende)
const MINE_PROF_XP := 10                # XP de Mineração por veio (× escala do alvo, ProfessionSystem.add_xp)
const LAPIDARY_PROF_XP := 12            # XP de Lapidação por gema lapidada/juntada
const MINE_PROF_XP_BONUS := 5           # XP de Mineração: alvo = prof do tier + isto (veio rico: + o dobro)
## Tier da gema pelo nível do mapa: < 20 Lascada (1), < 40 Polida (2), < 55 Brilhante (3), senão Perfeita (4).
const GEM_TIER_LEVELS := [20, 40, 55]
const GEM_TIER_CHAR_LEVEL := [1, 20, 40, 55]        # nível do personagem para lapidar/juntar no tier 1..4
const LAPIDARY_TIER_PROF := [1, 20, 40, 60]         # nível de Lapidação para lapidar/juntar no tier 1..4
const GEM_CUT_ROUGH := 1                # pedras brutas por gema
const GEM_CUT_GOLD := [30, 150, 600, 2000]          # ouro por lapidação (tier 1..4)
const GEM_UPGRADE_COUNT := 3            # gemas iguais para subir um tier
const GEM_UPGRADE_GOLD := [100, 400, 1500]          # ouro para juntar 3 do tier 1..3 em 1 do tier seguinte
const GEM_REMOVE_GOLD := 50             # tirar uma gema no Lapidário: × tier (P4 = b)
const GEM_ROUGH_PRICE := [15, 60, 200, 600]         # preço base (o mercador paga MERCHANT_SELL_PCT)
const GEM_PRICE := [60, 240, 800, 2400]
## Engastes por raridade da peça (0 comum .. 5 ancestral). Mão secundária com arma de 2 mãos = 0.
const SOCKETS_BY_RARITY := [0, 1, 1, 2, 2, 3]
const GEM_SLOT_MAX := 3                 # gemas guardadas por slot do personagem (= mais engastes de uma peça)
## Stat por gema e tier (chaves de Stats.STAT_KEYS, %): Rubi ATK/MATK, Safira MP e regen de MP, Esmeralda crítico,
## Topázio velocidade de ataque, Ametista DEF/MDEF, Diamante HP. 24 Perfeitas iguais ≈ +34% (todos os engastes de um 60 lendário).
const GEM_STATS := {
	"ruby": [{"atk_pct": 0.4, "matk_pct": 0.4}, {"atk_pct": 0.7, "matk_pct": 0.7}, {"atk_pct": 1.0, "matk_pct": 1.0}, {"atk_pct": 1.4, "matk_pct": 1.4}],
	"sapphire": [{"mp_pct": 1.0, "mp_regen_pct": 1.0}, {"mp_pct": 1.8, "mp_regen_pct": 1.8}, {"mp_pct": 2.6, "mp_regen_pct": 2.6}, {"mp_pct": 3.5, "mp_regen_pct": 3.5}],
	"emerald": [{"crit": 0.2}, {"crit": 0.35}, {"crit": 0.5}, {"crit": 0.7}],
	"topaz": [{"aspd_pct": 0.4}, {"aspd_pct": 0.7}, {"aspd_pct": 1.0}, {"aspd_pct": 1.4}],
	"amethyst": [{"def_pct": 0.8}, {"def_pct": 1.4}, {"def_pct": 2.0}, {"def_pct": 2.8}],
	"diamond": [{"hp_pct": 0.6}, {"hp_pct": 1.0}, {"hp_pct": 1.4}, {"hp_pct": 2.0}],
}
## Bots: gema pelo atributo principal da build; o resto (pedra bruta, gema de outro tipo) vai ao leilão como material.
const BOT_GEM_BY_ATTR := {"FOR": "ruby", "AGI": "emerald", "INT": "ruby", "WILL": "sapphire", "VIT": "diamond"}
const BOT_MINE_CHANCE := 0.3            # bot sem alvo que passa a BOT_MINE_RANGE m de um veio pronto: chance de minerar
const BOT_MINE_RANGE := 10.0
const BOT_MINE_RETRY_S := 30.0          # s até o bot sortear de novo depois de passar reto por um veio
const LAPIDARY_NPC_ROLE := "lapidary"   # papel do Lapidário (NpcServices, npc_ui)
const LAPIDARY_NEAR := 6.0              # m até o Lapidário para tirar gema
# ---- Pesca/Profissões (design/gdd/profissoes.md §7; ProfessionSystem, FishingSystem, CookingSystem) ----
const PROF_MAX_LEVEL := 100
const PROF_XP_LEVEL_BASE := 40.0     # XP do nível 1 -> 2
const PROF_XP_LEVEL_STEP := 6.0      # + passo × (nível−1)^POW
const PROF_XP_LEVEL_POW := 1.35
const PROF_XP_SCALE_MIN := 0.1       # alvo bem abaixo: quase nada
const PROF_XP_SCALE_MAX := 2.0       # alvo bem acima: dobro
const PROF_XP_FISH := {"common": 10, "uncommon": 16, "rare": 30, "junk": 4, "chest": 24, "legend": 120}
const PROF_XP_COOK := 12             # por prato (× escala pelo nível da receita)
const FISH_NEAR := 3.0               # m: até onde o personagem pode estar da borda do ponto (raio + isso)
const FISH_WAIT_MIN := 4.0           # s até "Fisgou!" (× (1 − bônus da vara))
const FISH_WAIT_MAX := 12.0
const FISH_HOOK_WINDOW := 0.8        # s para apertar F depois do "Fisgou!"
const FISH_NPC_NEAR := 2.0           # m: NPC mais perto que isto vence o F (senão, olhando a água dentro de um ponto, F pesca)
const FISH_LUCK_PER_LEVEL := 0.03    # × peso de incomum/raro por nível de profissão acima do da água (só para cima)
const FISH_LUCK_MAX := 1.5           # teto desse bônus
const FISH_LEGEND_CHANCE := 0.004    # por fisgada, só na água do peixe-lenda do ato e com nível >= o dele
## Varas: [id, nome, nível de pesca, preço, bônus de espera (0..1), sorte extra].
const FISH_RODS := [["rod_t1", "Vara de Bambu", 1, 30, 0.0, 0.0], ["rod_t2", "Vara de Freixo", 15, 400, 0.1, 0.1],
	["rod_t3", "Vara de Teixo Élfico", 30, 2500, 0.2, 0.2], ["rod_t4", "Vara da Maré Antiga", 50, 12000, 0.3, 0.35]]
const FOOD_BUFF_S := 1800.0          # s de jogo (30 min); uma comida por vez, morrer não tira
const FOOD_CD := 6.0                 # s de recarga do atalho depois de comer
const BOT_FISH_CHANCE := 0.15        # por decisão de bot à toa numa cidade com ponto de pesca perto
const BOT_FISH_RANGE := 70.0         # m até o ponto de pesca para o bot ir
const BOT_FISH_CASTS := 6            # lançadas por pausa de pesca
const BOT_FISH_SELL_KEEP := 2        # peixes de cada tipo que o bot guarda; o resto vai ao leilão
const BOT_FISH_AUCTION_MULT := 0.8   # × preço do item no leilão (barato)
## Faixa por ato (índice = ato − 1): nível de Pesca mínimo da água, nível de personagem das receitas do ato.
const FISH_ACT_PROF_LEVEL := [1, 10, 20, 30, 40]
const COOK_CHAR_LEVELS := [1, 30, 45, 50, 55]
const COOK_PROF_LEVELS := [1, 10, 20, 30, 40]   # nível de Culinária para cozinhar os pratos do ato
## Pesos da fisgada por categoria (comum, incomum, raro, lixo, baú afundado); sorte sobe incomum/raro/baú.
const FISH_WEIGHTS := {"common": 60.0, "uncommon": 18.0, "rare": 4.0, "junk": 12.0, "chest": 3.0}
const FISH_PRICES := [[3, 10, 60], [8, 25, 150], [14, 45, 300], [20, 70, 500], [28, 95, 700]]   # [comum, incomum, raro] por ato
const FISH_CHEST_GOLD := [[20, 60], [80, 200], [150, 400], [250, 600], [350, 800]]          # ouro do baú afundado por ato
const FISH_CHEST_POTIONS := ["potion_hp_s", "potion_mp_s"]                        # consumível às vezes no baú
const FISH_CHEST_ITEM_CHANCE := 0.4
## Prato: [a xp%, b ouro%, c xp%, c ouro%, c atk/matk%] por ato.
const FOOD_STATS := [[3.0, 8.0, 4.0, 10.0, 2.0], [4.0, 10.0, 5.0, 12.0, 3.0], [5.0, 12.0, 6.0, 14.0, 4.0], [6.0, 15.0, 8.0, 18.0, 5.0], [7.0, 18.0, 9.0, 21.0, 6.0]]
const FOOD_PRICES := [6, 20, 35, 50, 70]
const FISH_LAVA_ROD_TIER := 3         # lava (Ato V): só a vara de índice >= isto em FISH_RODS (a Maré Antiga)
const BOT_FISH_HOOK_CHANCE := 0.8    # bot pega a fisgada (senão escapa)
# PvP — Arenas (design/gdd/arenas-pvp.md; decisões do usuário 2026-12-11: só no 60, sem escala, Insígnias + loja)
const PVP_NPC_ROLE := "pvp"                  # papel do Mestre da Arena (NpcServices "pvp")
const PVP_MIN_LEVEL := 60                     # a janela da Arena abre neste nível (P2)
const PVP_FORMATS := {"1x1": 1, "2x2": 2, "3x3": 3}     # formato -> jogadores por lado (P1)
const PVP_HP_MULT := 6.0                      # vida máxima de quem luta na arena (decisão do usuário 2026-12-11: lutas de 60-150 s)
const PVP_DMG_MULT := 0.06                    # dano personagem x personagem (P4; calibrado 2026-12-11 com pvp_probe: 0,5 dava lutas de 6-13 s)
const PVP_HEAL_MULT := 0.15                   # cura em quem está na arena (calibrado: 0,4 deixava o Sacerdote invencível no 1x1)
const PVP_FORMAT_MULT := {"1x1": [1.0, 1.0], "2x2": [4.0, 0.3], "3x3": [4.0, 0.3]}     # [dano, cura] x PVP_DMG/HEAL_MULT por formato (2026-12-11: time com curandeiro e tanque parava até o círculo, 260 s)
const PVP_DR := [1.0, 0.5, 0.25, 0.0]         # controle: 1ª cheia, 2ª 50%, 3ª 25%, depois imune (por tipo)
const PVP_DR_RESET_S := 15.0                  # janela/imunidade do retorno decrescente
const ARENA_PVP_PREP_S := 15.0                # portões fechados: buffs e posição
const ARENA_PVP_SHRINK_S := 180.0             # s de luta até o círculo começar a fechar
const ARENA_PVP_SHRINK_DUR_S := 60.0          # o círculo leva isto para chegar ao centro
const PVP_ZONE_PCT := 5.0                     # % da vida máxima por s fora do círculo
const PVP_ZONE_HEAL_MULT := 0.0               # cura recebida fora do círculo (calibração 2026-12-11: sem isto o curandeiro vencia todo 1x1 no círculo)
const ARENA_PVP_POTIONS := 2                  # poções por luta (cada uma)
const ARENA_PVP_STEALTH_REVEAL_S := 150.0     # furtividade cai sozinha a partir daqui
const ARENA_PVP_END_S := 10.0                 # placar na tela antes de voltar
const ARENA_PVP_RADIUS := 18.0                # raio do círculo no começo (mapa provisório)
const PVP_RATING_START := 1500
const PVP_RATING_K := 32.0
const PVP_RATING_TIERS := [[1600, "Bronze"], [1800, "Prata"], [2000, "Ouro"], [2200, "Mestre"], [999999, "Grão-Mestre"]]
const ARENA_PVP_MATCH_SPREAD := 150           # adversário: classificação a até isto da sua
const ARENA_PVP_RIVAL_EVERY := 5              # o rival entra em 1 a cada N lutas
const PVP_COIN_WIN := 30
const PVP_COIN_LOSS := 10
const PVP_COIN_DAILY_FULL := 10               # depois desta luta do dia de jogo, metade (P7)
const PVP_DAY_S := 3600.0                     # "dia de jogo" = 1 h de jogo (relógio da sim)
const PVP_SEASON_H := 20.0                    # temporada em horas de jogo (P6)
const PVP_SEASON_RESET := 0.7                 # no fim: classificação volta 70% para PVP_RATING_START
const PVP_BOT_PULSE_S := 60.0                 # pulso da tabela dos bots (lutas fora da tela)
const PVP_BOT_TABLE := 24                     # bots na tabela
const PVP_INSIGNIA_MAX := 9999
## Loja da Arena (Insígnias): id -> {cost, kind: item|title|mount, item/title/mount, tier (faixa mínima pelo pico da temporada)}
const PVP_SHOP := {
	"potion": {"cost": 4, "kind": "item", "item": "potion_hp_m", "count": 5, "tier": ""},
	"elixir": {"cost": 12, "kind": "item", "item": "elixir_stone", "count": 1, "tier": ""},
	"title_bronze": {"cost": 40, "kind": "title", "title": "Gladiador de Bronze", "tier": "Bronze"},
	"title_silver": {"cost": 80, "kind": "title", "title": "Gladiador de Prata", "tier": "Prata"},
	"title_gold": {"cost": 160, "kind": "title", "title": "Gladiador de Ouro", "tier": "Ouro"},
	"title_master": {"cost": 300, "kind": "title", "title": "Mestre da Arena", "tier": "Mestre"},
	"title_grand": {"cost": 500, "kind": "title", "title": "Grão-Mestre da Arena", "tier": "Grão-Mestre"},
	"mount": {"cost": 600, "kind": "mount", "mount": "arena_steed", "tier": "Prata"}}
const PVP_SEASON_TITLE_TIER := "Ouro"         # fim da temporada: pico nesta faixa ou acima = título da temporada
## Bots no PvP (PvpBrain)
const PVP_BOT_DASH_CC := true                 # guardam o dash para sair do controle
const PVP_BOT_HEALER_HIDE := 6.0              # m do pilar mais perto que o curandeiro procura quando ferido
const PVP_BOT_FOCUS_EVERY := 1.5             # s entre reavaliações do foco do time (PvpBrain.team_focus)
const PVP_BOT_FOCUS_STICK := 0.7             # troca de foco só se o novo valer até isto x o atual (vida)
const PVP_BOT_FOCUS_REACH := 16.0            # m do centro do time: inimigo "ao alcance" para o foco
const PVP_BOT_HEALER_FOCUS := 0.35           # curandeiro inimigo pesa isto x a vida no foco (prioridade)
const PVP_BOT_PEEL_HP := 0.6                 # tanque separa quem aperta o aliado abaixo disto da vida
const PVP_BOT_PEEL_R := 5.0                  # m: inimigo tão perto do aliado ferido = apertando
const PVP_BOT_HEALER_BACK := 4.5             # m atrás do tanque (lado oposto ao time inimigo) onde o curandeiro fica
const PVP_BOT_HEALER_LEASH := 7.0            # m: o curandeiro não sai disto do lugar dele
const PVP_BOT_HEALER_HIDE_HP := 0.5          # curandeiro alvo de alguém abaixo disto da vida vai ao pilar
const PVP_BOT_HIT_WINDOW := 2.0              # s da janela de "levou dano" (alvo de alguém)
const PVP_BOT_HIT_PCT := 0.03                # fração da vida perdida na janela = é o alvo
const PVP_BOT_ZONE_MARGIN := 1.5             # m de folga para dentro da borda do círculo
const PVP_BOT_BLOCK := false                  # guarda reativa dos bots na arena (true = a do PvE; tanques viviam de guarda)

# ---------------------------------------------------------------- Masmorras Temáticas (GDD design/gdd/masmorras-tematicas.md §4/§7)
const THEME_DG_SEAL_WINGS := 2                 # chefes de ala mortos para abrir o Selo do Salão (1-3)
const THEME_DG_BOSS_HP := {"west": 1.0, "east": 1.0, "north": 1.0, "hall": 1.6, "final": 1.8, "secret": 2.3}     # × vida do chefe por vaga (±0,3)
const THEME_DG_LEGEND_REPEAT := 0.08           # chance do lendário do final depois da 1ª vitória (0-0,2)
const THEME_DG_PACKS := 18                     # bandos por masmorra (12-24; o provisório tem 20 vagas)
const THEME_DG_NOTABLE_FROM := 5               # bando a partir do qual entram notáveis (3-8)
const THEME_DG_DIFFICULTIES := ["normal", "heroic"]
const THEME_DG_HEROIC_LEVEL := 60              # Heroica abre com a Normal vencida e este nível
const THEME_DG_HEROIC_PLUS := 3                # lendário do 60 dado na 1ª vitória da Heroica: +N
# progresso (0 entrada .. 1 final) de cada vaga: nível = faixa.x + floor(progresso × (faixa.y − faixa.x)) (§4)
const THEME_DG_PROGRESS := {"hub": 0.0, "west": 0.45, "east": 0.45, "north": 0.45, "hall": 0.75, "ante": 0.9, "final": 1.0, "secret": 1.0}
const THEME_DG_LEVEL_STEP := {"hp": 0.06, "atk": 0.04, "def": 0.03}     # por nível do gradiente: × (1 + passo)^(nível − nível do catálogo)
const THEME_DG_PORTAL_INSET := 14.0            # m para dentro do 1º portal do mapa de entrada (portal provisório)
const THEME_DG_DOOR_NEAR := 8.0                # m do portal em que a janela da porta (dificuldade) é oferecida
const THEME_DG_SIZE := 260.0                   # lado do mapa provisório (m)
# --- Masmorras Temáticas — conteúdo (design/gdd/masmorras-tematicas.md §3.2/§3.4/§3.5/§4; P2 + P4) ---
## Vida do chefe = F2(chefe, nível) × THEME_DG_PARTY_HP[masmorra] no catálogo; a instância (sim) multiplica por THEME_DG_BOSS_HP[vaga] (§4; 5 bots do nível,
## calibrado na boss_probe com --party=5). Conselho: cada membro × THEME_DG_COUNCIL_HP (as 3 vidas somam ~1,35 de um chefe de ala).
const THEME_DG_PARTY_HP := {"frost": 6.5, "ship": 6.5, "library": 8.0, "temple": 6.0, "deep": 9.0}     # boss_probe 2026-12-11, 5 lutas por chefe (ver docs/notes/tdg-content-notes.md)
const THEME_DG_ATK := {"frost": 0.5, "ship": 0.6, "library": 0.6, "temple": 0.5, "deep": 0.6}     # boss_probe 2026-12-11 20 lutas: salão ×1,6 e secreto ×2,3 (curtos); Santuário +vida -ATK (alas 60-80 s, secreto 65%)
const THEME_DG_COUNCIL_HP := 0.45
const THEME_DG_COUNCIL_ATK := 0.45     # cada membro do conselho bate × isto (os três juntos ~1,35 de um chefe de ala)
## XP do chefe = Balance.mob_xp(nível) × isto (alas/salão/final/secreto; §4: chefes = 30% do XP da masmorra)
const THEME_DG_BOSS_XP := {"west": 18.0, "east": 18.0, "north": 18.0, "hall": 24.0, "final": 36.0, "secret": 40.0}
## Fúria por tempo (s de luta): ala 1,5-2,5 min, final/secreto 2,5-4 min (§3.2)
const THEME_DG_BERSERK := {"west": 200.0, "east": 200.0, "north": 200.0, "hall": 230.0, "final": 300.0, "secret": 300.0}
## Bandos: comum e notável (F2 comum/elite × mod). O notável cura os outros (Prece, interrompível) a cada THEME_DG_MEND_CD s.
# leash dos chefes temáticos (m, 40-80). 34 deixava o grupo puxar o chefe móvel para fora no kite (voltava a 100%: boss_probe Rei Sob a Pedra 2026-12-14).
const THEME_DG_BOSS_LEASH := 60.0
const THEME_DG_PACK_XP := {"common": 1.3, "notable": 3.0}     # × XP de monstro do nível (bando comum 1,0-1,6 / notável 2-4)
const THEME_DG_PACK_MODS := {"common": {"hp": 1.4, "atk": 1.1}, "notable": {"hp": 0.9, "atk": 1.0}}
const THEME_DG_MEND_CD := 9.0
const THEME_DG_MEND_STARTUP := 1.2           # s de preparo da Prece (janela para interromper)
## Lacaios (0 XP): F2 bruto do nível × isto
const THEME_DG_ADD_HP := 1.6
const THEME_DG_WARD := 0.6                   # corte de dano no chefe enquanto um lacaio de escudo vive
## Mecânicas (multiplicadores do ATK/MATK do chefe; ilhas e faixas não são esquiváveis: BossSignatures._hit)
const THEME_DG_RING_POWER := 1.6
const THEME_DG_LINE_POWER := 1.8
const THEME_DG_CIRCLE_POWER := 1.3
const THEME_DG_ISLAND_POWER := 2.4
const THEME_DG_ISLAND_R := 2.8
const THEME_DG_ISLAND_DELAY := 3.2
const THEME_DG_ISLAND_EVERY := 22.0
const THEME_DG_CHANNEL_S := 4.0              # canal "interrompa!" (Silêncio, Tempo Congelado)
const THEME_DG_CHANNEL_ATK := 40.0           # +% ATK do chefe se o canal termina
const THEME_DG_CHANNEL_BUFF_S := 12.0
## Heroica do 60 (T3 b): todo monstro vira o eco do 60 (F2 do papel no 60) × os unit_mods dele (PARTY_HP/ATK, conselho, bando) × isto
## (× THEME_DG_BOSS_HP da vaga no chefe); +1 mecânica no final e no secreto (ThemeDungeonsCatalog.BOSS_MODS heroic_skills). Sem fúria por tempo (eco).
const THEME_DG_HEROIC := {"boss_hp": 2.2, "pack_hp": 2.0, "atk": 1.0}     # 2026-12-14 boss_probe --tdg_heroic --lvl=60 --asc, 10 lutas: alas 82-108 s, finais/secretos 156-208 s, todos >= 7/10 (×1,0 dava 64-77 s)
# Heroica: × vida por chefe sobre o THEME_DG_HEROIC (0,6-1,2; padrão 1). Rei Sob a Pedra: grupos de pouco dano não fechavam (4/10, sem mortes; com 0,72: 9/10 em 210 s, 2026-12-14).
const THEME_DG_HEROIC_BOSS_HP := {"tdg_deep_secret": 0.72}
## Prêmio do secreto (§3.5): tingimento "Barco-Espectro" (Viúva de Breu) = cor nova na montaria `THEME_DG_DYE_KIND`
const THEME_DG_DYE_KIND := "horse"
const THEME_DG_DYE_INDEX := 6                # índice em MOUNT_DYES[THEME_DG_DYE_KIND] (cosmético "dye:horse:6")
const THEME_DG_DYE_COLOR := Color(0.36, 0.46, 0.5)     # verde-cinza de casco velho, brilho de espectro no modelo
