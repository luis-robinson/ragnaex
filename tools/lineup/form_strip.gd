extends Node3D
## Filme de um clipe de uma forma do Druida (lobo, urso, Alfa, Ent, pássaro) com a armadura de animal de UM nível:
## N cópias, cada uma num quadro do clipe. O `lineup --mob_strip` mostra o GLB cru (todas as armaduras ligadas de uma vez).
##   godot --path . tools/lineup/form_strip.tscn -- --form=<wolf|bear|alpha|ent|bird> --anim=<clipe> --shot=<png absoluto>
##     [--set=<build>] [--level=30] [--frames=8] [--f0=1 --fstep=2] (um boneco por quadro de 24 fps; sem --f0 = clipe inteiro)
##     [--view=side|game] (game = a câmera do jogo: 52° de cima, fov 35, a --dist m, padrão 24) [--gap=2.6] [--yaw=90]
const DEFAULT_SET := {"wolf": "fera", "alpha": "fera", "bear": "guardiao_verde", "ent": "guardiao_verde"}
var _time := 0.0
var _shot := ""

func _ready() -> void:
	var form := DevArgs.value("--form", "wolf")
	var clip := DevArgs.value("--anim", "attack")
	_shot = DevArgs.value("--shot", "")
	var def := MapDef.new()
	def.id = "lineup"
	def.size = Vector2(40, 40)
	def.ground_color = Color(0.48, 0.68, 0.38)
	def.ground_color_alt = Color(0.44, 0.63, 0.35)
	def.ambient = Color(0.97, 0.94, 0.86)
	def.sun_energy = 1.28
	var map := MapBuilder.build(def)
	add_child(map)
	var g := map.get_node_or_null("Grass")
	if g:
		g.queue_free()                    # patas à mostra
	var cls: ClassDef = GameData.classes["druid"]
	var eq := {}
	for iid in GameData.legendary_pool(cls, int(DevArgs.value("--level", "30")), DevArgs.value("--set", str(DEFAULT_SET.get(form, "")))):
		var it: ItemDef = GameData.items[iid]
		if not eq.has(it.slot):
			eq[it.slot] = it
	var frames := int(DevArgs.value("--frames", "8"))
	var gap := float(DevArgs.value("--gap", "2.6"))
	for i in range(frames):
		var f := FormModel.create(form)
		if f == null:
			printerr("form_strip: sem modelo da forma ", form)
			return
		add_child(f)
		f.scale = Vector3.ONE * float(EntityView.FORM_SCALE.get(form, 1.0))
		f.position = Vector3((i - (frames - 1) * 0.5) * gap, 0, 0)
		f.rotation.y = deg_to_rad(float(DevArgs.value("--yaw", "90")))
		f.apply_equipment(eq)
		if f.anim and f.anim.has_animation(clip):
			f.anim.play(clip)
			var length := f.anim.current_animation_length
			var t := length * i / maxf(1.0, frames - 1.0)
			if DevArgs.flag("--f0"):
				t = minf((float(DevArgs.value("--f0")) - 1.0 + float(i) * float(DevArgs.value("--fstep", "1"))) / 24.0, length)
			f.anim.seek(t, true)
			f.anim.pause()
		else:
			printerr("form_strip: ", form, " sem o clipe ", clip)
	var cam := Camera3D.new()
	add_child(cam)
	if DevArgs.value("--view", "side") == "game":
		var d := float(DevArgs.value("--dist", "24"))
		cam.fov = 35.0
		cam.look_at_from_position(Vector3(0, d * sin(deg_to_rad(52.0)), d * cos(deg_to_rad(52.0))), Vector3.ZERO, Vector3.UP)
	else:
		cam.fov = 30.0
		cam.look_at_from_position(Vector3(0, 2.2, 4.0 * gap * frames / 8.0 + 4.0), Vector3(0, 0.6, 0), Vector3.UP)

func _process(delta: float) -> void:
	_time += delta
	if _time > 0.8 and _shot != "":
		get_viewport().get_texture().get_image().save_png(_shot)
		_shot = ""
		get_tree().quit()
