class_name MountRear
extends RefCounted
## Pisotear (Paladino montado): a montaria empina e desce as patas da frente no tick do dano. O clipe "rear" é gerado em
## tempo de execução (como o "ride" do RidePose) no esqueleto de QUALQUER montaria de MountLook.MODELS: o tronco (osso
## "body") gira em volta do quadril de trás, as patas de trás ficam plantadas, as da frente encolhem e batem. Quem monta
## acompanha sozinho (EntityView._ride_saddle segue o osso "body"). Só apresentação: tempo e dano não mudam.
## Um GLB que já traga o clipe "rear" pronto vence (nada é gerado).

const CLIP := "rear"
const FPS := 24.0
const FRAMES := 19                 # quadros do clipe (0,75 s a 1x)
const IMPACT_FRAME := 8            # quadro em que as patas batem no chão = fim do startup do Pisotear
## Curvas (quadro, graus), amostradas por quadro com suavização. Tudo zero no quadro do impacto.
const PITCH := [[1, 0.0], [4, 32.0], [5.5, 38.0], [6.5, 30.0], [8, 0.0], [9, -4.0], [11, 1.5], [14, 0.0], [19, 0.0]]     # tronco (nariz para cima)
const TUCK := [[1, 0.0], [4, 58.0], [6, 40.0], [7, 62.0], [8, 0.0], [19, 0.0]]       # pata da frente: casco para a frente e para cima
const FOLD := [[1, 0.0], [4, 85.0], [6.5, 55.0], [8, 0.0], [19, 0.0]]                # canela da frente dobra para trás (só rig com *_lo)
const NECK := [[1, 0.0], [4, 12.0], [6, 8.0], [8, -10.0], [10, 3.0], [14, 0.0], [19, 0.0]]     # pescoço joga para trás e acena na batida
const PAW_SHIFT := 1.0             # quadros de atraso da pata esquerda (as duas não sobem coladas)
const FRONT := ["leg_fr", "leg_fl"]
const HIND := ["leg_br", "leg_bl"]

## O Pisotear faz a montaria empinar?
static func rears(s: SkillDef) -> bool:
	return s != null and s.id == Balance.MOUNT_TRAMPLE_SKILL

## Clipe da montaria: empina no Pisotear (se o bicho tem o clipe), corre andando ou golpeando, senão parada.
static func mount_clip(s: SkillDef, moving: bool, strike: bool, has_rear: bool) -> String:
	if strike and has_rear and rears(s):
		return CLIP
	return "run" if moving or strike else "idle"

## Velocidade do clipe: o quadro do impacto cai no fim do startup; o resto acaba junto com a skill.
static func speed(state_time: float, startup: float, duration: float) -> float:
	var imp := impact_time()
	if state_time < startup:
		return clampf(imp / maxf(startup, 0.05), 0.5, 3.0)
	return clampf((length() - imp) / maxf(duration - startup, 0.05), 0.5, 2.5)

static func impact_time() -> float:
	return float(IMPACT_FRAME - 1) / FPS

static func length() -> float:
	return float(FRAMES - 1) / FPS

## Valor da curva `keys` no quadro `f` (suavizado entre as chaves).
static func curve(keys: Array, f: float) -> float:
	if f <= float(keys[0][0]):
		return float(keys[0][1])
	for i in range(1, keys.size()):
		var f1 := float(keys[i][0])
		if f <= f1:
			var f0 := float(keys[i - 1][0])
			var t := (f - f0) / maxf(f1 - f0, 0.0001)
			return lerpf(float(keys[i - 1][1]), float(keys[i][1]), t * t * (3.0 - 2.0 * t))
	return float(keys[keys.size() - 1][1])

