class_name BuffAura
extends Node3D
## Buffs ativos no boneco (um por EntityView, criado quando o primeiro buff chega). Lê SimEntity.buffs e mostra,
## pelo BuffLooks de cada um: borda/padrão na pele (uniform buff_rim do toon: sem malha nem draw call a mais),
## casca (bolha de escudo / cristal de gelo / chama de fúria), auréola, e até 2 emissores de partículas. Tudo reaproveitado:
## nós criados uma vez e ligados/desligados; materiais e malhas compartilhados entre todos os bonecos
## (cor/força por instância). Entrada = "estouro" curto; saída = esmaece.
## Buffs de talento permanente (ct) e de aura recebida (aura_from) aparecem fracos: só a borda.

const SCAN_EVERY := 0.1
static var enabled := true  # --no_buff_fx (medir o custo)
const STRONG := 1.0        # força da borda de um buff lançado
const SUBTLE := 0.32        # permanente / aura do grupo
const FADE_TAIL := 0.6      # s finais em que o buff esmaece

var view: EntityView
var _poll := 0.0
var _pop := 0.0
var _seen: Dictionary = {}
var _seen_b: Dictionary = {}

# alvo (scan) e mostrado (suavizado por quadro)
var _rim_col := Color.WHITE
var _rim_style := 0
var _rim_t := 0.0
var _rim := 0.0
var _rim_sent := Color(0, 0, 0, 0)
var _style_sent := -1
var _shell_t := 0.0
var _shell := 0.0
var _shell_col := Color.WHITE
var _shell_facets := 0.0
var _shell_sent := Color(-1, -1, -1, -1)
var _halo_t := 0.0
var _halo := 0.0
var _halo_col := Color.WHITE
var _wings_t := 0.0
var _wings := 0.0
var _wings_col := Color.WHITE
var _wing_time := 0.0
var active := false          # algo à mostra (o EntityView para de chamar quando some tudo)

var _shell_mi: MeshInstance3D = null
var _halo_mi: MeshInstance3D = null
var _wings_node: Node3D = null          # asas do Modo Arcano: duas malhas de penas de luz (uma por lado)
var _wing_l: MeshInstance3D = null
var _wing_r: MeshInstance3D = null
var _emit: Array = [null, null]
var _emit_key: Array = ["", ""]
var _emit_off: Array = [0.0, 0.0]

static var _shell_mat: ShaderMaterial = null
static var _glow_mat: ShaderMaterial = null
static var _shell_mesh: Mesh = null
static var _crystal_mesh: Mesh = null
static var _halo_mesh: Mesh = null
static var _wing_mesh: Mesh = null
## Asas: penas em leque saindo do ombro (m, unidades do boneco de 1,9 m). Batem devagar (WING_FLAP rad, WING_RATE Hz).
## Câmera a 52°: uma asa plana some de perfil e a de trás fica escondida pela cabeça. Por isso a asa é um leque TORCIDO
## (penas de baixo varridas para trás, WING_TRAIL_DEG; as de cima abertas para os lados e acima da cabeça), a raiz fica
## fora do contorno da cabeça e a batida abre pouco (WING_SWEEP + WING_FLAP): as duas leem de frente, de lado e de costas.
const WING_FEATHERS := 9
const WING_SPAN := 1.4
const WING_ROOT := Vector3(0.24, 1.22, -0.3)
const WING_SWEEP := 0.14
const WING_FLAP := 0.2
const WING_RATE := 0.9
const WING_TRAIL_DEG := 62.0
static var _pmats: Dictionary = {}      # "preset:tema" -> ParticleProcessMaterial
static var _pmeshes: Dictionary = {}    # "malha:add" -> Mesh com material

