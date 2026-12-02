class_name Asc60Catalog
extends RefCounted
## Ato V — ascensão 46-60: passivos de COMPORTAMENTO (production/act5-ascension-60-behaviours.md, aprovado 2026-12-03).
## Por build 3 passivos em cadeia (Balance.ASC5_LEVELS / ASC5_BUILD_COST) e por classe 3 gerais (ASC5_GENERAL_LEVEL / _COST).
## Comprados com pontos na teia de ascensão (AscensionCatalog._class_web pendura cada linha no fim do ramo); regras em AscBehaviours.
## Ids `<classe>_a5_<nome>` (na teia `<classe>_a_x_<classe>_a5_<nome>`). Números SÓ em Balance.ASC5_*.
##
## Ganchos de cada passivo (pelo menos um; nenhum é só de atributo):
##   ct:   {"skill_mods": {skill: mod}}  — como os talentos de classe (N1: ClassTalentSystem.refresh junta)
##   fx:   [gatilho]                     — formato PieceEffects on_trigger (N2): on block|dodge|kill|kill:<skill>|ambush|cast:<id>|hit:<id>,
##                                          do [...], icd, max_hits, when (condição N3)
##   cond: [{"when": cond, "skill": id, "mod": skill_mod, "mp_mult": x}] — mods que só valem com a condição (N3)
##   auto: {"skill", "when", "every" | "uses_cd", "at": self|foe|ally_low, "power"} — lançamento automático (N4)
##   minion_save: {...} (N9) · flag: regra pequena num sistema de classe (ProgressionSystem.asc_flag)
## Condições (AscBehaviours.cond): hp_below, mp_above, ally_below, allies_below, buff, form, still_s, foes_on_me, foe_off_me,
##   cast_within; no alvo t_rooted, t_dots, t_sunder_full, t_behind.

const HOOK_KEYS := ["ct", "fx", "cond", "auto", "minion_save", "flag"]

static var _cache: Dictionary = {}

## Passivos da classe (dicionários prontos: id, name, branch, level, cost, desc + ganchos).
static func of(cid: String) -> Array:
	if _cache.is_empty():
		_cache = _build()
	return _cache.get(cid, [])

## Todos os passivos ({classe: [..]}).
static func all() -> Dictionary:
	if _cache.is_empty():
		_cache = _build()
	return _cache

## Linha da build (idx 0/1/2 = 50/55/60) ou geral (branch "").
static func _p(cid: String, nm: String, name: String, branch: String, idx: int, desc: String, hooks: Dictionary) -> Dictionary:
	var gen := branch == ""
	var out := {"id": "%s_a5_%s" % [cid, nm], "name": name, "branch": branch, "a5": true,
		"level": Balance.ASC5_GENERAL_LEVEL if gen else int(Balance.ASC5_LEVELS[idx]),
		"cost": Balance.ASC5_GENERAL_COST if gen else int(Balance.ASC5_BUILD_COST[idx]), "desc": desc}
	out.merge(hooks)
	return out

static func _pct(f: float) -> int:
	return roundi(f * 100.0)

static func _fx(on: String, acts: Array, extra: Dictionary = {}) -> Array:
	var d := {"on": on, "do": acts}
	d.merge(extra)
	return [d]

static func _mods(sid: String, mod: Dictionary) -> Dictionary:
	return {"skill_mods": {sid: mod}}

static func _dot_of(sid: String) -> Dictionary:
	var s: SkillDef = GameData.skills.get(sid) if GameData.skills.has(sid) else null
	return (s.effects.get("dot", {}) as Dictionary).duplicate() if s else {}

