class_name SkillSheet
## Ficha de uma skill para a janela de Skills (J): os números de AGORA do personagem, com rank, teia, talentos e
## equipamento (ProgressionSystem.resolve_skill + Stats). Só lê a sim; nada muda o estado. Mesmas contas do
## WorldSim._apply_skill/_apply_effects e do Combat.calc_damage, sem o sorteio (média, faixa e crítico).

const STAT_NAMES := {"atk_pct": "ATK", "matk_pct": "MATK", "def_pct": "DEF", "mdef_pct": "MDEF", "crit": "crítico", "aspd_pct": "vel. de ataque",
	"speed_pct": "velocidade", "heal_pct": "cura", "lifesteal": "roubo de vida", "evasion": "esquiva", "hit_poison": "veneno por golpe",
	"hp_pct": "vida", "block_chance": "bloqueio", "dr_pct": "dano recebido"}
const PCT_FLAT := ["crit", "lifesteal", "evasion", "block_chance"]          # somam pontos, não %
const TARGETS := {SkillDef.Target.SELF: "em você", SkillDef.Target.DIRECTION: "na direção", SkillDef.Target.GROUND: "no chão",
	SkillDef.Target.CONE: "em cone", SkillDef.Target.TARGET: "no alvo"}

## A skill como ela sai agora (rank, teia, talentos de classe, ascensão).
static func resolved(p: SimEntity, s: SkillDef) -> SkillDef:
	return ProgressionSystem.resolve_skill(Sim, p, s)

## Poder final do golpe (sem sorteio): rank × bônus de skill/conjunto × elemento × escudo.
static func power_of(p: SimEntity, r: SkillDef) -> float:
	var lv := p.mastery_of(r.id)
	var fusion := ElementalSystem.fusion_power_mult(p, r) if r.effects.has("elem_fusion") else 1.0     # Fusão: o elemento da forma do elemental
	return r.power_at(lv) * p.stats.skill_power_mult(r.id) * p.stats.element_mult(r.elements) * ShieldSystem.shield_power(Sim, p, r) 		* TitanSystem.power_mult(p, r) * FalconSystem.talon_mult(p, r) * fusion          # golpe duplo, Garras do falcão (mesma conta do _apply_skill)

## Dano médio por acerto contra alvo sem defesa (o boneco de treino): {avg, lo, hi, crit, crit_pct, hits}.
static func damage_of(p: SimEntity, r: SkillDef) -> Dictionary:
	var magical := r.kind == SkillDef.Kind.MAGICAL or r.kind == SkillDef.Kind.SUMMON
	var atk: float = p.stats.matk if magical else p.stats.patk
	var avg := atk * power_of(p, r) * (1.0 + p.stats.vit_dmg_pct / 100.0)
	var hits := 1
	if r.effects.get("strikes") is Dictionary:
		hits = Combat.strike_count(r.effects["strikes"])
	return {"avg": avg, "lo": avg * (1.0 - Balance.DMG_VARIANCE), "hi": avg * (1.0 + Balance.DMG_VARIANCE), "crit": avg * p.stats.crit_mult(),
		"crit_pct": p.stats.crit_mag if magical else p.stats.crit_phys, "hits": hits}