## Partículas por preset: onde nascem (centro, forma, raio), para onde vão, quanto vivem e o tamanho.
## Tamanho = multiplicador da malha de 0,1 m. Unidades de boneco humano (1.9 m até o alto da cabeça); a BuffAura escala para monstros grandes.
const PRESETS := {
	"snow": {"at": Vector3(0, 1.0, 0), "r": 0.6, "dir": Vector3.DOWN, "v": [0.05, 0.25], "spread": 180.0, "g": -0.5, "life": 1.6, "size": [0.8, 1.6], "mesh": "soft", "add": true, "ratio": 0.75, "ramp": "accent"},
	"dust": {"at": Vector3(0, 0.7, 0), "r": 0.5, "dir": Vector3.UP, "v": [0.3, 0.8], "spread": 60.0, "g": -2.0, "life": 0.9, "size": [0.4, 0.7], "mesh": "box", "add": false, "ratio": 0.6, "ramp": "color"},
	"bone": {"at": Vector3(0, 0.8, 0), "r": 0.5, "dir": Vector3.UP, "v": [0.2, 0.6], "spread": 80.0, "g": -1.5, "life": 1.0, "size": [0.4, 0.7], "mesh": "box", "add": false, "ratio": 0.6, "ramp": "color"},
	"leaves": {"at": Vector3(0, 1.1, 0), "r": 0.6, "dir": Vector3.DOWN, "v": [0.1, 0.3], "spread": 180.0, "g": -0.6, "life": 1.6, "size": [1.12, 1.92], "mesh": "soft", "add": false, "ratio": 0.6, "ramp": "color", "spin": true},
	"motes": {"at": Vector3(0, 0.2, 0), "ring": 0.5, "dir": Vector3.UP, "v": [0.5, 1.0], "spread": 8.0, "g": 0.3, "life": 1.5, "size": [0.96, 1.6], "mesh": "soft", "add": true, "ratio": 0.7, "ramp": "accent"},
	"embers": {"at": Vector3(0, 0.85, 0.1), "r": 0.42, "dir": Vector3.UP, "v": [0.7, 1.5], "spread": 25.0, "g": 1.2, "life": 0.6, "size": [1.0, 1.8], "mesh": "soft", "add": true, "ratio": 1.0, "ramp": "fire"},
	"sparks": {"at": Vector3(0, 0.9, 0.1), "r": 0.45, "dir": Vector3.UP, "v": [1.2, 2.6], "spread": 180.0, "g": 0.0, "life": 0.22, "size": [0.64, 1.12], "mesh": "soft", "add": true, "ratio": 0.9, "ramp": "accent"},
	"streaks": {"at": Vector3(0, 0.06, -0.15), "box": Vector3(0.35, 0.02, 0.2), "dir": Vector3.BACK, "v": [2.0, 3.5], "spread": 4.0, "g": 0.0, "life": 0.32, "size": [0.8, 1.2], "mesh": "streak", "add": true, "ratio": 1.0, "ramp": "color"},
	"smoke": {"at": Vector3(0, 0.1, 0), "ring": 0.45, "dir": Vector3.UP, "v": [0.2, 0.5], "spread": 20.0, "g": 0.2, "life": 1.4, "size": [4, 7.2], "mesh": "soft", "add": false, "ratio": 0.8, "ramp": "smoke"},
	"drip": {"at": Vector3(-0.34, 0.8, 0.22), "r": 0.08, "dir": Vector3.DOWN, "v": [0.0, 0.2], "spread": 20.0, "g": -5.0, "life": 0.45, "size": [0.6, 0.9], "mesh": "sphere", "add": false, "ratio": 1.0, "ramp": "color"},
	"shadow": {"at": Vector3(0, 0.7, 0), "r": 0.45, "dir": Vector3.UP, "v": [0.3, 0.7], "spread": 30.0, "g": 0.4, "life": 1.2, "size": [3.2, 5.6], "mesh": "soft", "add": false, "ratio": 0.8, "ramp": "smoke"},
	# Ato III (Lumeria): cor própria em "colors" (não a do tema); "lum" = some no aliado com AccessSettings.ally_fx abaixo de Tudo
	"confetti": {"at": Vector3(0, 1.7, 0), "r": 0.45, "dir": Vector3.UP, "v": [0.5, 1.1], "spread": 70.0, "g": -2.2, "life": 1.3, "size": [0.35, 0.6], "mesh": "box", "add": false, "ratio": 0.6, "ramp": "color", "spin": true, "lum": true, "colors": [Color(1.0, 0.68, 0.72), Color(1.0, 0.86, 0.5)]},
	"ribbons": {"at": Vector3(0, 0.25, 0), "ring": 0.5, "dir": Vector3.UP, "v": [0.5, 0.9], "spread": 10.0, "g": 0.2, "life": 1.6, "size": [0.9, 1.4], "mesh": "ribbon", "add": false, "ratio": 0.55, "ramp": "color", "spin": true, "lum": true, "colors": [Color(0.82, 0.68, 1.0), Color(1.0, 0.9, 0.62)]},
	"ribbons_wilt": {"at": Vector3(0, 1.5, 0), "r": 0.4, "dir": Vector3.DOWN, "v": [0.1, 0.3], "spread": 60.0, "g": -1.0, "life": 1.5, "size": [0.9, 1.3], "mesh": "ribbon", "add": false, "ratio": 0.45, "ramp": "color", "spin": true, "lum": true, "colors": [Color(0.66, 0.56, 0.62), Color(0.5, 0.46, 0.52)]},
	"rose_mist": {"at": Vector3(0, 0.1, 0), "ring": 0.45, "dir": Vector3.UP, "v": [0.15, 0.4], "spread": 20.0, "g": 0.15, "life": 1.5, "size": [3.6, 6.4], "mesh": "soft", "add": false, "ratio": 0.7, "ramp": "smoke", "lum": true, "colors": [Color(0.96, 0.66, 0.78), Color(1.0, 0.84, 0.9)]},
	"wine": {"at": Vector3(0, 1.15, 0.18), "r": 0.22, "dir": Vector3.DOWN, "v": [0.0, 0.25], "spread": 30.0, "g": -4.5, "life": 0.5, "size": [0.6, 0.9], "mesh": "sphere", "add": false, "ratio": 0.8, "ramp": "color", "lum": true, "colors": [Color(0.62, 0.12, 0.26), Color(0.85, 0.3, 0.42)]},
	# Ato IV (O Enxame Vivo, WP12): "quitina e âmbar" (BuffLooks.SWARM); sem "lum": valem para o enxame e para você
	"moss_wet": {"at": Vector3(0, 1.0, -0.12), "r": 0.38, "dir": Vector3.UP, "v": [0.05, 0.2], "spread": 40.0, "g": -0.6, "life": 1.2, "size": [0.5, 0.9], "mesh": "sphere", "add": false, "ratio": 0.6, "ramp": "color", "colors": [Color(0.42, 0.56, 0.26), Color(0.66, 0.78, 0.42)]},
	"creep_roots": {"at": Vector3(0, 0.04, 0), "ring": 0.34, "dir": Vector3.UP, "v": [0.15, 0.35], "spread": 8.0, "g": -0.2, "life": 0.8, "size": [0.35, 0.6], "mesh": "ribbon", "add": false, "ratio": 0.7, "ramp": "color", "spin": true, "colors": [Color(0.36, 0.38, 0.18), Color(0.54, 0.52, 0.26)]},
	"amber_link": {"at": Vector3(0, 0.9, 0), "r": 0.4, "dir": Vector3.UP, "v": [0.2, 0.5], "spread": 30.0, "g": 0.2, "life": 1.2, "size": [0.6, 1.0], "mesh": "soft", "add": true, "ratio": 0.5, "ramp": "accent", "colors": [Color(0.95, 0.68, 0.3), Color(1.0, 0.86, 0.5)]},
	"ash_flakes": {"at": Vector3(0, 1.4, 0), "r": 0.32, "dir": Vector3.DOWN, "v": [0.05, 0.2], "spread": 90.0, "g": -0.8, "life": 1.0, "size": [0.3, 0.5], "mesh": "box", "add": false, "ratio": 0.6, "ramp": "color", "spin": true, "colors": [Color(0.55, 0.55, 0.52), Color(0.36, 0.36, 0.34)]},
	"fungus_smoke": {"at": Vector3(0, 0.08, 0), "ring": 0.42, "dir": Vector3.UP, "v": [0.1, 0.3], "spread": 20.0, "g": 0.1, "life": 1.5, "size": [3.2, 5.6], "mesh": "soft", "add": false, "ratio": 0.7, "ramp": "smoke", "colors": [Color(0.62, 0.62, 0.56), Color(0.8, 0.8, 0.74)]},
	"amber_buzz": {"at": Vector3(0, 0.9, 0), "r": 0.45, "dir": Vector3.UP, "v": [0.8, 1.8], "spread": 180.0, "g": 0.0, "life": 0.3, "size": [0.6, 1.0], "mesh": "soft", "add": true, "ratio": 0.9, "ramp": "accent", "colors": [Color(1.0, 0.74, 0.32), Color(1.0, 0.9, 0.6)]},
	"chitin_flakes": {"at": Vector3(0, 1.3, 0), "r": 0.4, "dir": Vector3.UP, "v": [0.3, 0.7], "spread": 70.0, "g": -3.0, "life": 0.8, "size": [0.3, 0.55], "mesh": "box", "add": false, "ratio": 0.6, "ramp": "color", "spin": true, "colors": [Color(0.78, 0.8, 0.62), Color(0.95, 0.74, 0.38)]},
	"acid_drip": {"at": Vector3(0, 1.0, 0.1), "r": 0.3, "dir": Vector3.DOWN, "v": [0.0, 0.2], "spread": 30.0, "g": -5.0, "life": 0.5, "size": [0.5, 0.8], "mesh": "sphere", "add": false, "ratio": 0.8, "ramp": "color", "colors": [Color(0.6, 0.68, 0.2), Color(0.8, 0.85, 0.4)]},
	# Ato V (O Tributo, WP12, BuffLooks.ACT5): "bronze e brasa"; nada de vermelho (gramática de perigo)
	"shoulder_embers": {"at": Vector3(0, 1.32, -0.04), "box": Vector3(0.36, 0.05, 0.1), "dir": Vector3.UP, "v": [0.3, 0.8], "spread": 30.0, "g": 0.6, "life": 0.7, "size": [0.5, 0.9], "mesh": "soft", "add": true, "ratio": 0.8, "ramp": "accent", "colors": [Color(1.0, 0.64, 0.3), Color(1.0, 0.84, 0.52)]},
	"dark_steam": {"at": Vector3(0, 1.4, 0), "r": 0.3, "dir": Vector3.UP, "v": [0.5, 1.0], "spread": 25.0, "g": 0.4, "life": 0.55, "size": [2.4, 4.0], "mesh": "soft", "add": false, "ratio": 0.75, "ramp": "smoke", "colors": [Color(0.3, 0.28, 0.27), Color(0.46, 0.43, 0.4)]},
	"shards": {"at": Vector3(0, 1.75, 0), "r": 0.35, "dir": Vector3.UP, "v": [0.3, 0.8], "spread": 65.0, "g": -4.0, "life": 0.8, "size": [0.3, 0.55], "mesh": "box", "add": false, "ratio": 0.7, "ramp": "color", "spin": true, "lum": true, "colors": [Color(0.97, 0.94, 0.9), Color(0.95, 0.8, 0.45)]},
}