static func _build() -> Dictionary:
	var B := Balance
	var n: Dictionary = {}
	# --- Paladino ---------------------------------------------------------------------------------------------------
	var c := "paladin"
	n[c] = [
		_p(c, "swift_grace", "Graça Ligeira", "", 0, "Abaixo de %d%% da vida, Imposição de Mãos sai sem preparo e sem MP." % _pct(B.ASC5_PAL_SWIFT_GRACE["below"]),
			{"cond": [{"when": {"hp_below": B.ASC5_PAL_SWIFT_GRACE["below"]}, "skill": "pal_lay_hands", "mod": {"set": {"startup": B.ASC5_PAL_SWIFT_GRACE["startup"]}}, "mp_mult": B.ASC5_PAL_SWIFT_GRACE["mp_mult"]}]}),
		_p(c, "vigil_hands", "Mãos Vigilantes", "", 0, "Você ou um aliado a %d m abaixo de %d%% da vida e a Imposição de Mãos pronta: ela se lança sozinha nele (gasta a recarga)." % [B.ASC5_PAL_VIGIL_HANDS["radius"], _pct(B.ASC5_PAL_VIGIL_HANDS["below"])],
			{"auto": {"skill": "pal_lay_hands", "uses_cd": true, "at": "ally_low", "power": 100.0, "when": {"ally_below": {"below": B.ASC5_PAL_VIGIL_HANDS["below"], "radius": B.ASC5_PAL_VIGIL_HANDS["radius"], "self": true}}}}),
		_p(c, "marked_verdict", "Sentença Marcada", "", 0, "Golpe Sagrado que acerta deixa o alvo Sentenciado: +%d%% de dano recebido por %d s (1 vez a cada %d s)." % [B.ASC5_PAL_MARKED_VERDICT["pct"], B.ASC5_PAL_MARKED_VERDICT["time"], B.ASC5_PAL_MARKED_VERDICT["icd"]],
			{"fx": _fx("hit:pal_holy_strike", [{"do": "curse", "pct": B.ASC5_PAL_MARKED_VERDICT["pct"], "time": B.ASC5_PAL_MARKED_VERDICT["time"]}], {"icd": B.ASC5_PAL_MARKED_VERDICT["icd"]})}),
		_p(c, "taunting_throw", "Escudo Jurado", "guardiao", 0, "Cada inimigo em que o Escudo Ricochete bate dá 1 carga de Juramento.",
			{"fx": _fx("hit:pal_shield_throw", [{"do": "gain", "what": "oath", "n": 1}], {"max_hits": 5})}),
		_p(c, "wall_answer", "Muralha que Responde", "guardiao", 1, "Bloquear com a Muralha de Escudo ativa solta um Golpe de Égide de graça (%d%%; 1 a cada %d s)." % [B.ASC5_PAL_WALL_ANSWER["power"], B.ASC5_PAL_WALL_ANSWER["icd"]],
			{"fx": _fx("block", [{"do": "cast", "skill": "pal_aegis_slam", "at": "target", "power": B.ASC5_PAL_WALL_ANSWER["power"]}], {"icd": B.ASC5_PAL_WALL_ANSWER["icd"], "when": {"buff": "shield_wall"}})}),
		_p(c, "bastion_call", "Chamado do Bastião", "guardiao", 2, "Com a Aura do Bastião ligada e um inimigo a %d m mirando outro aliado, Provocar sai sozinho (de graça; 1 a cada %d s)." % [B.ASC5_PAL_BASTION_CALL["radius"], B.ASC5_PAL_BASTION_CALL["every"]],
			{"auto": {"skill": "pal_taunt", "every": B.ASC5_PAL_BASTION_CALL["every"], "at": "self", "power": 100.0, "when": {"buff": "bastion_aura", "foe_off_me": B.ASC5_PAL_BASTION_CALL["radius"]}}}),
		_p(c, "wave_chain", "Golpe que Ondula", "cruzado", 0, "Golpe do Cruzado que acerta solta uma Onda Sagrada de graça (%d%%; uma por lançamento)." % B.ASC5_PAL_WAVE_CHAIN["power"],
			{"fx": _fx("hit:pal_crusader_strike", [{"do": "cast", "skill": "pal_holy_wave", "at": "target", "power": B.ASC5_PAL_WAVE_CHAIN["power"]}], {"max_hits": 1})}),
		_p(c, "lunge_chain", "Estocada Encadeada", "cruzado", 1, "Estocada Sagrada que mata volta na hora (1 vez a cada %d s)." % B.ASC5_PAL_LUNGE_CHAIN["icd"],
			{"fx": _fx("kill:pal_lunge", [{"do": "cd_reset", "skill": "pal_lunge"}], {"icd": B.ASC5_PAL_LUNGE_CHAIN["icd"]})}),
		_p(c, "steady_valor", "Valor Inabalável", "cruzado", 2, "Com o Valor ativo você não é atordoado, preso nem puxado.",
			{"flag": "a5_steady_valor"}),
		_p(c, "bouncing_wrath", "Martelo Errante", "templario", 0, "Martelo da Ira ricocheteia no inimigo mais perto a 4 m (%d%% do dano)." % B.ASC5_PAL_BOUNCING_WRATH["pct"],
			{"fx": _fx("hit:pal_wrath_hammer", [{"do": "ricochet", "pct": B.ASC5_PAL_BOUNCING_WRATH["pct"]}])}),
		_p(c, "dawn_ground", "Alvorada que Fica", "templario", 1, "Coluna da Alvorada deixa o chão aceso %d s: pulsa luz nos inimigos e cura os aliados." % B.ASC5_PAL_DAWN_GROUND["time"],
			{"ct": _mods("pal_dawn_pillar", {"effects": {"zone": {"id": "a5_dawn", "duration": B.ASC5_PAL_DAWN_GROUND["time"], "pulse": B.ASC5_PAL_DAWN_GROUND["pulse"], "foe_power": B.ASC5_PAL_DAWN_GROUND["power"], "ally_heal": B.ASC5_PAL_DAWN_GROUND["heal"]}}})}),
		_p(c, "falling_wrath", "Ira que Desce", "templario", 2, "Durante a Ira Vingadora, um Martelo dos Justos cai sozinho no inimigo mais perto a cada %d s (%d%%)." % [B.ASC5_PAL_FALLING_WRATH["every"], B.ASC5_PAL_FALLING_WRATH["power"]],
			{"auto": {"skill": "pal_righteous_hammer", "every": B.ASC5_PAL_FALLING_WRATH["every"], "at": "foe", "power": B.ASC5_PAL_FALLING_WRATH["power"], "when": {"buff": "avenging_wrath"}}}),
	]
	# --- Berserker --------------------------------------------------------------------------------------------------
	c = "berserker"
	n[c] = [
		_p(c, "last_fury", "Fúria Derradeira", "", 0, "Abaixo de %d%% da vida e com a Fúria pronta, ela se lança sozinha (gasta a recarga)." % _pct(B.ASC5_BER_LAST_FURY["below"]),
			{"auto": {"skill": "ber_fury", "uses_cd": true, "at": "self", "power": 100.0, "when": {"hp_below": B.ASC5_BER_LAST_FURY["below"]}}}),
		_p(c, "landing_cleave", "Queda Rachada", "", 0, "Salto Selvagem solta um Rachar de graça onde você cai (%d%%)." % B.ASC5_BER_LANDING_CLEAVE["power"],
			{"fx": _fx("cast:ber_leap", [{"do": "cast", "skill": "ber_cleave", "at": "self", "power": B.ASC5_BER_LANDING_CLEAVE["power"]}])}),
		_p(c, "cleave_wings", "Rachar que Impulsiona", "", 0, "Cada inimigo que o Rachar acerta tira %d s da recarga do Salto Selvagem (até %d)." % [B.ASC5_BER_CLEAVE_WINGS["s"], B.ASC5_BER_CLEAVE_WINGS["max_hits"]],
			{"fx": _fx("hit:ber_cleave", [{"do": "cd_cut", "skill": "ber_leap", "s": B.ASC5_BER_CLEAVE_WINGS["s"]}], {"max_hits": B.ASC5_BER_CLEAVE_WINGS["max_hits"]})}),
		_p(c, "bouncing_axe", "Machado Ricocheteante", "carniceiro", 0, "Arremesso Brutal ricocheteia em mais um inimigo (%d%% do dano)." % _pct(B.ASC5_BER_BOUNCING_AXE["power"]),
			{"ct": _mods("ber_throw_axe", {"effects": {"bounce": {"count": B.ASC5_BER_BOUNCING_AXE["count"], "radius": 6.0, "falloff": B.ASC5_BER_BOUNCING_AXE["power"], "taunt": 0.0, "back": false}}})}),
		_p(c, "red_trail", "Rastro Rubro", "carniceiro", 1, "Investida de Lâminas põe o sangramento do Dilacerar em todos que atravessa.",
			{"ct": _mods("ber_blade_rush", {"effects": {"dot": _dot_of("ber_rend")}})}),
		_p(c, "storm_feeds", "Tempestade que Come", "carniceiro", 2, "Cada abate da Tempestade de Lâminas estica a sua Fúria ativa em %d s (até +%d s)." % [B.ASC5_BER_STORM_FEEDS["s"], B.ASC5_BER_STORM_FEEDS["cap"]],
			{"fx": _fx("kill:ber_bladestorm", [{"do": "extend", "buff": "fury", "s": B.ASC5_BER_STORM_FEEDS["s"], "cap": B.ASC5_BER_STORM_FEEDS["cap"]}])}),
		_p(c, "running_crack", "Rachadura que Corre", "executor", 0, "Racha-Terra põe %d carga de rachadura em cada inimigo atingido." % B.ASC5_BER_RUNNING_CRACK["add"],
			{"ct": _mods("ber_earthsplitter", {"effects": {"sunder": B.SUNDER.merged({"add": B.ASC5_BER_RUNNING_CRACK["add"]}, true)}})}),
		_p(c, "full_crack", "Rachadura Cheia", "executor", 1, "Fender Armadura em alvo com a rachadura cheia zera a recarga do Golpe Avassalador (1 vez a cada %d s)." % B.ASC5_BER_FULL_CRACK["icd"],
			{"fx": _fx("hit:ber_sunder", [{"do": "cd_reset", "skill": "ber_overhead"}], {"icd": B.ASC5_BER_FULL_CRACK["icd"], "when": {"t_sunder_full": true}})}),
		_p(c, "rolling_heads", "Cabeças Rolam", "executor", 2, "Decapitar que mata lança outro de graça (%d%%) no inimigo mais perto a %d m." % [B.ASC5_BER_ROLLING_HEADS["power"], B.ASC5_BER_ROLLING_HEADS["radius"]],
			{"fx": _fx("kill:ber_decapitate", [{"do": "cast", "skill": "ber_decapitate", "at": "near_t", "radius": B.ASC5_BER_ROLLING_HEADS["radius"], "power": B.ASC5_BER_ROLLING_HEADS["power"]}])}),
		_p(c, "tiger_slip", "Bote Esquivo", "punhos", 0, "Depois do Bote do Tigre, o próximo golpe direto em %.1f s é esquivado (dá Fúria do Punho e contra-ataque)." % B.ASC5_BER_TIGER_SLIP["time"],
			{"ct": _mods("ber_tiger_pounce", {"effects": {"buff": {"id": "a5_tiger_slip", "duration": B.ASC5_BER_TIGER_SLIP["time"]}}})}),
		_p(c, "stance_burst", "Postura que Explode", "punhos", 1, "Esquivar na Postura do Contra-Golpe solta uma Onda de Choque de graça (%d%%; 1 a cada %d s)." % [B.ASC5_BER_STANCE_BURST["power"], B.ASC5_BER_STANCE_BURST["icd"]],
			{"fx": _fx("dodge", [{"do": "cast", "skill": "ber_shockwave", "at": "target", "power": B.ASC5_BER_STANCE_BURST["power"]}], {"icd": B.ASC5_BER_STANCE_BURST["icd"], "when": {"buff": "counter_stance"}})}),
		_p(c, "hundred_pull", "Cem Punhos que Puxam", "punhos", 2, "Cem Punhos puxa para você os inimigos que acerta (chefe não).",
			{"ct": _mods("ber_hundred_fists", {"effects": {"pull": {"gap": 0.3}}})}),
	]
	# --- Bispo ------------------------------------------------------------------------------------------------------
	c = "bishop"
	n[c] = [
		_p(c, "urgent_heal", "Cura Urgente", "", 0, "Com um aliado a %d m abaixo de %d%% da vida, Curar sai sem preparo." % [B.ASC5_BIS_URGENT_HEAL["radius"], _pct(B.ASC5_BIS_URGENT_HEAL["below"])],
			{"cond": [{"when": {"ally_below": {"below": B.ASC5_BIS_URGENT_HEAL["below"], "radius": B.ASC5_BIS_URGENT_HEAL["radius"], "self": true}}, "skill": "bis_heal", "mod": {"set": {"startup": 0.0}}}]}),
		_p(c, "wandering_renew", "Renovar Errante", "", 0, "A cada %d s Renovar sai sozinho (%d%%) no aliado mais ferido a 15 m." % [B.ASC5_BIS_WANDERING_RENEW["every"], B.ASC5_BIS_WANDERING_RENEW["power"]],
			{"auto": {"skill": "bis_renew", "every": B.ASC5_BIS_WANDERING_RENEW["every"], "at": "ally_low", "power": B.ASC5_BIS_WANDERING_RENEW["power"], "when": {"ally_below": {"below": B.ASC5_BIS_WANDERING_RENEW["below"], "radius": B.ASC5_ALLY_RANGE, "self": true}}}}),
		_p(c, "cleansing_nova", "Nova Purificadora", "", 0, "Nova Sagrada tira 1 efeito ruim do aliado mais ferido por perto (1 vez a cada %d s)." % B.ASC5_BIS_CLEANSING_NOVA["icd"],
			{"fx": _fx("cast:bis_holy_nova", [{"do": "cleanse"}], {"icd": B.ASC5_BIS_CLEANSING_NOVA["icd"]})}),
		_p(c, "angel_cover", "Anjo que Cobre", "sacerdote", 0, "O Anjo Guardião põe um escudo sozinho em quem cair abaixo de %d%% da vida (1 a cada %d s)." % [_pct(B.ASC5_BIS_ANGEL_COVER["below"]), B.ASC5_BIS_ANGEL_COVER["icd"]],
			{"flag": "a5_angel_cover"}),
		_p(c, "called_miracle", "Milagre Chamado", "sacerdote", 1, "Com %d+ aliados a %d m abaixo de %d%% da vida, o Milagre se lança sozinho (gasta a recarga)." % [B.ASC5_BIS_CALLED_MIRACLE["n"], B.ASC5_BIS_CALLED_MIRACLE["radius"], _pct(B.ASC5_BIS_CALLED_MIRACLE["below"])],
			{"auto": {"skill": "bis_miracle", "uses_cd": true, "at": "self", "power": 100.0, "when": {"allies_below": {"n": B.ASC5_BIS_CALLED_MIRACLE["n"], "below": B.ASC5_BIS_CALLED_MIRACLE["below"], "radius": B.ASC5_BIS_CALLED_MIRACLE["radius"]}}}}),
		_p(c, "mend_ground", "Remendo que Fica", "sacerdote", 2, "Remendo Sagrado deixa o chão aceso %d s: cura quem está dentro a cada %d s." % [B.ASC5_BIS_MEND_GROUND["time"], B.ASC5_BIS_MEND_GROUND["pulse"]],
			{"ct": _mods("bis_mend", {"effects": {"zone": {"id": "a5_mend", "duration": B.ASC5_BIS_MEND_GROUND["time"], "pulse": B.ASC5_BIS_MEND_GROUND["pulse"], "ally_heal": B.ASC5_BIS_MEND_GROUND["power"]}}})}),
		_p(c, "absolving_hammer", "Martelo que Absolve", "inquisidor", 0, "Martelo de Luz cura o aliado mais ferido em %d%% do dano." % _pct(B.ASC5_BIS_ABSOLVING_HAMMER["pct"]),
			{"ct": _mods("bis_hammer", {"effects": {"mend_pct_of_dmg": B.ASC5_BIS_ABSOLVING_HAMMER["pct"]}})}),
		_p(c, "exorcism_chain", "Exorcismo em Cadeia", "inquisidor", 1, "Exorcismo que mata lança outro de graça (%d%%) no inimigo mais perto a %d m." % [B.ASC5_BIS_EXORCISM_CHAIN["power"], B.ASC5_BIS_EXORCISM_CHAIN["radius"]],
			{"fx": _fx("kill:bis_exorcism", [{"do": "cast", "skill": "bis_exorcism", "at": "near_t", "radius": B.ASC5_BIS_EXORCISM_CHAIN["radius"], "power": B.ASC5_BIS_EXORCISM_CHAIN["power"]}])}),
		_p(c, "judged_fire", "Julgamento que Consome", "inquisidor", 2, "Julgamento consome o Condenar no alvo e causa na hora o que faltava (+%d%%)." % B.ASC5_BIS_JUDGED_FIRE["bonus"],
			{"ct": _mods("bis_judgement", {"effects": {"combust": {"kind": "skill", "skill": "bis_condemn", "detonate": 1.0 + B.ASC5_BIS_JUDGED_FIRE["bonus"] / 100.0}}})}),
		_p(c, "leap_shelter", "Salto Abrigo", "batalha", 0, "Salto da Fé dá um escudo de %d%% da vida a você e aos aliados por perto." % B.ASC5_BIS_LEAP_SHELTER["pct"],
			{"fx": _fx("cast:bis_faith_leap", [{"do": "barrier", "pct": B.ASC5_BIS_LEAP_SHELTER["pct"]}])}),
		_p(c, "hymn_guard", "Hino que Protege", "batalha", 1, "Com o Hino de Batalha ativo, cada bloqueio cura você e os aliados por perto em %d%% (1 a cada %.1f s)." % [B.ASC5_BIS_HYMN_GUARD["pct"], B.ASC5_BIS_HYMN_GUARD["icd"]],
			{"fx": _fx("block", [{"do": "heal_allies", "pct": B.ASC5_BIS_HYMN_GUARD["pct"]}], {"icd": B.ASC5_BIS_HYMN_GUARD["icd"], "when": {"buff": "battle_hymn"}})}),
		_p(c, "divine_reset", "Martelo que Reabre", "batalha", 2, "Martelo Divino zera a recarga do Castigo do Escudo e da Martelada da Fé.",
			{"fx": _fx("cast:bis_divine_hammer", [{"do": "cd_reset", "skill": "bis_shield_smite"}, {"do": "cd_reset", "skill": "bis_holy_blow"}])}),
	]
	# --- Druida -----------------------------------------------------------------------------------------------------
	c = "druid"
	var bloom: Array = []
	for f in ["dru_bear_form", "dru_wolf_form", "dru_ent_form", "dru_alpha_form", "dru_bird_form"]:
		bloom.append({"on": "cast:" + f, "do": [{"do": "cast", "skill": "dru_regrowth", "at": "self", "power": 100.0}], "icd": B.ASC5_DRU_SHIFT_BLOOM["icd"]})
	n[c] = [
		_p(c, "shift_bloom", "Muda que Floresce", "", 0, "Entrar ou sair de uma forma lança Rebrotar de graça em você (1 vez a cada %d s)." % B.ASC5_DRU_SHIFT_BLOOM["icd"], {"fx": bloom}),
		_p(c, "thorn_snare", "Espinho que Prende", "", 0, "Espinhos prendem quem acertam por %.1f s (o chefe resiste)." % B.ASC5_DRU_THORN_SNARE["root"],
			{"ct": _mods("dru_thorns", {"effects": {"root": {"duration": B.ASC5_DRU_THORN_SNARE["root"]}}})}),
		_p(c, "root_spread", "Raiz que Alastra", "", 0, "Enraizar em alvo já preso lança outro de graça no inimigo mais perto a %d m (1 vez a cada %d s)." % [B.ASC5_DRU_ROOT_SPREAD["radius"], B.ASC5_DRU_ROOT_SPREAD["icd"]],
			{"fx": _fx("hit:dru_entangle", [{"do": "cast", "skill": "dru_entangle", "at": "near_t", "radius": B.ASC5_DRU_ROOT_SPREAD["radius"], "power": 100.0}], {"icd": B.ASC5_DRU_ROOT_SPREAD["icd"], "when": {"t_rooted": true}})}),
		_p(c, "oak_thorns", "Carvalho com Espinhos", "guardiao_verde", 0, "Com a Pele de Carvalho ativa, %d%% do dano corpo a corpo recebido volta para quem bateu." % B.ASC5_DRU_OAK_THORNS["thorns"],
			{"ct": _mods("dru_oak_skin", {"add": {"buff": {"thorns": B.ASC5_DRU_OAK_THORNS["thorns"]}}})}),
		_p(c, "stampede_taunt", "Estouro Provocador", "guardiao_verde", 1, "Estouro provoca por %d s todo inimigo que atravessa." % B.ASC5_DRU_STAMPEDE_TAUNT["taunt"],
			{"ct": _mods("dru_stampede", {"effects": {"provoke": {"duration": B.ASC5_DRU_STAMPEDE_TAUNT["taunt"]}}})}),
		_p(c, "mountain_wakes", "Montanha Desperta", "guardiao_verde", 2, "Com %d+ inimigos te mirando a %d m, a Fúria da Montanha se lança sozinha (gasta a recarga)." % [B.ASC5_DRU_MOUNTAIN_WAKES["n"], B.ASC5_DRU_MOUNTAIN_WAKES["radius"]],
			{"auto": {"skill": "dru_mountain", "uses_cd": true, "at": "self", "power": 100.0, "when": {"foes_on_me": {"n": B.ASC5_DRU_MOUNTAIN_WAKES["n"], "radius": B.ASC5_DRU_MOUNTAIN_WAKES["radius"]}}}}),
		_p(c, "open_claws", "Garras que Abrem", "fera", 0, "Garras em alvo sangrando por você esticam o sangramento %d s (até %d s)." % [B.ASC5_DRU_OPEN_CLAWS["s"], B.ASC5_DRU_OPEN_CLAWS["cap"]],
			{"ct": _mods("dru_claw", {"effects": {"wound_extend": {"add": B.ASC5_DRU_OPEN_CLAWS["s"], "cap": B.ASC5_DRU_OPEN_CLAWS["cap"]}}})}),
		_p(c, "frenzy_wolf", "Frenesi da Matilha", "fera", 1, "Frenesi chama %d Lobo Espiritual por %d s." % [B.ASC5_DRU_FRENZY_WOLF["count"], B.ASC5_DRU_FRENZY_WOLF["time"]],
			{"fx": _fx("cast:dru_frenzy", [{"do": "summon", "monster": "spirit_wolf", "n": B.ASC5_DRU_FRENZY_WOLF["count"], "time": B.ASC5_DRU_FRENZY_WOLF["time"]}])}),
		_p(c, "rampage_hops", "Fúria que Salta", "fera", 2, "Fúria Selvagem salta de inimigo em inimigo (%d saltos a %d m), um golpe em cada." % [B.ASC5_DRU_RAMPAGE_HOPS["hops"], B.ASC5_DRU_RAMPAGE_HOPS["radius"]],
			{"ct": _mods("dru_rampage", {"effects": {"hop_strikes": {"count": B.ASC5_DRU_RAMPAGE_HOPS["hops"], "every": 0.2, "radius": B.ASC5_DRU_RAMPAGE_HOPS["radius"]}}})}),
		_p(c, "swarm_hops", "Enxame que Muda", "xama", 0, "Quando o Enxame acaba ou o alvo morre, os insetos passam para %d inimigos a %d m." % [B.ASC5_DRU_SWARM_HOPS["targets"], B.ASC5_DRU_SWARM_HOPS["radius"]],
			{"ct": _mods("dru_swarm", {"effects": {"seed": {"delay": float(_dot_of("dru_swarm").get("duration", 5.0)), "radius": B.ASC5_DRU_SWARM_HOPS["radius"], "power": 0.0, "max_targets": B.ASC5_DRU_SWARM_HOPS["targets"] + 1, "spread_dot": true}}})}),
		_p(c, "grove_answer", "Bosque que Responde", "xama", 1, "A cada %d s Rebrotar sai sozinho (%d%%) no aliado mais ferido abaixo de %d%% da vida a 15 m." % [B.ASC5_DRU_GROVE_ANSWER["every"], B.ASC5_DRU_GROVE_ANSWER["power"], _pct(B.ASC5_DRU_GROVE_ANSWER["below"])],
			{"auto": {"skill": "dru_regrowth", "every": B.ASC5_DRU_GROVE_ANSWER["every"], "at": "ally_low", "power": B.ASC5_DRU_GROVE_ANSWER["power"], "when": {"ally_below": {"below": B.ASC5_DRU_GROVE_ANSWER["below"], "radius": B.ASC5_ALLY_RANGE, "self": true}}}}),
		_p(c, "bird_quick", "Asas Ligeiras", "xama", 2, "Na forma de Pássaro Arcano, Chuva Estelar e Ciclone saem sem preparo.",
			{"cond": [{"when": {"form": "bird"}, "skill": "dru_starfall", "mod": {"set": {"startup": B.ASC5_DRU_BIRD_QUICK["startup"]}}},
				{"when": {"form": "bird"}, "skill": "dru_cyclone", "mod": {"set": {"startup": B.ASC5_DRU_BIRD_QUICK["startup"]}}}]}),
	]
	# --- Ranger -----------------------------------------------------------------------------------------------------
	c = "ranger"
	n[c] = [
		_p(c, "anchor_retreat", "Recuo Ancorado", "", 0, "Recuar dispara uma Flecha Âncora de graça (%d%%) no inimigo mais perto a %d m." % [B.ASC5_RAN_ANCHOR_RETREAT["power"], B.ASC5_RAN_ANCHOR_RETREAT["radius"]],
			{"fx": _fx("cast:ran_disengage", [{"do": "cast", "skill": "ran_anchor", "at": "foe", "radius": B.ASC5_RAN_ANCHOR_RETREAT["radius"], "power": B.ASC5_RAN_ANCHOR_RETREAT["power"]}])}),
		_p(c, "quick_dressing", "Curativo Rápido", "", 0, "Abaixo de %d%% da vida e com o Curativo de Campo pronto, ele sai sozinho (gasta a recarga)." % _pct(B.ASC5_RAN_QUICK_DRESSING["below"]),
			{"auto": {"skill": "ran_field_dressing", "uses_cd": true, "at": "self", "power": 100.0, "when": {"hp_below": B.ASC5_RAN_QUICK_DRESSING["below"]}}}),
		_p(c, "planted_shot", "Tiro Plantado", "", 0, "Parado há %d s, o Tiro Poderoso atravessa todos na linha." % B.ASC5_RAN_PLANTED_SHOT["still_s"],
			{"cond": [{"when": {"still_s": B.ASC5_RAN_PLANTED_SHOT["still_s"]}, "skill": "ran_power_shot", "mod": {"set": {"projectile_pierce": true}}}]}),
		_p(c, "frost_field", "Chão Gélido", "cacador", 0, "Flecha Gélida deixa o chão gelado %d s em volta do alvo (retarda %d%%)." % [B.ASC5_RAN_FROST_FIELD["time"], B.ASC5_RAN_FROST_FIELD["slow"]],
			{"fx": _fx("hit:ran_frost_arrow", [{"do": "zone", "skill": "ran_frost_arrow", "radius": B.ASC5_RAN_FROST_FIELD["radius"], "zone": {"id": "a5_frost_field", "duration": B.ASC5_RAN_FROST_FIELD["time"], "pulse": 1.0, "foe_slow": B.ASC5_RAN_FROST_FIELD["slow"]}}], {"max_hits": 1})}),
		_p(c, "net_volley", "Rede e Saraivada", "cacador", 1, "Rede solta uma Saraivada de graça (%d%%) no inimigo mais perto." % B.ASC5_RAN_NET_VOLLEY["power"],
			{"fx": _fx("cast:ran_net", [{"do": "cast", "skill": "ran_volley", "at": "foe", "power": B.ASC5_RAN_NET_VOLLEY["power"]}])}),
		_p(c, "paired_hunt", "Caça em Par", "cacador", 2, "O mergulho do falcão manda o lince dar o Ataque da Fera no mesmo alvo (%d%%; 1 a cada %d s)." % [B.ASC5_RAN_PAIRED_HUNT["power"], B.ASC5_RAN_PAIRED_HUNT["icd"]],
			{"flag": "a5_paired_hunt"}),
		_p(c, "chain_mines", "Minas em Cadeia", "atirador", 0, "Mina Explosiva que explode detona as suas outras armadilhas a %d m (cada uma com o efeito dela)." % B.ASC5_RAN_CHAIN_MINES["radius"],
			{"flag": "a5_chain_mines"}),
		_p(c, "spotter_turret", "Torreta Observadora", "atirador", 1, "A torreta põe Foco Mortal no alvo dela a cada %d s." % B.ASC5_RAN_SPOTTER_TURRET["every"],
			{"flag": "a5_spotter_turret"}),
		_p(c, "unblinking", "Olho que Não Pisca", "atirador", 2, "Com o Olho de Águia, Tiro na Cabeça sai sem preparo e cada acerto tira %d s da recarga dele." % B.ASC5_RAN_UNBLINKING["s"],
			{"cond": [{"when": {"buff": "deadeye"}, "skill": "ran_headshot", "mod": {"set": {"startup": B.ASC5_RAN_UNBLINKING["startup"]}}}],
			 "fx": _fx("hit:ran_headshot", [{"do": "cd_cut", "skill": "ran_headshot", "s": B.ASC5_RAN_UNBLINKING["s"]}], {"when": {"buff": "deadeye"}})}),
		_p(c, "pinning_javelin", "Dardo que Prega", "lanceiro", 0, "Dardo de Caça prende o alvo %.1f s." % B.ASC5_RAN_PINNING_JAVELIN["root"],
			{"ct": _mods("ran_javelin", {"effects": {"root": {"duration": B.ASC5_RAN_PINNING_JAVELIN["root"]}}})}),
		_p(c, "impale_drag", "Empalar e Arrastar", "lanceiro", 1, "Empalar puxa o alvo até você (chefe não).",
			{"ct": _mods("ran_impale", {"effects": {"pull": {"gap": B.ASC5_RAN_IMPALE_DRAG["gap"]}}})}),
		_p(c, "landing_shout", "Pouso Bradado", "lanceiro", 2, "Salto Dracônico, ao pousar, renova o seu Brado ativo e repete o pulso dele no grupo.",
			{"flag": "a5_landing_shout"}),
	]
	# --- Assassino --------------------------------------------------------------------------------------------------
	c = "assassin"
	n[c] = [
		_p(c, "back_step", "Volta às Sombras", "", 0, "Apunhalar pelas costas zera a recarga do Passo das Sombras (1 vez a cada %d s)." % B.ASC5_ASS_BACK_STEP["icd"],
			{"fx": _fx("hit:ass_backstab", [{"do": "cd_reset", "skill": "ass_shadowstep"}], {"icd": B.ASC5_ASS_BACK_STEP["icd"], "when": {"t_behind": true}})}),
		_p(c, "shadow_parry", "Sombra Vigia", "", 0, "Com o clone da Sombra Gêmea vivo, o 1º golpe direto em você vai para o clone (0 de dano; 1 por clone).",
			{"flag": "a5_shadow_parry"}),
		_p(c, "last_shadow", "Última Sombra", "", 0, "Abaixo de %d%% da vida e com o Passo das Sombras pronto, ele sai sozinho para o inimigo mais perto e você fica furtivo %.1f s." % [_pct(B.ASC5_ASS_LAST_SHADOW["below"]), B.ASC5_ASS_LAST_SHADOW["stealth"]],
			{"auto": {"skill": "ass_shadowstep", "uses_cd": true, "at": "foe", "power": 100.0, "stealth": B.ASC5_ASS_LAST_SHADOW["stealth"], "when": {"hp_below": B.ASC5_ASS_LAST_SHADOW["below"]}}}),
		_p(c, "poison_fan", "Leque Envenenado", "laminas", 0, "Leque de Facas põe o veneno da Lâmina Venenosa em cada alvo.",
			{"ct": _mods("ass_fan", {"effects": {"dot": _dot_of("ass_poison")}})}),
		_p(c, "evis_spread", "Eviscerar que Espalha", "laminas", 1, "Eviscerar que consome %d+ venenos põe %d venenos novos em cada inimigo a %d m." % [B.ASC5_ASS_EVIS_SPREAD["min"], B.ASC5_ASS_EVIS_SPREAD["n"], B.ASC5_ASS_EVIS_SPREAD["radius"]],
			{"flag": "a5_evis_spread"}),
		_p(c, "vanish_dance", "Dança ao Sair", "laminas", 2, "O golpe que sai da furtividade lança a Dança da Morte de graça (%d%%; 1 a cada %d s)." % [B.ASC5_ASS_VANISH_DANCE["power"], B.ASC5_ASS_VANISH_DANCE["icd"]],
			{"fx": _fx("ambush", [{"do": "cast", "skill": "ass_dance", "at": "self", "power": B.ASC5_ASS_VANISH_DANCE["power"]}], {"icd": B.ASC5_ASS_VANISH_DANCE["icd"]})}),
		_p(c, "cross_guard", "Corte que Guarda", "duelista", 0, "Corte Cruzado abre a janela de aparar da Guarda.",
			{"ct": _mods("ass_cross_slash", {"effects": {"riposte": true}})}),
		_p(c, "whirl_parry", "Turbilhão que Apara", "duelista", 1, "Durante o Turbilhão de Aço você apara também os projéteis que vêm de frente.",
			{"flag": "a5_whirl_parry"}),
		_p(c, "master_echo", "Golpe de Mestre Ecoa", "duelista", 2, "Golpe de Mestre com %d+ de Ímpeto chama o clone da Sombra por %d s, que repete o golpe." % [B.ASC5_ASS_MASTER_ECHO["momentum"], B.ASC5_ASS_MASTER_ECHO["time"]],
			{"fx": _fx("cast:ass_master", [{"do": "clone", "time": B.ASC5_ASS_MASTER_ECHO["time"]}], {"when": {"momentum": B.ASC5_ASS_MASTER_ECHO["momentum"]}})}),
		_p(c, "loaded_dice", "Dados Viciados", "corsario", 0, "Dados da Sorte: o pior resultado é rolado de novo (1 vez).",
			{"flag": "a5_loaded_dice"}),
		_p(c, "boarding_shot", "Abordagem a Tiros", "corsario", 1, "Gancho de Abordagem dispara um Tiro de Pistola de graça (%d%%) no inimigo mais perto." % B.ASC5_ASS_BOARDING_SHOT["power"],
			{"fx": _fx("cast:ass_grapple", [{"do": "cast", "skill": "ass_pistol_shot", "at": "foe", "power": B.ASC5_ASS_BOARDING_SHOT["power"]}])}),
		_p(c, "flag_salvo", "Salva da Bandeira", "corsario", 2, "Com a Bandeira Negra, uma Bordada sai sozinha no inimigo mais perto a cada %d s (%d%%)." % [B.ASC5_ASS_FLAG_SALVO["every"], B.ASC5_ASS_FLAG_SALVO["power"]],
			{"auto": {"skill": "ass_broadside", "every": B.ASC5_ASS_FLAG_SALVO["every"], "at": "foe", "power": B.ASC5_ASS_FLAG_SALVO["power"], "when": {"buff": "black_flag"}}}),
	]
	# --- Elementalista ----------------------------------------------------------------------------------------------
	c = "elementalist"
	n[c] = [
		_p(c, "guarding_elemental", "Elemental Guardião", "", 0, "Abaixo de %d%% da vida, o elemental passa sozinho a proteger você por %d s e depois volta (1 vez a cada %d s)." % [_pct(B.ASC5_ELE_GUARDING["below"]), B.ASC5_ELE_GUARDING["time"], B.ASC5_ELE_GUARDING["icd"]],
			{"flag": "a5_guarding_elemental"}),
		_p(c, "prism_blink", "Prisma que Abre", "", 0, "Prisma Elemental zera a recarga do Piscar.",
			{"fx": _fx("cast:ele_prism", [{"do": "cd_reset", "skill": "ele_blink"}])}),
		_p(c, "flare_leap", "Choque que Salta", "", 0, "Choque Térmico ricocheteia no inimigo mais perto (%d%% do dano)." % B.ASC5_ELE_FLARE_LEAP["pct"],
			{"fx": _fx("hit:ele_frost_flare", [{"do": "ricochet", "pct": B.ASC5_ELE_FLARE_LEAP["pct"]}], {"max_hits": 1})}),
		_p(c, "combust_seed", "Combustão que Semeia", "fogo", 0, "Combustão planta a Semente Ígnea em cada alvo que acerta.",
			{"ct": _mods("ele_combustion", {"effects": {"seed": (B.EMBER_SEED as Dictionary).duplicate()}})}),
		_p(c, "meteor_ground", "Cratera Ardente", "fogo", 1, "Meteoro deixa o chão em chamas %d s (queima quem fica)." % B.ASC5_ELE_METEOR_GROUND["time"],
			{"ct": _mods("ele_meteor", {"effects": {"zone": {"id": "a5_crater", "duration": B.ASC5_ELE_METEOR_GROUND["time"], "pulse": B.ASC5_ELE_METEOR_GROUND["pulse"], "foe_power": B.ASC5_ELE_METEOR_GROUND["power"]}}})}),
		_p(c, "fire_elemental", "Elemental Incendiário", "fogo", 2, "O elemental na forma de fogo lança a sua Onda de Chamas (%d%%) no alvo dele a cada %d s." % [B.ASC5_ELE_FIRE_ELEMENTAL["power"], B.ASC5_ELE_FIRE_ELEMENTAL["every"]],
			{"flag": "a5_fire_elemental"}),
		_p(c, "shatter_nova", "Estilhaço Gelado", "gelo", 0, "Estilhaçar solta uma Nova de Gelo de graça (%d%%) no lugar do alvo." % B.ASC5_ELE_SHATTER_NOVA["power"],
			{"fx": _fx("hit:ele_shatter", [{"do": "cast", "skill": "ele_frost_nova", "at": "target", "power": B.ASC5_ELE_SHATTER_NOVA["power"]}], {"max_hits": 1})}),
		_p(c, "shared_armor", "Armadura Partilhada", "gelo", 1, "Com a Armadura de Gelo ativa, os aliados do grupo a %d m também cortam dano (%d%% da força)." % [B.ASC5_ELE_SHARED_ARMOR["radius"], _pct(B.ASC5_ELE_SHARED_ARMOR["strength"])],
			{"flag": "a5_shared_armor"}),
		_p(c, "ice_ring", "Anel da Geleira", "gelo", 2, "Geleira deixa um anel de gelo %d s; inimigo dentro dele fica preso %d s (1 vez por inimigo)." % [B.ASC5_ELE_ICE_RING["time"], B.ASC5_ELE_ICE_RING["root"]],
			{"fx": _fx("cast:ele_glacier", [{"do": "zone", "skill": "ele_glacier", "zone": {"id": "a5_ice_ring", "duration": B.ASC5_ELE_ICE_RING["time"], "pulse": 0.5, "foe_root": B.ASC5_ELE_ICE_RING["root"]}}])}),
		_p(c, "static_step", "Passo Estático", "raio", 0, "Passo Relampejante deixa um Campo Estático de graça (%d%%) onde você chega." % B.ASC5_ELE_STATIC_STEP["power"],
			{"fx": _fx("cast:ele_bolt_step", [{"do": "cast", "skill": "ele_static", "at": "self", "power": B.ASC5_ELE_STATIC_STEP["power"]}])}),
		_p(c, "overload_arc", "Sobrecarga em Arco", "raio", 1, "Durante a Sobrecarga, Faísca acerta até %d alvos." % B.ASC5_ELE_OVERLOAD_ARC["max_targets"],
			{"cond": [{"when": {"buff": "overload"}, "skill": "ele_spark", "mod": {"set": {"max_targets": B.ASC5_ELE_OVERLOAD_ARC["max_targets"], "projectile_pierce": true}}}]}),
		_p(c, "called_thunder", "Trovão Chamado", "raio", 2, "Por %d s depois do Senhor da Tempestade, um Trovão cai sozinho no inimigo mais perto a cada %d s (%d%%)." % [B.ASC5_ELE_CALLED_THUNDER["window"], B.ASC5_ELE_CALLED_THUNDER["every"], B.ASC5_ELE_CALLED_THUNDER["power"]],
			{"auto": {"skill": "ele_thunder", "every": B.ASC5_ELE_CALLED_THUNDER["every"], "at": "foe", "power": B.ASC5_ELE_CALLED_THUNDER["power"], "when": {"cast_within": ["ele_storm_lord", B.ASC5_ELE_CALLED_THUNDER["window"]]}}}),
	]
	# --- Necromante -------------------------------------------------------------------------------------------------
	c = "necromancer"
	n[c] = [
		_p(c, "desperate_drain", "Dreno Desesperado", "", 0, "Abaixo de %d%% da vida, Drenar Vida sai sem preparo e cura %d%% do dano." % [_pct(B.ASC5_NEC_DESPERATE_DRAIN["below"]), _pct(B.ASC5_NEC_DESPERATE_DRAIN["heal"])],
			{"cond": [{"when": {"hp_below": B.ASC5_NEC_DESPERATE_DRAIN["below"]}, "skill": "nec_drain", "mod": {"set": {"startup": 0.0}, "effects": {"heal_pct_of_dmg": B.ASC5_NEC_DESPERATE_DRAIN["heal"]}}}]}),
		_p(c, "bone_wall_rise", "Muralha que Ergue", "", 0, "Muralha de Ossos ergue %d esqueletos por %d s." % [B.ASC5_NEC_BONE_WALL_RISE["n"], B.ASC5_NEC_BONE_WALL_RISE["time"]],
			{"fx": _fx("cast:nec_bone_wall", [{"do": "summon", "monster": "skeleton_minion", "n": B.ASC5_NEC_BONE_WALL_RISE["n"], "time": B.ASC5_NEC_BONE_WALL_RISE["time"]}])}),
		_p(c, "minion_shield", "Servo Escudo", "", 0, "Golpe que mataria você: a sua invocação mais perto a %d m cai no seu lugar e você fica com %d%% da vida (1 vez a cada %d s)." % [B.ASC5_NEC_MINION_SHIELD["radius"], _pct(B.ASC5_NEC_MINION_SHIELD["hp"]), B.ASC5_NEC_MINION_SHIELD["cd"]],
			{"minion_save": (B.ASC5_NEC_MINION_SHIELD as Dictionary).duplicate()}),
		_p(c, "useful_corpse", "Cadáver Útil", "invocador", 0, "Explosão de Cadáver que mata ergue 1 esqueleto por %d s (até %d por explosão)." % [B.ASC5_NEC_USEFUL_CORPSE["time"], B.ASC5_NEC_USEFUL_CORPSE["max"]],
			{"fx": _fx("kill:nec_corpse_explosion", [{"do": "summon", "monster": "skeleton_minion", "n": 1, "time": B.ASC5_NEC_USEFUL_CORPSE["time"], "at": "target"}], {"max_hits": B.ASC5_NEC_USEFUL_CORPSE["max"]})}),
		_p(c, "king_command", "Rei que Comanda", "invocador", 1, "O Rei Esqueleto provoca os inimigos a %d m dele a cada %d s." % [B.ASC5_NEC_KING_COMMAND["radius"], B.ASC5_NEC_KING_COMMAND["every"]],
			{"flag": "a5_king_command"}),
		_p(c, "lich_curses", "Lich Maldizente", "invocador", 2, "O Lich põe a Maldição da Fraqueza sozinho no alvo dele a cada %d s." % B.ASC5_NEC_LICH_CURSES["every"],
			{"flag": "a5_lich_curses"}),
		_p(c, "soul_seed", "Alma Semeada", "ceifador", 0, "Rasgar Alma planta uma semente: em %d s (ou na morte do alvo) estoura uma Colheita (%d%%) a %d m." % [B.ASC5_NEC_SOUL_SEED["time"], _pct(B.ASC5_NEC_SOUL_SEED["power"]), B.ASC5_NEC_SOUL_SEED["radius"]],
			{"ct": _mods("nec_soul_rend", {"effects": {"seed": {"delay": B.ASC5_NEC_SOUL_SEED["time"], "radius": B.ASC5_NEC_SOUL_SEED["radius"], "power": B.ASC5_NEC_SOUL_SEED["power"], "max_targets": 6}}})}),
		_p(c, "demon_reach", "Alcance do Demônio", "ceifador", 1, "Na Forma Demoníaca, Ceifar avança %d m até o alvo." % B.ASC5_NEC_DEMON_REACH["dist"],
			{"cond": [{"when": {"form": "demon"}, "skill": "nec_reap", "mod": {"effects": {"dash": B.ASC5_NEC_DEMON_REACH["dist"]}}}]}),
		_p(c, "endless_grim", "Ceifeiro Insaciável", "ceifador", 2, "Ceifeiro Sinistro que mata volta na hora (1 vez a cada %d s)." % B.ASC5_NEC_ENDLESS_GRIM["icd"],
			{"fx": _fx("kill:nec_grim", [{"do": "cd_reset", "skill": "nec_grim"}], {"icd": B.ASC5_NEC_ENDLESS_GRIM["icd"]})}),
		_p(c, "flay_rot", "Açoite que Apodrece", "pestilento", 0, "Açoite Mental põe a Podridão no alvo.",
			{"ct": _mods("nec_mind_flay", {"effects": {"dot": _dot_of("nec_rot")}})}),
		_p(c, "soul_mend", "Alma que Remenda", "pestilento", 1, "Sugar Alma cura também o aliado mais ferido em %d%% do dano." % _pct(B.ASC5_NEC_SOUL_MEND["pct"]),
			{"ct": _mods("nec_drain_soul", {"effects": {"mend_pct_of_dmg": B.ASC5_NEC_SOUL_MEND["pct"]}})}),
		_p(c, "endless_plague", "Contágio Perpétuo", "pestilento", 2, "Inimigo com %d+ danos no tempo seus que morre lança a Pandemia de graça (%d%%) onde caiu (1 vez a cada %d s)." % [B.ASC5_NEC_ENDLESS_PLAGUE["dots"], B.ASC5_NEC_ENDLESS_PLAGUE["power"], B.ASC5_NEC_ENDLESS_PLAGUE["icd"]],
			{"fx": _fx("kill", [{"do": "cast", "skill": "nec_pandemic", "at": "target", "power": B.ASC5_NEC_ENDLESS_PLAGUE["power"]}], {"icd": B.ASC5_NEC_ENDLESS_PLAGUE["icd"], "when": {"t_dots": B.ASC5_NEC_ENDLESS_PLAGUE["dots"]}})}),
	]
	return n

