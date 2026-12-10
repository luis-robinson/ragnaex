class_name FxManager
extends Node3D
## Efeitos visuais lidos do EventBus: dano flutuante, hit-stop, anéis de skill, projéteis, loot, retículo.

var camera: CameraRig
var main                          # Main (para saber o mapa atual)
var _projectiles: Dictionary = {}   # id -> Node3D
var _loot_nodes: Array = []
var floats: FloatText            # textos flutuantes (pool, faixas por alvo, "Esquiva! ×N")
var reticle: MeshInstance3D
var dir_reticle: MeshInstance3D
var cone_reticle: MeshInstance3D
var _reticle_shader: Shader
var impacts: ImpactFx
var arcs: WeaponArcs             # arcos de golpe por família de arma + faíscas + hit-stop local

var show_reticle := true      # bancada de skills desliga (o cursor do mouse não interessa nas fotos)

static var live: FxManager = null    # o FxManager atual (TeleportFx, chamado pela EntityView)
static var fx_shadows := false    # --fx_shadows: efeitos voltam a projetar sombra (medir)

## Efeito não projeta sombra: cada objeto com sombra era redesenhado em cada cascata + pré-passada
## (≈4-5 draw calls por faísca, número de dano ou anel; a briga somava +1000 draws).
func _on_node_added(n: Node) -> void:
	if not fx_shadows and n is GeometryInstance3D and is_ancestor_of(n):
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _ready() -> void:
	live = self
	get_tree().node_added.connect(_on_node_added)
	floats = FloatText.new()
	add_child(floats)
	_reticle_shader = load("res://shaders/ground_reticle.gdshader")
	reticle = _make_reticle(0)
	dir_reticle = _make_reticle(1)
	cone_reticle = _make_reticle(2)
	Events.damage_dealt.connect(_on_damage)
	Events.healed.connect(_on_heal)
	Events.asc_auto_cast.connect(_on_asc_auto)
	Events.hit_stop.connect(_on_hit_stop_event)
	arcs = WeaponArcs.new()
	arcs.fx = self
	add_child(arcs)
	impacts = ImpactFx.new()            # faíscas por material, marcas do chão e clarão de soltura (V3/V5)
	impacts.fx = self
	add_child(impacts)
	Events.skill_effect.connect(_on_skill_effect)
	Events.projectile_spawned.connect(_on_projectile)
	Events.projectile_removed.connect(_on_projectile_removed)
	Events.loot_dropped.connect(_on_loot)
	Events.monster_emerged.connect(_on_emerged)
	Events.trap_placed.connect(_on_trap_placed)
	Events.hazard_placed.connect(_on_hazard_placed)
	Events.ally_strike_placed.connect(_on_ally_strike)
	Events.storm_started.connect(_on_storm_started)
	Events.dodged.connect(_on_dodged)
	Events.trap_removed.connect(_on_trap_removed)
	Events.level_up.connect(_on_level_up)
	Events.blocked_hit.connect(_on_block)
	Events.shield_block.connect(_on_shield_block)
	Events.guard_flanked.connect(_on_guard_flanked)
	Events.skill_cast.connect(_on_skill_cast)
	Events.entity_died.connect(_on_died)
	Events.buff_applied.connect(_on_buff)
	Events.monster_shift.connect(_on_monster_shift)
	var sig := BossSigView.new()             # avisos das assinaturas de chefe (lê o estado da sim a cada quadro)
	sig.fx = self
	add_child(sig)

func _make_reticle(shape: int) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	mi.mesh = q
	var m := ShaderMaterial.new()
	m.shader = _reticle_shader
	m.set_shader_parameter("shape", shape)
	mi.material_override = m
	mi.visible = false
	mi.position.y = 0.03
	add_child(mi)
	return mi

# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	_update_projectiles(delta)
	if show_reticle:
		_update_reticle()
	else:
		reticle.visible = false; dir_reticle.visible = false; cone_reticle.visible = false
	_update_loot(delta)
	_update_auras(delta)
	_update_mob_auras(delta)
	_update_domes(delta)
	if main != null:
		_update_target_ring()

## Retículo de mira estilo MOBA: mostra alcance/forma da skill cujo número está sendo segurado,
## senão um pequeno cursor no chão.
func _update_reticle() -> void:
	var p: SimEntity = Sim.player
	if p == null or main == null or main.controller == null:
		return
	var aim: Vector3 = main.controller.aim_point
	var held: SkillDef = null
	for i in range(Balance.SKILL_SLOTS + Balance.ASC_SLOTS):     # 1-6 e 7 8 9 0 (ascensão)
		if Input.is_action_pressed("skill_%d" % (i + 1)) and i < p.skills.size():
			held = p.skills[i]
	if held == null and InputMap.has_action("ultimate") and Input.is_action_pressed("ultimate"):
		held = Sim.ultimate_of(p)                    # segurar R mostra a área da Suprema
	if held == null and p.state == SimEntity.State.CASTING and p.current_skill and p.current_skill_slot >= 0:
		held = p.current_skill
	reticle.visible = false
	dir_reticle.visible = false
	cone_reticle.visible = false
	if held == null:
		reticle.visible = true
		reticle.position = Vector3(aim.x, 0.03, aim.z)
		reticle.scale = Vector3(0.35, 1, 0.35)
		reticle.material_override.set_shader_parameter("color", Color(1, 1, 1, 0.5))
		return
	var col := held.icon_color
	col.a = 0.85
	match held.target:
		SkillDef.Target.GROUND when held.effects.has("fire_wall"):
			var cw := Combat.clamp_aim(p, aim, held.range)       # muralha: a faixa real, atravessada na mira
			dir_reticle.visible = true
			dir_reticle.position = Vector3(cw.x, 0.03, cw.z)
			dir_reticle.rotation.y = p.facing + PI * 0.5
			dir_reticle.scale = Vector3(float(held.effects["fire_wall"].get("width", Balance.FIRE_WALL_WIDTH)) * 0.5, 1, held.radius)
			dir_reticle.material_override.set_shader_parameter("color", col)
		SkillDef.Target.GROUND:
			var c := Combat.clamp_aim(p, aim, held.range)
			reticle.visible = true
			reticle.position = Vector3(c.x, 0.03, c.z)
			reticle.scale = Vector3(held.radius, 1, held.radius)
			reticle.material_override.set_shader_parameter("color", col)
		SkillDef.Target.DIRECTION:
			dir_reticle.visible = true
			var f := p.forward()
			dir_reticle.position = p.position + f * held.range * 0.5 + Vector3(0, 0.03, 0)
			dir_reticle.rotation.y = p.facing
			dir_reticle.scale = Vector3(maxf(held.radius, 0.35), 1, held.range * 0.5)
			dir_reticle.material_override.set_shader_parameter("color", col)
		SkillDef.Target.CONE:
			cone_reticle.visible = true
			cone_reticle.position = p.position + Vector3(0, 0.03, 0)
			cone_reticle.rotation.y = p.facing + PI
			cone_reticle.scale = Vector3(held.radius, 1, held.radius)
			cone_reticle.material_override.set_shader_parameter("color", col)
		SkillDef.Target.SELF:
			reticle.visible = true
			reticle.position = p.position + Vector3(0, 0.03, 0)
			reticle.scale = Vector3(maxf(held.radius, 1.0), 1, maxf(held.radius, 1.0))
			reticle.material_override.set_shader_parameter("color", col)
		SkillDef.Target.TARGET:
			reticle.visible = true
			reticle.position = Vector3(aim.x, 0.03, aim.z)
			reticle.scale = Vector3(0.9, 1, 0.9)
			reticle.material_override.set_shader_parameter("color", col)

# ---------------------------------------------------------------------------
func _on_damage(attacker_id: int, target_id: int, amount: int, crit: bool, blocked: bool, kind: String) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	if t == null or t.map_id != main.current_map_id:
		return
	var own := _own(attacker_id) or _own(target_id)
	# faíscas do arco: as suas sempre; as do grupo só com "Efeitos dos aliados: Tudo" (AccessSettings)
	arcs.on_damage(attacker_id, target_id, own or ((_mine(attacker_id) or _mine(target_id)) and AccessSettings.ally_fx == AccessSettings.Density.ALL))
	if not own and not AccessSettings.ally_pass():
		return                                 # número de dano dos outros (grupo, bots) reduzido/desligado
	if not _mine(attacker_id) and not _mine(target_id):
		# briga dos outros (guarnição x investida): número só de perto e por amostra, senão a batalha grande trava o quadro
		if Sim.player == null or t.position.distance_to(Sim.player.position) > 16.0 or randf() > 0.25:
			return
	var col := Color(1, 0.95, 0.85)
	if kind == "magical":
		col = Color(0.7, 0.8, 1)
	if kind == "dot":
		col = Color(0.6, 0.95, 0.5)
	if kind == "dot_fire":                 # queimadura
		col = Color(1.0, 0.62, 0.25)
	if t == Sim.player:
		col = Color(1, 0.4, 0.4)
	var txt := str(amount)
	var size := 1.0
	if kind == "echo":                     # arma lendária: golpe que ecoa
		col = Color(1.0, 0.72, 0.3)
		txt = "✦" + txt
	if kind in ["thorns", "riposte"]:      # arma lendária: dano devolvido / contra-ataque
		col = Color(0.95, 0.55, 0.4)
	if kind == "shadow":                   # Sombra Gêmea: o golpe repetido pelo clone
		col = Color(0.72, 0.55, 1.0)
		size = 0.85
		SkillFx.burst(self, t.position + Vector3(0, 0.8, 0), "shadow", 6, Vector3.UP, 0.3)
	if kind == "chain":                    # Arco Voltaico
		col = Color(0.75, 0.75, 1.0)
		txt = "⚡" + txt
	if kind == "splash":                   # Pólvora
		col = Color(1.0, 0.6, 0.3)
	if kind == "shot":                     # Bala na Agulha (Corsário): tiro de graça da pistola
		col = Color(1.0, 0.78, 0.35)
		txt = "✦" + txt
	if kind == "holy_edge":                # Lâmina Justa (espada do Guardião): dano sagrado a mais
		col = Color(1.0, 0.92, 0.55)
		txt = "✦" + txt
	if kind == "penance":                  # Penitência (Templário): explosão de fogo sagrado
		col = Color(1.0, 0.85, 0.35)
		txt = "✦" + txt
		size = 1.3
	if kind == "detonate":                 # Combustão: a queimadura explode de uma vez
		col = Color(1.0, 0.42, 0.12)
		txt = "✦" + txt
		size = 1.5
		SkillFx.explosion(self, t.position, 1.3 * t.scale, "fire")
	if kind == "aura":                     # pulso da aura do tanque: faísca sagrada em quem está perto
		col = Color(1.0, 0.88, 0.45)
		SkillFx.burst(self, t.position + Vector3(0, 0.6, 0), "holy", 8, Vector3.UP, 0.25)
	if kind == "interrupt":                # escudo arremessado cortou a preparação do golpe
		_float_text(t.position + Vector3(0, 2.0 * t.scale, 0), "Interrompido!", Color(1.0, 0.9, 0.45), 1.1, t.id, true)
		return
	if kind == "shatter":                  # gelo em alvo retardado/preso: estilhaço
		col = Color(0.55, 0.95, 1.0)
		txt = "❄" + txt
		size = 1.3
	if crit:
		txt += "!"
		size = 1.6
		col = Color(1, 0.75, 0.2) if t != Sim.player else Color(1, 0.3, 0.3)
		if t != Sim.player:              # crítico mágico: cor do elemento (decisão 2026-11-23; físico segue dourado)
			HitTint.ensure()
			col = HitTint.crit_number_color(kind, HitTint.caster_theme(attacker_id), col)
	if blocked:
		txt = "⛨ " + txt
		col = Color(0.75, 0.8, 1)
	var hitter: SimEntity = Sim.get_entity(attacker_id)
	var away := (t.position - hitter.position) if hitter != null and hitter != t else Vector3.ZERO
	_float_text(t.position + Vector3(0, 1.6 * t.scale, 0), txt, col, size, t.id, false, away)     # longe do golpe (onda 4, FloatText.hit_offset)
	# flash na câmera quando o jogador leva dano forte
	if t == Sim.player and amount > t.stats.max_hp * 0.12:
		var src: SimEntity = Sim.get_entity(attacker_id)
		camera.add_shake(0.12, (t.position - src.position) if src else Vector3.ZERO)     # tranco no sentido do golpe

## Do jogador ou do grupo dele (e as invocações deles): o que sempre mostra número.
## Só o jogador e as invocações dele (o grupo conta como aliado: AccessSettings.ally_fx reduz os efeitos dele).
func _own(id: int) -> bool:
	var p: SimEntity = Sim.player
	if p == null:
		return false
	if id == p.id:
		return true
	var e: SimEntity = Sim.get_entity(id)
	return e != null and e.owner_id == p.id

## Personagem (não monstro) que não é o jogador nem invocação dele: efeito dele passa pelo AccessSettings.ally_pass.
func _ally_fx_skip(e: SimEntity) -> bool:
	if e == null or AccessSettings.ally_fx == AccessSettings.Density.ALL:
		return false
	if e.kind == SimEntity.Kind.MONSTER or _own(e.id):
		return false
	return not AccessSettings.ally_pass()

func _mine(id: int) -> bool:
	var p: SimEntity = Sim.player
	if p == null:
		return false
	var e: SimEntity = Sim.get_entity(id)
	if e == null:
		return false
	if e == p or e.owner_id == p.id:
		return true
	return p.party_id >= 0 and e.party_id == p.party_id

func _on_heal(_src: int, target_id: int, amount: int) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	if t and t.map_id == main.current_map_id and amount > 0:
		if not _own(target_id) and not _own(_src) and not AccessSettings.ally_pass():
			return                             # cura dos outros: reduzida/desligada (AccessSettings)
		_float_text(t.position + Vector3(0, 1.7 * t.scale, 0), "+%d" % amount, Color(0.5, 1, 0.5), 1.1, t.id)
		SkillFx.burst(self, t.position + Vector3(0, 0.3, 0), "heal", 14, Vector3.UP, 0.35)

## Ato V: passivo de ascensão lançou uma skill sozinho: "Auto: <skill>" sobre quem lançou (só o seu e o do grupo visível).
func _on_asc_auto(entity_id: int, skill_id: String) -> void:
	var e: SimEntity = Sim.get_entity(entity_id)
	if e == null or e.map_id != main.current_map_id or (not _own(entity_id) and not AccessSettings.ally_pass()):
		return
	var s: SkillDef = GameData.skills.get(skill_id)
	_float_text(e.position + Vector3(0, 2.1 * e.scale, 0), "Auto: %s" % (s.name if s else skill_id), Color(1.0, 0.85, 0.45), 0.8, e.id)