## Linhas [rótulo, valor] da ficha, na ordem da janela.
static func rows(p: SimEntity, s: SkillDef) -> Array:
	var r := resolved(p, s)
	var lv := p.mastery_of(r.id)
	var out: Array = []
	var longer: float = 1.0 + p.stats.buff_duration / 100.0
	if r.power > 0.0 and r.kind == SkillDef.Kind.HEAL:
		var heal := p.stats.matk * power_of(p, r) * p.stats.heal_power
		out.append(["Cura", "%d  (crítico %d)" % [roundi(heal), roundi(heal * p.stats.crit_mult())]])
	elif r.power > 0.0 and r.kind != SkillDef.Kind.BUFF:
		var d := damage_of(p, r)
		var txt := "%d  (%d-%d)" % [roundi(d["avg"]), roundi(d["lo"]), roundi(d["hi"])]
		if int(d["hits"]) > 1:
			txt += "  em %d golpes" % int(d["hits"])
		out.append(["Dano", txt])
		out.append(["Crítico", "%d  (%.0f%% de chance)" % [roundi(d["crit"]), float(d["crit_pct"])]])
	if r.ultimate:
		out.append(["Custo", "Carga Suprema cheia (%d)" % int(Balance.ULT_MAX)])
		out.append(["Recarga", "%s sem encher depois de soltar" % _secs(Balance.ULT_MIN_GAP)])
	else:
		out.append(["Custo", "%d MP" % roundi(r.mp_cost_at(lv))])
		out.append(["Recarga", _secs(r.cooldown_at(lv))])
		var mx := ChargeSystem.max_of(p, r.id)
		if mx > 1:            # nó "em Cargas": mesma conta do try_cast (recarga com redução x SKILL_CHARGE_RECHARGE_MULT)
			var each := r.cooldown_at(lv) * p.stats.skill_cooldown_mult(r.id) * Balance.SKILL_CHARGE_RECHARGE_MULT
			out.append(["Cargas", "%d (recarga %s cada)" % [mx, _secs(each)]])
	if r.startup >= 0.25:
		out.append(["Preparo", _secs(r.startup)])
	var reach := _reach(r)
	if reach != "":
		out.append(["Alcance", reach])
	var area := _area(r)
	if area != "":
		out.append(["Área", area])
	if r.max_targets > 0 and r.max_targets < 99 and r.kind != SkillDef.Kind.BUFF:
		out.append(["Alvos", "até %d" % r.max_targets])
	out.append_array(_effect_rows(p, r, longer))
	return out

static func _secs(t: float) -> String:
	return ("%.1f s" % t).replace(".", ",") if t < 10.0 and not is_equal_approx(t, roundf(t)) else "%d s" % roundi(t)

static func _m(x: float) -> String:
	return ("%.1f m" % x).replace(".", ",")

static func _reach(r: SkillDef) -> String:
	match r.target:
		SkillDef.Target.SELF, SkillDef.Target.CONE:
			return ""
		SkillDef.Target.DIRECTION:
			return _m(r.range) + (" (projétil)" if r.projectile_speed > 0.0 else "")
	return _m(r.range)

static func _area(r: SkillDef) -> String:
	match r.target:
		SkillDef.Target.CONE:
			return "cone de %s, %d°" % [_m(r.radius), roundi(r.cone_angle_deg)]
		SkillDef.Target.SELF:
			return "%s ao redor" % _m(r.radius) if r.radius > 0.0 else ""
		SkillDef.Target.DIRECTION:
			return "faixa de %s" % _m(maxf(r.line_width, r.radius * 2.0)) if r.projectile_speed <= 0.0 or r.radius > 0.6 else ""
	return "raio de %s" % _m(r.radius) if r.radius > 0.0 else ""