func setup(v: EntityView) -> void:
	view = v
	name = "BuffAura"

## Chamado pelo EntityView a cada quadro enquanto há buff ou algo à mostra.
func update(delta: float) -> void:
	_poll -= delta
	if _poll <= 0.0:
		_poll = SCAN_EVERY if view._is_player else SCAN_EVERY * 2.5     # os outros: 4x/s basta (o estouro vem do FxManager)
		_scan()
	_blend(delta)

func _scan() -> void:
	var e := view.entity
	var hide := not e.is_alive() or e.stealth_left > 0.0 or view._ghost_on
	_seen_b.clear()
	var rim_t := 0.0
	var rim_col := _rim_col
	var rim_style := _rim_style
	var shell_t := 0.0
	var shield_t := 0.0
	var shield_col := _shell_col
	var flame_t := 0.0
	var flame_col := _shell_col
	var crystal_t := 0.0
	var crystal_col := _shell_col
	var strong := false
	var halo_t := 0.0
	var p1 := ""
	var p1_th := ""
	var p2 := ""
	var p2_th := ""
	var popped := false
	var moving := e.state == SimEntity.State.MOVING or e.state == SimEntity.State.DASHING
	var wings_t := 0.0
	# aliado (não você) com densidade de efeitos abaixo de Tudo: as partículas da Festa (preset "lum") ficam só na borda
	var lum_quiet := not view._is_player and e.is_character() and AccessSettings.ally_fx != AccessSettings.Density.ALL
	for pass_i in 2:                 # 0 = buffs; 1 = debuffs com visual (BuffLooks.DEBUFF_LOOKS: Fumo Doce, Banquete quebrado)
		if hide:
			break
		var arr: Array = e.buffs if pass_i == 0 else e.debuffs
		for b in arr:
			var id: String = str(b.get("id", ""))
			if pass_i == 1 and not BuffLooks.DEBUFF_LOOKS.has(id):
				continue
			var lk: Dictionary = BuffLooks.look(id, e)
			if lk.is_empty():
				continue
			var fam: String = lk["family"]
			if fam == "form":
				continue
			var rem: float = b.get("remaining", 0.0)
			if rem <= 0.0:
				continue
			var fade := 1.0 if rem == INF else clampf(rem / FADE_TAIL, 0.0, 1.0)
			var subtle: bool = b.get("ct", false) or b.has("aura_from")
			_seen_b[id] = true
			if not subtle and not _seen.has(id):
				popped = true
			var strength := (SUBTLE if subtle else STRONG) * fade
			if fam == "shield":
				var sr := clampf(e.shield_hp / maxf(1.0, e.stats.max_hp * 0.2), 0.0, 1.0)
				if sr > 0.0 and (0.35 + 0.65 * sr) * fade > shield_t:
					shield_t = (0.35 + 0.65 * sr) * fade
					shield_col = lk["color"]
				continue                  # o escudo é a bolha; a borda fica para o buff do lado
			if not subtle:
				strong = true
				rim_t = strength          # o mais recente lançado manda na borda
				rim_col = lk["color"]
				rim_style = lk["rim_style"]
			elif not strong and strength > rim_t:
				rim_t = strength
				rim_col = lk["color"]
				rim_style = lk["rim_style"]
			if subtle:
				continue
			if int(lk["shell"]) == 2:
				crystal_t = maxf(crystal_t, 0.9 * fade)
				crystal_col = lk["color"]
			elif int(lk["shell"]) == 3:
				flame_t = 1.0 * fade        # o mais recente manda na cor
				flame_col = lk["color"]
			if fam == "wings":
				wings_t = maxf(wings_t, fade)
				_wings_col = lk["accent"]
			if lk["halo"]:
				halo_t = maxf(halo_t, fade)
				_halo_col = lk["accent"] if lk["theme"] == "holy" else lk["color"]
			var parts: String = lk["parts"]
			if lum_quiet and parts != "" and bool((PRESETS.get(parts, {}) as Dictionary).get("lum", false)):
				parts = ""
			if parts != "" and parts != p1:
				p2 = p1
				p2_th = p1_th
				p1 = parts
				p1_th = lk["theme"]
	if crystal_t > 0.0:              # gelo: a casca de cristal também conta o escudo
		shell_t = maxf(crystal_t, shield_t)
		_shell_col = crystal_col
		_shell_facets = 1.0
	elif shield_t > 0.0:
		shell_t = shield_t
		_shell_col = shield_col
		_shell_facets = 0.0
	elif flame_t > 0.0:
		shell_t = flame_t
		_shell_col = flame_col
		_shell_facets = 2.0
	# troca o conjunto de ids vistos (sem alocar: dois dicionários que se alternam)
	var tmp := _seen
	_seen = _seen_b
	_seen_b = tmp
	if popped:
		_pop = 1.0
	_rim_t = rim_t
	_rim_col = rim_col
	_rim_style = rim_style
	_shell_t = shell_t
	_halo_t = halo_t
	_wings_t = wings_t
	var f := maxf(0.4, view._status_head() / 1.9)
	scale = Vector3.ONE * f
	position.y = view.model_root.position.y + (EntityView.SADDLE_Y if e.mounted else 0.0)
	rotation.y = view.model_root.rotation.y
	_set_emitter(0, p1, p1_th, moving)
	_set_emitter(1, p2, p2_th, moving)
	active = rim_t > 0.0 or shell_t > 0.0 or halo_t > 0.0 or wings_t > 0.0 or _rim > 0.005 or _shell > 0.005 or _halo > 0.005 or _wings > 0.005 or p1 != ""

