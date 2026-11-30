class_name EnvMotion
extends Node3D
## Peças do cenário que giram (só apresentação): pás de moinho. O `MapBuilder._make_spinners` põe cada peça num pivô
## no cubo; aqui o pivô gira no eixo dele, na velocidade do vento do mapa (`Wind.strength`; sem vento = parado).

const SPIN_RAD_S := 0.55       # rad/s com vento 1 (uma volta a cada ~11 s: moinho de vila, sem pressa)

var _spinners: Array = []      # {node: Node3D, axis: Vector3 (local)}

static func create(spinners: Array) -> EnvMotion:
	var m := EnvMotion.new()
	m.name = "EnvMotion"
	m._spinners = spinners
	return m

func _process(delta: float) -> void:
	var step := SPIN_RAD_S * Wind.strength * delta
	if step == 0.0:
		return
	for s in _spinners:
		var n: Node3D = s["node"]
		if is_instance_valid(n) and n.is_visible_in_tree():
			n.rotate_object_local(s["axis"], step)
