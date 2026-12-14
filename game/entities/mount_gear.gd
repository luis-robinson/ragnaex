class_name MountGear
extends RefCounted
## Peças do Combate Montado do Paladino que só existem na sela (só apresentação; modelos de tools/blender/mount_props.py):
##   Estandarte (Templário 45, portão Balance.MOUNT_BANNER_FLAG): enquanto o bônus vale (MountedCombat.banner_mult > 1,
##     ou seja, montado) um gonfalão num mastro fincado atrás da sela, na cor do conjunto (tint) com o sol em destaque (tint2).
##   Lança Pesada (Cruzado 40, portão Balance.MOUNT_LANCE_FLAG): montado, uma lança de justa em pé ao lado da sela; na
##     Carga Montada ela vai para a mão direita no lugar da arma (o atk_thrust vira lança em riste) e volta no fim.
## Os dois são filhos do kit (seguem a sela, inclusive quando a montaria empina); a lança em riste segue a mão.

const BANNER_MODEL := "res://assets/models/prop_pal_banner.glb"
const LANCE_MODEL := "res://assets/models/prop_pal_lance.glb"
## Lugar no kit (m; o boneco olha para +Z, a direita dele é -X) e inclinação (graus: X para trás, Z para o lado).
const BANNER_AT := Vector3(0.3, 0.34, -0.42)
const BANNER_TILT := Vector3(-9.0, 0.0, -4.0)
const BANNER_TURN := 45.0                     # giro do pano em volta do mastro: de frente e de lado sempre mostra uma face (espelho: mount_props.BANNER_TURN; mudou = refazer prop_pal_banner)
const BANNER_WAVE := 0.035                    # m de onda do pano ao vento
const LANCE_AT := Vector3(-0.36, 0.5, -0.16)
const LANCE_TILT := Vector3(-10.0, 0.0, 8.0)
const LANCE_SCALE := 0.95
const HAND_BONE := "hand.R"
const LANCE_COUCH_DIR := Vector3(-0.1, 0.06, 1.0)        # direção da lança em riste no kit (frente +Z, direita -X)
const LANCE_COUCH_AT := Vector3(-0.42, 0.8, -0.1)        # empunhadura em riste: ao lado do peito (x, y) e recuo em relação à mão (z)

static func fights(e: SimEntity) -> bool:
	return e != null and e.mounted and not e.asc_tree.is_empty() and MountedCombat.fights_mounted(e)

## O Estandarte aparece? (a mesma conta do bônus das auras)
static func shows_banner(e: SimEntity) -> bool:
	return e != null and MountedCombat.banner_mult(e) > 1.0

## A lança de justa aparece? (montado com a Lança Pesada)
static func shows_lance(e: SimEntity) -> bool:
	return fights(e) and ProgressionSystem.asc_flag(e, Balance.MOUNT_LANCE_FLAG)

## Lança em riste: durante a Carga Montada.
static func couched(e: SimEntity) -> bool:
	return shows_lance(e) and e.state == SimEntity.State.CASTING and e.current_skill != null and e.current_skill.id == Balance.MOUNT_CHARGE_SKILL

## [cor do conjunto, destaque]: a peça do tronco manda (sem ela, a arma; sem nada, aço e carmim).
static func colors(e: SimEntity) -> Array:
	return colors_of(e.equipment)

static func colors_of(equipment: Dictionary) -> Array:
	var it: ItemDef = equipment.get(ItemDef.Slot.BODY)
	if it == null:
		it = equipment.get(ItemDef.Slot.WEAPON)
	if it == null:
		return [Color(0.75, 0.77, 0.82), Color(0.62, 0.13, 0.17)]
	var acc: Color = GearCatalog.set_accent(it.set_id) if it.set_id != "" else Color(0, 0, 0, 0)
	return [it.icon_color, acc if acc.a > 0.0 else ItemDef.accent(it.icon_color)]

## Instância do prop com o toon do jogo; devolve null sem o arquivo. `wave` > 0 = o pano (tint/tint2) ondula.
static func make(path: String, wave: float = 0.0) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var n: Node3D = (load(path) as PackedScene).instantiate()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in range(mi.get_surface_override_material_count()):
			var base := mi.get_active_material(i)
			var tm := Materials.toon_unique(base.albedo_color if base is BaseMaterial3D else Color(0.8, 0.8, 0.8))
			tm.resource_name = base.resource_name if base else ""
			tm.set_shader_parameter("paint", 1.0)
			if wave > 0.0 and tm.resource_name in ["tint", "tint2"]:
				tm.set_shader_parameter("cloth_wave", wave)
				(tm.next_pass as ShaderMaterial).set_shader_parameter("cloth_wave", wave)
			mi.set_surface_override_material(i, tm)
	return n

## Pinta as superfícies `tint` / `tint2` do prop.
static func paint(n: Node3D, cols: Array) -> void:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in range(mi.get_surface_override_material_count()):
			var tm := mi.get_surface_override_material(i) as ShaderMaterial
			if tm == null:
				continue
			if tm.resource_name == "tint":
				tm.set_shader_parameter("albedo", cols[0])
			elif tm.resource_name == "tint2":
				tm.set_shader_parameter("albedo", cols[1])

static func _tilt(deg: Vector3) -> Basis:
	return Basis.from_euler(Vector3(deg_to_rad(deg.x), deg_to_rad(deg.y), deg_to_rad(deg.z)))

## Estandarte no lugar (filho do kit).
static func banner_transform() -> Transform3D:
	return Transform3D(_tilt(BANNER_TILT) * Basis(Vector3.UP, deg_to_rad(BANNER_TURN)), BANNER_AT)

## Lança guardada: em pé ao lado direito da sela (filha do kit).
static func lance_stowed() -> Transform3D:
	return Transform3D(_tilt(LANCE_TILT).scaled(Vector3.ONE * LANCE_SCALE), LANCE_AT)

## Lança em riste: debaixo do braço direito, nivelada e apontada para a frente (um pouco para fora e para cima, livrando
## o pescoço e a cabeça da montaria); só o avanço (Z) segue a mão: o braço estoca e a lança vai junto, sempre deitada.
## `hand` = posição da mão no espaço do kit.
static func lance_couched(hand: Vector3) -> Transform3D:
	var y := LANCE_COUCH_DIR.normalized()
	var x := (Vector3.DOWN - y * Vector3.DOWN.dot(y)).normalized()       # flâmula para baixo
	return Transform3D(Basis(x, y, x.cross(y)).scaled(Vector3.ONE * LANCE_SCALE), Vector3(LANCE_COUCH_AT.x, LANCE_COUCH_AT.y, hand.z + LANCE_COUCH_AT.z))

## Posição da mão direita no espaço do kit (pose de agora).
static func hand_in_kit(kit: Node3D, sk: Skeleton3D) -> Vector3:
	var idx := sk.find_bone(HAND_BONE)
	if idx < 0:
		return LANCE_AT
	return kit.global_transform.affine_inverse() * (sk.global_transform * sk.get_bone_global_pose(idx).origin)