func _blend(delta: float) -> void:
	_blend_wings(delta)
	if _emit_key[0] != "" or _emit_key[1] != "":
		rotation.y = view.model_root.rotation.y     # rastros/gotas acompanham a frente do boneco
	# parado no alvo (o caso comum: buff longo, permanente): nada a mandar para a GPU neste quadro
	if _pop == 0.0 and _shell_col == _shell_sent and absf(_rim - _rim_t) < 0.003 and absf(_shell - _shell_t) < 0.003 and absf(_halo - _halo_t) < 0.003 			and _rim_style == _style_sent and not _emitter_fading():
		return
	_pop = maxf(0.0, _pop - delta / 0.4)
	var k := minf(1.0, delta * 7.0)
	_rim = lerpf(_rim, _rim_t, k)
	_shell = lerpf(_shell, _shell_t, k)
	_halo = lerpf(_halo, _halo_t, k)
	if absf(_rim - _rim_t) < 0.003:
		_rim = _rim_t
	if absf(_shell - _shell_t) < 0.003:
		_shell = _shell_t
	if absf(_halo - _halo_t) < 0.003:
		_halo = _halo_t
	_shell_sent = _shell_col
	# borda na pele (só manda o uniform quando muda)
	var ra := _rim + _pop * 0.7 * (1.0 if _rim_t > 0.0 else 0.0)
	if ra < 0.004:
		ra = 0.0
	var rc := Color(_rim_col.r, _rim_col.g, _rim_col.b, minf(1.0, ra))
	if absf(rc.a - _rim_sent.a) > 0.004 or rc.r != _rim_sent.r or rc.g != _rim_sent.g or rc.b != _rim_sent.b or _rim_style != _style_sent:
		_rim_sent = rc
		_style_sent = _rim_style
		view.set_buff_rim(rc, _rim_style)
	# casca
	if _shell > 0.004 or _shell_t > 0.0:
		if _shell_mi == null:
			_shell_mi = _make_shell()
		_shell_mi.visible = true
		_shell_mi.mesh = _crystal_mesh if is_equal_approx(_shell_facets, 1.0) else _shell_mesh
		_shell_mi.set_instance_shader_parameter("shell_amount", _shell + _pop * 0.5)
		_shell_mi.set_instance_shader_parameter("shell_color", _shell_col)
		_shell_mi.set_instance_shader_parameter("facets", _shell_facets)
		var s := 1.0 + 0.25 * _pop
		_shell_mi.scale = Vector3(0.7, 0.98, 0.7) * s
	elif _shell_mi and _shell_mi.visible:
		_shell_mi.visible = false
	# auréola
	if _halo > 0.004 or _halo_t > 0.0:
		if _halo_mi == null:
			_halo_mi = _make_halo()
		_halo_mi.visible = true
		_halo_mi.set_instance_shader_parameter("glow_amount", _halo * 0.9 + _pop * 0.5)
		_halo_mi.set_instance_shader_parameter("glow_color", _halo_col)
		_halo_mi.scale = Vector3.ONE * (1.0 + 0.4 * _pop)
	elif _halo_mi and _halo_mi.visible:
		_halo_mi.visible = false
	# emissores desligados somem de vez depois que as últimas partículas morrem
	for i in 2:
		var em: GPUParticles3D = _emit[i]
		if em and not em.emitting and em.visible:
			_emit_off[i] = float(_emit_off[i]) + delta
			if _emit_off[i] > em.lifetime + 0.2:
				em.visible = false

