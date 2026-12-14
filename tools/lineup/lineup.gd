extends Node3D
## Fila de revisão dos personagens (loop de modelos): cada classe com o equipamento inicial (fila da frente)
## e com o conjunto lendário de cada build (filas de trás), na luz/toon do jogo.
##   godot --path . tools/lineup/lineup.tscn -- --shot=<png> [--anim=idle|run|atk_1h_a|cast...] [--level=30] [--t=0.6]
##   --block_film: a guarda como o jogo toca: erguer, soltar e andar bloqueando, quadro a quadro
##   --shields: as 8 famílias de escudo vistas da câmera do jogo, com paladino (fila de trás) e bispo (fila da frente)
##     [--styles=<estilo>,...]: só esses estilos (shield_style), de perto, cada um no kit da classe dona e no clipe que o
##     escudo toca no jogo (--anim=run|block_shield vira a variante do escudo alto); [--phase=<0..1>] para o clipe nesse ponto;
##     [--shield_view=game|front|side] câmera; [--yaw=<graus>] gira os bonecos; [--plain] ignora as variantes (comparar com o clipe comum)
##   --strip=<classe> --shield=<item>: o filme com esse escudo na mão (corrida/guarda na variante dele)
##   --mounted --guard=<item>,<item>: paladinos a cavalo na guarda montada (Muralha a Cavalo), um por escudo
##   --strip=<classe>: filme de um clipe — 8 cópias da classe, cada uma num instante do clipe, vistas de lado
##     ([--frames=N] bonecos; [--f0=<quadro> --fstep=1] = um boneco por quadro de 24 fps a partir desse)
##     [--titan[=<item>]]: Berserker com machado de 2 mãos nas duas mãos (Empunhadura de Titã)
##   --mounted --titan [--plain] [--ride_anim=<clipe>]: quatro Berserkers com o par na sela (--plain = o "ride" comum)
##   --body=<male|female>: troca o corpo da classe nos filmes e fileiras (revisar o kit do outro sexo)
## Salva a screenshot e sai.

var _shot := ""
var _anim := "idle"
var _level := 30
var _t := 0.6
var _kits: Array = []
var _time := 0.0
var _strip := ""
var _side := false
var _front := false
var _mobs := ""               # --mobs=<modelo>,<modelo> [--yaws=<graus>,...] [--cam_dist=<m>]: modelos de monstro lado a lado (de 3/4) no --anim
var _tiers := false
var _looks := ""
var _mounted := false            # --mounted: bonecos a cavalo (revisar sela, pose e escala), de lado e de 3/4               # --looks=<male|female>[:<classe>]: uma cabeça por estilo de cabelo/barba/olhos (revisar a criação)             # --tiers (--strip=<classe> --set=<build>): um boneco por nível lendário, de 3/4
var _trail := false
var _couched: Array = []        # --lance=hand: [kit, lança] para seguir a mão a cada quadro
var _shields := false
var _film := false
var _film_items: Array = []
const FILM_SHOT := 1.6          # s até a foto: cada boneco recebe o comando `t` antes dela
var _form := ""                 # --form=wolf|bear (--strip=druid --set=<build>): o bicho com a armadura de animal de cada tier
var _set := ""                  # rastro das armas ligado (revisar o efeito com --anim=<golpe>)                  # filme visto de frente (padrão: de perfil)

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): _shot = a.get_slice("=", 1)
		if a.begins_with("--anim="): _anim = a.get_slice("=", 1)
		if a.begins_with("--level="): _level = int(a.get_slice("=", 1))
		if a.begins_with("--t="): _t = float(a.get_slice("=", 1))
		if a.begins_with("--strip="): _strip = a.get_slice("=", 1)
		if a == "--front": _front = true
		if a == "--tiers": _tiers = true
		if a.begins_with("--looks="): _looks = a.get_slice("=", 1)
		if a == "--mounted": _mounted = true
		if a.begins_with("--mobs="): _mobs = a.get_slice("=", 1)
		if a == "--trail": _trail = true
		if a.begins_with("--set="): _set = a.get_slice("=", 1)
		if a == "--shields": _shields = true
		if a == "--block_film": _film = true
		if a.begins_with("--form="): _form = a.get_slice("=", 1)
	var def := MapDef.new()
	def.id = "lineup"
	def.size = Vector2(40, 40)
	def.ground_color = Color(0.48, 0.68, 0.38)
	def.ground_color_alt = Color(0.44, 0.63, 0.35)
	def.ambient = Color(0.97, 0.94, 0.86)
	def.sun_energy = 1.28
	var map := MapBuilder.build(def)
	add_child(map)
	if _strip != "" or DevArgs.flag("--mob_strip") or DevArgs.flag("--styles"):
		var g := map.get_node_or_null("Grass")
		if g:
			g.queue_free()                    # filme: pernas à mostra
	if "--plus_demo" in OS.get_cmdline_user_args():      # mesmo equipamento em +0, +5 e +9 (brilho do aprimoramento)
		_build_plus_demo()
		return
	if _form != "":
		_build_forms()
		return
	if _mounted:
		_build_mounted()
		return
	if _looks != "":
		_build_looks()
		return
	if DevArgs.flag("--mob_strip"):
		_build_mob_strip(DevArgs.value("--mob_strip"))
		return
	if _mobs != "":
		_build_mobs()
		return
	if _strip != "" and _tiers:
		_build_tiers()
		return
	if _strip != "":
		_build_strip()
		return
	if _film:
		_build_block_film()
		return
	if _shields:
		_build_shields()
		return
	var classes: Array = GameData.class_list()
	var x0 := -float(classes.size() - 1) * 1.1
	for i in range(classes.size()):
		var cls: ClassDef = classes[i]
		var eq := {}
		for iid in cls.starting_equipment:
			var it: ItemDef = GameData.items[iid]
			eq[it.slot] = it
		_spawn(cls, eq, Vector3(x0 + i * 2.2, 0, 2.2), i)
		for b in range(cls.builds.size()):
			var leq := {}
			for iid in GameData.legendary_pool(cls, _level, cls.builds[b]["id"]):
				var it: ItemDef = GameData.items[iid]
				if not leq.has(it.slot):
					leq[it.slot] = it
			_spawn(cls, leq, Vector3(x0 + i * 2.2, 0, -b * 2.6), i * 10 + b)
	var cam := Camera3D.new()
	cam.fov = 34.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 9.5, 17.0), Vector3(0, 0.6, -1.6), Vector3.UP)