## Cria (uma vez por AnimationPlayer) o clipe "rear". false = esqueleto sem "body" ou sem as quatro patas.
static func ensure_clip(anim: AnimationPlayer, sk: Skeleton3D) -> bool:
	if anim == null or sk == null:
		return false
	if anim.has_animation(CLIP):
		return true
	var body := sk.find_bone("body")
	if body < 0:
		return false
	for b in FRONT + HIND:
		if sk.find_bone(b) < 0:
			return false
	var prefix := ""
	for an in anim.get_animation_list():
		var src: Animation = anim.get_animation(an)
		for t in range(src.get_track_count()):
			var path := String(src.track_get_path(t))
			if ":" in path:
				prefix = path.get_slice(":", 0)
				break
		if prefix != "":
			break
	if prefix == "":
		return false
	# pivô = quadril de trás; frente = para onde ficam as patas da frente (eixo Z do esqueleto)
	var pivot := Vector3.ZERO
	var front := Vector3.ZERO
	for b in HIND:
		pivot += sk.get_bone_global_rest(sk.find_bone(b)).origin * 0.5
	for b in FRONT:
		front += sk.get_bone_global_rest(sk.find_bone(b)).origin * 0.5
	var up := -1.0 if front.z > pivot.z else 1.0        # sinal do giro em X que levanta a frente
	var a := Animation.new()
	a.length = length()
	a.loop_mode = Animation.LOOP_NONE
	var n := sk.get_bone_count()
	var rot_tr: Array = []
	var pos_tr: Array = []
	for i in n:
		var tp := NodePath("%s:%s" % [prefix, sk.get_bone_name(i)])
		var tr := a.add_track(Animation.TYPE_ROTATION_3D)
		a.track_set_path(tr, tp)
		rot_tr.append(tr)
		var tq := a.add_track(Animation.TYPE_POSITION_3D)
		a.track_set_path(tq, tp)
		pos_tr.append(tq)
	var body_rest := sk.get_bone_global_rest(body)
	var body_parent := sk.get_bone_parent(body)
	var parent_inv := sk.get_bone_global_rest(body_parent).affine_inverse() if body_parent >= 0 else Transform3D.IDENTITY
	for f in range(1, FRAMES + 1):
		var t := float(f - 1) / FPS
		var total: Array = []            # giro total em X (rad, espaço do esqueleto) de cada osso neste quadro
		total.resize(n)
		for i in n:                      # os pais vêm antes dos filhos
			var bname := sk.get_bone_name(i)
			var par := sk.get_bone_parent(i)
			var inherit: float = total[par] if par >= 0 else 0.0
			var ang := inherit
			if i == body:
				ang = deg_to_rad(curve(PITCH, f)) * up
			elif bname in HIND:
				ang = 0.0                # plantada: fica como no repouso
			elif bname in FRONT:
				ang = inherit + deg_to_rad(curve(TUCK, float(f) - (PAW_SHIFT if bname.ends_with("l") else 0.0))) * up
			elif bname.ends_with("_lo") and bname.trim_suffix("_lo") in FRONT:
				ang = inherit - deg_to_rad(curve(FOLD, float(f) - (PAW_SHIFT if bname.trim_suffix("_lo").ends_with("l") else 0.0))) * up
			elif bname == "neck":
				ang = inherit + deg_to_rad(curve(NECK, f)) * up
			elif bname == "head":
				ang = inherit - deg_to_rad(curve(NECK, f)) * 0.6 * up
			total[i] = ang
			var rest := sk.get_bone_rest(i)
			var pb := sk.get_bone_global_rest(par).basis.orthonormalized() if par >= 0 else Basis.IDENTITY
			var turn := pb.inverse() * Basis(Vector3.RIGHT, ang - inherit) * pb
			a.rotation_track_insert_key(rot_tr[i], t, (turn * rest.basis.orthonormalized()).get_rotation_quaternion())
			var pos := rest.origin
			if i == body:                # gira em volta do quadril de trás, não do próprio pivô
				pos = parent_inv * (pivot + Basis(Vector3.RIGHT, ang) * (body_rest.origin - pivot))
			a.position_track_insert_key(pos_tr[i], t, pos)
	var lib := anim.get_animation_library("")
	if lib == null:
		lib = AnimationLibrary.new()
		anim.add_animation_library("", lib)
	lib.add_animation(CLIP, a)
	return true
