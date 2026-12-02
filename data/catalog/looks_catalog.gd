class_name LooksCatalog
extends RefCounted
## Aparência da criação de personagem: sexo, cabelo, barba e olhos (estilo + cor). GDD design/gdd/aparencia-ampliada.md.
## Os estilos são malhas do arquivo de aparência assets/models/kit_looks_<sexo>.glb (tools/blender/looks.py:
## base_hair_<id>, base_beard_<id>, base_eyes_<id>, base_brows_<id>, base_mouth_<id>, base_marks_<id>); o KitModel
## anexa ao boneco só as escolhidas (KitModel.LOOKS_PATH). Os ids daqui = listas HAIR/BEARDS/... do looks.py.
## Look = {"sex", "skin", "hair", "hair_color", "beard", "beard_color", "eyes", "eye_color", "brows", "mouth", "marks", "mark_color"};
## cores em hex ("rrggbb"), sempre o hex FINAL (já com o tom: shade). Pele = material m_skin.

const SEXES := {"male": "Masculino", "female": "Feminino"}
const HAIR := {"short": "Curto", "long": "Comprido", "spiky": "Espetado", "ponytail": "Rabo de cavalo", "bob": "Chanel", "buzz": "Raspado",
	"twintails": "Maria-chiquinha", "braid": "Trança", "mohawk": "Moicano", "topknot": "Coque", "messy": "Bagunçado", "curly": "Cacheado",
	"side_shave": "Raspado de lado", "high_ponytail": "Rabo alto", "long_braids": "Tranças longas", "mane": "Juba", "updo": "Penteado preso",
	"wavy": "Ondulado", "pixie": "Joãozinho", "afro": "Black power", "locs": "Dreads", "side_part": "Repartido", "hime": "Franja reta",
	"twin_buns": "Dois coques"}
const BROWS := {"none": "Discretas", "thin": "Finas", "thick": "Grossas", "angry": "Bravas", "worried": "Preocupadas"}
const MOUTHS := {"none": "Sem boca", "smile": "Sorriso", "neutral": "Séria", "open": "Aberta", "fang": "Caninos"}
const MARKS := {"none": "Nenhuma", "scar": "Cicatriz", "freckles": "Sardas", "warpaint": "Pintura de guerra", "blush": "Rubor", "tattoo": "Tatuagem"}
## Pele: SKIN_NATURAL naturais (do muito claro ao muito escuro, subtom quente/frio alternado) e depois as de fantasia
## (cinza, lilás, pálida élfica, verde-orc, azul, bronze-avermelhado). Os 9 hex antigos continuam na lista (saves batem).
const SKIN_COLORS := ["f8e4dc", "fae0cc", "f5d6b8", "ecc8a8", "e8c09a", "d4a07a", "c08860", "b07a52", "9a6444", "8a5a3a", "5e3c28", "46301f",
	"9ea2a6", "c4aede", "f0eef2", "c8d8b0", "b8c8e8", "b0644a"]
const SKIN_NATURAL := 12
const DEFAULT_SKIN := "fae0cc"         # pele do visual padrão (a de sempre)
const MARK_COLORS := ["3a66d8", "c03030", "2e8a4a", "e0a020", "8a3ab0", "1c1a20", "f0f0f0",
	"20a8b0", "e0702a", "e070a8", "8a3e1e", "d8b040"]
const BEARDS := {"none": "Sem barba", "stubble": "Por fazer", "mustache": "Bigode", "goatee": "Cavanhaque", "full": "Cheia",
	"braided": "Trançada", "wizard": "Longa de mago", "sideburns": "Costeletas", "chinstrap": "Contorno", "handlebar": "Bigode guidão",
	"boxed": "Aparada"}
const EYES := {"round": "Redondos", "big": "Grandes", "narrow": "Sonolentos", "sharp": "Afiados"}
const HAIR_COLORS := ["1c1a20", "3b2a20", "6b4429", "a0663a", "d8a35a", "f0dc9a", "e8e4dc", "9a9aa6", "b8322e", "e0703a", "3a5aa8", "5c3a8a", "2e7a5a", "e48ab0",
	"52372a", "85552f", "e6c27a", "a8481e", "a8b8cc", "1e2638", "f2b8c8", "8ad0b0", "b49ad8", "e4f0fa"]