## Crossfade real do jogo: cada boneco avança até um instante depois do comando (mesmo tempo de mistura da EntityView).
func _build_block_film() -> void:
	var cls: ClassDef = GameData.classes["paladin"]
	var eq := {}
	for iid in cls.starting_equipment:
		eq[GameData.items[iid].slot] = GameData.items[iid]
	eq[ItemDef.Slot.OFFHAND] = GameData.items["shield_abraco_criador"]
	var times := [0.0, 0.03, 0.06, 0.09, 0.14, 0.22, 0.4]
	for row in range(3):
		for i in range(times.size()):
			var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
			add_child(k)
			k.position = Vector3((i - 3) * 1.9, 0, row * 2.2 - 2.2)
			k.apply_equipment(eq)
			k.anim.play(k.resolve("idle") if row != 1 else _worn_clip(k, "block_shield"))
			_film_items.append({"k": k, "row": row, "at": FILM_SHOT - times[i], "done": false})
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 6.6
	add_child(cam)
	cam.look_at_from_position(Vector3(0.3, 13.0, 10.2), Vector3(0.3, 0.6, 0.0), Vector3.UP)
	_side = true

## Clipe que o boneco toca com o equipamento dele: a variante do escudo alto se houver (--plain = sempre o comum).
func _worn_clip(k: KitModel, clip: String) -> String:
	var tall := "" if DevArgs.has("--plain") else k.tall_clip(clip)
	if tall == "" and not DevArgs.has("--plain"):
		tall = k.titan_clip(clip)              # --titan: idle/run do par de machados de 2 mãos
	return tall if tall != "" else k.resolve(clip)

## --shields --styles=a,b: um boneco por estilo de escudo, no kit da classe dona, de perto.
func _build_shield_styles(styles: PackedStringArray) -> void:
	var by_style := {}
	for iid in GameData.items:
		var it: ItemDef = GameData.items[iid]
		if it.weapon_type == "shield" and it.shield_style != "" and it.plus == 0 and not by_style.has(it.shield_style):
			by_style[it.shield_style] = it
	var view := DevArgs.value("--shield_view", "game")
	var dx := 1.9
	for i in range(styles.size()):
		var off: ItemDef = by_style.get(styles[i])
		if off == null:
			print("LINEUP sem item para o estilo ", styles[i])
			continue
		var cls: ClassDef = GameData.classes["bishop" if styles[i].begins_with("bis") else "paladin"]
		var eq := {}
		for iid in cls.starting_equipment:
			eq[GameData.items[iid].slot] = GameData.items[iid]
		eq[ItemDef.Slot.OFFHAND] = off
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		add_child(k)
		k.position = Vector3((i - (styles.size() - 1) * 0.5) * dx, 0, 0)
		k.rotation.y = deg_to_rad(float(DevArgs.value("--yaw", "0")))
		if view == "side":
			k.rotation.y = -PI * 0.5              # lado do escudo para a câmera
		k.apply_equipment(eq)
		var clip := _worn_clip(k, _anim)
		if clip != "":
			k.anim.play(clip)
			if DevArgs.flag("--phase"):
				k.anim.seek(k.anim.current_animation_length * float(DevArgs.value("--phase")), true)
				k.anim.pause()
		print("LINEUP %s %s clipe=%s" % [styles[i], off.id, clip])
		_kits.append(k)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = maxf(3.2, styles.size() * dx * 9.0 / 16.0)     # a largura da tela cabe todos
	add_child(cam)
	if view == "game":
		cam.look_at_from_position(Vector3(0.0, 13.0, 10.2), Vector3(0.0, 0.75, 0.0), Vector3.UP)
	else:
		cam.look_at_from_position(Vector3(0.0, 0.85, 14.0), Vector3(0.0, 0.85, 0.0), Vector3.UP)
	if DevArgs.flag("--phase"):
		_side = true                             # já parado no ponto pedido