func _on_block(target_id: int) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	if t and t.map_id == main.current_map_id:
		_ring(t.position + Vector3(0, 0.8, 0), 0.6, Color(0.7, 0.8, 1), 0.25, true)

## Golpe por fora do arco: o jogador precisa saber por que a guarda não segurou.
func _on_guard_flanked(target_id: int) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	if t and t.map_id == main.current_map_id and t == Sim.player:
		_float_text(t.position + Vector3(0, 2.6 * t.scale, 0), "FLANQUEADO!", Color(1.0, 0.45, 0.3), 1.2, t.id, true)

## Impacto no escudo: leque na direção do golpe e faíscas na cor do escudo; aparar acende em dourado e congela um instante.
func _on_shield_block(target_id: int, attacker_id: int, theme: String, parried: bool, from: Vector3) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	var a: SimEntity = Sim.get_entity(attacker_id)
	if t == null or t.map_id != main.current_map_id:
		return
	var d := from - t.position     # origem do golpe (projétil, área, investida), não onde o atacante está agora
	d.y = 0.0
	var dir: Vector3 = d.normalized() if d.length() > 0.01 else t.forward()
	var at := t.position + dir * 0.75 + Vector3(0, 0.85, 0)
	var th := "holy" if parried else theme
	SkillFx.sector(self, t.position + Vector3(0, 0.1, 0), dir, 3.0 if parried else 2.1, 160.0 if parried else 120.0, th, 0.34)
	SkillFx.burst(self, at, th, 70 if parried else 34, dir + Vector3.UP * 0.5, 0.35)
	SkillFx.flash(self, at, th, 6.0 if parried else 3.0, 8.0 if parried else 5.0)
	_ring(t.position + Vector3(0, 0.15, 0), 2.6 if parried else 1.6, SkillFx.col(th), 0.35)
	if parried:
		_ring(at, 1.5, Color(1.0, 0.9, 0.5), 0.35, true)
		SkillFx.slash_x(self, at, "holy", 2.0)
		_float_text(t.position + Vector3(0, 3.0 * t.scale, 0), "APARADO!", Color(1.0, 0.86, 0.3), 1.6, t.id, true)
		if t == Sim.player or a == Sim.player:
			_local_stop(5, [t.id, a.id] if a else [t.id])

## hit_stop da sim: SEMPRE local (C2, combat-plan 2026-11-23), nunca Engine.time_scale. Golpe de família com arco
## congela quem bateu e quem apanhou com o stop_mult da família (WeaponArcs); o resto (golpe de monstro, projétil,
## golpe sem arco) congela os mesmos dois pelos quadros da sim, com teto Balance.HIT_STOP_CAP_FRAMES.
## attacker_id < 0 = golpe à distância (projétil, área longe; WorldSim.contact_stop): só quem apanha para, e o evento
## nunca consome o arco de um golpe corpo a corpo do mesmo quadro (onda 1 da animação, B3).
func _on_hit_stop_event(frames: int, attacker_id: int = -1, target_ids: Array = []) -> void:
	if attacker_id >= 0 and arcs.on_hit_stop(frames):
		camera.add_shake(0.03 * frames)
		return
	_local_stop(frames, stop_ids(attacker_id, target_ids))

## Quem segura o quadro no hit-stop: os alvos e, só se veio de contato (attacker_id >= 0), quem bateu. Puro (teste).
static func stop_ids(attacker_id: int, target_ids: Array) -> Array:
	var ids: Array = [attacker_id] if attacker_id >= 0 else []
	ids.append_array(target_ids)
	return ids

## Parada local: as views da lista seguram o quadro (EntityView.hit_react); o resto do mundo segue.
func _local_stop(frames: int, ids: Array) -> void:
	var stop := minf(float(frames), float(Balance.HIT_STOP_CAP_FRAMES)) / 60.0
	if main != null:
		for id in ids:
			var v = main.views.get(id)
			if v:
				v.hit_react(Vector3.ZERO, stop)
	if camera:
		camera.add_shake(0.03 * frames)

## Golpe final de "strikes" (Golpe do Cruzado): clarão e tremida a mais (só apresentação).
const STRIKE_FINAL_FLASH := 4.0
const STRIKE_FINAL_SHAKE := 0.12

## O evento é o último golpe da sequência de quem está na origem (channel_done já contou todos)?
func _strike_final(s: SkillDef, origin: Vector3) -> bool:
	for o in Sim.map_entities(main.current_map_id):
		if o.current_skill != null and o.current_skill.id == s.id and o.position.distance_to(origin) < 0.05:
			return o.channel_done >= Combat.strike_count(s.effects["strikes"])
	return false

## Tema visual: o da skill (`vfx`), ou a aparência do básico da build (`look`); sem nenhum, físico.
static func theme_of(s: SkillDef) -> String:
	if s == null:
		return ""
	if s.vfx != "":
		return s.vfx
	return s.look if s.look != "" else "physical"

## raio-marcador do evento skill_effect do tiro que atravessou (WorldSim._apply_skill; aim = o último da fila)
const PIERCE_TRACE := -3.0
## raio-marcador da batida dos martelos que giram (efeito "orbit", AuraSystem.orbit_tick)
const ORBIT_PULSE := -2.0
const ORBIT_DRAW_R := 0.8                  # os martelos giram a 80% do raio do golpe (dentro do aro, lê como "pega quem está perto")
## skills de martelo de luz que caem do céu (SkillFx.falling_hammer na preparação, pousa no tick do dano)
static func falling_hammer_skill(s: SkillDef) -> bool:
	return s != null and "hammer" in s.id and s.vfx == "holy" and (s.target == SkillDef.Target.GROUND or (s.target == SkillDef.Target.TARGET and s.kind == SkillDef.Kind.MAGICAL))
const FUSION_THEMES := {"fire": "fire", "frost": "ice", "storm": "lightning"}

## Tema da Fusão Elemental pela forma do elemental de quem lançou (quem está na origem do evento).
func _fusion_theme(origin: Vector3, fallback: String) -> String:
	for o in Sim.map_entities(main.current_map_id):
		if o.is_character() and o.position.distance_to(origin) < 0.05:
			return FUSION_THEMES.get(ElementalSystem.default_form(o), fallback)
	return fallback

## Efeito da skill: desenha dentro da camada dela (SkillFx.TIERS: tetos de tamanho, clarão, alfa e partículas; V1).
func _on_skill_effect(skill_id: String, origin: Vector3, aim: Vector3, radius: float) -> void:
	SkillFx.tier = SkillFx.tier_of(GameData.skill_or_basic(skill_id))
	_skill_effect_body(skill_id, origin, aim, radius)
	SkillFx.tier = "skill"

## Efeito da skill pelo TEMA (SkillDef.vfx) e na FORMA real da hitbox (SkillFx).
func _skill_effect_body(skill_id: String, origin: Vector3, aim: Vector3, radius: float) -> void:
	if Sim.ticking_map != "" and Sim.ticking_map != main.current_map_id:
		return                 # efeito de outro mapa (a sim roda todos): antes aparecia no seu, nas coordenadas do outro
	if Sim.player and origin.distance_to(Sim.player.position) > main.VIEW_CULL_DIST and aim.distance_to(Sim.player.position) > main.VIEW_CULL_DIST:
		return                 # longe da tela: ninguém vê
	if skill_id == ChoirSystem.BARRIER_SKILL + "_stop":      # projétil barrado na borda da Barreira Sagrada
		_ring(aim, radius, DOME_COLOR, 0.3, true)
		return
	if skill_id.ends_with("_bolt") and GameData.skills.has(skill_id.trim_suffix("_bolt")):     # Coração do Bosque: Fogo Lunar da árvore no alvo
		var bs: SkillDef = GameData.skills[skill_id.trim_suffix("_bolt")]
		_beam(origin + Vector3(0, 2.6, 0), aim + Vector3(0, 0.9, 0), origin.distance_to(aim), Color(0.75, 0.85, 1.0), 0.3)
		SkillFx.burst(self, aim + Vector3(0, 0.9, 0), theme_of(bs), 10, Vector3.UP, 0.4)
		return
	var s: SkillDef = GameData.skill_or_basic(skill_id)
	if s == null:
		return
	if AccessSettings.ally_fx != AccessSettings.Density.ALL and not skill_id.begins_with("mob_") and _ally_fx_skip(arcs._attacker(skill_id, origin)):
		return                 # efeito de outro personagem (grupo, bot): reduzido/desligado; o seu e os de monstro sempre
	var th := theme_of(s)
	_build_accent(s, skill_id, origin, aim, radius)     # V4: forma/cor da build por cima do tema (Supremas inclusas)
	if s.ultimate or skill_id.begins_with("ber_ult_"):
		_ult_b1_fx(skill_id, origin, aim)     # Supremas B1: estandarte, árvore, fendas...
	if custom_fx_of(s) != "":
		_custom_fx(s, th, origin, aim, radius)    # V1: saltos (Sete Ventos, Lua Rubra) e Oferenda têm forma própria
		return
	if s.effects.has("elem_fusion"):                      # Fusão: a cor/forma do elemento do elemental de quem lançou
		th = _fusion_theme(origin, th)
	if s.ultimate and th == "lightning" and s.effects.get("storm") is Dictionary and origin.distance_to(aim) < 0.05:
		_sky_bolt(aim, Color(0.78, 0.88, 1.0), 0.3)     # Olho da Tempestade: o raio cai do céu
		SkillFx.burst(self, aim + Vector3(0, 0.5, 0), th, 14, Vector3.UP, 0.6)
		SkillFx.circle(self, aim, maxf(0.8, radius), th, 0.25)
		return
	if radius == ORBIT_PULSE:                              # batida dos Martelos Abençoados (AuraSystem.orbit_tick): faíscas em volta
		var rr := float(s.radius)
		SkillFx.burst(self, origin + Vector3(0, 0.7, 0), th, 14, Vector3.UP, rr * 0.7, 0.8)
		return
	if radius <= PIERCE_TRACE:                             # tiro que atravessou a fila (Tiro Fantasma): rastro até o último
		SkillFx.gunshot(self, origin + Vector3(0, 1.1, 0), aim + Vector3(0, 0.9, 0), true)
		return
	if s.effects.has("explode") and origin.distance_to(aim) < 0.05:      # Bola de Fogo: explosão no impacto, no raio real
		SkillFx.explosion(self, aim, radius, th)
		SkillFx.circle(self, aim, radius, th, 0.35)
		return
	if th == "physical" and skill_id.begins_with("mob_"):    # golpe físico de monstro: impacto quente (leque branco lia como aviso "neutro")
		th = MOB_HIT_THEME
	# área no chão de golpe de monstro é sempre carmim (verde/branco nunca é golpe); o tema fica só nas partículas
	var area_th := MOB_HIT_THEME if skill_id.begins_with("mob_") and s.kind != SkillDef.Kind.BUFF and s.kind != SkillDef.Kind.HEAL else th
	if skill_id == ChoirSystem.ANGEL_SKILL and origin.distance_to(aim) > 0.5 and radius <= 0.0:      # o anjo cura: fio de luz até o aliado
		_beam(origin + Vector3(0, Balance.ANGEL_HOVER, 0), aim + Vector3(0, 1.0, 0), origin.distance_to(aim), DOME_COLOR, 0.35)
		SkillFx.burst(self, aim + Vector3(0, 1.0, 0), th, 10, Vector3.UP, 0.4)
		return
	var basic := skill_id.begins_with("basic_")
	if radius < 0.0 and s.effects.has("bounce"):      # escudo arremessado batendo num alvo
		SkillFx.ricochet(self, aim, th)
		return
	var dir := aim - origin
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else Vector3.FORWARD
	if s.effects.get("shot", false) and not basic:       # pistola do Corsário: clarão na boca do cano e rastro da bala
		_pistol_fx(s, origin, aim, dir, radius)
		return
	match s.target:
		SkillDef.Target.GROUND:
			if s.effects.get("dash_to_aim", false):      # gancho: a corda vai da mão até onde ele chegou
				SkillFx.rope(self, origin + Vector3(0, 1.0, 0) - dir * 0.4, aim + Vector3(0, 1.0, 0))
			if s.effects.has("fire_wall"):               # muralha: a faixa de fogo é desenhada pela armadilha (_fire_wall_fx)
				SkillFx.flash(self, aim + Vector3(0, 0.6, 0), th, 2.5, radius * 1.5)
				return
			_ground_impact(s, th, aim, radius, area_th)
			if s.kind == SkillDef.Kind.PHYSICAL and not falling_hammer_skill(s):     # martelo que cai do céu: sem crescente de arma em quem chamou
				arcs.swing(skill_id, s, th, origin, dir)     # salto de arma corpo a corpo: crescente onde caiu (WeaponArcs)
		SkillDef.Target.SELF:
			if s.kind == SkillDef.Kind.BUFF or s.kind == SkillDef.Kind.HEAL or s.effects.has("shield"):
				SkillFx.burst(self, origin + Vector3(0, 0.8, 0), th, 18, Vector3.UP, 0.4)
				if s.effects.get("aura") is Dictionary:      # aura liga: onda até o alcance dela e coluna de luz
					SkillFx.circle(self, origin, float(s.effects["aura"].get("radius", 8.0)), th, 0.9)
					SkillFx.column(self, origin, 0.9, th, 0.6)
					SkillFx.flash(self, origin + Vector3(0, 1.0, 0), th, 2.5, 6.0)
				if s.kind == SkillDef.Kind.HEAL and radius > 2.0:
					SkillFx.circle(self, origin, radius, th, 0.6)
			elif s.effects.has("orbit"):            # Martelos Abençoados: aro do raio real e clarão (os martelos vêm do buff)
				SkillFx.circle(self, origin, maxf(radius, 1.0), area_th, 0.5)
				SkillFx.flash(self, origin + Vector3(0, 1, 0), th, 2.2, maxf(radius, 1.0) * 1.6)
				SkillFx.burst(self, origin + Vector3(0, 0.8, 0), th, 20, Vector3.UP, 0.5)
			else:
				# golpe em volta de si (giro, nova, provocar): aro que abre até o raio real + partículas em anel
				var drew := s.kind == SkillDef.Kind.PHYSICAL and arcs.swing(skill_id, s, th, origin, dir)
				if WeaponArcs.self_ring(drew, arcs.last_form_id if drew else ""):
					SkillFx.circle(self, origin, maxf(radius, 1.0), area_th, 0.5)     # pisão das formas de bicho (QUIET_FORMS): só as marcas (impacto, não aviso)
				if drew:
					pass                           # giro de família com arco: o aro do golpe substitui leque e partículas
				elif s.kind == SkillDef.Kind.PHYSICAL:
					SkillFx.burst(self, origin + Vector3(0, 0.5, 0), th, 30, Vector3.UP, maxf(radius, 1.0) * 0.6)
					SkillFx.sector(self, origin, dir, maxf(radius, 1.0) * 0.9, 360.0, area_th, 0.3)
				else:
					SkillFx.burst(self, origin + Vector3(0, 0.5, 0), th, 30, Vector3.UP, maxf(radius, 1.0) * 0.6)
					SkillFx.flash(self, origin + Vector3(0, 1, 0), th, 1.8, maxf(radius, 1.0) * 1.6)
		SkillDef.Target.CONE:
			if s.effects.get("strikes") is Dictionary and _strike_final(s, origin):
				# golpe final da sequência (crítico garantido): clarão e faíscas onde a arma cai, tremida maior
				var hit_at := origin + dir * radius * 0.6
				SkillFx.flash(self, hit_at + Vector3(0, 0.8, 0), th, STRIKE_FINAL_FLASH, radius * 1.4)
				SkillFx.burst(self, hit_at + Vector3(0, 0.5, 0), th, 26, Vector3.UP, 0.45, 1.3)
				camera.add_shake(STRIKE_FINAL_SHAKE)
			if "hammer" in skill_id and s.kind == SkillDef.Kind.PHYSICAL and not basic:     # Martelo dos Justos: a onda de luz corre pelo leque
				SkillFx.decal_sector(self, origin, dir, radius, s.cone_angle_deg, th, 0.6)
				SkillFx.sector(self, origin, dir, radius, s.cone_angle_deg, th, 0.4, 0.3)
				SkillFx.burst(self, origin + dir * 0.9 + Vector3(0, 0.2, 0), th, 26, Vector3.UP, 0.5, 1.2)
				SkillFx.burst(self, origin + dir * radius * 0.75 + Vector3(0, 0.4, 0), th, 18, dir + Vector3.UP * 0.6, 0.6)
				camera.add_shake(0.1)
			if arcs.swing(skill_id, s, th, origin, dir):
				pass                           # família com arco: o crescente do tamanho do cone substitui leque e partículas
			elif basic:                        # básico: o tema da build num rastro curto (não compete com as skills)
				if th != "physical":
					SkillFx.sector(self, origin, dir, radius, s.cone_angle_deg, th, 0.26)
					SkillFx.burst(self, origin + dir * radius * 0.75 + Vector3(0, 0.7, 0), th, 12, dir + Vector3.UP * 0.5, 0.35)
			else:
				SkillFx.sector(self, origin, dir, radius, s.cone_angle_deg, area_th, 0.32)
				SkillFx.burst(self, origin + dir * radius * 0.7 + Vector3(0, 0.6, 0), th, 18, dir + Vector3.UP * 0.4, 0.4)
		SkillDef.Target.DIRECTION:
			if s.effects.has("dash"):
				var path := Vector2(aim.x - origin.x, aim.z - origin.z).length()    # investida barrada desenha só o que andou
				SkillFx.streak(self, origin, dir, minf(path, float(s.effects["dash"])), th)
				if not mob_hit_ground_free(skill_id):
					SkillFx.decal_line(self, origin, dir, path, s.radius * 2.0, th, 0.45)
				if s.kind == SkillDef.Kind.PHYSICAL:
					arcs.swing(skill_id, s, th, origin, dir, -1.0, aim)     # bote/investida de bicho: garras onde pousou (WeaponArcs)
			elif s.projectile_speed <= 0.0:
				SkillFx.wave(self, origin, dir, s.range, maxf(s.radius * 2.0, 0.6), th, 0.35, area_th, not mob_hit_ground_free(skill_id))
		SkillDef.Target.TARGET:
			if s.effects.has("pull"):            # gancho de chefe: a corda vai de quem puxa até quem foi puxado
				SkillFx.rope(self, origin + Vector3(0, 1.0, 0) + dir * 0.4, aim + Vector3(0, 1.0, 0))
			if s.kind == SkillDef.Kind.HEAL or s.kind == SkillDef.Kind.BUFF:
				SkillFx.column(self, aim, 0.7, th, 0.55)
				SkillFx.burst(self, aim + Vector3(0, 0.4, 0), th, 18, Vector3.UP, 0.4)
			else:
				if s.kind == SkillDef.Kind.PHYSICAL and (not arcs.swing(skill_id, s, th, origin, dir, clampf(origin.distance_to(aim) + 0.4, 1.2, 3.0)) or arcs.last_form):
					SkillFx.slash_x(self, aim, th, 1.5)     # forma de bicho: garras no chão E o corte no alvo (decisão 2026-11-15)
				SkillFx.burst(self, aim + Vector3(0, 0.8, 0), th, 22, Vector3.UP, 0.3)
				if th == "fire" and s.radius > 1.0:          # Combustão, Choque Térmico: o alvo explode
					SkillFx.explosion(self, aim, s.radius, th)
					SkillFx.column(self, aim, 0.7, th, 0.4)
					camera.add_shake(0.1)
				if th == "lightning":
					# raio sai da mão até o alvo e, se a skill acerta vários, pula pros vizinhos
					var hand := origin + Vector3(0, 1.0, 0) + dir * 0.4
					var prev := aim + Vector3(0, 0.8, 0)
					SkillFx.arc_bolt(self, hand, prev)
					SkillFx.flash(self, prev, th, 2.0)
					if s.max_targets > 1:
						var hops := 0
						for o in Sim.map_entities(main.current_map_id):
							if hops >= mini(s.max_targets - 1, 4) or not o.is_alive() or o.kind != SimEntity.Kind.MONSTER:
								continue
							var op: Vector3 = o.position + Vector3(0, 0.8, 0)
							if op.distance_to(prev) > 0.6 and op.distance_to(aim) < maxf(radius, 1.0) + o.radius:     # só quem o raio real alcança (antes 5 m fixos)
								SkillFx.arc_bolt(self, prev, op)
								prev = op
								hops += 1
				elif th in ["holy", "lunar"] and s.kind != SkillDef.Kind.PHYSICAL:
					SkillFx.column(self, aim, 0.6, th, 0.45)
				if s.radius > 1.0:
					SkillFx.circle(self, aim, s.radius, th, 0.45)

