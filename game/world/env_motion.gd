class_name EnvMotion
extends Node3D
## Peças do cenário que se mexem sozinhas (só apresentação). O `MapBuilder` põe cada uma num pivô e passa aqui:
## - giro (padrão): pás de moinho na velocidade do vento (`Wind.strength`; sem vento, paradas) ou `speed` fixo (facho do farol);
## - "rock": navio ancorado, boia e bote balançam na água (rolar, arfar, subir e descer) em volta do `base` (`amp` = ganho);
## - "swing": peça pendurada (sino) vai e vem em volta da origem (o ponto de pendurar), mais com o vento;
## - "slew": lança de guindaste gira devagar de um lado para o outro em volta do poste (eixo vertical da origem).

const SPIN_RAD_S := 0.55       # pás do moinho: rad/s com vento 1 (uma volta a cada ~11 s)
const ROCK_ROLL := 0.025       # rad (~1,4°) de um bordo ao outro
const ROCK_PITCH := 0.01       # rad de proa a popa
const ROCK_HEAVE := 0.06       # m que o casco sobe e desce
const ROCK_SPEED := 0.8        # rad/s do balanço (ondas da baía)
const SWING_ANGLE := 0.06      # rad (~3,4°) que o sino vai e vem com vento 1
const SWING_SPEED := 1.4       # rad/s (pêndulo curto e pesado)
const SLEW_ANGLE := 0.45       # rad (~26°) para cada lado
const SLEW_SPEED := 0.22       # rad/s (vai e volta em ~28 s: guindaste trabalhando, sem pressa)

var _movers: Array = []        # {node, axis, speed?} | {node, mode: "rock", base, phase}
var _t := 0.0

static func create(movers: Array) -> EnvMotion:
	var m := EnvMotion.new()
	m.name = "EnvMotion"
	m._movers = movers
	return m

func _process(delta: float) -> void:
	_t += delta
	for s in _movers:
		var n: Node3D = s["node"]
		if not is_instance_valid(n) or not n.is_visible_in_tree():
			continue
		if s.get("mode", "") == "slew":
			var yaw := sin(_t * SLEW_SPEED + float(s["phase"])) * SLEW_ANGLE
			n.transform = (s["base"] as Transform3D) * Transform3D(Basis(Vector3.UP, yaw))
			continue
		if s.get("mode", "") == "swing":
			var st := _t * SWING_SPEED + float(s["phase"])
			var amp := SWING_ANGLE * (0.35 + 0.65 * Wind.strength)
			n.transform = (s["base"] as Transform3D) * Transform3D(Basis.from_euler(Vector3(sin(st) * amp, 0.0, sin(st * 0.61 + 1.3) * amp * 0.4)))
			continue
		if s.get("mode", "") == "rock":
			var ph: float = s["phase"]
			var t := _t * ROCK_SPEED + ph
			var amp: float = s.get("amp", 1.0)          # boia/bote: mais leve que o navio, balança mais (MapBuilder.FLOAT_AMP)
			var roll := sin(t) * ROCK_ROLL * (0.6 + 0.4 * Wind.strength) * amp
			var pitch := sin(t * 0.73 + 1.1) * ROCK_PITCH * amp
			var heave := sin(t * 1.31 + 0.4) * ROCK_HEAVE * sqrt(amp)
			n.transform = (s["base"] as Transform3D) * Transform3D(Basis.from_euler(Vector3(pitch, 0.0, roll)), Vector3(0.0, heave, 0.0))
		else:
			var speed: float = s.get("speed", SPIN_RAD_S * Wind.strength)
			if speed != 0.0:
				n.rotate_object_local(s["axis"], speed * delta)