## Folha de escudos: páginas de 6 no ângulo do jogo, de perto (--page=0..3). Sem página, todos juntos de longe.
func _build_shields() -> void:
	if DevArgs.flag("--styles"):
		_build_shield_styles(DevArgs.value("--styles").split(",", false))
		return
	var all := ["shield_wood", "shield_iron", "shield_bone", "shield_dragon"]
	for d in GearCatalog.SHIELDS:
		all.append("shield_" + d[0])
	var page := -1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--page="): page = int(a.get_slice("=", 1))
	var list: Array = all if page < 0 else all.slice(page * 6, page * 6 + 6)
	var cols := 9 if page < 0 else 6
	var dx := 1.5 if page < 0 else 1.9
	var cls: ClassDef = GameData.classes["paladin"]
	for i in range(list.size()):
		var eq := {}
		for iid in cls.starting_equipment:
			eq[GameData.items[iid].slot] = GameData.items[iid]
		eq[ItemDef.Slot.WEAPON] = GameData.items["sword_rusty"]
		eq[ItemDef.Slot.OFFHAND] = GameData.items[list[i]]
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		add_child(k)
		k.position = Vector3((i % cols - (cols - 1) * 0.5) * dx - 0.2, 0, (i / cols) * 2.2 - 1.1)
		k.apply_equipment(eq)
		var clip := k.resolve(_anim)
		if clip != "":
			k.anim.play(clip)
		_kits.append(k)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL     # todas as colunas no mesmo ângulo, como quem está no centro da tela
	cam.size = 5.4 if page < 0 else 4.7
	add_child(cam)
	cam.look_at_from_position(Vector3(0.3, 13.0, 10.2 - (1.1 if page >= 0 else 0.0)), Vector3(0.3, 0.6, 0.0 - (1.1 if page >= 0 else 0.0)), Vector3.UP)

## Filme: 8 cópias lado a lado, cada uma parada num instante do clipe (0..fim).
func _build_strip() -> void:
	var cls: ClassDef = GameData.classes[_strip]
	var eq := {}
	for iid in cls.starting_equipment:
		eq[GameData.items[iid].slot] = GameData.items[iid]
	if _set != "":                         # --set=<build>: filme com o conjunto lendário dessa build no --level
		eq = {}
		for iid in GameData.legendary_pool(cls, _level, _set):
			var it: ItemDef = GameData.items[iid]
			var slot: int = ItemDef.Slot.OFFHAND if iid.ends_with("_offhand") else it.slot     # 2ª arma (Gêmeos, garras) vai na outra mão
			if not eq.has(slot):
				eq[slot] = it
	if DevArgs.has("--titan") or DevArgs.flag("--titan"):     # --titan: Empunhadura de Titã (o machado de 2 mãos da principal também na esquerda)
		var w: ItemDef = GameData.items.get(DevArgs.value("--titan")) if DevArgs.flag("--titan") else eq.get(ItemDef.Slot.WEAPON)
		if w and w.weapon_type in Balance.TITAN_WEAPONS:
			eq[ItemDef.Slot.WEAPON] = w
			eq[ItemDef.Slot.OFFHAND] = w
	if DevArgs.flag("--shield") and GameData.items.has(DevArgs.value("--shield")):     # --shield=<item>: esse escudo na mão esquerda
		eq[ItemDef.Slot.OFFHAND] = GameData.items[DevArgs.value("--shield")]
	var frames := int(DevArgs.value("--frames", "8"))     # --frames=N: N instantes (menos bonecos = câmera mais perto); --yaw=<graus>: giro de todos
	for i in range(frames):
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		add_child(k)
		k.position = Vector3(-float(frames - 1) + i * 2.0, 0, 0)
		k.rotation.y = 0.0 if _front else PI * 0.5            # de frente ou de perfil para a câmera
		if DevArgs.flag("--yaw"):
			k.rotation.y = deg_to_rad(float(DevArgs.value("--yaw")))
		k.apply_equipment(eq)
		var clip := _worn_clip(k, _anim)
		if clip != "":
			k.anim.play(clip)
			k.anim.seek(k.anim.current_animation_length * float(i) / float(frames), true)
			if DevArgs.flag("--f0"):               # --f0=<quadro> [--fstep=1]: um boneco por quadro de 24 fps a partir desse (base 1)
				k.anim.seek(minf((float(DevArgs.value("--f0")) - 1.0 + float(i) * float(DevArgs.value("--fstep", "1"))) / 24.0, k.anim.current_animation_length), true)
			k.anim.pause()
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 1.4, 15.0 if frames >= 8 else 2.4 * float(frames)), Vector3(0, 0.7 if frames >= 8 else 1.0, 0), Vector3.UP)
	if DevArgs.flag("--high") or "--high" in OS.get_cmdline_user_args():     # --high: o filme visto do ângulo da câmera do jogo (52° de cima), mais perto
		var hd := 15.0 if frames >= 8 else 2.4 * float(frames)
		var ha := deg_to_rad(52.0)
		cam.look_at_from_position(Vector3(0, 0.8 + hd * sin(ha), hd * cos(ha)), Vector3(0, 0.8, 0), Vector3.UP)
	_side = true