## Pistola (skills com "shot"): o tiro sai da mão esquerda. Alvo único = um rastro; leque (Bordada) = vários rastros
## espalhados no cone; Tiro Entre os Olhos = tiro grosso e tremida de câmera.
## Golpe em linha de monstro (Empalar, Estocada): depois do impacto não deixa faixa no chão. A faixa rosa sem borda
## ficava 0,45 s e lia como um aviso fora da gramática (arte R2 #6); o aviso de verdade é o _telegraph, antes do golpe.
## Acento da build (V4, BuildAccent): rajada pequena da forma/cor da build no ponto do efeito, sempre no ar.
## Fora: monstro, básico (repete demais), batida dos martelos que giram e o rastro do tiro que atravessou.
func _build_accent(s: SkillDef, skill_id: String, origin: Vector3, aim: Vector3, radius: float) -> void:
	if skill_id.begins_with("mob_") or skill_id.begins_with("basic_") or radius == ORBIT_PULSE or radius <= PIERCE_TRACE:
		return
	var key := BuildAccent.of_skill(s, arcs._attacker(skill_id, origin) if s.build == "" else null)
	if key == "":
		return
	var dir := aim - origin
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else Vector3.FORWARD
	var r := maxf(radius, 1.0)
	var extra := 4 if s.ultimate else 0
	match s.target:
		SkillDef.Target.TARGET:
			BuildAccent.burst(self, aim + Vector3(0, 0.9, 0), key, 8 + extra, Vector3.UP, 0.3)
		SkillDef.Target.GROUND:
			BuildAccent.burst(self, aim + Vector3(0, 0.5, 0), key, 10 + extra, Vector3.UP, minf(r * 0.35, 1.4))
		SkillDef.Target.CONE:
			BuildAccent.burst(self, origin + dir * r * 0.6 + Vector3(0, 0.8, 0), key, 9 + extra, dir + Vector3.UP * 0.5, 0.4)
		SkillDef.Target.SELF:
			BuildAccent.burst(self, origin + Vector3(0, 0.7, 0), key, 10 + extra, Vector3.UP, clampf(r * 0.3, 0.6, 1.2))     # em volta: a cabeça chibi esconde o centro
		_:
			BuildAccent.burst(self, origin + dir * 0.8 + Vector3(0, 1.0, 0), key, 7 + extra, dir + Vector3.UP * 0.3, 0.2)

static func mob_hit_ground_free(skill_id: String) -> bool:
	return skill_id.begins_with("mob_")

func _pistol_fx(s: SkillDef, origin: Vector3, aim: Vector3, dir: Vector3, radius: float) -> void:
	var left := Vector3.UP.cross(dir).normalized()
	var muzzle := origin + Vector3(0, 0.95, 0) + dir * 0.6 + left * 0.22
	var big := s.effects.has("combo_spend")
	match s.target:
		SkillDef.Target.CONE:
			var n := 5
			for i in range(n):
				var a := deg_to_rad(s.cone_angle_deg) * (float(i) / float(n - 1) - 0.5)
				var d2 := dir.rotated(Vector3.UP, a)
				SkillFx.gunshot(self, muzzle, origin + d2 * radius * randf_range(0.75, 1.0) + Vector3(0, 0.8, 0), i == n / 2)
			SkillFx.sector(self, origin, dir, radius, s.cone_angle_deg, "fire", 0.22)
			camera.add_shake(0.08)
		_:
			var hit := aim + Vector3(0, 0.85, 0)
			if s.effects.has("bounce"):
				if radius < 0.0:                              # bala ricocheteando entre alvos: só o estalo no alvo
					SkillFx.ricochet(self, aim, "fire")
				else:                                         # disparo: clarão e fumaça (a bala é o projétil)
					SkillFx.gunshot(self, muzzle, hit, false, false)
				return
			if s.range <= 3.0:                                # Corte e Tiro: o corte primeiro, o tiro à queima-roupa
				SkillFx.slash_x(self, aim, "physical", 1.3)
			SkillFx.gunshot(self, muzzle, hit, big)
			if big:
				SkillFx.explosion(self, aim, 0.9, "fire")
				camera.add_shake(0.12)

## Impacto no chão por tema (o círculo sempre tem o raio real).
func _ground_impact(s: SkillDef, th: String, at: Vector3, radius: float, area_th: String = "") -> void:
	SkillFx.circle(self, at, radius, area_th if area_th != "" else th, 0.6)
	match th:
		"fire":
			if "meteor" in s.id or "phoenix" in s.id:
				pass     # a queda começou na preparação (_on_skill_cast) e explode exatamente agora
			else:
				SkillFx.explosion(self, at, radius, th)
		"lightning":
			SkillFx.bolt(self, at)
			SkillFx.burst(self, at + Vector3(0, 0.2, 0), th, 24, Vector3.UP, radius * 0.4)
		"holy", "lunar":
			if falling_hammer_skill(s):
				camera.add_shake(0.1)     # o martelo (preparação) pousa agora e faz o estouro
				return
			if s.ultimate:                 # Sol do Julgamento: facho estreito + raios no chão (antes a coluna larga lavava a tela de creme)
				SkillFx.column(self, at, radius * 0.25, th, 0.6)
				SkillFx.sun_rays(self, at, radius, th, 12, 0.9)
			else:
				SkillFx.column(self, at, radius * 0.55, th, 0.6)
			SkillFx.burst(self, at + Vector3(0, 0.3, 0), th, 26, Vector3.UP, radius * 0.4)
		"ice":
			SkillFx.burst(self, at + Vector3(0, 2.5, 0), th, 30, Vector3.DOWN, radius * 0.5, 1.2)
			SkillFx.burst(self, at + Vector3(0, 0.2, 0), th, 18, Vector3.UP, radius * 0.4)
		"earth":
			SkillFx.burst(self, at + Vector3(0, 0.1, 0), th, 30, Vector3.UP, radius * 0.45, 1.3)
			camera.add_shake(0.12)
		_:
			SkillFx.burst(self, at + Vector3(0, 0.3, 0), th, 30, Vector3.UP, radius * 0.45)

## Martelos girando na view de `e` (efeito "orbit"): troca os que já estavam (relançar renova o tempo).
## Duelo Supremo: leque prateado (arco da guarda, alcance da resposta) no chão à frente, que gira com o boneco.
func _guard_fan(e: SimEntity, b: Dictionary, duration: float) -> void:
	var view: Node3D = main.views.get(e.id)
	if view == null:
		return
	var ang := deg_to_rad(float(b["riposte_arc"]))
	var root := Node3D.new()
	root.name = "GuardFan"
	add_child(root)
	var fill := _fan(Balance.RIPOSTE_RANGE, ang, Color(GUARD_FAN, 0.10))
	var rim := _danger_rim("fan", Balance.RIPOSTE_RANGE, ang, 0.0, DANGER_RIM_W * 0.7)
	(rim.material_override as StandardMaterial3D).albedo_color = Color(GUARD_FAN, 0.7)
	root.add_child(fill)
	root.add_child(rim)
	var tw := root.create_tween()
	tw.tween_method(func(_v: float): _follow_fan(root, view, e), 0.0, 1.0, maxf(0.1, duration))
	tw.tween_callback(root.queue_free)
const GUARD_FAN := Color(0.85, 0.9, 1.0)
const VOID_DISC := Color(0.09, 0.04, 0.14)

func _follow_fan(root: Node3D, view: Node3D, e: SimEntity) -> void:
	if not is_instance_valid(view) or not e.is_alive():
		root.visible = false
		return
	root.global_position = view.global_position + Vector3(0, 0.06, 0)
	root.rotation.y = e.facing

func _orbit_fx(e: SimEntity, b: Dictionary, duration: float) -> void:
	var view: Node3D = main.views.get(e.id)
	if view == null:
		return
	var old := view.get_node_or_null("OrbitHammers")
	if old:
		old.queue_free()
	var ob: Dictionary = b["orbit"]
	var sk: SkillDef = GameData.skills.get(str(ob.get("skill", "")))
	var n := int(sk.effects.get("orbit", {}).get("count", 3)) if sk else 3
	var th := theme_of(sk) if sk else "holy"
	SkillFx.orbit_hammers(view, n, float(ob.get("radius", 2.5)) * ORBIT_DRAW_R, maxf(0.5, duration), th)