## Gerais escolhidos pelos bots (2 por build; sem sorteio). Chave "<classe>/<build>"; vale também "<classe>" como padrão.
const BOT_GENERALS := {
	"paladin/guardiao": ["vigil_hands", "swift_grace"], "paladin/cruzado": ["marked_verdict", "vigil_hands"], "paladin/templario": ["marked_verdict", "vigil_hands"],
	"berserker": ["last_fury", "landing_cleave"],
	"bishop": ["urgent_heal", "wandering_renew"],
	"druid/guardiao_verde": ["shift_bloom", "thorn_snare"], "druid/fera": ["shift_bloom", "thorn_snare"], "druid/xama": ["shift_bloom", "thorn_snare"],
	"ranger": ["anchor_retreat", "quick_dressing"],
	"assassin": ["back_step", "last_shadow"],
	"elementalist": ["flare_leap", "guarding_elemental"],          # Prisma que Abre devolvia o Piscar: o bot gastava o tempo piscando (sonda 2026-12-02)
	"necromancer": ["minion_shield", "bone_wall_rise"],
}

## Ids (de catálogo) dos 2 gerais do bot da build.
static func bot_generals(cid: String, build_id: String) -> Array:
	var l: Array = BOT_GENERALS.get("%s/%s" % [cid, build_id], BOT_GENERALS.get(cid, []))
	return l.map(func(x): return "%s_a5_%s" % [cid, x])