func _emitter_fading() -> bool:
	for i in 2:
		var em: GPUParticles3D = _emit[i]
		if em and not em.emitting and em.visible:
			return true
	return false

func _set_emitter(i: int, preset: String, theme: String, moving: bool) -> void:
	var key := "" if preset == "" else preset + ":" + theme
	var em: GPUParticles3D = _emit[i]
	if key == "":
		if em and em.emitting:
			em.emitting = false
			_emit_off[i] = 0.0
		_emit_key[i] = ""
		return
	if em == null:
		em = GPUParticles3D.new()
		em.amount = 24
		em.local_coords = true
		em.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		em.visibility_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 4, 4))
		add_child(em)
		_emit[i] = em
	var pr: Dictionary = PRESETS[preset]
	if _emit_key[i] != key:
		_emit_key[i] = key
		em.process_material = _pmat(preset, theme)
		em.draw_pass_1 = _pmesh(str(pr["mesh"]), bool(pr["add"]))
		em.lifetime = float(pr["life"])
		em.position = Vector3.ZERO
		em.visible = true
		em.emitting = true
		em.restart()
	elif not em.emitting:
		em.visible = true
		em.emitting = true
	var ratio := float(pr["ratio"])
	if preset == "streaks" and not moving:
		ratio *= 0.3                      # parado: só um fiapo de vento
	if not is_equal_approx(em.amount_ratio, ratio):
		em.amount_ratio = ratio