func _on_skill_cast(entity_id: int, skill_id: String, phase: String) -> void:
	if phase != "startup":
		return
	var e: SimEntity = Sim.get_entity(entity_id)
	if e == null or e.map_id != main.current_map_id or skill_id == "dash" or skill_id == "jump":
		return
	var s: SkillDef = GameData.skill_or_basic(skill_id)
	if _ally_fx_skip(e):
		return                 # preparação de outro personagem (AccessSettings); monstro nunca passa aqui (avisos ficam)
	# skill rápida (V2): brilho na arma / fagulha do tema na mão até o impacto (a pose armada já sai no 1º quadro)
	if WindupGlint.wants(e, s) and main.views.has(e.id):
		WindupGlint.spawn(self, main.views[e.id], s, theme_of(s))
	# meteoro: começa a cair já na preparação, pra chegar no chão no instante do dano
	if s and s.target == SkillDef.Target.GROUND and s.vfx == "fire" and ("meteor" in s.id or "phoenix" in s.id):
		SkillFx.meteor(self, e.skill_aim, s.radius, s.vfx, maxf(0.15, s.startup))
	if s and s.target == SkillDef.Target.GROUND and falling_hammer_skill(s):      # martelo de luz: cai já na preparação
		SkillFx.falling_hammer(self, Combat.clamp_aim(e, e.skill_aim, s.range), s.radius, s.vfx, maxf(0.15, s.startup))
	# magia no alvo: a marca cresce em cima de quem vai levar (lê de longe antes do impacto)
	if s and s.target == SkillDef.Target.TARGET and s.kind == SkillDef.Kind.MAGICAL and s.startup >= 0.2 and e.kind != SimEntity.Kind.MONSTER:
		var foe := _foe_under(e, s)
		if foe and main.views.has(foe.id):
			SkillFx.brand(self, main.views[foe.id], maxf(0.8, minf(s.radius, 3.0)), s.vfx, s.startup)
			if falling_hammer_skill(s):          # martelo de luz: cai do céu e bate no quadro do dano
				SkillFx.falling_hammer(self, foe.position, 1.4, s.vfx, s.startup)
	# preparação: magia junta energia do tema nas mãos; golpe lento mostra o aro de aviso
	if s and s.kind != SkillDef.Kind.PHYSICAL and s.startup >= 0.2:
		SkillFx.gather(self, e.position + Vector3(0, 1.0, 0) + e.forward() * 0.35, s.vfx, s.startup)
	elif s and s.startup >= 0.3 and e.kind != SimEntity.Kind.MONSTER:
		_ring(e.position, 0.7, SkillFx.col(s.vfx), s.startup, false, true)
	if s and e.kind == SimEntity.Kind.MONSTER and s.startup >= 0.25 and s.kind != SkillDef.Kind.BUFF and not s.effects.has("barrage") 			and not (s.boss_signature and s.target == SkillDef.Target.SELF):     # assinatura em volta: BossSigView
		_telegraph(e, s)          # chuva de chefe: cada círculo avisa sozinho (_on_hazard_placed)

## Inimigo que a magia TARGET vai pegar (o mesmo critério de Combat.select_targets, só leitura).
func _foe_under(e: SimEntity, s: SkillDef) -> SimEntity:
	var picked: Array = Combat.select_targets(e, s, e.skill_aim, Sim.map_entities(e.map_id))
	return picked[0] if not picked.is_empty() and picked[0] != e else null

## Gramática única de perigo (golpe de monstro, chuva de chefe; BossSigView usa as mesmas cores): área quente bem fraca,
## borda forte e um miolo que ENCHE do centro (faixa: da origem) até o instante do impacto. Verde/branco nunca é golpe.
## Lava é laranja com crosta escura e SEM borda: o aviso é carmim com borda creme que pulsa (nunca confunde com a lava).
const DANGER := Color(0.9, 0.08, 0.16)              # carmim: dano (mais vermelho que a lava laranja)
const DANGER_BASE_A := 0.14                          # área inteira desde o começo
const DANGER_FILL_A := 0.30                          # miolo que cresce (base + miolo ~ 0,4 no fim: o boneco continua visível)
const DANGER_FILL_START := 0.2                       # escala do miolo no quadro 0 (nunca só a borda creme)
const DANGER_RIM := Color(1.0, 0.95, 0.8, 0.95)      # borda creme (a lava não tem borda)
const DANGER_RIM_LOW_A := 0.45                       # alfa mínimo do pulso da borda
const DANGER_RIM_PULSE := 0.16                       # s de cada meia-batida do pulso
const DANGER_RIM_W := 0.14                           # m (chefe: × 1,6)
const MOB_HIT_THEME := "blood"                       # tema do impacto de golpe físico de monstro (SkillFx.PALETTE)

## Aviso de golpe de monstro: a área de verdade (círculo no chão, cone na frente, faixa da investida) na gramática de perigo.
const DANGER_CONTROL := Color(0.5, 0.26, 0.72)      # roxo: controle sem muito dano (raiz do Arquidruida); a borda creme continua
const CONTROL_TELEGRAPH := {"mob_entangle": true, "mob_lanista_duel": true, "mob_herald_chains": true, "mob_r3_exec_duel": true, "mob_r3_exec_duel_fast": true, "mob_r3_throne_duel": true}     # Ato V: Desafio e Correntes = controle   # skills de monstro que avisam em roxo (gramática: sombra/controle)

func _telegraph(e: SimEntity, s: SkillDef) -> void:
	var dur := maxf(0.2, s.startup)
	var mech := AccessSettings.Mech.CONTROL if CONTROL_TELEGRAPH.has(s.id) else AccessSettings.Mech.DAMAGE
	var dc := AccessSettings.tele_color(mech, DANGER_CONTROL if CONTROL_TELEGRAPH.has(s.id) else DANGER)
	var pat: TelePattern = TelePattern.new() if AccessSettings.patterns_on() else null     # modos de contraste: padrão por cima
	var root := Node3D.new()
	add_child(root)
	var rw := DANGER_RIM_W * (1.6 if e.monster_def and e.monster_def.is_boss else 1.0)
	var base: MeshInstance3D
	var fill: MeshInstance3D
	var rim: MeshInstance3D
	match s.target:
		SkillDef.Target.CONE:
			root.position = e.position + Vector3(0, 0.05, 0)
			root.rotation.y = e.facing
			var ang := deg_to_rad(s.cone_angle_deg)
			base = _fan(s.radius, ang, Color(dc, DANGER_BASE_A))
			fill = _fan(s.radius, ang, Color(dc, DANGER_FILL_A))
			rim = _danger_rim("fan", s.radius, ang, 0.0, rw)
			if pat:
				pat.fan(mech, s.radius, ang, DANGER_RIM, Color(dc, 0.55), 0.03)
		SkillDef.Target.DIRECTION:
			var length := float(s.effects.get("dash", s.range))
			var w := maxf(1.2, s.radius * 2.0)
			root.position = e.position + Vector3(0, 0.05, 0)
			root.rotation.y = e.facing
			base = _strip(length, w, Color(dc, DANGER_BASE_A))
			fill = _strip(length, w, Color(dc, DANGER_FILL_A))
			rim = _danger_rim("strip", w * 0.5, 0.0, length, rw)
			if pat:
				pat.strip(mech, Vector3.ZERO, Vector3(0, 0, 1), length, w, DANGER_RIM, Color(dc, 0.55), 0.03)
		_:
			var r := s.radius if s.radius > 0.0 else 1.6
			root.position = (e.skill_aim if s.target in [SkillDef.Target.GROUND, SkillDef.Target.TARGET] else e.position) + Vector3(0, 0.05, 0)     # alvo único: a marca fica em quem vai levar
			if s.target == SkillDef.Target.TARGET and not (e.monster_def and e.monster_def.is_boss):
				if _spot_taken(root.position, r):       # matilha batendo no mesmo alvo: 1 marca (6 empilhadas viravam disco opaco)
					root.queue_free()
					return
				_tele_spots.append([root, root.position, r])
			base = _disc(r, Color(dc, DANGER_BASE_A))
			fill = _disc(r, Color(dc, DANGER_FILL_A))
			rim = _danger_rim("disc", r, 0.0, 0.0, rw)
			if pat:
				pat.circle(mech, Vector3.ZERO, r, DANGER_RIM, Color(dc, 0.55), 0.03)
	_danger_grow(root, base, fill, rim, s.target == SkillDef.Target.DIRECTION, dur)
	_add_pattern(root, pat)

var _tele_spots: Array = []                          # [nó, posição, raio] das marcas em alvo único ainda vivas

func _spot_taken(at: Vector3, r: float) -> bool:
	_tele_spots = _tele_spots.filter(func(t: Array) -> bool: return is_instance_valid(t[0]))
	for t: Array in _tele_spots:
		if (t[1] as Vector3).distance_to(at) < 0.6 and absf(float(t[2]) - r) < 0.3:
			return true
	return false

## Chuva de chefe (MobSystem.place_barrage): círculo de perigo que enche até a hora da queda, como o aviso de golpe.
func _on_hazard_placed(map_id: String, pos: Vector3, radius: float, delay: float, _skill_id: String) -> void:
	if map_id != main.current_map_id:
		return
	var root := Node3D.new()
	add_child(root)
	root.position = pos + Vector3(0, 0.05, 0)
	var dc := AccessSettings.tele_color(AccessSettings.Mech.DAMAGE, DANGER)
	_danger_grow(root, _disc(radius, Color(dc, DANGER_BASE_A)), _disc(radius, Color(dc, DANGER_FILL_A)),
		_danger_rim("disc", radius, 0.0, 0.0, DANGER_RIM_W * 1.6), false, maxf(0.2, delay))
	if AccessSettings.patterns_on():
		var pat := TelePattern.new()
		pat.circle(AccessSettings.Mech.DAMAGE, Vector3.ZERO, radius, DANGER_RIM, Color(dc, 0.55), 0.03)
		_add_pattern(root, pat)

## Padrão do modo de contraste (TelePattern) montado uma vez no aviso; some junto com o `root`.
func _add_pattern(root: Node3D, pat: TelePattern) -> void:
	if pat == null:
		return
	var mi := pat.commit()
	if mi:
		mi.name = "TelePattern"
		root.add_child(mi)

## Golpe avisado de Suprema (aliado: StormSystem): mesma forma do aviso de chefe, mas em AREIA/dourado (gramática: dano
## de inimigo é vermelho; o seu nunca). O miolo cresce até o impacto.
const ALLY_STRIKE := Color(1.0, 0.78, 0.38)
const ALLY_STRIKE_RIM := Color(1.0, 0.95, 0.75, 0.9)
func _on_ally_strike(map_id: String, pos: Vector3, radius: float, delay: float, _skill_id: String) -> void:
	if map_id != main.current_map_id or delay <= 0.0:
		return
	var root := Node3D.new()
	add_child(root)
	root.position = pos + Vector3(0, 0.05, 0)
	var rim := _danger_rim("disc", radius, 0.0, 0.0, DANGER_RIM_W)
	(rim.material_override as StandardMaterial3D).albedo_color = ALLY_STRIKE_RIM
	_danger_grow(root, _disc(radius, Color(ALLY_STRIKE, 0.12)), _disc(radius, Color(ALLY_STRIKE, 0.26)), rim, false, maxf(0.15, delay))
	var s: SkillDef = GameData.skills.get(_skill_id)
	if s != null and s.vfx == "fire":           # meteoro / bala de canhão: cai do céu e chega junto com o golpe
		SkillFx.meteor(self, pos, radius, "fire", maxf(0.15, delay))

## Área da tempestade de Suprema: anel fino de areia no chão pela duração (segue o dono quando `follows`).
func _on_storm_started(map_id: String, owner_id: int, _skill_id: String, center: Vector3, radius: float, duration: float, follows: bool) -> void:
	if map_id != main.current_map_id:
		return
	var rim := _danger_rim("disc", radius, 0.0, 0.0, DANGER_RIM_W * 0.8)
	(rim.material_override as StandardMaterial3D).albedo_color = Color(ALLY_STRIKE, 0.55)
	add_child(rim)
	rim.position = center + Vector3(0, 0.06, 0)
	if follows and main.views.has(owner_id):
		rim.reparent(main.views[owner_id], false)
		rim.position = Vector3(0, 0.06, 0)
	var tw := rim.create_tween()
	tw.tween_interval(maxf(0.1, duration - 0.4))
	tw.tween_property(rim.material_override, "albedo_color:a", 0.0, 0.4)
	tw.tween_callback(rim.queue_free)
	var ss: SkillDef = GameData.skills.get(_skill_id)
	if ss != null and ss.vfx == "shadow" and not follows:     # Eclipse do Vazio: o disco escuro do vazio fica no chão (quase preto, não é aviso)
		var void_disc := _disc(radius, Color(VOID_DISC, 0.0))
		add_child(void_disc)
		void_disc.position = center + Vector3(0, 0.04, 0)
		var vm := void_disc.material_override as StandardMaterial3D
		var vt := void_disc.create_tween()
		vt.tween_property(vm, "albedo_color:a", 0.42, 0.35)
		vt.tween_interval(maxf(0.1, duration - 0.75))
		vt.tween_property(vm, "albedo_color:a", 0.0, 0.4)
		vt.tween_callback(void_disc.queue_free)

## Monta base + miolo + borda em `root`, o miolo cresce em `dur` s e o aviso some.
func _danger_grow(root: Node3D, base: MeshInstance3D, fill: MeshInstance3D, rim: MeshInstance3D, line: bool, dur: float) -> void:
	root.add_child(base)
	root.add_child(fill)
	root.add_child(rim)
	fill.position.y = 0.01
	rim.position.y = 0.02
	fill.scale = Vector3(1, 1, DANGER_FILL_START) if line else Vector3(DANGER_FILL_START, 1, DANGER_FILL_START)     # já nasce com miolo carmim
	var tw := create_tween()
	tw.tween_property(fill, "scale", Vector3.ONE, dur)
	tw.tween_callback(root.queue_free)
	var rm := rim.material_override as StandardMaterial3D      # borda pisca enquanto carrega (morre junto com o root)
	var pulse := root.create_tween().set_loops()
	pulse.tween_property(rm, "albedo_color:a", DANGER_RIM_LOW_A, DANGER_RIM_PULSE)
	pulse.tween_property(rm, "albedo_color:a", DANGER_RIM.a, DANGER_RIM_PULSE)