const EYE_COLORS := ["201828", "4a2e1e", "7a5230", "2e6a3a", "3a6ab0", "6ab0e0", "8a3ab0", "c03030", "d8a020", "9aa0a8",
	"c8861e", "3aa8a0", "5a6878", "d86a9a", "e8c860", "b090e0"]
## Campos de cor do look -> paleta (o controle de tom vale nestes; a pele não tem tom).
const SHADED := {"hair_color": HAIR_COLORS, "beard_color": HAIR_COLORS, "eye_color": EYE_COLORS, "mark_color": MARK_COLORS}
const COLOR_KEYS := ["skin", "hair_color", "beard_color", "eye_color", "mark_color"]

## Visual padrão de uma classe (save antigo, NPC): cabelo pela cor da classe.
static func default_look(cls: ClassDef, sex: String = "") -> Dictionary:
	var s := sex if sex != "" else (cls.body_type if cls else "male")
	var hc := cls.hair_color.to_html(false) if cls else "3b2a20"
	return {"sex": s, "skin": DEFAULT_SKIN, "hair": "long" if s == "female" else "short", "hair_color": hc, "beard": "none", "beard_color": hc,
		"eyes": "round", "eye_color": "201828", "brows": "none", "mouth": "none", "marks": "none", "mark_color": MARK_COLORS[0]}

## Visual aleatório (bots, NPCs com look_seed, "Visual aleatório" da Criação): sorteia de todas as listas, barba só no
## masculino, pele de fantasia com chance Balance.LOOK_BOT_FANTASY_SKIN e tom em -LOOK_BOT_SHADE_STEPS..+.
## Tira do `rng` de quem chama EXATAMENTE os mesmos sorteios, na mesma ordem, de antes da aparência ampliada (sexo, cor,
## [randf + randi da barba no masculino], pele, cabelo, olhos, cor dos olhos, sobrancelha, boca, randf [+ randi] das marcas,
## cor das marcas): o rng da sim continua igual (bots e lutas calibradas não mudam). Os sorteios novos (pele de fantasia,
## tom) saem de um gerador próprio semeado por esses números.
static func random_look(rng: RandomNumberGenerator) -> Dictionary:
	var d_sex := rng.randi()
	var d_hc := rng.randi()
	var s: String = SEXES.keys()[d_sex % SEXES.size()]
	var beard := "none"
	if s == "male" and rng.randf() < 0.5:
		beard = BEARDS.keys()[1 + rng.randi() % (BEARDS.size() - 1)]
	var d_skin := rng.randi()
	var d_hair := rng.randi()
	var d_eyes := rng.randi()
	var d_ec := rng.randi()
	var d_brows := rng.randi()
	var d_mouth := rng.randi()
	var marks := "none"
	if rng.randf() < 0.35:
		marks = MARKS.keys()[1 + rng.randi() % (MARKS.size() - 1)]
	var d_mc := rng.randi()
	var r := RandomNumberGenerator.new()      # extras, sem tocar no rng de quem chama
	r.seed = hash([d_sex, d_hc, d_skin, d_hair, d_eyes, d_ec, d_mc])
	var skin: String = SKIN_COLORS[d_skin % SKIN_NATURAL]
	if r.randf() < Balance.LOOK_BOT_FANTASY_SKIN:
		skin = SKIN_COLORS[SKIN_NATURAL + r.randi() % (SKIN_COLORS.size() - SKIN_NATURAL)]
	var hc := shade(HAIR_COLORS[d_hc % HAIR_COLORS.size()], _bot_step(r))
	return {"sex": s, "skin": skin, "hair": HAIR.keys()[d_hair % HAIR.size()], "hair_color": hc, "beard": beard, "beard_color": hc,
		"eyes": EYES.keys()[d_eyes % EYES.size()], "eye_color": shade(EYE_COLORS[d_ec % EYE_COLORS.size()], _bot_step(r)),
		"brows": BROWS.keys()[d_brows % BROWS.size()], "mouth": MOUTHS.keys()[d_mouth % MOUTHS.size()],
		"marks": marks, "mark_color": shade(MARK_COLORS[d_mc % MARK_COLORS.size()], _bot_step(r))}

static func _bot_step(r: RandomNumberGenerator) -> int:
	return r.randi_range(-Balance.LOOK_BOT_SHADE_STEPS, Balance.LOOK_BOT_SHADE_STEPS)