func _build_mounted() -> void:
	var cls_ids := ["paladin", "ranger", "elementalist", "berserker"]
	var guard: PackedStringArray = DevArgs.value("--guard").split(",", false)     # --guard: só paladinos, cada um com um escudo, bloqueando
	if not guard.is_empty():
		cls_ids.clear()
		for g in guard:
			cls_ids.append("paladin")
	var titan := DevArgs.has("--titan")       # --mounted --titan [--plain] [--ride_anim=<clipe>]: Berserkers com o par de Titã na sela
	if titan:
		cls_ids = ["berserker", "berserker", "berserker", "berserker"]
	var ride_set := DevArgs.value("--ride_set")      # --mounted --ride_set=<classe>:<build>[:<nível>]: quatro da classe com o lendário da build
	if ride_set != "":
		cls_ids = [ride_set.get_slice(":", 0), ride_set.get_slice(":", 0), ride_set.get_slice(":", 0), ride_set.get_slice(":", 0)]
	var turns := DevArgs.has("--turns")              # --turns: cada cavaleiro virado 90° a mais (frente, lado, costas, outro lado)
	var horse_frames: PackedStringArray = DevArgs.value("--horse_frames").split(",", false)     # --horse_frames=1,4,6,8: quadro do clipe do cavalo por cavaleiro
	for i in range(cls_ids.size()):
		var cls: ClassDef = GameData.classes[cls_ids[i]]
		var root := Node3D.new()
		add_child(root)
		root.position = Vector3(-4.5 + i * 3.0, 0, 0)
		root.rotation.y = (0.0 if _front else (PI * 0.5 if i % 2 == 0 else 0.6))
		if not guard.is_empty() and DevArgs.has("--shield_side"):
			root.rotation.y = -PI * 0.5              # lado do escudo para a câmera
		if turns:
			root.rotation.y = PI * 0.5 * i + deg_to_rad(float(DevArgs.value("--yaw", "0")))
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		root.add_child(k)
		k.apply_look(LooksCatalog.default_look(cls))
		var eq := {}
		for iid in cls.starting_equipment:
			eq[GameData.items[iid].slot] = GameData.items[iid]
		if not guard.is_empty() and GameData.items.has(guard[i]):
			eq[ItemDef.Slot.OFFHAND] = GameData.items[guard[i]]
		if titan:
			for iid in GameData.legendary_pool(cls, 35, "executor"):
				var it: ItemDef = GameData.items[iid]
				if not eq.has(it.slot) or it.slot == ItemDef.Slot.WEAPON:
					eq[it.slot] = it
			eq[ItemDef.Slot.OFFHAND] = eq[ItemDef.Slot.WEAPON]
		if ride_set != "":
			for iid in GameData.legendary_pool(cls, int(ride_set.get_slice(":", 2)) if ride_set.get_slice_count(":") > 2 else 35, ride_set.get_slice(":", 1)):
				var it: ItemDef = GameData.items[iid]
				if not eq.has(it.slot) or it.slot != ItemDef.Slot.OFFHAND:
					eq[it.slot] = it
		k.apply_equipment(eq)
		if DevArgs.has("--banner"):           # --banner: Estandarte do Templário atrás da sela (MountGear)
			var bn := MountGear.make(MountGear.BANNER_MODEL, MountGear.BANNER_WAVE)
			bn.transform = MountGear.banner_transform()
			k.add_child(bn)
			MountGear.paint(bn, MountGear.colors_of(eq))
		if DevArgs.has("--lance") or DevArgs.flag("--lance"):     # --lance: lança de justa guardada; --lance=hand: em riste na mão
			var ln := MountGear.make(MountGear.LANCE_MODEL)
			MountGear.paint(ln, MountGear.colors_of(eq))
			k.add_child(ln)
			ln.transform = MountGear.lance_stowed()
			if DevArgs.value("--lance") == "hand":
				k.set_main_stowed(true)
				_couched.append([k, ln])
		var h := FormModel.create_from(MountLook.path_of(DevArgs.value("--mount_model", "mob_horse")))     # --mount_model=<modelo>: outro bicho
		h.scale = Vector3.ONE * EntityView.HORSE_SCALE

		h.paint(EntityView.HORSE_COATS[i % EntityView.HORSE_COATS.size()])
		root.add_child(h)
		h.visible = not ("--nohorse" in OS.get_cmdline_user_args())     # só o boneco: conferir a pose
		k.position.y = EntityView.SADDLE_Y
		RidePose.ensure_clip(k.anim, k.skeleton)
		var clip := k.resolve("ride")
		if titan and RidePose.ensure_titan_clip(k.anim, k.skeleton):
			clip = _worn_clip(k, "ride")
			var strike := DevArgs.value("--ride_anim")       # golpe da sela: o clipe do golpe + pernas na sela (RideLegs), no impacto
			if strike != "" and k.resolve(strike) != "":
				RidePose.ensure_titan_strikes(k.anim, k.skeleton)
				clip = strike if DevArgs.has("--plain") else RidePose.strike_clip(k.anim, strike)     # --plain = o golpe a pé (antes)
				var rl := RideLegs.new()
				rl.setup(k.skeleton)
				k.skeleton.add_child(rl)
				rl.active = true
			print("LINEUP montado titan clipe=%s" % clip)
		if not guard.is_empty() and RidePose.ensure_guard_clip(k.anim, k.skeleton):      # como no jogo: guarda montada + pernas na sela
			clip = _worn_clip(k, RidePose.GUARD_CLIP)
			var legs := RideLegs.new()
			legs.setup(k.skeleton)
			k.skeleton.add_child(legs)
			legs.active = true
			print("LINEUP montado %s clipe=%s" % [guard[i], clip])
		var pal_strike := DevArgs.value("--ride_anim")
		if not titan and guard.is_empty() and pal_strike != "" and k.resolve(pal_strike) != "":     # golpe da sela de qualquer classe
			clip = k.resolve(pal_strike)
			var rl2 := RideLegs.new()
			rl2.setup(k.skeleton)
			k.skeleton.add_child(rl2)
			rl2.active = true
		if clip != "":
			var base_clip := clip.trim_suffix(RidePose.STRIKE_SUFFIX)
			var at_frame := float(DevArgs.value("--ride_frame", "0"))      # --ride_frame=<n>: quadro do golpe (padrão: o do impacto)
			k.anim.play(clip)
			k.anim.seek((at_frame - 1.0) / 24.0 if at_frame > 0.0 else (float(EntityView.IMPACT_FRAME[base_clip] - 1) / 24.0 if EntityView.IMPACT_FRAME.has(base_clip) else 0.2), true)
			k.anim.pause()
		if _anim == MountRear.CLIP:
			MountRear.ensure_clip(h.anim, h.skeleton)
		if h.anim and h.anim.has_animation(_anim):     # cada cavalo numa fase do clipe (0, 1/4, 2/4, 3/4)
			h.anim.play(_anim)
			h.anim.seek((float(horse_frames[i % horse_frames.size()]) - 1.0) / 24.0 if not horse_frames.is_empty() else h.anim.get_animation(_anim).length * i / cls_ids.size(), true)
			h.anim.pause()
			k.global_transform = h.bone_delta("body") * root.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, EntityView.SADDLE_Y, 0))
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 3.0, 13.0), Vector3(0, 1.1, 0), Vector3.UP)
	if DevArgs.value("--view") == "game":      # a câmera do jogo (52°, fov 35) a --cam_dist m
		var dist := float(DevArgs.value("--cam_dist", "16"))
		cam.fov = 35.0
		cam.look_at_from_position(Vector3(0, 1.3 + dist * sin(deg_to_rad(52.0)), dist * cos(deg_to_rad(52.0))), Vector3(0, 1.3, 0), Vector3.UP)
	_side = true