## Borda do aviso (`w` m de largura): "disc" raio r; "fan" arco r de abertura `ang` + os dois lados; "strip" retângulo
## de meia-largura r e `length` para +z.
func _danger_rim(kind: String, r: float, ang: float, length: float, w: float) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match kind:
		"strip":
			var x := r
			_rim_quad(st, Vector3(-x, 0, 0), Vector3(-x + w, 0, 0), Vector3(-x + w, 0, length), Vector3(-x, 0, length))
			_rim_quad(st, Vector3(x - w, 0, 0), Vector3(x, 0, 0), Vector3(x, 0, length), Vector3(x - w, 0, length))
			_rim_quad(st, Vector3(-x, 0, length - w), Vector3(x, 0, length - w), Vector3(x, 0, length), Vector3(-x, 0, length))
			_rim_quad(st, Vector3(-x, 0, 0), Vector3(x, 0, 0), Vector3(x, 0, w), Vector3(-x, 0, w))
		_:
			var full := kind == "disc"
			var a0 := 0.0 if full else -ang * 0.5
			var span := TAU if full else ang
			var n := maxi(8, int(48.0 * span / TAU))
			for i in range(n):
				var t0 := a0 + span * i / n
				var t1 := a0 + span * (i + 1) / n
				var d0 := Vector3(sin(t0), 0, cos(t0))
				var d1 := Vector3(sin(t1), 0, cos(t1))
				_rim_quad(st, d0 * (r - w), d0 * r, d1 * r, d1 * (r - w))
			if not full:
				for t in [a0, a0 + span]:
					var d := Vector3(sin(t), 0, cos(t))
					var sd := Vector3(d.z, 0, -d.x) * (w * 0.5)
					_rim_quad(st, -sd, sd, d * r + sd, d * r - sd)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _flat_mat(DANGER_RIM)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

static func _rim_quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for v: Vector3 in [a, b, c, a, c, d]:
		st.add_vertex(v)

func _flat_mat(col: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = col
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.disable_fog = true
	return m

func _disc(r: float, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = 0.02
	cm.radial_segments = 32
	mi.mesh = cm
	mi.material_override = _flat_mat(col)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

## Leque no chão apontando para +z local (frente do monstro).
func _fan(r: float, angle: float, col: Color) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 20
	for i in range(n):
		var a0 := -angle * 0.5 + angle * i / n
		var a1 := -angle * 0.5 + angle * (i + 1) / n
		st.add_vertex(Vector3.ZERO)
		st.add_vertex(Vector3(sin(a0) * r, 0, cos(a0) * r))
		st.add_vertex(Vector3(sin(a1) * r, 0, cos(a1) * r))
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _flat_mat(col)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

## Faixa da investida: começa no monstro e vai `length` para a frente.
func _strip(length: float, w: float, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(w, 0.02, length)
	mi.mesh = bm
	mi.material_override = _flat_mat(col)
	mi.position.z = length * 0.5
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var holder := MeshInstance3D.new()
	holder.add_child(mi)
	return holder

## Buff/escudo: estouro curto no tema (BuffLooks) quando entra; aura ligada ganha o anel no chão.
func _on_buff(entity_id: int, buff_id: String, duration: float) -> void:
	var e: SimEntity = Sim.get_entity(entity_id)
	if e == null or e.map_id != main.current_map_id or not main.views.has(entity_id):
		return
	if buff_id == Balance.BRAVADO_BUFF:          # Bravata: só o número subindo em cima da cabeça (o HUD mostra as cargas)
		if _mine(entity_id):
			_float_text(e.position + Vector3(0, 2.3 * e.scale, 0), "Bravata %d" % e.buff_stacks(buff_id), Color(1.0, 0.8, 0.4), 0.6, e.id)
		return
	for b in e.buffs:                            # Dados da Sorte: o que saiu nos dados
		if b.get("id") == buff_id and b.has("label") and _mine(entity_id):
			_float_text(e.position + Vector3(0, 2.6 * e.scale, 0), "Dados: %s!" % b["label"], Color(1.0, 0.92, 0.5), 1.2, e.id)
	if buff_id.begins_with("form_"):
		_transform_fx(e, buff_id.substr(5))
		return
	for b in e.buffs:                            # Martelos Abençoados: martelos girando em volta enquanto o buff dura
		if b.get("id") == buff_id and b.get("orbit") is Dictionary:
			_orbit_fx(e, b, duration)
		if b.get("id") == buff_id and b.has("riposte_arc"):     # Duelo Supremo: o arco da guarda no chão, virando com ele
			_guard_fan(e, b, duration)
	if buff_id.ends_with("_off"):
		return
	var lk: Dictionary = BuffLooks.look(buff_id, e)
	var th: String = lk.get("theme", "holy")
	var aura_b: Dictionary = {}
	for b in e.buffs:
		if b.get("id") == buff_id and (b.get("toggle", false) or b.has("aura_from")):
			aura_b = b
	if not aura_b.is_empty():
		_aura_ring(e, buff_id, th, aura_b)
		return
	if buff_id == "juramento" or duration < 0.0:     # Juramento acumula a cada bloqueio (o HUD conta)
		return
	# estouro curto na entrada; o que fica enquanto dura é da BuffAura (no próprio boneco)
	var sc := e.scale
	if BuffLooks.QUIET_ENTRY.has(buff_id):          # ferino: anel cinza, sem estouro de tema (nada de roxo)
		_ring(e.position, 0.9 * sc, lk.get("color", Color(0.6, 0.6, 0.56)), 0.4, false, false)
		return
	SkillFx.burst(self, e.position + Vector3(0, 0.9 * sc, 0), th, 18, Vector3.UP, 0.3 * sc, sc)
	_ring(e.position, 0.9 * sc, SkillFx.col(th, 0), 0.4, false, false)

## Auras ligadas: [entity_id, buff_id] -> nó; some quando o buff sai (desligou, saiu do raio, morreu).
var _auras: Dictionary = {}
var _aura_poll := 0.0

# ---------------------------------------------------------------------------
# Barreira Sagrada (Bispo ascendido): cúpula de luz que anda com o Bispo. Lê Sim.maps[mapa]["barriers"] (ChoirSystem).
# ---------------------------------------------------------------------------
const DOME_COLOR := Color(1.0, 0.88, 0.5)
var _domes: Dictionary = {}       # id da cúpula -> Node3D

func _make_dome(radius: float) -> Node3D:
	var root := Node3D.new()
	var shell := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = radius; sm.height = radius; sm.is_hemisphere = true; sm.radial_segments = 32; sm.rings = 10
	shell.mesh = sm
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(DOME_COLOR.r, DOME_COLOR.g, DOME_COLOR.b, 0.13)
	m.rim_enabled = false
	m.emission_enabled = true
	m.emission = DOME_COLOR
	m.emission_energy_multiplier = 0.6
	m.disable_receive_shadows = true
	shell.material_override = m
	shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shell.name = "Shell"
	root.add_child(shell)
	var rim := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = radius - 0.12; tm.outer_radius = radius; tm.rings = 48; tm.ring_segments = 5
	rim.mesh = tm
	rim.material_override = Materials.glow(Color(DOME_COLOR.r, DOME_COLOR.g, DOME_COLOR.b, 0.85), 2.2)
	rim.position.y = 0.06
	rim.scale.y = 0.35
	root.add_child(rim)
	var floor_disc := _disc(radius, Color(DOME_COLOR.r, DOME_COLOR.g, DOME_COLOR.b, 0.1))
	floor_disc.position.y = 0.04
	root.add_child(floor_disc)
	root.scale = Vector3.ONE * 0.05
	add_child(root)
	create_tween().tween_property(root, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	return root

func _update_domes(delta: float) -> void:
	var list: Array = Sim.maps.get(main.current_map_id, {}).get("barriers", []) if main != null else []
	if list.is_empty() and _domes.is_empty():
		return
	var live := {}
	for b in list:
		var id: int = b["id"]
		live[id] = true
		var pos: Vector3 = b["pos"]
		var n: Node3D = _domes.get(id)
		if n == null or not is_instance_valid(n):
			n = _make_dome(float(b["radius"]))
			n.position = pos
			_domes[id] = n
		n.position = n.position.lerp(pos, minf(1.0, delta * 20.0))
		var shell := n.get_node_or_null("Shell") as MeshInstance3D
		if shell:        # pulsa de leve; nos primeiros BARRIER_HOLD s do santuário (nó dos 45) brilha mais
			var holding: bool = b["hold"] and Sim.time <= float(b["born"]) + Balance.BARRIER_HOLD
			(shell.material_override as StandardMaterial3D).albedo_color.a = (0.26 if holding else 0.13) + sin(Sim.time * 4.0) * 0.03
	for id in _domes.keys():
		if not live.has(id):
			var n: Variant = _domes[id]
			if is_instance_valid(n):
				SkillFx.fade_out(self, n as Node3D, 0.35)
			_domes.erase(id)

## View que nasceu depois dos eventos (fila de views, chegada no mapa): refaz o que o _on_buff deixaria ligado.
## Só estado que dura (anel de aura ligada / `aura_from`, forma atual para o tema da saída); sem estouros.
## Exemplo (main._create_view): `views[e.id] = v; fx.sync_entity_visuals(e)`
func sync_entity_visuals(e: SimEntity) -> void:
	if e == null or main == null or not main.views.has(e.id):
		return
	if e.form != "":
		_last_form[e.id] = e.form
	for b in e.buffs:
		var bid := str(b.get("id", ""))
		if bid == "" or bid.begins_with("form_") or bid.ends_with("_off"):
			continue
		if b.get("toggle", false) or b.has("aura_from"):
			_aura_ring(e, bid, str(BuffLooks.look(bid, e).get("theme", "holy")), b)

func _aura_ring(e: SimEntity, buff_id: String, th: String, b: Dictionary) -> void:
	var key := "%d:%s" % [e.id, buff_id]
	if _auras.has(key) and is_instance_valid(_auras[key]):
		return
	if hostile_mob(e):              # inimigo buffado não ganha anel no pé (uma dúzia de anéis vermelhos lia como áreas de dano)
		return
	var R: float = float((b.get("aura", {}) as Dictionary).get("radius", 0.0)) if b.get("toggle", false) else 0.0
	_auras[key] = SkillFx.aura_ring(self, main.views[e.id], th, R, 0.75 * e.scale)

func _update_auras(delta: float) -> void:
	_aura_poll -= delta
	if _aura_poll > 0.0 or _auras.is_empty():
		return
	_aura_poll = 0.25
	for key in _auras.keys():
		var n: Variant = _auras[key]          # o nó morre junto com a view (despawn): checar antes de tipar
		if not is_instance_valid(n):
			_auras.erase(key)
			continue
		var parts: PackedStringArray = str(key).split(":")
		var e: SimEntity = Sim.get_entity(int(parts[0]))
		if e == null or not e.buffs.any(func(b): return b.get("id") == parts[1]):
			SkillFx.fade_out(self, n as Node3D, 0.35)
			_auras.erase(key)

## Aura de facção de monstro (Agitador da Horda): quem emite ganha fagulhas e o círculo do raio no chão (fino, dessaturado:
## não é aviso de dano); some quando ele morre. Os buffados NÃO ganham anel no pé (hostile_mob; o anel creme é só do alvo).
var _mob_auras: Dictionary = {}       # id do monstro -> nó
var _mob_aura_poll := 0.0

## Raio (m) do círculo da aura que este monstro emite (Balance.MOB_AURAS); 0 = não emite.
static func mob_aura_reach(def: MonsterDef) -> float:
	if def == null or def.aura == "":
		return 0.0
	return float((Balance.MOB_AURAS.get(def.aura, {}) as Dictionary).get("radius", 0.0))

func _update_mob_auras(delta: float) -> void:
	_mob_aura_poll -= delta
	if _mob_aura_poll > 0.0:
		return
	_mob_aura_poll = 0.25
	for e in Sim.map_entities(main.current_map_id):
		if e.kind != SimEntity.Kind.MONSTER or e.monster_def.aura == "" or not e.is_alive():
			continue
		if _mob_auras.has(e.id) and is_instance_valid(_mob_auras[e.id]):
			continue
		var reach := mob_ring_reach(e)
		if not main.views.has(e.id):
			continue
		var buff_id := str(Balance.MOB_AURAS[e.monster_def.aura]["id"])
		var th: String = BuffLooks.look(buff_id, e).get("theme", "blood")
		_mob_auras[e.id] = SkillFx.aura_ring(self, main.views[e.id], th, reach, 0.75 * e.scale, true)
	for id in _mob_auras.keys():
		var n: Variant = _mob_auras[id]       # o nó morre junto com a view (despawn): checar antes de tipar
		if not is_instance_valid(n):
			_mob_auras.erase(id)
			continue
		var e: SimEntity = Sim.get_entity(int(id))
		if e == null or not e.is_alive():
			SkillFx.fade_out(self, n as Node3D, 0.35)
			_mob_auras.erase(id)

## Raio do círculo grande desenhado no chão para a aura deste monstro: inimigo = 0 (só as fagulhas no emissor e a marca
## nos buffados). O círculo de 10-30 m sempre ligado lia como área de dano (arte R2 #7: minas, Rei Troll).
static func mob_ring_reach(e: SimEntity) -> float:
	if e == null or hostile_mob(e):
		return 0.0
	return mob_aura_reach(e.monster_def)

## Monstro inimigo do jogador (não é invocação de ninguém): não ganha anel de aura no pé.
static func hostile_mob(e: SimEntity) -> bool:
	return e != null and e.kind == SimEntity.Kind.MONSTER and e.owner_id < 0

## Anel do alvo: só sob o alvo atual do jogador (último inimigo que ele acertou, o mesmo do NameplateCrowd),
## fino e creme (não é cor de perigo). Some se o alvo morreu, trocou de mapa ou ficou longe.
const TARGET_RING_COL := Color(1.0, 0.95, 0.82, 0.85)
const TARGET_RING_MAX_DIST := 30.0            # m
var _target_ring: MeshInstance3D = null

func _update_target_ring() -> void:
	var p: SimEntity = Sim.player
	var t: SimEntity = Sim.get_entity(p.last_target_id) if p != null and p.last_target_id >= 0 else null
	var show: bool = t != null and t.is_alive() and t.map_id == main.current_map_id and t != p and not t.is_friend(p) \
		and t.position.distance_to(p.position) <= TARGET_RING_MAX_DIST
	if not show:
		if _target_ring:
			_target_ring.visible = false
		return
	if _target_ring == null:
		_target_ring = MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.inner_radius = 0.93
		tm.outer_radius = 1.0
		tm.rings = 48
		tm.ring_segments = 3
		_target_ring.mesh = tm
		_target_ring.material_override = _flat_mat(TARGET_RING_COL)
		_target_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_target_ring)
	var r := maxf(0.6, t.radius * 1.25 + 0.15)
	_target_ring.visible = true
	_target_ring.position = Vector3(t.position.x, 0.07, t.position.z)
	_target_ring.scale = Vector3(r, 0.15, r)

## Transformação (liga ou desliga uma forma): estouro de partículas, coluna de luz e clarão no tema da forma
## (fantasma = névoa lunar, demônio = fogo, lobo/urso = natureza). O aperto/estouro do boneco é da EntityView._morph.
const FORM_FX_THEME := {"phantom": "lunar", "demon": "fire", "wolf": "nature", "bear": "nature", "lich": "ice",
	"ent": "nature", "alpha": "nature", "bird": "lightning"}

var _last_form: Dictionary = {}       # id -> forma de onde está saindo (o desligar usa o tema dela)

func _transform_fx(e: SimEntity, form: String) -> void:
	var leaving := form == "human"
	var was: String = _last_form.get(e.id, "")
	_last_form[e.id] = "" if leaving else form
	var th: String = FORM_FX_THEME.get(was if leaving else form, "lunar")
	var s := e.scale
	var mid := e.position + Vector3(0, 0.9 * s, 0)
	SkillFx.burst(self, mid, th, 20 if leaving else 34, Vector3.UP, 0.35 * s, s)
	if not leaving and form != "phantom":         # troca de modelo (bicho/demônio): a coluna esconde o estalo
		SkillFx.column(self, e.position, 0.55 * s, th, 0.35)
	SkillFx.flash(self, mid, th, 1.6, 4.0)
	_ring(e.position, 1.1 * s, SkillFx.col(th, 0), 0.45, false, false)

## Metamorfose de monstro (ShiftSystem): conjuração = folhas girando para dentro + gesto; troca = estouro de folhas e coluna
## (esconde o estalo do modelo); volta = estouro menor. Tema nature.
func _on_monster_shift(entity_id: int, _form_id: String, phase: String) -> void:
	var e: SimEntity = Sim.get_entity(entity_id)
	if e == null or e.map_id != main.current_map_id or phase == "cancel":
		return
	var s := e.scale
	var mid := e.position + Vector3(0, 0.9 * s, 0)
	if phase == "cast":
		var dur := e.shift_left if e.shift_left > 0.0 else Balance.SHIFT_CAST_S
		SkillFx.gather(self, mid, "nature", dur)
		var v = main.views.get(entity_id)
		if v and v.has_method("shift_gesture"):
			v.shift_gesture()
		if v is Node3D:
			SkillFx.aura(self, v, "nature", dur, 0.9 * s)      # anel de folhas subindo em volta (o gather sozinho quase não aparecia)
		return
	SkillFx.burst(self, mid, "nature", 34 if phase == "done" else 20, Vector3.UP, 0.35 * s, s)
	if phase == "done":
		SkillFx.column(self, e.position, 0.55 * s, "nature", 0.35)
	_ring(e.position, 1.1 * s, SkillFx.col("nature", 0), 0.45, false, false)

func _on_died(entity_id: int, killer: int) -> void:
	var e: SimEntity = Sim.get_entity(entity_id)
	if e and e.map_id == main.current_map_id:
		_ring(e.position, 0.8 * e.scale, Color(0.3, 0.25, 0.35), 0.6)
		var k: SimEntity = Sim.get_entity(killer)
		if k != null and k != e and main.views.has(e.id):
			main.views[e.id].die_from(e.position - k.position)     # cai para longe do golpe que matou (onda 4, só desenho)

func _on_level_up(entity_id: int, new_level: int) -> void:
	var e: SimEntity = Sim.get_entity(entity_id)
	if e and e.map_id == main.current_map_id:
		_float_text(e.position + Vector3(0, 2.2, 0), "LEVEL %d!" % new_level, Color(1, 0.9, 0.3), 1.8, e.id)
		_pillar(e.position, 0.8, Color(1, 0.9, 0.3), 1.2)

# ---------------------------------------------------------------------------
## Texto flutuante: vai para o FloatText (faixas por alvo, teto, Label3D reaproveitados). `key` = id do alvo;
## `merge` = repetição do mesmo texto no alvo vira "texto ×N".
func _float_text(pos: Vector3, text: String, color: Color, size: float = 1.0, key: int = -1, merge: bool = false, away := Vector3.ZERO) -> void:
	floats.pop(pos, text, color, size, key, merge, away)

func _ring(pos: Vector3, radius: float, color: Color, duration: float, raised: bool = false, shrink: bool = false) -> void:
	var mi := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.8
	tm.outer_radius = 1.0
	tm.rings = 20
	tm.ring_segments = 5
	mi.mesh = tm
	mi.material_override = Materials.glow(color, 2.0)
	mi.position = pos + Vector3(0, 0.08 if not raised else 0.0, 0)
	mi.scale = Vector3.ONE * (0.2 if not shrink else radius * 2.0)
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(radius, 0.4, radius) if not shrink else Vector3.ONE * 0.3, duration).set_ease(Tween.EASE_OUT)
	tw.tween_property(mi.material_override, "albedo_color:a", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)

func _pillar(pos: Vector3, radius: float, color: Color, duration: float) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = 4.0
	cm.radial_segments = 10
	mi.mesh = cm
	var m := Materials.glow(color, 1.5)
	m.albedo_color.a = 0.55
	mi.material_override = m
	mi.position = pos + Vector3(0, 2.0, 0)
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(0.1, 1.3, 0.1), duration).set_ease(Tween.EASE_IN)
	tw.tween_property(m, "albedo_color:a", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)

func _arc(pos: Vector3, radius: float, color: Color, duration: float) -> void:
	var p: SimEntity = Sim.player
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = radius
	cm.bottom_radius = radius
	cm.height = 0.08
	cm.radial_segments = 14
	mi.mesh = cm
	var m := Materials.glow(color, 1.5)
	m.albedo_color.a = 0.35
	mi.material_override = m
	mi.position = pos + Vector3(0, 0.3, 0)
	mi.scale = Vector3(0.3, 1, 0.3)
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(1, 1, 1), duration).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "albedo_color:a", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)