## Asas do Modo Arcano: abrem (escala 0 -> 1, com o estouro) e batem devagar enquanto ligado; fecham ao desligar.
func _blend_wings(delta: float) -> void:
	if _wings_t <= 0.0 and _wings <= 0.004:
		if _wings_node and _wings_node.visible:
			_wings_node.visible = false
		return
	if _wings_node == null:
		_make_wings()
	_wings = move_toward(_wings, _wings_t, delta * 3.0)
	_wing_time += delta
	_wings_node.visible = _wings > 0.004
	_wings_node.rotation.y = view.model_root.rotation.y - rotation.y
	var flap := sin(_wing_time * TAU * WING_RATE) * WING_FLAP
	var open := lerpf(0.15, 1.0, _wings)
	_wing_l.scale = Vector3.ONE * open
	_wing_r.scale = Vector3(-1, 1, 1) * open
	_wing_l.rotation = Vector3(0, -WING_SWEEP - flap, 0)
	_wing_r.rotation = Vector3(0, WING_SWEEP + flap, 0)
	var amt := _wings * 0.85 + _pop * 0.4
	_wing_l.set_instance_shader_parameter("glow_amount", amt)
	_wing_r.set_instance_shader_parameter("glow_amount", amt)
	_wing_l.set_instance_shader_parameter("glow_color", _wings_col)
	_wing_r.set_instance_shader_parameter("glow_color", _wings_col)