## Linhas das mecânicas de ascensão (35-45) do Paladino, Bispo, Ranger e Druida com os nós comprados: o que o nó muda aparece na ficha (auditoria 2026-12-07).
## Mesmas contas das regras: ChoirSystem, RangerAscension, FalconSystem, MountedCombat, DruidAscension.
static func _asc_rows_pbdr(p: SimEntity, r: SkillDef, fx: Dictionary) -> Array:
	var out: Array = []
	var flag := func(f: String) -> bool: return ProgressionSystem.asc_flag(p, f)
	if fx.has("arcane"):                       # Modo Arcano: gasto de MP e os refinos das asas
		var ward: bool = flag.call(Balance.ARCANE_WARD_FLAG)
		out.append(["Gasto", "%s MP por s ligado" % ("%.1f" % (Balance.ARCANE_MP_PER_S * (Balance.ARCANE_WARD_MP_MULT if ward else 1.0))).replace(".", ",")])
		if flag.call(Balance.ARCANE_GUARD_FLAG):
			out.append(["Asas com Bloqueio", "+%d%% de bloqueio com escudo" % roundi(Balance.ARCANE_GUARD_BLOCK)])
		if ward:
			out.append(["Asas Protetoras", "-%d%% de dano no grupo a %s" % [int(Balance.ARCANE_WARD["dr_pct"]), _m(float(Balance.ARCANE_WARD["radius"]))]])
	if r.id == Balance.MOUNT_CHARGE_SKILL and flag.call(Balance.MOUNT_LANCE_FLAG):
		out.append(["Lança Pesada", "+%d%% de alcance (já nos números)" % roundi((Balance.MOUNT_LANCE_MULT - 1.0) * 100.0)])
	if fx.get("aura") is Dictionary and flag.call(Balance.MOUNT_BANNER_FLAG):
		out.append(["Estandarte", "montado, a aura alcança %d%% mais longe" % roundi((Balance.MOUNT_BANNER_MULT - 1.0) * 100.0)])
	if r.id in Balance.MOUNT_WALL_SKILLS and flag.call(Balance.MOUNT_WALL_FLAG):
		out.append(["Muralha a Cavalo", "sai montado"])
	if fx.has("choir_angel"):                  # Anjo Guardião: cura de agora (WILL/MATK × poder × cura), Anjo Forte, quantos
		var heal := p.stats.matk * ChoirSystem.angel_power(p, Balance.ANGEL_HEAL) * p.stats.heal_power
		var part := p.stats.matk * ChoirSystem.angel_power(p, Balance.ANGEL_PARTING_HEAL) * p.stats.heal_power
		out.append(["Anjo", "cura %d a cada %s por %s; até %d anjo(s)" % [roundi(heal), _secs(Balance.ANGEL_HEAL_EVERY), _secs(p.stats.summon_time_of(Balance.ANGEL_TIME)), ChoirSystem.angel_max(p)]])
		out.append(["Luz de Partida", "cura %d a %s no fim" % [roundi(part), _m(Balance.ANGEL_PARTING_RADIUS)]])
		if flag.call(ChoirSystem.FLAG_ANGEL_STRONG):
			out.append(["Anjo Forte", "+%d%% de cura (já nos números)" % roundi(Balance.ANGEL_STRONG_PCT)])
	if fx.has("choir_barrier"):                # Barreira Sagrada e os refinos
		out.append(["Barreira", "-%d%% de dano em quem está dentro por %s" % [roundi(Balance.BARRIER_DR), _secs(Balance.BARRIER_TIME)]])
		if flag.call(ChoirSystem.FLAG_HOLD):
			out.append(["Santuário", "nos primeiros %s ninguém dentro cai abaixo de 1 de vida" % _secs(Balance.BARRIER_HOLD)])
		if flag.call(ChoirSystem.FLAG_BURN):
			out.append(["Queima", "%d por s em inimigo dentro" % roundi(p.stats.matk * Balance.BARRIER_BURN_POWER)])
		if flag.call(ChoirSystem.FLAG_MARCH):
			out.append(["Em Marcha", "anda colada em você; escudo de %d (%d%% da vida) por %s em quem está dentro" % [roundi(p.stats.max_hp * Balance.BARRIER_MARCH_SHIELD / 100.0), roundi(Balance.BARRIER_MARCH_SHIELD), _secs(Balance.BARRIER_MARCH_SHIELD_TIME)]])
	if fx.has("choir_return"):
		out.append(["Retorno", "volta com %d%% da vida" % roundi(Balance.RES_HP_PCT * 100.0)])
		if flag.call(ChoirSystem.FLAG_RES_SHIELD):
			out.append(["Retorno Blindado", "escudo de %d%% da vida por %s" % [roundi(Balance.RES_BATTLE_SHIELD), _secs(Balance.RES_BATTLE_SHIELD_TIME)]])
	if fx.has("turret"):                       # Torreta de Campo: tempo com Torreta Firme/Veterana (a recarga já vem resolvida)
		var n := RangerAscension.turret_refines(p)
		var t := p.stats.summon_time_of(Balance.TURRET_TIME + Balance.TURRET_REFINE_TIME * n + PieceEffects.cap(p, "turret_time"))
		out.append(["Torreta", "atira por %s%s" % [_secs(t), (" (%d refino%s)" % [n, "s" if n > 1 else ""]) if n > 0 else ""]])
	if fx.get("falcon_call", false):           # falcão: o mergulho sozinho com as garras da teia
		var dive := p.stats.patk * Balance.FALCON_DIVE_POWER * FalconSystem.talon_bonus(p) * RangerAscension.asc_power(FalconSystem.BUILD, p.level)
		out.append(["Falcão", "mergulha sozinho a cada %s: %d de dano%s" % [_secs(Balance.FALCON_DIVE_CD), roundi(dive), (" (+%d%% das garras)" % roundi(p.stats.falcon_pct)) if p.stats.falcon_pct > 0.0 else ""]])
		out.append(["Presa", "+%d%% de dano recebido de todos por %s" % [roundi(Balance.FALCON_TAKEN), _secs(Balance.FALCON_PREY_TIME)]])
		if flag.call(Balance.FALCON_FLAG_ROYAL):
			out.append(["Falcão Real", "a Presa passa ao inimigo mais perto a %s quando morre" % _m(Balance.FALCON_ROYAL_RANGE)])
	if fx.get("falcon_eyes", false) and flag.call(Balance.FALCON_FLAG_FLOCK):
		out.append(["Revoada", "%d falcões mergulham em %d alvos" % [Balance.FALCON_FLOCK, Balance.FALCON_FLOCK]])
	if fx.has("dragon_jump") and flag.call(Balance.DOUBLE_JUMP_FLAG):
		out.append(["Salto Duplo", "%s depois do pouso para saltar de novo; depois recarga ×%d" % [_secs(Balance.DOUBLE_JUMP_WINDOW), roundi(Balance.DOUBLE_JUMP_CD_MULT)]])
	if fx.has("shout") and flag.call(Balance.SHOUT_COMBO_FLAG):
		out.append(["Brado Combinado", "o Brado anterior fica até %s (recarga %s)" % [_secs(Balance.SHOUT_COMBO_TIME), _secs(Balance.SHOUT_COMBO_CD)]])
	# Druida: refinos da forma ancestral (skills da forma; fora dela só anunciados, nela já nos números)
	var form := r.requires_form if DruidAscension.is_ancestral(r.requires_form) else str(fx.get("form", ""))
	if not DruidAscension.is_ancestral(form) and DruidAscension.is_ancestral(p.form) and not DruidAscension.form_mods(r.id, p.form).is_empty():
		form = p.form                          # variante da skill na forma ancestral em que você está
	var nref := DruidAscension.refines_for(p, form) if DruidAscension.is_ancestral(form) else 0
	if nref > 0:
		var txt := "+%d%% de poder e +%d%% de duração" % [roundi(DruidAscension.refine_power_for(p, form) * 100.0), roundi(Balance.ANC_REFINE_TIME * nref * 100.0)]
		out.append(["Refinos da forma", txt + (" (já nos números)" if p.form == form else " na forma")])
	return out