## Raio vertical do céu até `at` (dois segmentos tortos, some em `duration` s).
func _sky_bolt(at: Vector3, color: Color, duration: float) -> void:
	var kink := at + Vector3(randf_range(-0.6, 0.6), 4.0, randf_range(-0.6, 0.6))
	for seg in [[at + Vector3(0, 0.2, 0), kink], [kink, at + Vector3(randf_range(-0.8, 0.8), 10.0, randf_range(-0.8, 0.8))]]:
		var a: Vector3 = seg[0]
		var b: Vector3 = seg[1]
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.22, a.distance_to(b), 0.22)
		mi.mesh = bm
		var m := Materials.glow(color, 3.0)
		mi.material_override = m
		add_child(mi)
		mi.global_position = (a + b) * 0.5
		mi.basis = Basis(Quaternion(Vector3.UP, (b - a).normalized()))
		var tw := create_tween()
		tw.set_parallel(true)
		tw.tween_property(mi, "scale", Vector3(0.1, 1.0, 0.1), duration)
		tw.tween_property(m, "albedo_color:a", 0.0, duration)
		tw.chain().tween_callback(mi.queue_free)

func _beam(origin: Vector3, aim: Vector3, length: float, color: Color, duration: float) -> void:
	var d := aim - origin
	d.y = 0.0
	if d.length() < 0.01:
		return
	var dir := d.normalized()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.35, 0.35, length)
	mi.mesh = bm
	var m := Materials.glow(color, 2.5)
	m.albedo_color.a = 0.8
	mi.material_override = m
	mi.position = origin + dir * length * 0.5 + Vector3(0, 0.9, 0)
	mi.rotation.y = atan2(dir.x, dir.z)
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(0.1, 0.1, 1.0), duration)
	tw.tween_property(m, "albedo_color:a", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)

# ---------------------------------------------------------------------------
## Malhas dos projéteis guardadas (uma por raio / a flecha): a batalha grande soltava centenas de malhas novas por segundo.
static var _sphere_cache := {}
static var _arrow_cache: Array = []

static func _proj_sphere(r: float) -> SphereMesh:
	var key := snappedf(r, 0.05)
	if not _sphere_cache.has(key):
		var sm := SphereMesh.new()
		sm.radius = key
		sm.height = key * 2.0
		sm.radial_segments = 8
		sm.rings = 4
		_sphere_cache[key] = sm
	return _sphere_cache[key]

## Flecha lida da câmera de 52° a 24 m (onda 1 da animação, B2): haste 1,7x mais grossa, ponta prateada maior,
## penas creme em cruz e um risco branco fino atrás (não brilha: não é magia). Antes: haste de 6 cm sem penas nem rastro.
const ARROW_SHAFT := Vector3(0.1, 0.1, 1.1)
const ARROW_TIP := Vector3(0.24, 0.32, 0.1)
const ARROW_FLETCH := Vector3(0.26, 0.02, 0.3)    # uma pena (duas em cruz)
const ARROW_STREAK_LEN := 1.6                      # m do risco atrás da flecha
const ARROW_STREAK_ALPHA := 0.32
const ARROW_SHAFT_COLOR := Color(0.62, 0.45, 0.27)
const ARROW_TIP_COLOR := Color(0.88, 0.9, 0.95)
const ARROW_FLETCH_COLOR := Color(0.96, 0.92, 0.8)

static func _arrow_meshes() -> Array:
	if _arrow_cache.is_empty():
		var shaft := BoxMesh.new()
		shaft.size = ARROW_SHAFT
		var tipm := PrismMesh.new()
		tipm.size = ARROW_TIP
		var fl := BoxMesh.new()
		fl.size = ARROW_FLETCH
		var streak := CylinderMesh.new()
		streak.top_radius = ARROW_SHAFT.x * 0.45
		streak.bottom_radius = 0.0
		streak.height = ARROW_STREAK_LEN
		streak.radial_segments = 5
		streak.rings = 1
		_arrow_cache = [shaft, tipm, fl, streak]
	return _arrow_cache

## Flecha física: haste, ponta, penas e risco (filhos de `mi`, que anda para +z local).
static func _dress_arrow(mi: MeshInstance3D, streak: bool) -> void:
	var ms := _arrow_meshes()
	mi.mesh = ms[0]
	mi.material_override = Materials.toon(ARROW_SHAFT_COLOR, false)
	var tip := MeshInstance3D.new()
	tip.mesh = ms[1]
	tip.rotation.x = PI * 0.5
	tip.position.z = ARROW_SHAFT.z * 0.5 + ARROW_TIP.y * 0.4
	tip.material_override = Materials.toon(ARROW_TIP_COLOR, false)
	mi.add_child(tip)
	for k in 2:
		var f := MeshInstance3D.new()
		f.mesh = ms[2]
		f.position.z = -ARROW_SHAFT.z * 0.5 + ARROW_FLETCH.z * 0.5
		f.rotation.z = PI * 0.5 * k
		f.material_override = Materials.toon(ARROW_FLETCH_COLOR, false)
		mi.add_child(f)
	if streak:
		var st := MeshInstance3D.new()
		st.mesh = ms[3]
		st.rotation.x = PI * 0.5
		st.position.z = -ARROW_SHAFT.z * 0.5 - ARROW_STREAK_LEN * 0.5
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		sm.albedo_color = Color(1, 1, 1, ARROW_STREAK_ALPHA)
		st.material_override = sm
		st.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.add_child(st)

func _on_projectile(p: SimProjectile) -> void:
	if p.map_id != main.current_map_id:
		return
	var n := Node3D.new()
	var mi := MeshInstance3D.new()
	var sm := _proj_sphere(maxf(p.radius * 0.6, 0.15))
	mi.mesh = sm
	var th := theme_of(p.skill) if p.skill else ""
	if th == "physical" and p.skill and p.skill.vfx == "":
		th = ""
	var pcol: Color = SkillFx.col(th, 0) if th != "" else p.color
	mi.material_override = Materials.glow(pcol, 2.5)
	n.add_child(mi)
	# físico: flecha (dono com arco) ou lâmina girando (arremesso), em vez da bola de energia
	var owner: SimEntity = Sim.get_entity(p.owner_id)
	# flecha física (arco sem tema): sem rastro brilhante nem luz; projétil mágico segue brilhando (V5)
	var phys_arrow: bool = owner != null and owner.stats != null and owner.stats.weapon_type == "bow" and th in ["", "physical"]
	var bow_shot: bool = owner != null and owner.stats != null and owner.stats.weapon_type == "bow" and p.skill != null and p.skill.id.begins_with("basic_")
	if p.skill and p.skill.effects.has("bounce") and not p.skill.effects.get("shot", false):     # bala (Corsário) fica a bolinha de fogo
		mi.mesh = null
		mi.add_child(SkillFx.thrown_hammer(th) if "hammer" in p.skill.id else SkillFx.thrown_shield(th))
		mi.set_meta("spin", true)
	elif th in ["physical", "blood", "earth", "bone"] or bow_shot or (owner and owner.stats and owner.stats.weapon_type == "bow" and th in ["", "physical"]):
		if owner and owner.stats and owner.stats.weapon_type == "bow":
			_dress_arrow(mi, phys_arrow)
			if owner.is_character():          # estalo da corda no disparo (uma faísca branca curta, sem luz de magia)
				SkillFx.burst(self, p.position, "physical", 6, p.direction, 0.12, 0.5)
		else:
			var disc := CylinderMesh.new()
			disc.top_radius = maxf(p.radius, 0.35)
			disc.bottom_radius = maxf(p.radius, 0.35)
			disc.height = 0.05
			disc.radial_segments = 10
			mi.mesh = disc
			mi.material_override = Materials.glow(SkillFx.col(th if th != "" else "physical", 1), 1.2)
			mi.rotation.z = 0.35
			mi.set_meta("spin", true)
	if th != "" and not p.is_basic:
		var trail_p := CPUParticles3D.new()
		trail_p.amount = 24
		trail_p.lifetime = 0.35
		trail_p.local_coords = false
		trail_p.gravity = Vector3(0, float(SkillFx.PARTS.get(th, {}).get("g", 0.0)) * 0.3, 0)
		trail_p.initial_velocity_min = 0.0
		trail_p.initial_velocity_max = 0.4
		trail_p.spread = 180.0
		var tq := QuadMesh.new()
		tq.size = Vector2(sm.radius * 1.2, sm.radius * 1.2)
		trail_p.mesh = tq
		var tg := Gradient.new()
		tg.set_color(0, SkillFx.col(th, 1))
		tg.set_color(1, Color(pcol, 0.0))
		trail_p.color_ramp = tg
		var tpm := SkillFx._mat(Color.WHITE)
		tpm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		tpm.albedo_texture = SkillFx.soft()
		trail_p.material_override = tpm
		n.add_child(trail_p)
		var ak := BuildAccent.of_skill(p.skill, owner)      # V4: rastro curto na forma/cor da build atrás do projétil
		if ak != "":
			n.add_child(BuildAccent.trail(ak, sm.radius))
	if (th == "" or p.is_basic) and not phys_arrow:
		var trail := MeshInstance3D.new()
		var tm := CylinderMesh.new()
		tm.top_radius = sm.radius * 0.6
		tm.bottom_radius = 0.0
		tm.height = 1.2
		tm.radial_segments = 6
		trail.mesh = tm
		trail.rotation.x = PI * 0.5
		trail.position.z = -0.6         # atrás do projétil (ele anda pra +z local)
		var trm := Materials.glow(pcol, 1.5)
		trm.albedo_color.a = 0.5
		trail.material_override = trm
		n.add_child(trail)
	var light := OmniLight3D.new()
	light.light_color = pcol
	light.light_energy = 1.0
	light.visible = not phys_arrow
	light.omni_range = 3.0
	n.add_child(light)
	n.set_meta("vfx", th)
	n.set_meta("caught", not p.bounce.is_empty())
	n.set_meta("radius", p.skill.radius if p.skill else 0.5)
	n.position = p.position
	n.rotation.y = atan2(p.direction.x, p.direction.z)
	add_child(n)
	_projectiles[p.id] = n