## Completa um look parcial (save antigo ou campo faltando) com o padrão da classe; id ou cor que não existe cai no padrão.
static func normalized(look: Dictionary, cls: ClassDef) -> Dictionary:
	var base := default_look(cls, str(look.get("sex", "")))
	var dflt := base.duplicate()
	for k in base:
		if look.has(k):
			base[k] = str(look[k])
	if not SEXES.has(base["sex"]):
		base["sex"] = cls.body_type if cls else "male"
	if not HAIR.has(base["hair"]):
		base["hair"] = "short"
	if not BEARDS.has(base["beard"]):
		base["beard"] = "none"
	if not EYES.has(base["eyes"]):
		base["eyes"] = "round"
	for k in [["brows", BROWS], ["mouth", MOUTHS], ["marks", MARKS]]:
		if not k[1].has(base[k[0]]):
			base[k[0]] = "none"
	for k in COLOR_KEYS:
		if not valid_hex(str(base[k])):
			base[k] = dflt[k]
	return base

## "rrggbb" (ou "#rrggbb") válido?
static func valid_hex(h: String) -> bool:
	var s := h.trim_prefix("#")
	return s.length() == 6 and s.is_valid_hex_number()

## Tom da cor (GDD §4): HSL(h, s, clamp(l + k * LOOK_SHADE_STEP, 0,04, 0,96)); devolve o hex final ("rrggbb").
static func shade(hex: String, k: int) -> String:
	if k == 0:
		return hex.to_lower().trim_prefix("#")
	var hsl := _to_hsl(Color.html(hex))
	var l := clampf(hsl.z + k * Balance.LOOK_SHADE_STEP, 0.04, 0.96)
	return _from_hsl(hsl.x, hsl.y, l).to_html(false)

## Amostra + passo mais perto de um hex salvo: [índice na paleta, passo]. Fora da paleta = amostra mais perto, passo 0.
static func nearest_shade(hex: String, palette: Array) -> Array:
	var target := Color.html(hex) if valid_hex(hex) else Color.html(palette[0])
	var best := [0, 0]
	var best_d := INF
	for i in palette.size():
		for k in range(-Balance.LOOK_SHADE_STEPS, Balance.LOOK_SHADE_STEPS + 1):
			var d := _dist(Color.html(shade(palette[i], k)), target)
			if d < best_d - 1e-6:
				best_d = d
				best = [i, k]
	if best_d > 0.0001:                    # não é amostra + passo: a amostra mais perto, sem tom
		best_d = INF
		for i in palette.size():
			var d := _dist(Color.html(palette[i]), target)
			if d < best_d:
				best_d = d
				best = [i, 0]
	return best

static func _dist(a: Color, b: Color) -> float:
	return (a.r - b.r) * (a.r - b.r) + (a.g - b.g) * (a.g - b.g) + (a.b - b.b) * (a.b - b.b)

## RGB -> (h 0-1, s, l).
static func _to_hsl(c: Color) -> Vector3:
	var mx := maxf(c.r, maxf(c.g, c.b))
	var mn := minf(c.r, minf(c.g, c.b))
	var l := (mx + mn) * 0.5
	if mx - mn < 1e-6:
		return Vector3(0.0, 0.0, l)
	var d := mx - mn
	var s := d / (2.0 - mx - mn) if l > 0.5 else d / (mx + mn)
	var h := 0.0
	if mx == c.r:
		h = (c.g - c.b) / d + (6.0 if c.g < c.b else 0.0)
	elif mx == c.g:
		h = (c.b - c.r) / d + 2.0
	else:
		h = (c.r - c.g) / d + 4.0
	return Vector3(h / 6.0, s, l)

static func _from_hsl(h: float, s: float, l: float) -> Color:
	if s < 1e-6:
		return Color(l, l, l)
	var q := l * (1.0 + s) if l < 0.5 else l + s - l * s
	var p := 2.0 * l - q
	return Color(_hue(p, q, h + 1.0 / 3.0), _hue(p, q, h), _hue(p, q, h - 1.0 / 3.0))

static func _hue(p: float, q: float, t: float) -> float:
	var x := fposmod(t, 1.0)
	if x < 1.0 / 6.0:
		return p + (q - p) * 6.0 * x
	if x < 0.5:
		return q
	if x < 2.0 / 3.0:
		return p + (q - p) * (2.0 / 3.0 - x) * 6.0
	return p