func _build_looks() -> void:
	var sex := _looks.get_slice(":", 0)
	var cid := _looks.get_slice(":", 1) if ":" in _looks else ""
	var hairs: Array = LooksCatalog.HAIR.keys()
	var off := 0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--page="):
			off = int(a.get_slice("=", 1)) * 6           # --page=1 mostra os próximos 6 cabelos
	hairs = hairs.slice(off) + hairs.slice(0, off)
	var beards: Array = LooksCatalog.BEARDS.keys()
	var eyes: Array = LooksCatalog.EYES.keys()
	for i in range(6):
		var k := KitModel.create(sex, Color.WHITE, 0.025, cid)
		if k == null:
			return
		add_child(k)
		k.position = Vector3(-5.0 + i * 2.0, 0, 0)
		k.apply_look({"hair": hairs[i % hairs.size()], "beard": beards[i % beards.size()] if sex == "male" else "none", "eyes": eyes[i % eyes.size()],
			"hair_color": LooksCatalog.HAIR_COLORS[(i * 3) % LooksCatalog.HAIR_COLORS.size()], "beard_color": LooksCatalog.HAIR_COLORS[(i * 3 + 2) % LooksCatalog.HAIR_COLORS.size()],
			"eye_color": LooksCatalog.EYE_COLORS[(i * 2 + 3) % LooksCatalog.EYE_COLORS.size()],
			"skin": LooksCatalog.SKIN_COLORS[i % LooksCatalog.SKIN_COLORS.size()], "brows": LooksCatalog.BROWS.keys()[i % LooksCatalog.BROWS.size()],
			"mouth": LooksCatalog.MOUTHS.keys()[i % LooksCatalog.MOUTHS.size()], "marks": LooksCatalog.MARKS.keys()[i % LooksCatalog.MARKS.size()],
			"mark_color": LooksCatalog.MARK_COLORS[i % LooksCatalog.MARK_COLORS.size()]})
		k.apply_equipment({})
		var idle := k.resolve("idle")
		if idle != "":
			k.anim.play(idle)
			k.anim.seek(0.2, true)
			k.anim.pause()
	var cam := Camera3D.new()
	cam.fov = 26.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 1.6, 9.0), Vector3(0, 1.1, 0), Vector3.UP)
	_side = true