func _on_projectile_removed(id: int) -> void:
	if _projectiles.has(id):
		var n: Node3D = _projectiles[id]
		_projectiles.erase(id)
		var th: String = n.get_meta("vfx", "")
		if n.get_meta("caught", false):           # escudo voltou para a mão: brilho curto, sem explosão
			SkillFx.flash(self, n.position, th, 1.2, 2.5)
			n.queue_free()
			return
		if th == "":
			_ring(n.position - Vector3(0, 0.8, 0), 0.6, Color(1, 1, 1, 0.8), 0.25)
		elif th == "fire":
			SkillFx.explosion(self, n.position - Vector3(0, 0.8, 0), maxf(1.6, float(n.get_meta("radius", 0.5)) * 2.0), th)
		else:
			SkillFx.burst(self, n.position, th, 22, Vector3.UP, 0.3)
			SkillFx.flash(self, n.position, th, 1.5, 3.0)
		n.queue_free()

func _update_projectiles(_delta: float) -> void:
	if main == null or not Sim.maps.has(main.current_map_id):
		return
	for p in Sim.maps[main.current_map_id]["projectiles"]:
		if _projectiles.has(p.id):
			var pn: Node3D = _projectiles[p.id]
			pn.position = p.position
			var body := pn.get_child(0) as Node3D
			if body and body.has_meta("spin"):
				body.rotate_y(_delta * 22.0)          # lâmina arremessada gira

# ---------------------------------------------------------------------------
# Armadilhas do Ranger: marca no chão (anel da área + a peça), pulso enquanto arma, estouro quando disparam
var _traps := {}            # id -> Node3D
const TRAP_LOOK := {"jaw": [Color(0.85, 0.7, 0.45), "physical"], "mine": [Color(1.0, 0.45, 0.2), "fire"], "frost": [Color(0.55, 0.85, 1.0), "ice"]}

func _on_trap_placed(id: int, kind: String, pos: Vector3, radius: float, map_id: String) -> void:
	if map_id != main.current_map_id:
		return
	if kind == "miasma":                       # nuvem do Necromante ascendido (NecroAscension usa o canal das armadilhas)
		_miasma_fx(id, pos, radius)
		return
	if kind == TrapSystem.WALL:                # Muralha de Fogo: faixa atravessada, do tamanho real (TrapSystem.in_wall)
		_fire_wall_fx(id, map_id)
		return
	if kind == TrapSystem.ZONE:                # Chão Sagrado / Estandarte da Fé: disco do tamanho real que pulsa
		_zone_fx(id, map_id)
		return
	var look: Array = TRAP_LOOK.get(kind, TRAP_LOOK["jaw"])
	var col: Color = look[0]
	var n := Node3D.new()
	n.position = pos
	n.set_meta("theme", look[1])
	add_child(n)
	_traps[id] = n
	var ring := MeshInstance3D.new()          # área de efeito, discreta
	var tm := TorusMesh.new()
	tm.inner_radius = 0.93
	tm.outer_radius = 1.0
	tm.rings = 24
	tm.ring_segments = 4
	ring.mesh = tm
	ring.material_override = Materials.glow(Color(col, 0.55), 1.2)
	ring.scale = Vector3(radius, 0.3, radius)
	ring.position.y = 0.04
	n.add_child(ring)
	match kind:
		"jaw":                                 # duas mandíbulas de ferro abertas
			for sx in [-1.0, 1.0]:
				var jaw := MeshInstance3D.new()
				var jm := TorusMesh.new()
				jm.inner_radius = 0.28
				jm.outer_radius = 0.36
				jaw.mesh = jm
				jaw.material_override = Materials.toon(Color(0.5, 0.5, 0.55))
				jaw.rotation = Vector3(0, 0, sx * 0.9)
				jaw.position = Vector3(sx * 0.12, 0.1, 0)
				n.add_child(jaw)
			var plate := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.16
			cm.bottom_radius = 0.18
			cm.height = 0.06
			plate.mesh = cm
			plate.material_override = Materials.toon(col)
			plate.position.y = 0.04
			n.add_child(plate)
		"mine":                                # disco escuro com luz vermelha piscando
			var body := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.26
			cm.bottom_radius = 0.3
			cm.height = 0.12
			body.mesh = cm
			body.material_override = Materials.toon(Color(0.22, 0.22, 0.26))
			body.position.y = 0.06
			n.add_child(body)
			var lamp := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = 0.07
			sm.height = 0.14
			lamp.mesh = sm
			lamp.material_override = Materials.glow(Color(1, 0.2, 0.15), 2.5)
			lamp.position.y = 0.15
			n.add_child(lamp)
			var tw := create_tween().set_loops()
			tw.tween_property(lamp, "scale", Vector3.ONE * 1.5, 0.35)
			tw.tween_property(lamp, "scale", Vector3.ONE, 0.35)
			n.tree_exiting.connect(tw.kill)
		_:                                     # gelo: cristal de pé
			var crystal := MeshInstance3D.new()
			var pm := PrismMesh.new()
			pm.size = Vector3(0.3, 0.55, 0.3)
			crystal.mesh = pm
			crystal.material_override = Materials.glow(col, 1.4)
			crystal.position.y = 0.28
			n.add_child(crystal)
	_ring(pos, radius, col, 0.6, false, true)      # pulso enquanto arma

## Miasma: chão manchado, borda e névoa verde baixa enquanto a nuvem dura (some no trap_removed).
func _miasma_fx(id: int, pos: Vector3, radius: float) -> void:
	var col := Color(0.45, 0.62, 0.25)
	var n := Node3D.new()
	n.position = pos
	n.set_meta("theme", "poison")
	add_child(n)
	_traps[id] = n
	var stain := _disc(radius, Color(col.r * 0.6, col.g * 0.6, col.b * 0.5, 0.26))
	stain.position.y = 0.04
	n.add_child(stain)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.96
	tm.outer_radius = 1.0
	tm.rings = 40
	tm.ring_segments = 4
	ring.mesh = tm
	ring.material_override = Materials.glow(Color(col, 0.6), 1.1)
	ring.scale = Vector3(radius, 0.3, radius)
	ring.position.y = 0.05
	n.add_child(ring)
	var fog := CPUParticles3D.new()
	fog.amount = int(clampf(radius * radius * 3.0, 24.0, 110.0))
	fog.lifetime = 2.4
	fog.preprocess = 1.2
	fog.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	fog.emission_ring_axis = Vector3.UP
	fog.emission_ring_radius = radius * 0.92
	fog.emission_ring_inner_radius = 0.0
	fog.emission_ring_height = 0.3
	fog.direction = Vector3.UP
	fog.spread = 40.0
	fog.gravity = Vector3(0, 0.12, 0)
	fog.initial_velocity_min = 0.08
	fog.initial_velocity_max = 0.3
	fog.scale_amount_min = 1.5
	fog.scale_amount_max = 2.8
	var qm := QuadMesh.new()
	qm.size = Vector2.ONE
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	fm.vertex_color_use_as_albedo = true
	fm.albedo_texture = SkillFx.soft()
	fm.albedo_color = col
	qm.material = fm
	fog.mesh = qm
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1, 1, 1, 0.0))
	ramp.set_color(1, Color(0.8, 0.7, 1.0, 0.0))
	ramp.add_point(0.3, Color(1, 1, 1, 0.5))
	fog.color_ramp = ramp
	fog.position.y = 0.35
	fog.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(fog)
	n.scale = Vector3(0.2, 1.0, 0.2)
	var tw := create_tween()
	tw.tween_property(n, "scale", Vector3.ONE, 0.3).set_ease(Tween.EASE_OUT)
	n.tree_exiting.connect(tw.kill)

const ZONE_BED_A := 0.1                  # leito da zona (mistura, cor principal do tema; V1)
const ZONE_MOTES_MAX := 24.0             # motas da zona: poucas e pequenas
const ZONE_MOTE_M := 0.16                # m: lado do quad de cada mota
## Chão que fica (TrapSystem.place_zone): disco claro nos tons do tema (nunca vermelho cheio: gramática de aviso de chefe),
## borda que respira no ritmo do pulso e motas subindo; o Estandarte da Fé ganha o mastro com o pano no centro.
func _zone_fx(id: int, map_id: String) -> void:
	var t: Dictionary = {}
	for z in Sim.maps.get(map_id, {}).get("traps", []):
		if z["id"] == id:
			t = z
	if t.is_empty():
		return
	var theme: String = str(t.get("theme", "holy"))
	var pal: Array = SkillFx.PALETTE.get(theme, SkillFx.PALETTE["holy"])
	var col: Color = pal[0]
	var light: Color = pal[1]
	var radius := float(t["radius"])
	var n := Node3D.new()
	n.position = t["pos"]
	n.set_meta("theme", theme)
	add_child(n)
	_traps[id] = n
	light = SkillFx.ring(theme)               # V1: tom do tema, nunca creme (o leito creme + motas grandes lavavam a tela)
	var bed := _disc(radius, Color(col.r, col.g, col.b, ZONE_BED_A))
	bed.position.y = 0.035
	n.add_child(bed)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.95
	tm.outer_radius = 1.0
	tm.rings = 40
	tm.ring_segments = 4
	ring.mesh = tm
	ring.material_override = Materials.glow(Color(col, 0.6), 1.3)
	ring.scale = Vector3(radius, 0.3, radius)
	ring.position.y = 0.05
	n.add_child(ring)
	var motes := CPUParticles3D.new()       # motas de luz subindo do chão
	motes.amount = int(clampf(radius * radius * 1.2, 10.0, ZONE_MOTES_MAX))
	motes.lifetime = 1.6
	motes.preprocess = 0.8
	motes.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	motes.emission_ring_axis = Vector3.UP
	motes.emission_ring_radius = radius * 0.95
	motes.emission_ring_inner_radius = 0.0
	motes.emission_ring_height = 0.05
	motes.direction = Vector3.UP
	motes.spread = 10.0
	motes.gravity = Vector3(0, 0.6, 0)
	motes.initial_velocity_min = 0.3
	motes.initial_velocity_max = 0.8
	motes.scale_amount_min = 0.6
	motes.scale_amount_max = 1.0
	var qm := QuadMesh.new()
	qm.size = Vector2.ONE * ZONE_MOTE_M          # tamanho na malha (a escala da partícula não encolhia o quad de 1 m: discos cortados pelo chão)
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA     # mistura (V1): somadas, o brilho da tela virava discos creme de 2 m
	fm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	fm.vertex_color_use_as_albedo = true
	fm.albedo_texture = SkillFx.soft()
	qm.material = fm
	motes.mesh = qm
	var ramp := Gradient.new()
	ramp.set_color(0, Color(light, 0.75))
	ramp.set_color(1, Color(col, 0.0))
	motes.color_ramp = ramp
	motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(motes)
	if str(t.get("zone", "")) == "faith_banner":       # o estandarte fincado
		var pole := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.04
		cm.bottom_radius = 0.05
		cm.height = 2.6
		pole.mesh = cm
		pole.material_override = Materials.toon(Color(0.55, 0.42, 0.28))
		pole.position.y = 1.3
		n.add_child(pole)
		var cloth := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.75, 1.0, 0.03)
		cloth.mesh = bm
		cloth.material_override = Materials.toon(Color(0.95, 0.92, 0.82))
		cloth.position = Vector3(0.4, 2.0, 0.0)
		n.add_child(cloth)
		var mark := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.16
		sm.height = 0.32
		mark.mesh = sm
		mark.material_override = Materials.glow(col, 1.6)
		mark.position = Vector3(0.4, 2.05, 0.03)
		n.add_child(mark)
	var tw := create_tween().set_loops()     # borda respira no ritmo do pulso
	var half := maxf(0.1, float(t.get("pulse", 1.0)) * 0.5)
	tw.tween_property(ring, "scale", Vector3(radius * 1.04, 0.45, radius * 1.04), half)
	tw.tween_property(ring, "scale", Vector3(radius, 0.3, radius), half)
	n.tree_exiting.connect(tw.kill)
	n.scale = Vector3(0.2, 1.0, 0.2)
	var grow := create_tween()
	grow.tween_property(n, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT)
	n.tree_exiting.connect(grow.kill)

## Muralha de Fogo: faixa brilhante no chão (2 × half_len por 2 × half_w) com chamas subindo ao longo dela.
func _fire_wall_fx(id: int, map_id: String) -> void:
	var t: Dictionary = {}
	for w in Sim.maps.get(map_id, {}).get("traps", []):
		if w["id"] == id:
			t = w
	if t.is_empty():
		return
	var along: Vector3 = t["along"]
	var hl := float(t["half_len"])
	var hw := float(t["half_w"])
	var n := Node3D.new()
	n.position = t["pos"]
	n.rotation.y = atan2(along.x, along.z)
	n.set_meta("theme", "fire")
	add_child(n)
	_traps[id] = n
	var bed := MeshInstance3D.new()          # chão em brasa: o tamanho real da faixa
	var bm := BoxMesh.new()
	bm.size = Vector3(hw * 2.0, 0.04, hl * 2.0)
	bed.mesh = bm
	bed.material_override = Materials.glow(Color(1.0, 0.45, 0.12, 0.6), 1.6)
	bed.position.y = 0.03
	n.add_child(bed)
	var fire := CPUParticles3D.new()         # chamas ao longo da faixa
	fire.amount = int(clampf(hl * 14.0, 24.0, 90.0))
	fire.lifetime = 0.7
	fire.preprocess = 0.6
	fire.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	fire.emission_box_extents = Vector3(hw * 0.8, 0.05, hl)
	fire.direction = Vector3.UP
	fire.spread = 12.0
	fire.gravity = Vector3(0, 1.2, 0)
	fire.initial_velocity_min = 0.6
	fire.initial_velocity_max = 1.4
	fire.scale_amount_min = 0.5
	fire.scale_amount_max = 1.0
	var qm := QuadMesh.new()
	qm.size = Vector2(0.6, 0.9)
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	fm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	fm.vertex_color_use_as_albedo = true
	fm.albedo_texture = SkillFx.soft()
	qm.material = fm
	fire.mesh = qm
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1.0, 0.85, 0.4, 0.9))
	ramp.set_color(1, Color(0.9, 0.2, 0.05, 0.0))
	fire.color_ramp = ramp
	fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(fire)
	n.scale = Vector3(1.0, 1.0, 0.15)
	var tw := create_tween()
	tw.tween_property(n, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT)
	n.tree_exiting.connect(tw.kill)