func _make_wings() -> void:
	_ensure_glow()
	if _wing_mesh == null:
		_wing_mesh = _build_wing_mesh()
	_wings_node = Node3D.new()
	_wings_node.name = "ArcaneWings"
	add_child(_wings_node)
	for side in [1.0, -1.0]:
		var mi := MeshInstance3D.new()
		mi.mesh = _wing_mesh
		mi.material_override = _glow_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = Vector3(WING_ROOT.x * side, WING_ROOT.y, WING_ROOT.z)
		_wings_node.add_child(mi)
		if side > 0.0:
			_wing_l = mi
		else:
			_wing_r = mi

## Uma asa (lado +X; o outro lado é a mesma malha espelhada): penas em losango, em leque do ombro para fora e
## para cima, as de fora mais longas. Leque torcido: a pena mais baixa sai varrida para trás (WING_TRAIL_DEG) e a
## mais alta aberta para o lado, então sempre há penas de frente para a câmera alta.
static func _build_wing_mesh() -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in WING_FEATHERS:
		var u := float(i) / float(WING_FEATHERS - 1)
		var d := wing_feather_dir(u)
		var ang := lerpf(deg_to_rad(-15.0), deg_to_rad(62.0), u)
		var length := WING_SPAN * lerpf(0.6, 1.0, sin(u * PI * 0.5 + 0.3))    # as do meio/de cima mais longas: lê como asa
		var side := Vector3(-sin(ang), cos(ang), 0.0).normalized() * length * 0.17
		var base := d * 0.05
		var tip := d * length
		var mid := d * length * 0.55
		for tri in [[base, mid + side, tip], [base, tip, mid - side]]:
			for v in tri:
				st.add_vertex(v)
	return st.commit()

## Direção da pena `u` (0 = a mais baixa, 1 = a mais alta) na asa do lado +X.
static func wing_feather_dir(u: float) -> Vector3:
	var ang := lerpf(deg_to_rad(-15.0), deg_to_rad(62.0), u)       # de um pouco abaixo da horizontal (fora) até o alto
	var trail := deg_to_rad(WING_TRAIL_DEG) * (1.0 - u)             # quanto a pena vai para trás em vez de para o lado
	return Vector3(cos(ang) * cos(trail), sin(ang), -cos(ang) * sin(trail) - 0.2).normalized()

# --- recursos compartilhados ------------------------------------------------------------------------------------
func _make_shell() -> MeshInstance3D:
	if _shell_mat == null:
		_shell_mat = ShaderMaterial.new()
		_shell_mat.shader = preload("res://shaders/buff_shell.gdshader")
		var sm := SphereMesh.new()
		sm.radius = 1.0; sm.height = 2.0; sm.radial_segments = 20; sm.rings = 10
		_shell_mesh = sm
		var cm := SphereMesh.new()        # poucas faces: lê como cristal lapidado
		cm.radius = 1.0; cm.height = 2.0; cm.radial_segments = 7; cm.rings = 4
		_crystal_mesh = cm
	var mi := MeshInstance3D.new()
	mi.mesh = _shell_mesh
	mi.material_override = _shell_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position.y = 0.95
	add_child(mi)
	return mi

static func _ensure_glow() -> void:
	if _glow_mat == null:
		_glow_mat = ShaderMaterial.new()
		_glow_mat.shader = preload("res://shaders/buff_glow.gdshader")

func _make_halo() -> MeshInstance3D:
	_ensure_glow()
	if _halo_mesh == null:
		var tm := TorusMesh.new()
		tm.inner_radius = 0.24; tm.outer_radius = 0.31; tm.rings = 24; tm.ring_segments = 6
		_halo_mesh = tm
	var mi := MeshInstance3D.new()
	mi.mesh = _halo_mesh
	mi.material_override = _glow_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position.y = 2.02
	add_child(mi)
	return mi