func _build_mobs() -> void:
	var ids := _mobs.split(",")
	for i in range(ids.size()):
		var ps: PackedScene = load("res://assets/models/%s.glb" % ids[i])
		if ps == null:
			continue
		var n: Node3D = ps.instantiate()
		add_child(n)
		if ("--toon" in OS.get_cmdline_user_args()):
			_mob_toon(n)
		n.position = Vector3((i - (ids.size() - 1) * 0.5) * float(DevArgs.value("--gap", "2.2")), 0, 0)
		var scales := DevArgs.value("--scales")      # --scales=<k>,<k>: escala de cada cópia (como MonsterDef.scale no jogo)
		if scales != "" and i < scales.get_slice_count(","):
			n.scale = Vector3.ONE * float(scales.get_slice(",", i))
		n.rotation.y = 0.5
		var yaws := DevArgs.value("--yaws")      # --yaws=<graus>,<graus>: giro de cada cópia (0 = de frente, 180 = de costas)
		if yaws != "":
			n.rotation.y = deg_to_rad(float(yaws.get_slice(",", mini(i, yaws.get_slice_count(",") - 1))))
		var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
		if ap and ap.has_animation(_anim):
			ap.play(_anim)
			ap.seek(0.3, true)
			ap.pause()
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	var dist := float(DevArgs.value("--cam_dist", "9"))      # --cam_dist=<m>: câmera mais perto (revisar costas/lado de um modelo)
	cam.look_at_from_position(Vector3(0, 0.9 + dist * 0.233, dist), Vector3(0, 0.9, 0), Vector3.UP)
	if DevArgs.value("--view") == "game":      # --mobs ... --view=game: a câmera do jogo (52°, fov 35) a --cam_dist m
		cam.fov = 35.0
		cam.look_at_from_position(Vector3(0, 0.5 + dist * sin(deg_to_rad(52.0)), dist * cos(deg_to_rad(52.0))), Vector3(0, 0.5, 0), Vector3.UP)
	_side = true