## Efeitos da skill como o lançamento usa: catálogo + extra do rank + evoluções/talentos/nós da ascensão (talent_effects;
## "add" soma). Mesma ordem do WorldSim._apply_skill_body, sem o sorteio.
static func effects_of(p: SimEntity, r: SkillDef) -> Dictionary:
	var fx := r.effects.duplicate(true)
	var extra: Dictionary = r.mastery_entry(p.mastery_of(r.id)).get("extra", {})
	for k in extra:
		fx[k] = extra[k]
	for k in r.talent_effects:
		if k != "add":
			fx[k] = r.talent_effects[k]
	if r.talent_effects.get("add") is Dictionary:
		ClassTalentSystem.merge_add(fx, r.talent_effects["add"])
	if fx.has("elem_fusion"):            # Fusão: o golpe leva o efeito da forma do elemental (ElementalSystem.fusion)
		var hit: Dictionary = Balance.ELEM_FUSION_HIT.get(ElementalSystem.default_form(p), {})
		for k in hit:
			fx[k] = (hit[k] as Dictionary).duplicate()
	return fx

## Efeitos com os números de agora (duração com a Bênção do Sacerdote, dano no tempo com MATK).
static func _effect_rows(p: SimEntity, r: SkillDef, longer: float) -> Array:
	var fx: Dictionary = effects_of(p, r)
	var out: Array = _asc_rows_pbdr(p, r, fx)
	if TitanSystem.double_hit(p, r):           # Empunhadura de Titã: o Dano acima já conta a 2ª arma
		out.append(["Golpe duplo", "as duas armas batem: +%.0f%% (já no Dano)" % (p.stats.titan_hit * 100.0)])
	elif p.stats.titan_pair and r.kind != SkillDef.Kind.BUFF and TitanSystem.refined(p, Balance.SECOND_AXE_FLAG):
		out.append(["Segundo Machado", "alvo abaixo de %.0f%% da vida: +%.0f%%" % [Balance.SECOND_AXE_BELOW * 100.0, p.stats.titan_hit * 100.0]])
	if fx.get("storm") is Dictionary:          # Suprema: tempestade (StormSystem)
		var st: Dictionary = fx["storm"]
		var n := int(float(st.get("duration", 8.0)) / maxf(0.05, float(st.get("every", 1.0))))
		var where := "presa onde você lançou" if str(st.get("anchor", "")) == "ground" else "segue você"
		var what := "pulsos em toda a área" if str(st.get("mode", "strikes")) == "pulse" else "golpes de %s m de raio" % _m(float(st.get("strike_radius", 2.0)))
		out.append(["Tempestade", "%d %s em %s, raio %s m, %s" % [n, what, _secs(float(st.get("duration", 8.0))), _m(float(st.get("radius", 6.0))), where]])
	if fx.get("hop_strikes") is Dictionary:    # golpes que saltam entre inimigos (HopSystem; mesma conta: lançamento × power_mult)
		var hs: Dictionary = fx["hop_strikes"]
		var each := roundi(float(damage_of(p, r)["avg"]) * float(hs.get("power_mult", 1.0)))
		var after := "depois do pouso, " if bool(hs.get("after_hit", false)) else ""
		var pref := ", rachados primeiro (gasta as cargas)" if str(hs.get("prefer", "")) == "sunder" or str(hs.get("only", "")) == "sunder" else ""
		out.append(["Golpes", "%s%d golpes de %d saltando entre inimigos a %s%s" % [after, int(hs.get("count", 3)), each, _m(float(hs.get("radius", 8.0))), pref]])
	if fx.get("execute_below") is Dictionary:
		var xb: Dictionary = fx["execute_below"]
		out.append(["Execução", "alvo abaixo de %d%% da vida: x%s (chefe x%s)" % [roundi(float(xb.get("below", 0.3)) * 100.0),
			str(snappedf(float(xb.get("mult", 1.5)), 0.01)).replace(".", ","), str(snappedf(float(xb.get("boss_mult", 1.25)), 0.01)).replace(".", ",")]])
	if fx.get("buff") is Dictionary and not fx.has("summon_pact"):
		var b: Dictionary = fx["buff"]
		var parts: Array = []
		for k in b:
			if STAT_NAMES.has(k) and float(b[k]) != 0.0:
				var v := float(b[k])
				parts.append("%s%s%s %s" % ["+" if v > 0 else "", ("%.0f" % v), "" if k in PCT_FLAT else "%", STAT_NAMES[k]])
		if b.get("dr_int", false):          # Armadura de Gelo: corte de dano pela INT de agora
			parts.append("-%d%% de dano recebido (INT %d)" % [roundi(Stats.frost_armor_dr(float(p.stats.attrs["INT"]))), int(p.stats.attrs["INT"])])
		var dur := "ligado até desligar" if b.get("toggle", false) else "por " + _secs(float(b.get("duration", 10)) * longer)
		out.append(["Buff", ", ".join(parts) + ("  " if parts.size() > 0 else "") + dur])
	if fx.get("shield") is Dictionary:
		var sh: Dictionary = fx["shield"]
		var amt := p.stats.max_hp * float(sh.get("amount_pct_hp", 20)) / 100.0
		out.append(["Escudo", "%d de vida (%d%%) por %s" % [roundi(amt), roundi(float(sh.get("amount_pct_hp", 20))), _secs(float(sh.get("duration", 5)) * longer)]])
	var last_fx = fx["strikes"].get("last_effects") if fx.get("strikes") is Dictionary else null
	if last_fx is Dictionary and (last_fx as Dictionary).get("dot") is Dictionary:      # veneno só no último golpe (Golpe Gêmeo)
		var ld: Dictionary = last_fx["dot"]
		var ldb: Array = ClassTalentSystem.dot_boost(p)
		var ldps := float(ld.get("dps", 5)) * (p.stats.matk / 20.0) * float(ldb[1]) * p.stats.dot_mult()
		var lt := float(ld.get("duration", 4)) * float(ldb[0])
		out.append(["Efeito", "o último golpe envenena: %d por s por %s (%d no total)" % [roundi(ldps), _secs(lt), roundi(ldps * lt)]])
	if fx.get("dot") is Dictionary and (fx["dot"] as Dictionary).has("atk_pct"):      # sangramento: % do ATK (WorldSim._apply_effects)
		var bd: Dictionary = fx["dot"]
		var bdps := maxf(1.0, p.stats.patk * float(bd["atk_pct"]) / 100.0) * p.stats.dot_mult()
		var bt := float(bd.get("duration", Balance.BLEED_TIME_DEFAULT))
		out.append(["Efeito", "sangramento: %d%% do ATK, %d por s por %s (%d no total; renova)" % [roundi(float(bd["atk_pct"])), roundi(bdps), _secs(bt), roundi(bdps * bt)]])
	elif fx.get("dot") is Dictionary:
		var d: Dictionary = fx["dot"]
		var db: Array = ClassTalentSystem.dot_boost(p)
		var dps := float(d.get("dps", 5)) * (p.stats.matk / 20.0) * float(db[1]) * p.stats.dot_mult()
		var t := float(d.get("duration", 4)) * float(db[0])
		var what := "queimadura" if d.get("fire", false) or r.elements.has("fire") or r.vfx == "fire" else "dano no tempo"
		out.append(["Efeito", "%s: %d por s por %s (%d no total)" % [what, roundi(dps), _secs(t), roundi(dps * t)]])
	if fx.get("slow") is Dictionary:
		var sl: Dictionary = fx["slow"]
		var extra := ", -%d%% vel. de ataque" % roundi(Balance.FROST_ASPD_SLOW) if sl.get("frost", false) else ""
		out.append(["Efeito", "lentidão de %d%%%s por %s" % [roundi(float(sl.get("pct", 30))), extra, _secs(float(sl.get("duration", 2)))]])
	for k in [["stun", "atordoa"], ["root", "prende"]]:
		if fx.get(k[0]) is Dictionary:
			out.append(["Efeito", "%s por %s" % [k[1], _secs(float(fx[k[0]].get("duration", 1)))]])
	if fx.get("summon") is Dictionary:
		var sm: Dictionary = fx["summon"]
		var md: MonsterDef = GameData.monsters.get(str(sm.get("monster_id", "")))
		# mesma conta do _apply_skill_body: talento que deixa para sempre, Senhor dos Mortos (x1,5), talento de tempo, acessório
		var dur := 0.0 if ClassTalentSystem.summon_permanent(p, r.id) or ElementalSystem.takes_over(p, sm) else float(sm.get("duration", 0.0)) * NecroAscension.summon_time_mult(p) * ClassTalentSystem.summon_time(p)
		var txt := "%d× %s%s" % [int(sm.get("count", 1)), md.name if md else "?", (" por " + _secs(p.stats.summon_time_of(dur))) if dur > 0.0 else " (fica)"]
		if not sm.get("ignore_max", false):
			txt += ", até %d de pé" % (int(sm.get("max", 3)) + ClassTalentSystem.summon_extra(p, r.id) + NecroAscension.summon_extra(p))
		if NecroAscension.is_necro(p) and ProgressionSystem.asc_flag(p, "nec_army"):
			txt += ", +%d de vida (Exército)" % roundi(p.stats.max_hp * Balance.LORD_ARMY_HP_SHARE)
		out.append(["Invoca", txt])
	out.append_array(_asc_rows_aen(p, r, fx))
	if fx.has("heal_pct_of_dmg"):
		out.append(["Efeito", "cura %d%% do dano causado" % roundi(float(fx["heal_pct_of_dmg"]) * 100.0)])
	if fx.has("mend_pct_of_dmg"):
		out.append(["Efeito", "%d%% do dano cura o aliado mais ferido" % roundi(float(fx["mend_pct_of_dmg"]) * 100.0)])
	if fx.has("heal_pct"):
		out.append(["Efeito", "cura %d%% da vida" % roundi(float(fx["heal_pct"]))])
	if fx.has("dash"):
		out.append(["Efeito", "avança %s" % _m(float(fx["dash"]))])
	if fx.has("stealth"):
		out.append(["Efeito", "furtivo por %s" % _secs(float(fx["stealth"]))])
	if fx.has("taunt"):
		out.append(["Efeito", "provoca os inimigos em volta"])
	if fx.get("knockback") != null:
		out.append(["Efeito", "empurra"])
	return out