static func _ramp(kind: String, c: Color, a: Color) -> GradientTexture1D:
	var g := Gradient.new()
	match kind:
		"accent":
			g.set_color(0, Color(a, 0.0)); g.add_point(0.2, Color(a, 1.0)); g.set_color(1, Color(c, 0.0))
		"fire":
			g.set_color(0, Color(c.lerp(a, 0.5), 0.9)); g.add_point(0.4, Color(c, 0.8)); g.set_color(1, Color(c.darkened(0.5), 0.0))
		"smoke":
			g.set_color(0, Color(c, 0.0)); g.add_point(0.25, Color(c, 0.55)); g.set_color(1, Color(c.darkened(0.3), 0.0))
		_:
			g.set_color(0, Color(c, 1.0)); g.add_point(0.7, Color(c, 0.9)); g.set_color(1, Color(c, 0.0))
	var t := GradientTexture1D.new()
	t.gradient = g
	t.width = 32
	return t

static func _pmat(preset: String, theme: String) -> ParticleProcessMaterial:
	var key := preset + ":" + theme
	if _pmats.has(key):
		return _pmats[key]
	var pr: Dictionary = PRESETS[preset]
	var c := SkillFx.col(theme, 0)
	var a := SkillFx.col(theme, 1)
	if pr.has("colors"):                          # Lumeria: cor do preset, não do tema
		c = pr["colors"][0]
		a = pr["colors"][1]
	if preset == "smoke" and theme == "shadow":
		c = Color(0.62, 0.62, 0.68)               # cortina de fumaça: cinza
	if preset == "shadow":
		c = Color(0.42, 0.18, 0.62)
	var m := ParticleProcessMaterial.new()
	var at: Vector3 = pr["at"]
	m.emission_shape_offset = at
	if pr.has("ring"):
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		m.emission_ring_axis = Vector3.UP
		m.emission_ring_radius = float(pr["ring"])
		m.emission_ring_inner_radius = float(pr["ring"]) * 0.75
		m.emission_ring_height = 0.05
	elif pr.has("box"):
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		m.emission_box_extents = pr["box"]
	else:
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		m.emission_sphere_radius = float(pr["r"])
	m.direction = pr["dir"]
	m.spread = float(pr["spread"])
	m.initial_velocity_min = float(pr["v"][0])
	m.initial_velocity_max = float(pr["v"][1])
	m.gravity = Vector3(0, float(pr["g"]), 0)
	m.scale_min = float(pr["size"][0])
	m.scale_max = float(pr["size"][1])
	if pr.get("spin", false):
		m.angular_velocity_min = -180.0
		m.angular_velocity_max = 180.0
		m.angle_min = 0.0
		m.angle_max = 360.0
	if preset in ["smoke", "shadow", "rose_mist", "fungus_smoke"]:
		var sc := CurveTexture.new()
		var cv := Curve.new()
		cv.add_point(Vector2(0, 0.5)); cv.add_point(Vector2(1, 1.0))
		sc.curve = cv
		m.scale_curve = sc
	m.color_ramp = _ramp(str(pr["ramp"]), c, a)
	_pmats[key] = m
	return m

static func _pmesh(kind: String, add: bool) -> Mesh:
	var key := kind + (":a" if add else ":m")
	if _pmeshes.has(key):
		return _pmeshes[key]
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo = true
	mat.disable_fog = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	if add:
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var mesh: Mesh
	match kind:
		"box":
			var b := BoxMesh.new()
			b.size = Vector3.ONE * 0.1
			mesh = b
		"sphere":
			var s := SphereMesh.new()
			s.radius = 0.05; s.height = 0.1; s.radial_segments = 6; s.rings = 3
			mesh = s
		"ribbon":                      # fita da Festa: tira fina de frente para a câmera, girando (spin)
			var rq := QuadMesh.new()
			rq.size = Vector2(0.035, 0.24)
			mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			mesh = rq
		"streak":                      # risco deitado no chão, no sentido do movimento (lê de cima)
			var p := PlaneMesh.new()
			p.size = Vector2(0.05, 0.5)
			mat.albedo_texture = SkillFx.soft()
			mesh = p
		_:
			var q := QuadMesh.new()
			q.size = Vector2(0.1, 0.1)
			mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			mat.albedo_texture = SkillFx.soft()
			mesh = q
	(mesh as PrimitiveMesh).material = mat
	_pmeshes[key] = mesh
	return mesh