## --toon: material do jogo no monstro (como EntityView._apply_toon_recursive: toon_unique com a cor do albedo; peça que brilha mantém a emissão).
func _mob_toon(n: Node) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		for i in range(mi.get_surface_override_material_count()):
			var base := mi.get_active_material(i)
			var col := Color(0.8, 0.8, 0.8)
			if base is BaseMaterial3D:
				col = base.albedo_color
			var glow := 0.0 if ("--no_glow" in OS.get_cmdline_user_args()) else EntityView.mob_glow(base)      # brasa/runa/olho brilham como no jogo (--no_glow = como antes)
			if glow > 0.0:
				col = EntityView.glow_color(base)
			var tm := Materials.toon_unique(col)
			if glow > 0.0:
				tm.set_shader_parameter("emission_amount", glow)
			if base is BaseMaterial3D and base.albedo_texture:
				tm.set_shader_parameter("albedo_tex", base.albedo_texture)
			mi.set_surface_override_material(i, tm)
	for c in n.get_children():
		_mob_toon(c)

## --mob_strip=<modelo> --anim=<clipe>: filme de um clipe de monstro/forma — 8 cópias, cada uma num instante, de perfil.
func _build_mob_strip(model: String) -> void:
	var ps: PackedScene = load("res://assets/models/%s.glb" % model)
	if ps == null:
		printerr("mob_strip: sem modelo ", model)
		return
	for i in range(8):
		var n: Node3D = ps.instantiate()
		add_child(n)
		if ("--toon" in OS.get_cmdline_user_args()):
			_mob_toon(n)
		n.position = Vector3((i - 3.5) * float(DevArgs.value("--gap", "2.0")), 0, 0)      # --gap=<m>: espaço entre cópias (modelo grande)
		n.rotation.y = PI * 0.5
		var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
		if ap and ap.has_animation(_anim):
			ap.play(_anim)
			ap.seek(ap.current_animation_length * i / 7.0, true)
			ap.pause()
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	var ch := float(DevArgs.value("--cam_h", "2.2"))      # --cam_h=<m>: câmera baixa (rente ao chão) mostra peça que fura o chão
	cam.look_at_from_position(Vector3(0, ch, 16.0 * float(DevArgs.value("--gap", "2.0")) / 2.0), Vector3(0, minf(0.6, ch), 0), Vector3.UP)
	_side = true

## Aprimoramento: a classe (--strip, padrão paladino) com o equipamento inicial em +0, +5 e +9, de 3/4.
func _build_plus_demo() -> void:
	var cls: ClassDef = GameData.classes[_strip if _strip != "" else "paladin"]
	var eq := {}
	for iid in cls.starting_equipment:
		eq[GameData.items[iid].slot] = GameData.items[iid]
	for i in range(3):
		var veq := {}
		for sl in eq:
			veq[sl] = GameData.plus_item(eq[sl], [0, Balance.PLUS_GLOW_LOW, Balance.PLUS_GLOW_HIGH][i])
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		add_child(k)
		k.position = Vector3(-2.4 + i * 2.4, 0, 0)
		k.rotation.y = 0.5
		k.apply_equipment(veq)
		var clip := k.resolve(_anim)
		if clip != "":
			k.anim.play(clip)
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 3.0, 9.0), Vector3(0, 0.9, 0), Vector3.UP)
	_side = true

## Conjuntos de uma build lado a lado (5..30), parados no --anim, de 3/4 (ou de costas com --front).
func _build_tiers() -> void:
	var cls: ClassDef = GameData.classes[_strip]
	var levels: Array = Balance.LEGENDARY_LEVELS
	if DevArgs.flag("--levels"):                 # --levels=20,30: só esses níveis (revisar um detalhe de perto)
		levels = Array(DevArgs.value("--levels").split(",")).map(func(s): return int(s))
	for i in range(levels.size()):
		var eq := {}
		for iid in GameData.legendary_pool(cls, int(levels[i]), _set):
			var it: ItemDef = GameData.items[iid]
			var slot: int = ItemDef.Slot.OFFHAND if iid.ends_with("_offhand") else it.slot     # 2ª arma (Gêmeos, garras) vai na outra mão
			if slot == ItemDef.Slot.WEAPON and DevArgs.flag("--wtype") and it.weapon_type != DevArgs.value("--wtype"):
				continue                             # --wtype=mace: a arma desse tipo do conjunto (ex.: o martelo do Templário)
			if not eq.has(slot):
				eq[slot] = it
		var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
		add_child(k)
		k.position = Vector3((-5.0 if levels.size() > 4 else -float(levels.size() - 1)) + i * 2.0, 0, 0)
		k.rotation.y = PI + 0.5 if _front else 0.5
		if DevArgs.flag("--beard"):              # --beard=<id>: barba (cabelo curto) para ver elmo fechado x barba
			k.apply_look({"hair": "short", "beard": DevArgs.value("--beard"), "eyes": "round", "hair_color": "6b4429", "beard_color": "6b4429"})
		k.apply_equipment(eq)
		var clip := k.resolve(_anim)
		if clip != "":
			k.anim.play(clip)
			k.anim.seek(0.3, true)
			k.anim.pause()
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0, 4.0, 13.0), Vector3(0, 0.8, 0), Vector3.UP)
	var view := DevArgs.value("--view")          # --view=game: a câmera do jogo (52°, 24 m, fov 35); --view=close: de perto
	if view == "game":
		cam.fov = 35.0
		cam.look_at_from_position(Vector3(0, 0.8 + 24.0 * sin(deg_to_rad(52.0)), 24.0 * cos(deg_to_rad(52.0))), Vector3(0, 0.8, 0), Vector3.UP)
	elif view == "close":
		cam.look_at_from_position(Vector3(0, 2.6, 6.2), Vector3(0, 1.0, 0), Vector3.UP)
	_side = true