func _on_trap_removed(id: int, triggered: bool) -> void:
	var n: Node3D = _traps.get(id)
	if n == null:
		return
	_traps.erase(id)
	if triggered:
		var theme: String = n.get_meta("theme", "physical")
		SkillFx.burst(self, n.position + Vector3(0, 0.3, 0), theme, 40, Vector3.UP, 0.4)
		SkillFx.flash(self, n.position + Vector3(0, 0.5, 0), theme, 3.0, 4.0)
	n.queue_free()

func _on_dodged(id: int) -> void:
	var t: SimEntity = Sim.get_entity(id)
	if t == null or t.map_id != main.current_map_id:
		return
	if not _mine(id) and (Sim.player == null or t.position.distance_to(Sim.player.position) > 16.0):
		return                          # esquiva dos outros só de perto (a briga grande enchia a tela)
	_float_text(t.position + Vector3(0, 2.4 * t.scale, 0), "Esquiva!", Color(0.75, 0.9, 1.0), 1.0, t.id, true)

func sync_traps_for_map() -> void:
	for id in _traps:
		_traps[id].queue_free()
	_traps.clear()
	if not Sim.maps.has(main.current_map_id):
		return
	for t in Sim.maps[main.current_map_id].get("traps", []) + Sim.maps[main.current_map_id].get(NecroAscension.ZONES, []):
		_on_trap_placed(t["id"], t["kind"], t["pos"], t["radius"], main.current_map_id)

func clear_map_fx() -> void:
	for id in _projectiles:
		_projectiles[id].queue_free()
	_projectiles.clear()
	for l in _loot_nodes:
		l.queue_free()
	_loot_nodes.clear()

# ---------------------------------------------------------------------------
## Chefe saindo da água: anéis de respingo na beira do lago.
func _on_emerged(map_id: String, position: Vector3) -> void:
	if main == null or map_id != main.current_map_id:
		return
	for k in range(3):
		_ring(position, 1.2 + k * 1.1, Color(0.7, 0.88, 1.0, 0.85 - k * 0.2), 0.7 + k * 0.25, true)

func _on_loot(map_id: String, position: Vector3, item_id: String, count: int) -> void:
	if map_id != main.current_map_id:
		return
	_spawn_loot_node(position, item_id)

func _spawn_loot_node(position: Vector3, item_id: String) -> void:
	var n := LootChest.make(item_id)       # baú de tesouro (ou moedas), malhas compartilhadas
	n.position = position
	n.rotation.y = fposmod(position.x * 7.3 + position.z * 3.1, TAU)     # cada baú virado para um lado
	n.set_meta("item", item_id)
	n.set_meta("origin", position)
	add_child(n)
	_loot_nodes.append(n)

func _update_loot(delta: float) -> void:
	if main == null or not Sim.maps.has(main.current_map_id):
		return
	var loot: Array = Sim.maps[main.current_map_id]["loot"]
	# remove nós cujo loot sumiu (pego ou expirou)
	for n in _loot_nodes.duplicate():
		var found := false
		var origin: Vector3 = n.get_meta("origin")
		var seen := true
		for l in loot:
			if l["pos"].distance_to(origin) < 0.01 and l["item"] == n.get_meta("item"):
				found = true
				seen = Sim.loot_visible_to(Sim.player, l)     # do outro: só aparece quando ficar livre
				break
		n.visible = seen
		if not found:
			_loot_nodes.erase(n)
			n.queue_free()
		else:
			var glow: OmniLight3D = n.get_node_or_null("Glow")
			if glow:                       # brilho pulsando devagar (o baú fica parado no chão)
				glow.light_energy = maxf(0.2, glow.light_energy + sin(Time.get_ticks_msec() / 250.0 + origin.x) * delta * 0.6)
			var icon: Node3D = n.get_node_or_null("Icon")
			if icon:                       # a arte do item boia em cima do baú
				icon.position.y = 1.05 + sin(Time.get_ticks_msec() / 420.0 + origin.x * 1.7) * 0.07

func sync_loot_for_map() -> void:
	clear_map_fx()
	if not Sim.maps.has(main.current_map_id):
		return
	for l in Sim.maps[main.current_map_id]["loot"]:
		_spawn_loot_node(l["pos"], l["item"])
	for p in Sim.maps[main.current_map_id]["projectiles"]:
		_on_projectile(p)
	sync_traps_for_map()

# ---------------------------------------------------------------------------
# Supremas da onda B1 (GDD ultimates-lv40): o que a forma genérica do tema não mostra. Só desenho; o efeito normal segue.
func _ult_b1_fx(skill_id: String, origin: Vector3, aim: Vector3) -> void:
	var U: Dictionary = Balance.ULT_NUMBERS
	match skill_id:
		"pal_ult_dawn_bastion":            # estandarte de luz fincado + onda até o raio + fios até os aliados protegidos
			var n: Dictionary = U[skill_id]
			_ring(origin, float(n["radius"]), DOME_COLOR, 0.7)
			_pillar(origin, 0.7, DOME_COLOR, 0.9)
			_standard(origin, DOME_COLOR, float(n["duration"]))
			if Sim.player != null:
				for o in Sim.map_entities(main.current_map_id):
					if o.is_character() and o.is_alive() and o.position.distance_to(origin) <= float(n["radius"]) and o.position.distance_to(origin) > 0.5 and (o == Sim.player or (o.party_id >= 0 and o.party_id == Sim.player.party_id)):
						_beam(origin, o.position, origin.distance_to(o.position), DOME_COLOR, 0.6)
		"ber_ult_blood_feast":             # explosão de sangue em pé (nada vermelho no chão: o chão vermelho é aviso de chefe)
			SkillFx.burst(self, origin + Vector3(0, 1.0, 0), "blood", 40, Vector3.UP, 0.6, 1.4)
			_pillar(origin, 0.55, Color(0.95, 0.2, 0.2), 0.7)
		"dru_ult_elder_heart":             # a árvore ancestral brota no ponto e fica o tempo da zona
			_elder_tree(aim, float(U[skill_id]["duration"]))

## Estandarte de luz (Bastião da Aurora): mastro + pano dourado aceso, fica `life` s e some.
func _standard(pos: Vector3, color: Color, life: float) -> void:
	var root := Node3D.new()
	root.position = pos
	add_child(root)
	var pole := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.05
	cm.bottom_radius = 0.07
	cm.height = 2.8
	pole.mesh = cm
	pole.material_override = Materials.glow(color.darkened(0.2), 1.2)
	pole.position = Vector3(0, 1.4, 0)
	root.add_child(pole)
	var cloth := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.9, 0.7, 0.04)
	cloth.mesh = bm
	cloth.material_override = Materials.glow(color, 2.2)
	cloth.position = Vector3(0.48, 2.3, 0)
	root.add_child(cloth)
	root.scale = Vector3(1, 0.05, 1)
	var tw := create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(maxf(0.1, life - 0.6))
	tw.tween_property(root, "scale", Vector3(1, 0.05, 1), 0.35)
	tw.tween_callback(root.queue_free)

## Árvore ancestral (Coração do Bosque Ancião): tronco + copa que brotam e somem no fim.
func _elder_tree(pos: Vector3, life: float) -> void:
	var root := Node3D.new()
	root.position = Vector3(pos.x, 0.0, pos.z)
	add_child(root)
	var trunk := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.28
	cm.bottom_radius = 0.5
	cm.height = 2.4
	trunk.mesh = cm
	trunk.material_override = Materials.glow(Color(0.45, 0.32, 0.2), 0.6)
	trunk.position = Vector3(0, 1.2, 0)
	root.add_child(trunk)
	for k in range(3):
		var crown := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 1.1 - k * 0.2
		sm.height = sm.radius * 1.7
		crown.mesh = sm
		crown.material_override = Materials.glow(Color(0.45, 0.85, 0.45).lightened(k * 0.1), 1.3)
		crown.position = Vector3((k - 1) * 0.5, 2.7 + k * 0.35, (k % 2) * 0.3)
		root.add_child(crown)
	root.scale = Vector3.ONE * 0.05
	SkillFx.burst(self, root.position + Vector3(0, 1.5, 0), "nature", 30, Vector3.UP, 0.8, 1.4)
	var tw := create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(maxf(0.1, life - 0.8))
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.4)
	tw.tween_callback(root.queue_free)

# ---------------------------------------------------------------------------
# V1: skills com forma própria (a forma genérica do tema virava "aro branco fino" ou anéis empilhados).

## "" = desenho genérico do tema; "hop" = saltos entre inimigos (Sete Ventos, Lua Rubra); "offering" = Oferenda Sombria.
static func custom_fx_of(s: SkillDef) -> String:
	if s == null:
		return ""
	if s.effects.get("hop_strikes") is Dictionary:
		return "hop"
	if s.effects.get("sacrifice") is Dictionary:
		return "offering"
	return ""

func _custom_fx(s: SkillDef, th: String, origin: Vector3, aim: Vector3, radius: float) -> void:
	match custom_fx_of(s):
		"hop":
			_hop_fx(s, th, origin, aim)
		"offering":
			_offering_fx(aim, radius)

const HOP_CUT_STEP_DEG := 51.0         # cada salto gira o crescente: os 7 cortes abrem um leque em volta do alvo
const VERDICT_CRACK_R := 1.8           # m: rachadura no chão de cada golpe do Veredito
const VERDICT_SHAKE := 0.1
const VERDICT_TRAIL_DOTS := 7          # gotas de sangue ao longo do arco do pulo
const HOP_TARGET_AHEAD := 1.0         # m: o alvo fica logo à frente de onde o lançador reaparece (HopSystem._jump)

## Um salto (HopSystem posta origem = de onde saiu, aim = onde reapareceu). Vento: rastro, crescente e espiral no 1º,
## aro e clarão no último. Lunar (Lua Rubra): lua carmim no ar no 1º, crescente dessaturado no chão, sangue e as garras.
func _hop_fx(s: SkillDef, th: String, origin: Vector3, aim: Vector3) -> void:
	var hs: Dictionary = s.effects["hop_strikes"]
	var count := int(hs.get("count", 3))
	var who: SimEntity = null
	for o in Sim.map_entities(main.current_map_id):
		if o.is_character() and o.is_alive() and o.position.distance_to(aim) < 0.3:
			who = o
			break
	var k := count - 1
	if who != null and str(who.hop.get("skill", "")) == s.id:
		k = clampi(count - int(who.hop.get("left", 1)) - 1, 0, count - 1)     # o evento sai no sync, com o salto já descontado
	var dir := aim - origin
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.05 else (who.forward() if who else Vector3.FORWARD)
	var hit := aim + dir * HOP_TARGET_AHEAD
	if th == "lunar":
		if k == 0 and who != null and main.views.has(who.id) and (main.views[who.id] as Node3D).get_node_or_null("BloodMoon") == null:
			SkillFx.blood_moon(main.views[who.id], float(hs.get("every", 0.8)) * count + 0.4)
		SkillFx.crescent(self, hit, dir.rotated(Vector3.UP, 0.6 * k), 1.3, 220.0, SkillFx.BLOOD_MOON_MARK, 0.4, 0.9, 0.06)
		SkillFx.burst(self, hit + Vector3(0, 0.8, 0), "blood", 12, Vector3.UP, 0.3)
		arcs.swing(s.id, s, th, aim, dir)            # garras do lobo onde pousou (WeaponArcs, forma)
		return
	if bool(hs.get("leap", false)):                 # Veredito: pulo em arco (rastro de gotas) e o machado cai no pouso
		var land := float(hs.get("land", 0.25))
		var hop_len := origin.distance_to(aim)
		var h_top := EntityView.arc_height(hop_len, EntityView.HOP_LEAP_HEIGHT_MIN)     # a mesma altura do arco da EntityView
		for i in range(1, VERDICT_TRAIL_DOTS):
			var f := float(i) / float(VERDICT_TRAIL_DOTS)
			var dot_at := origin.lerp(aim, f) + Vector3(0, 0.9 + sin(f * PI) * h_top, 0)
			get_tree().create_timer(land * f).timeout.connect(_verdict_drop.bind(dot_at))
		get_tree().create_timer(land).timeout.connect(_verdict_land.bind(hit))
		return
	SkillFx.streak(self, origin, dir, origin.distance_to(aim), th)
	SkillFx.crescent(self, hit, dir.rotated(Vector3.UP, deg_to_rad(HOP_CUT_STEP_DEG * k)), 1.6, 200.0, SkillFx.ring(th), 0.85, 0.32, 0.9)
	SkillFx.burst(self, hit + Vector3(0, 0.9, 0), th, 14, Vector3.UP, 0.3)
	if k == 0:
		SkillFx.wind_spiral(self, hit, 2.6, th, 0.8)
	if k >= count - 1:
		SkillFx.circle(self, hit, 3.0, th, 0.5)
		SkillFx.flash(self, hit + Vector3(0, 1.0, 0), th, 3.0, 6.0)
		camera.add_shake(0.08)

## Gota do rastro do pulo do Veredito.
func _verdict_drop(p: Vector3) -> void:
	SkillFx.burst(self, p, "blood", 3, Vector3.DOWN, 0.08, 0.7)

## Pouso do Veredito: o chão racha sob o golpe, sangue e tranco da câmera.
func _verdict_land(hit: Vector3) -> void:
	SkillFx.circle(self, hit, VERDICT_CRACK_R, "earth", 0.6)
	SkillFx.burst(self, hit + Vector3(0, 0.6, 0), "blood", 22, Vector3.UP, 0.45, 1.2)
	camera.add_shake(VERDICT_SHAKE)

var _offer_ring_t := -10.0
const OFFER_RING_WINDOW := 0.2         # s: as explosões de uma mesma Oferenda dividem um aro só

## Oferenda Sombria: cada invocação implode (disco escuro que fecha); um aro violeta só por lançamento.
func _offering_fx(at: Vector3, radius: float) -> void:
	SkillFx.implosion(self, at, radius)
	var now := Time.get_ticks_msec() / 1000.0
	if now - _offer_ring_t > OFFER_RING_WINDOW:
		_offer_ring_t = now
		SkillFx.circle(self, at, radius, "shadow", 0.6)
		SkillFx.flash(self, at + Vector3(0, 0.8, 0), "shadow", 1.5, radius * 1.5)