## Mecânicas da ascensão (Ato II) com os nós comprados: Sombra Gêmea e Execução (Assassino), Comando Elemental (Elementalista),
## Pacto, Miasma, Marca da Cova e Forma de Lich (Necromante). Mesmas contas do ShadowSystem/ElementalSystem/NecroAscension.
static func _asc_rows_aen(p: SimEntity, r: SkillDef, fx: Dictionary) -> Array:
	var out: Array = []
	if fx.has("shadow_clone"):
		out.append(["Clone", "%s ao seu lado; repete cada golpe com %d%% do dano" % [_secs(ShadowSystem.clone_time(p)), roundi(ShadowSystem.share(Sim, p) * 100.0)]])
		if ProgressionSystem.asc_flag(p, ShadowSystem.FLAG_STEALTH):
			out.append(["Sombra Furtiva", "sair de Sumir golpeando chama o clone por %s, sem recarga" % _secs(Balance.SHADOW_STEALTH_TIME)])
	if fx.has("execute"):
		var avg: float = damage_of(p, r)["avg"]
		var full := (1.0 + Balance.EXECUTION_NODE_PCT * p.stats.execute_pct / 100.0) * ShadowSystem.asc_power(Sim, p)
		out.append(["Execução", "alvo abaixo de %d%% da vida: %d; acima: %d" % [roundi(Balance.EXECUTION_BELOW * 100.0), roundi(avg * full),
			roundi(avg * Balance.EXECUTION_WEAK / Balance.EXECUTION_POWER)]])
		if ProgressionSystem.asc_flag(p, ShadowSystem.FLAG_CHAIN):
			out.append(["Contra-Ataque", "esquivar deixa a Execução pronta, sem recarga (1 carga, %s)" % _secs(Balance.CHAIN_COUNTER_TIME)])
	if fx.has("elem_command"):
		var form := ElementalSystem.default_form(p)
		var st := ElementalSystem.stage_of(p)
		var txt := "%s (%s, forma de %s)" % [SkillsCatalog.ELEM_STAGE_NAMES[form][st], SkillsCatalog.ELEM_STAGE_LABELS[st], SkillsCatalog.ELEM_FORM_LABELS[form]]
		if ElementalSystem.form_refined(p, form):
			txt += "; refinado: +%d%% de ataque e de vida" % roundi(float(Balance.ELEM_FORM_REFINE["atk"]) * 100.0)
		out.append(["Elemental", txt])
		var gate := elem_gate_hint(p)
		if gate != "":
			out.append(["Ancestral", gate])
	if fx.has("elem_fusion"):
		var ff := ElementalSystem.default_form(p)
		var k := float(Balance.ELEM_SUPPORT_STAGE[ElementalSystem.stage_of(p)]) * ElementalSystem.fusion_weight(ff)
		out.append(["Fusão", "forma de %s: você ganha +%d%% MATK e +%d%% de dano de %s por %s (maior com o estágio)" % [SkillsCatalog.ELEM_FORM_LABELS[ff],
			roundi(Balance.ELEM_FUSION_MATK_PCT * k), roundi(Balance.ELEM_FUSION_ELEMENT_PCT * k), SkillsCatalog.ELEM_FORM_LABELS[ff], _secs(Balance.ELEM_FUSION_TIME)]])
	if fx.get("summon_pact") is Dictionary:
		var sp: Dictionary = fx["summon_pact"]
		var dur := float((fx.get("buff", {}) as Dictionary).get("duration", Balance.LORD_PACT_TIME))
		out.append(["Pacto", "invocações a %s: +%d%% de dano, +%d%% de velocidade, %d%% do dano delas cura você, por %s" % [_m(Balance.LORD_PACT_RADIUS),
			roundi(float(sp.get("dmg_pct", 0))), roundi(float(sp.get("speed_pct", 0))), roundi(float(sp.get("leech_pct", 0))), _secs(dur)]])
	if fx.get("miasma") is Dictionary:
		var z: Dictionary = fx["miasma"]
		out.append(["Nuvem", "por %s: inimigos dentro causam -%d%% de dano e andam -%d%% (uma nuvem por vez)" % [_secs(float(z.get("duration", Balance.LORD_MIASMA_TIME))),
			roundi(float(z.get("weaken_pct", 0))), roundi(float(z.get("slow_pct", 0)))]])
	if fx.get("grave_mark") is Dictionary:
		var g: Dictionary = fx["grave_mark"]
		out.append(["Marca", "por %s: monstro comum que morre marcado levanta como esqueleto por %s (até %d)" % [_secs(float(g.get("duration", Balance.LORD_GRAVE_MARK_TIME))),
			_secs(float(g.get("raise", Balance.LORD_GRAVE_RAISE_TIME))), Balance.LORD_GRAVE_MAX]])
	if str(fx.get("form", "")) == NecroAscension.LICH:
		var t := float(Balance.FORM_DURATION.get(NecroAscension.LICH, 0.0)) * ClassTalentSystem.form_time(p, NecroAscension.LICH)
		if ProgressionSystem.asc_flag(p, "nec_lich_reaper"):
			t += Balance.LORD_LICH_REAPER_TIME
		var spread := Balance.LORD_LICH_SPREAD * (Balance.LORD_LICH_PLAGUE_MULT if ProgressionSystem.asc_flag(p, "nec_lich_plague") else 1.0)
		out.append(["Forma", "Lich por %s: +%d%% MATK, suas maldições passam a quem está a %s do alvo, +%d invocação de cada tipo" % [_secs(t),
			roundi(float(Balance.FORM_STATS[NecroAscension.LICH]["matk_pct"])), _m(spread), Balance.LORD_LICH_SUMMON_EXTRA]])
	return out

## Dica do estágio Ancestral do elemental ("" = nada a dizer): falta o nó Chamado Ancestral da teia de ascensão, ou o nível.
## Usada na ficha J e na barra de experiência do elemental no HUD.
static func elem_gate_hint(p: SimEntity) -> String:
	var top := Balance.ELEM_STAGE_XP.size() - 1
	if not ElementalSystem.ascended(p) or ElementalSystem.stage_of(p) >= top:
		return ""
	var gate: String = Balance.ELEM_STAGE_FLAG[top]
	if gate != "" and not ProgressionSystem.asc_flag(p, gate):
		return "precisa do nó Chamado Ancestral na teia de ascensão (nível %d)" % int(Balance.ELEM_STAGE_LEVEL[top])
	return ""