## Forma de animal do Druida: uma por tier lendário (5..30), cada uma com a armadura de animal do conjunto daquele nível.
func _build_forms() -> void:
	var cls: ClassDef = GameData.classes.get(_strip, GameData.classes["druid"])
	var levels: Array = Balance.LEGENDARY_LEVELS
	if DevArgs.flag("--levels"):                 # --levels=30,35,40,45: só esses níveis
		levels = Array(DevArgs.value("--levels").split(",")).map(func(s): return int(s))
	var x0: float = -6.25 if levels.size() > 5 else -1.25 * float(levels.size() - 1)
	for i in range(levels.size()):
		var eq := {}
		for iid in GameData.legendary_pool(cls, int(levels[i]), _set):
			var it: ItemDef = GameData.items[iid]
			if not eq.has(it.slot):
				eq[it.slot] = it
		var f := FormModel.create(_form)
		if f == null:
			return
		add_child(f)
		f.scale = Vector3.ONE * EntityView.FORM_SCALE.get(_form, 1.0)
		f.position = Vector3(x0 + i * 2.5, 0, 0)
		f.rotation.y = 0.6 if _front else PI * 0.5
		f.apply_equipment(eq)
		if f.anim and f.anim.has_animation(_anim):
			f.anim.play(_anim)
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	if levels.size() <= 5:                       # poucos bichos: mais perto
		cam.look_at_from_position(Vector3(0, 5.2, 12.0), Vector3(0, 0.6, 0), Vector3.UP)
	else:
		cam.look_at_from_position(Vector3(0, 6.0, 14.0), Vector3(0, 0.5, 0), Vector3.UP)

func _spawn(cls: ClassDef, eq: Dictionary, pos: Vector3, seed_i: int) -> void:
	var k := KitModel.create(DevArgs.value("--body", cls.body_type), cls.hair_color, 0.025, cls.id)
	if k == null:
		return
	add_child(k)
	k.position = pos
	k.apply_equipment(eq)
	k.trail_on = _trail
	var clip := k.resolve(_anim)
	if clip != "":
		k.anim.play(clip)
	_kits.append(k)

func _process(delta: float) -> void:
	for c in _couched:
		c[1].transform = MountGear.lance_couched(MountGear.hand_in_kit(c[0], c[0].skeleton))
	_time += delta
	if _film:
		for it in _film_items:
			if it["row"] == 2:
				it["k"].legs.drive(delta, true, 2.6, 5.5)
			if not it["done"] and _time >= it["at"]:
				it["done"] = true
				it["k"].anim.play(it["k"].resolve("idle") if it["row"] == 1 else _worn_clip(it["k"], "block_shield"), 0.12 if it["row"] == 1 else 0.07)
		if _time >= FILM_SHOT:
			_save_shot()
			get_tree().quit()
		return
	if _trail:
		# rastro: foto no meio do golpe (--t = segundos), sem pausar
		if _time > _t and _shot != "":
			_save_shot()
			get_tree().quit()
		return
	if _time > _t + 0.5 and _shot != "" and not _side:
		for k in _kits:
			k.anim.pause()
	if _time > _t + 0.7:
		if _shot != "":
			_save_shot()
		get_tree().quit()

## --crop=<y0>,<y1> (fração da altura) e --half: recorta a faixa dos bonecos e reduz (laço de revisão: tools/lineup/film_all.sh)
func _save_shot() -> void:
	var img := get_viewport().get_texture().get_image()
	var crop := DevArgs.value("--crop")
	if crop != "":
		var y0 := int(float(crop.get_slice(",", 0)) * img.get_height())
		var y1 := int(float(crop.get_slice(",", 1)) * img.get_height())
		img = img.get_region(Rect2i(0, y0, img.get_width(), y1 - y0))
	if DevArgs.has("--half"):
		img.resize(img.get_width() / 2, img.get_height() / 2, Image.INTERPOLATE_LANCZOS)
	img.save_png(_shot)
