class_name KitModel
extends Node3D
## Personagem do kit modular (assets/models/kit_<corpo>.glb): corpo + TODAS as peças de equipamento.
## Liga só as peças do equipamento atual e pinta cada uma com a cor do item.
## Usado pela EntityView (mundo) e pela prévia da janela de personagem (C).
##  - armadura: arm_<estilo>_<slot>_*  (sem peça de corpo = roupa de couro simples)
##  - armas:    wpn_main_<tipo> / wpn_off_<tipo>
##  - material "tint" = cor do item · "hair" = cor do cabelo · elmo/capuz escondem o cabelo

const LOOPS := ["idle", "idle_bow", "idle_staff", "run", "block", "block_shield", "fall", "run_shield_tall", "block_shield_tall", "block_ride_tall",
	"idle_titan", "run_titan", "fall_titan", "block_titan"]
## Escudos altos (espelho de shield_kit.TALL, tools/blender): a placa de 1,1 m+ só fica rente ao antebraço com a guarda
## mais baixa e a corrida de braço quieto. A montagem deles é medida nesses clipes, então quem empunha um sempre os toca.
const TALL_SHIELDS := ["presa", "perdao", "serpente", "pal_t20", "bis_s30", "pal_t30", "relicario", "veredito", "asa_negra",
	"suspiros", "asa", "escama", "coluna", "cruel", "pal_g25", "pal_g30", "bis_b15"]
## clipe comum -> variante do escudo alto (block_ride_tall vem no kit: escudo para o lado, fora do pescoço do cavalo;
## kit antigo sem ele: RidePose.ensure_guard_clip cria um a partir da guarda a pé)
const TALL_CLIPS := {"run": "run_shield_tall", "block_shield": "block_shield_tall", "block_ride": "block_ride_tall"}

const TRAIL_TIME := 0.2             # duração do rastro do golpe (s)

var anim: AnimationPlayer = null
var skeleton: Skeleton3D = null
var mats: Array = []                 # todos os materiais toon (hit flash)
## rastro das armas: ligado pela EntityView durante o golpe (fita que segue a lâmina e some)
var trail_on := false
var trail_tint := Color(0, 0, 0, 0)     # cor do tema da skill no rastro (alfa 0 = cor da arma)
var _trails: Array = []              # [{bone, base, tip (no espaço do osso), color, samples: [[base_w, tip_w, t]]}]
var _trail_mesh: ImmediateMesh
var _trail_mat: StandardMaterial3D
var _trail_drawn := false
var _time := 0.0
var _nodes: Dictionary = {}          # nome do nó -> MeshInstance3D
var _tints: Dictionary = {}          # nome do nó -> [ShaderMaterial] com material "tint"
var _hair: Array = []                # materiais "hair"
var _beard: Array = []               # materiais "beard"
var _iris: Array = []                # materiais "iris" (olhos)
var _skin: Array = []                # materiais "m_skin" (pele)
var _mark: Array = []                # materiais "mark" (pintura/tatuagem do rosto)
var _look := {"hair": "", "beard": "none", "eyes": "round", "brows": "none", "mouth": "none", "marks": "none"}     # estilos ligados; hair "" = padrão do kit
## prefixo da malha -> campo do look (uma variante ligada por campo; "none" = nenhuma)
const LOOK_PARTS := {"base_beard_": "beard", "base_eyes_": "eyes", "base_brows_": "brows", "base_mouth_": "mouth", "base_marks_": "marks"}
var _hide_hair := false
var _hide_beard := false
## Elmos FECHADOS (cobrem boca e queixo): além do cabelo, escondem a barba (decisão do usuário 2026-12-02). Estilo de armadura
## da peça de cabeça (o que fica depois da troca do kit extra). Elmo aberto, capuz, tiara e as máscaras do Ato III deixam a barba.
## Espelho À MÃO do Blender: chibi_kit.kit_set_pal1 (viseira até o queixo); paladin_sets PAL_SETS "helm": "closed" e "great"
## (viseira jaw/bevor) + Ato II pal_g35/pal_c35 (bico)/pal_t35; berserker_sets "helm": "great" + ber_e35 (build_siege);
## necromancer_sets nec_c35 (capuz de carrasco, rosto no escuro). Elmo fechado novo: entra aqui (check _check_looks_file).
const CLOSED_HELMS := ["pal1", "pal_g10", "pal_g15", "pal_g20", "pal_g25", "pal_g30", "pal_c25",
	"pal_t5", "pal_t10", "pal_t15", "pal_t20", "pal_t25", "pal_t30", "pal_g35", "pal_c35", "pal_t35",
	"ber_e5", "ber_e15", "ber_e25", "ber_e30", "ber_e35", "nec_c35"]
## Otimização: peça que não aparece sai da árvore (não desenha, não processa) e só ganha material toon quando aparece a 1ª vez.
static var prune := true             # --no_prune: comportamento antigo (tudo na árvore, materiais na criação), para medir
var _parent_of: Dictionary = {}      # nome -> nó pai (para religar)
var _prepared: Dictionary = {}       # nome -> true quando os materiais toon já foram criados
var _outline := 0.025
var _cols := {}                      # cores do visual guardadas para peças que aparecem depois (hair, beard, iris, m_skin, mark)
var legs: LegOverlay = null          # pernas correndo por cima do golpe
var titan_pair := false              # Empunhadura de Titã (machado de 2 mãos nas duas mãos): guarda e corrida próprias
var tall_shield := false             # escudo alto na mão esquerda (apply_equipment): corrida e guarda próprias
var shield_ground: ShieldGround = null     # a ponta do escudo encolhe em vez de furar o chão (kits com o osso da ponta)
var fade: PoseFade = null            # troca de clipe sem tranco (desliza da pose da tela)
var _glows: Dictionary = {}          # nome do nó -> [ShaderMaterial] com material "tint_glow*" (brilho na cor do nível, Ato II)
var _accents: Dictionary = {}        # nome do nó -> [ShaderMaterial] com material "tint2" (capa, manto, faixa)
var _plus_of: Dictionary = {}        # slot -> aprimoramento da peça (brilho)
var _glow_of: Dictionary = {}        # prefixo/nó -> aprimoramento
## Otimização de draw calls: as peças ligadas viram UMA malha (uma superfície por material igual: mesma cor, brilho e contorno).
## As peças continuam na árvore, invisíveis (rastro e escudo leem a malha delas); refaz quando o equipamento/visual muda.
static var merge := true             # --no_merge: desliga (medir)
var _merged: MeshInstance3D = null
var _merge_queued := false
var _vis: Dictionary = {}            # nome -> visível (lógico, antes da fusão)
## Kit extra (<kit>_a2.glb, tools/blender chibi_kit.build_kit_a2): peças de armadura que não cabem no kit principal (teto
## de malhas por boneco). Mesmo esqueleto do kit principal; só é lido quando uma peça dele é vestida (apply_equipment ->
## load_addon) e as malhas entram em _nodes como as outras (fusão, cor, brilho, flash). Sem o arquivo, o boneco veste o
## estilo do nível 30 da build (GearCatalog.act2_fallback_style). Hoje: armaduras do Ato II do Paladino (`_a2`) e os
## conjuntos do nível 50 de todas as classes (`_a3`, Ato III; chibi_kit.build_kit_a3) e os do nível 60 (`_a5`, Ato V;
## chibi_kit.build_kit_a5; sem o arquivo o boneco veste a malha do 50 na cor do 60): um arquivo por sufixo de
## ADDON_SUFFIXES, cada um lido só quando uma peça dele é vestida (addon_suffix_of diz em qual mora o estilo).
const ADDON_SUFFIXES := ["_a2", "_a3", "_a4", "_a5"]
static var _addon_scenes: Dictionary = {}    # caminho -> PackedScene (null = arquivo não existe)
static var addon_loads := 0                  # arquivos extras lidos do disco (checks e medição)
static var addon_last_ms := 0.0              # custo do último load_addon que anexou peças (ms; a 1ª vez inclui ler o arquivo)
var addon_loaded := false                    # este boneco já tem as peças de algum kit extra
var _addon_path := ""                        # caminho do kit extra `_a2`; os outros sufixos saem dele (_addon_file)
var _addon_tried: Dictionary = {}            # sufixo -> já tentou anexar
var _addon_done: Dictionary = {}             # sufixo -> anexou
## Arquivo de aparência (design/gdd/aparencia-ampliada.md §3.7; tools/blender looks.build_looks_kit): kit_looks_<sexo>.glb
## tem SÓ as malhas base_hair_/beard_/eyes_/brows_/mouth_/marks_ de todos os estilos, presas no osso `head`. Os kits de
## classe e os genéricos não têm mais essas malhas. O arquivo é lido uma vez por sexo (as malhas ficam guardadas) e cada
## boneco ganha só as peças escolhidas (_ensure_look), com o skin do próprio kit: a skin do arquivo tem 18 juntas e a dos
## kits de escudo 19 (shield_tip.L no meio), então vale quando o índice do `head` é o mesmo nas duas.
## Sem o arquivo: boneco sem cabelo/rosto, sem erro. Kit antigo que ainda traz as malhas: usa as dele.
const LOOKS_PATH := "res://assets/models/kit_looks_%s.glb"
const LOOK_BONE := "head"
const LOOK_PREFIXES := ["base_hair_", "base_beard_", "base_eyes_", "base_brows_", "base_mouth_", "base_marks_"]
static var _look_lib: Dictionary = {}        # sexo -> {"head": índice do bind, "meshes": {nome: [Mesh, Transform3D]}} ({} = sem arquivo)
static var looks_loads := 0                  # arquivos de aparência lidos do disco (checks)
var _body := ""                              # "male" | "female" (qual arquivo de aparência)
var _look_ok := -1                           # -1 = não testado; 0 = o skin deste kit não serve; 1 = serve

## kit_<classe>_<sexo>.glb (corpo + conjuntos da classe); senão kit_<classe>.glb antigo; senão o genérico kit_<male|female> (NPCs).
static func path_for(body: String, class_id: String = "") -> String:
	if class_id != "":
		for own in ["res://assets/models/kit_%s_%s.glb" % [class_id, body], "res://assets/models/kit_%s.glb" % class_id]:
			if ResourceLoader.exists(own):
				return own
	return "res://assets/models/kit_%s.glb" % body

static func exists(body: String, class_id: String = "") -> bool:
	return body != "" and ResourceLoader.exists(path_for(body, class_id))

## Kit extra do kit escolhido por path_for: o mesmo caminho com o sufixo (kit_<classe>_<sexo>_a2.glb, ..._a3.glb).
static func addon_path_for(body: String, class_id: String = "", suffix: String = "_a2") -> String:
	return path_for(body, class_id).trim_suffix(".glb") + suffix + ".glb"

static func addon_exists(body: String, class_id: String = "", suffix: String = "_a2") -> bool:
	return body != "" and ResourceLoader.exists(addon_path_for(body, class_id, suffix))

## Sufixo do kit extra em que mora um estilo de conjunto: nível 50 no fim do nome (`pal_g50`) = `_a3`; 60 (`pal_g60`) = `_a5`;
## o resto = `_a2`.
static func addon_suffix_of(style: String) -> String:
	if style.ends_with("60"):
		return "_a5"
	if style.ends_with("55"):          # Ato IV: malha própria do 55 (GearCatalog.ACT4_VISUALS)
		return "_a4"
	return "_a3" if style.ends_with("50") else "_a2"

## Caminho do kit extra deste boneco para um sufixo (a partir do `_a2`, que create() guarda).
func _addon_file(suffix: String) -> String:
	return _addon_path if suffix == "_a2" or _addon_path == "" else _addon_path.trim_suffix("_a2.glb") + suffix + ".glb"

## Anexa as peças de um kit extra a este boneco (uma vez por sufixo; o arquivo é lido uma vez por caminho e fica guardado).
## false = não há esse kit extra, ou o esqueleto dele não é o deste kit (ossos do skin em outra ordem: a fusão usa um skin só).
func load_addon(suffix: String = "_a2") -> bool:
	if _addon_tried.has(suffix):
		return _addon_done.get(suffix, false)
	_addon_tried[suffix] = true
	var path := _addon_file(suffix)
	if skeleton == null or path == "" or _nodes.is_empty():
		return false
	var t0 := Time.get_ticks_usec()
	if not _addon_scenes.has(path):
		var found := ResourceLoader.exists(path)
		_addon_scenes[path] = (load(path) as PackedScene) if found else null
		addon_loads += 1 if found else 0
	var ps: PackedScene = _addon_scenes[path]
	if ps == null:
		return false
	var ref: MeshInstance3D = null
	for n in _nodes:
		if (_nodes[n] as MeshInstance3D).skin != null:
			ref = _nodes[n]
			break
	if ref == null:
		return false
	var inst: Node = ps.instantiate()
	var sks := inst.find_children("*", "Skeleton3D", true, false)
	var want := _bind_names(ref.skin, skeleton)
	var added := 0
	for c in inst.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		if _nodes.has(mi.name) or mi.skin == null or sks.is_empty() or _bind_names(mi.skin, sks[0]) != want:
			continue
		mi.owner = null
		mi.get_parent().remove_child(mi)
		mi.skin = ref.skin                     # mesmo skin do kit principal: a malha fundida usa um só
		mi.skeleton = NodePath("..")
		_nodes[mi.name] = mi
		_parent_of[mi.name] = skeleton
		_vis[mi.name] = false
		mi.visible = false
		if not prune:                          # modo antigo (fotos de ícone): tudo na árvore, materiais já criados
			skeleton.add_child(mi)
			_prepare(mi)
		added += 1
	inst.free()
	if added == 0:
		push_warning("kit extra sem peças que sirvam neste esqueleto: %s" % path)
		return false
	addon_loaded = true
	_addon_done[suffix] = true
	addon_last_ms = float(Time.get_ticks_usec() - t0) / 1000.0
	return true

## Ossos de um skin na ordem dos binds (nome do bind, ou o do osso do esqueleto dono quando o bind é por índice).
static func _bind_names(skin: Skin, skel: Skeleton3D) -> PackedStringArray:
	var out := PackedStringArray()
	for i in range(skin.get_bind_count()):
		var bn := String(skin.get_bind_name(i))
		if bn == "" and skel != null and skin.get_bind_bone(i) >= 0:
			bn = skel.get_bone_name(skin.get_bind_bone(i))
		out.append(bn)
	return out

## O kit (principal + extra já anexado) tem a peça deste estilo no slot?
func _has_style(style: String, slot_name: String) -> bool:
	var pre := "arm_%s_%s_" % [style, slot_name]
	for n in _nodes:
		if String(n).begins_with(pre):
			return true
	return false

## Cria o modelo (ou null se o kit não existir). class_id: usa o kit da classe (com os conjuntos dela).
## Tempo por etapa de criação de boneco (µs somados; medição da troca de mapa: --bench). Zere com `prof.clear()`.
static var prof: Dictionary = {}

static func _prof_add(k: String, t0: int) -> void:
	prof[k] = int(prof.get(k, 0)) + Time.get_ticks_usec() - t0

static func create(body: String, hair: Color, outline_width: float = 0.025, class_id: String = "") -> KitModel:
	if not exists(body, class_id):
		return null
	var t0 := Time.get_ticks_usec()
	var k := KitModel.new()
	k.name = "Kit"
	var inst: Node = (load(path_for(body, class_id)) as PackedScene).instantiate()
	_prof_add("instanciar", t0)
	t0 = Time.get_ticks_usec()
	k.add_child(inst)
	k.anim = k._find_anim(inst)
	if k.anim:
		for a in LOOPS:
			if k.anim.has_animation(a):
				k.anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	k._outline = outline_width
	k._body = body
	k._addon_path = addon_path_for(body, class_id)
	k._cols["hair"] = hair
	k._toon(inst, outline_width)
	for n in k._nodes:              # começa tudo fora da árvore: apply_equipment/apply_look ligam só o que aparece
		if prune:
			k._show(n, false)
		else:
			k._prepare(k._nodes[n])
	_prof_add("esconder", t0)
	t0 = Time.get_ticks_usec()
	var sks := inst.find_children("*", "Skeleton3D", true, false)
	k.skeleton = sks[0] if sks.size() > 0 else null
	if k.skeleton:
		k.fade = PoseFade.new()
		k.skeleton.add_child(k.fade)                   # antes das pernas: o passo corre por cima do deslize
	if k.skeleton and k.anim and k.anim.has_animation("run"):
		k.legs = LegOverlay.new()
		k.legs.setup(k.anim.get_animation("run"), k.skeleton)
		k.skeleton.add_child(k.legs)
	if k.skeleton and k.skeleton.find_bone(ShieldGround.TIP_BONE) >= 0:
		k.shield_ground = ShieldGround.new()
		k.shield_ground.active = false
		k.shield_ground.floor_node = k.get_parent_node_3d()
		k.skeleton.add_child(k.shield_ground)          # depois do deslize e das pernas: mede o antebraço já na pose da tela
	k._make_trail_node()
	GatherPose.ensure_clips(k.anim, k.skeleton)       # colheita: agachar/puxar e picareta (gerados do idle)
	_prof_add("esqueleto", t0)
	prof["n"] = int(prof.get("n", 0)) + 1
	return k

## Colhendo: esconde as armas da mão e mostra a picareta se for minério ("" volta ao normal).
var _tool: BoneAttachment3D = null
var _rod: BoneAttachment3D = null      # vara de pesca na mão (FishingFx.make_rod; set_gathering("fish"))
var _hidden_wpns: Array = []

## Brilho do aprimoramento: nada até +4; +5..+8 azul-claro leve; +9 dourado forte.
static func plus_glow_color(pl: int) -> Color:
	if pl >= Balance.PLUS_GLOW_HIGH:
		return Color(1.0, 0.8, 0.35, 0.6)
	if pl >= Balance.PLUS_GLOW_LOW:
		return Color(0.6, 0.85, 1.0, 0.22 + 0.04 * (pl - Balance.PLUS_GLOW_LOW))
	return Color(0, 0, 0, 0)

## Escudo arremessado (Escudo Ricochete): esconde o escudo da mão enquanto ele voa; false devolve.
var _thrown: Array = []
func set_offhand_thrown(on: bool) -> void:
	if on and _thrown.is_empty():
		for n in _nodes:
			if String(n).begins_with("wpn_off_shield") and _vis.get(n, false):
				_thrown.append(n)
				_show(n, false)
	elif not on and not _thrown.is_empty():
		for n in _thrown:
			_show(n, true)
		_thrown.clear()

## Lança em riste (MountGear, Carga Montada com a Lança Pesada): a arma principal some da mão enquanto a lança está nela.
var _stowed: Array = []
func set_main_stowed(on: bool) -> void:
	if on and _stowed.is_empty():
		for n in _nodes:
			if String(n).begins_with("wpn_main") and _vis.get(n, false):
				_stowed.append(n)
				_show(n, false)
	elif not on and not _stowed.is_empty():
		for n in _stowed:
			_show(n, true)
		_stowed.clear()

## `pick` = melhor picareta da bolsa (cor da cabeça; 0 = ferro).
func set_gathering(kind: String, pick: int = 0) -> void:
	if kind != "" and _hidden_wpns.is_empty():
		for n in _nodes:
			if String(n).begins_with("wpn_") and _vis.get(n, false):
				_hidden_wpns.append(n)
				_show(n, false)
	elif kind == "":
		for n in _hidden_wpns:
			_show(n, true)
		_hidden_wpns.clear()
	var mine := kind in GatherPose.MINE_KINDS
	if mine and _tool == null and skeleton:
		_tool = GatherPose.make_pickaxe(skeleton)
	if _tool:
		_tool.visible = mine
		if mine:
			GatherPose.paint_pick(_tool, pick)
	var fish := kind == "fish"                # pesca (profissoes.md §3.1): vara no lugar das armas
	if fish and _rod == null and skeleton:
		_rod = FishingFx.make_rod(skeleton)
	if _rod:
		_rod.visible = fish

func _make_trail_node() -> void:
	_trail_mesh = ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.name = "WeaponTrail"
	mi.mesh = _trail_mesh
	mi.top_level = true                       # vértices em coordenada de mundo
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_trail_mat = StandardMaterial3D.new()
	_trail_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_trail_mat.vertex_color_use_as_albedo = true
	_trail_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_trail_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_trail_mat.disable_fog = true

## Nome real do clip ("" se o kit não tiver).
func resolve(clip: String) -> String:
	return clip if anim and anim.has_animation(clip) else ""

## Variante do clipe para o escudo alto empunhado ("" = toca o comum: sem escudo alto, clipe sem variante ou kit antigo).
func tall_clip(clip: String) -> String:
	return resolve(TALL_CLIPS.get(clip, "")) if tall_shield else ""

## Variante do clipe para o par de machados de 2 mãos ("" = toca o comum: sem o par, clipe sem variante ou kit antigo).
## Onda 2: tranco, pulo, queda, pouso, dash, guarda (os dois cruzados), morte e a sela (ride_titan, criado pelo RidePose).
const TITAN_CLIPS := {"idle": "idle_titan", "run": "run_titan", "hit": "hit_titan", "jump": "jump_titan", "fall": "fall_titan", "land": "land_titan",
	"dash": "dash_titan", "block": "block_titan", "die": "die_titan", "ride": "ride_titan"}
func titan_clip(clip: String) -> String:
	return resolve(TITAN_CLIPS.get(clip, "")) if titan_pair else ""

## Corrida de quem está com este equipamento ("run", ou a do escudo alto / do par de Titã).
func run_clip() -> String:
	var t := tall_clip("run")
	if t == "":
		t = titan_clip("run")
	return t if t != "" else resolve("run")

## Clipe de quem está montado com este equipamento ("ride", ou a guarda do par de Titã na sela: RidePose.ensure_titan_clip).
func ride_clip() -> String:
	var t := titan_clip("ride")
	return t if t != "" else resolve("ride")

## Guarda de escudo de quem está com este equipamento ("block_shield", ou a do escudo alto).
func guard_clip() -> String:
	var t := tall_clip("block_shield")
	return t if t != "" else resolve("block_shield")

## O estilo de escudo pede os clipes de escudo alto?
static func is_tall_shield(off: ItemDef) -> bool:
	return off != null and off.weapon_type == "shield" and off.shield_style in TALL_SHIELDS

func _find_anim(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var r := _find_anim(c)
		if r:
			return r
	return null

func _toon(n: Node, outline_width: float) -> void:
	if n is MeshInstance3D:
		_nodes[n.name] = n
	for c in n.get_children():
		_toon(c, outline_width)

## Liga/desliga uma peça: escondida sai da árvore; ao aparecer volta ao mesmo pai (e cria os materiais na 1ª vez).
func _show(n: String, vis: bool) -> void:
	var mi: MeshInstance3D = _nodes[n]
	if vis:
		if not _prepared.has(n):
			_prepare(mi)
		if mi.get_parent() == null and _parent_of.has(n):
			_parent_of[n].add_child(mi)
	elif prune and mi.get_parent() != null:
		mi.owner = null                 # fora da cena importada: religar não avisa "owner inconsistente"
		_parent_of[n] = mi.get_parent()
		mi.get_parent().remove_child(mi)
	mi.visible = vis
	_vis[n] = vis
	if merge and not _merge_queued:
		_merge_queued = true
		_remerge.call_deferred()

## Chave do material: peças com a mesma chave dividem a superfície (e o material) na malha fundida.
func _mat_key(m: Material) -> String:
	if not (m is ShaderMaterial):
		return "o%d" % m.get_instance_id()
	var sm := m as ShaderMaterial
	var albedo = sm.get_shader_parameter("albedo")
	var col: Color = albedo if albedo is Color else Color.WHITE     # shader sem albedo (efeito): chave só pelos outros campos
	return "%s|%s|%s|%s|%d|%s" % [col.to_html(), str(sm.get_shader_parameter("spec_strength")), str(sm.get_shader_parameter("emission_amount")),
		str(sm.get_shader_parameter("shadow_strength")), 1 if sm.next_pass else 0, str(sm.get_shader_parameter("plus_glow"))]

## Cor no vértice: peças que só diferem na cor dividem UMA superfície (a cor vai no COLOR do vértice, em sRGB, e o
## material da fusão é branco com `vcol_srgb`). Um boneco tinha ~12 superfícies (x contorno, x sombra, x prepass);
## agora 2-4. --no_vcol_merge volta à fusão por cor (medir).
static var vcol_merge := not DevArgs.has("--no_vcol_merge")
var _shared_mats: Dictionary = {}    # chave sem cor -> material branco da fusão (reaproveitado entre refusões)

## Chave do material sem a cor: o que muda o shader além do albedo (brilho, sombra, contorno, aprimoramento, textura).
func _shared_key(m: Material) -> String:
	if not (m is ShaderMaterial):
		return "o%d" % m.get_instance_id()
	var sm := m as ShaderMaterial
	var tex = sm.get_shader_parameter("albedo_tex")
	return "%s|%s|%s|%s|%d|%s|%d" % [str(sm.get_shader_parameter("emission_amount")),
		str(sm.get_shader_parameter("shadow_strength")), str(sm.get_shader_parameter("rim_strength")), str(sm.get_shader_parameter("paint")),
		1 if sm.next_pass else 0, str(sm.get_shader_parameter("plus_glow")), tex.get_instance_id() if tex else 0]

func _shared_mat(key: String, like: ShaderMaterial) -> ShaderMaterial:
	if _shared_mats.has(key):
		return _shared_mats[key]
	var m := like.duplicate() as ShaderMaterial      # mesmo shader e parâmetros (flash/estado atuais inclusive); contorno compartilhado
	m.set_shader_parameter("albedo", Color.WHITE)
	m.set_shader_parameter("vcol_srgb", true)
	_shared_mats[key] = m
	mats.append(m)                                     # hit flash e estado (EntityView._mats é este array)
	return m

## Cor (sRGB) de cada vértice da superfície fundida, peça por peça na ordem do append ([] se a contagem não bater);
## o alfa leva a força do brilho (spec_strength) da peça. Se as peças já tinham cor de vértice, multiplica o RGB.
static func _vertex_colors(parts: Array, total: int, src) -> PackedColorArray:
	var out := PackedColorArray()
	for p in parts:
		var seg := PackedColorArray()
		seg.resize((p[0] as ArrayMesh).surface_get_array_len(p[1]))
		seg.fill(p[2])
		out.append_array(seg)
	if out.size() != total:
		return PackedColorArray()
	if src is PackedColorArray and (src as PackedColorArray).size() == total:
		var sc := src as PackedColorArray
		for i in total:
			out[i] = Color(out[i].r * sc[i].r, out[i].g * sc[i].g, out[i].b * sc[i].b, out[i].a)
	return out

## Geometria fundida por grupo (sem a cor do vértice, que muda por boneco): peças iguais = mesmos arrays.
## Chave = grupo de material + malhas/superfícies na ordem. As malhas são do kit carregado (as mesmas em todo boneco
## do mesmo kit), então bonecos com o mesmo equipamento e visual só trocam a cor (como o RigidMerge dos monstros).
static var _geo: Dictionary = {}
const GEO_CACHE_MAX := 600                 # entradas; passou, recomeça (o kit em uso volta a encher em poucos bonecos)
static var geo_hits := 0                   # medição (--bench): reaproveitou / montou
static var geo_cache := not DevArgs.has("--no_geo_cache")     # --no_geo_cache: monta sempre (medir A/B)
static var geo_builds := 0

static func _group_arrays(key: String, parts: Array) -> Array:
	var ids := PackedStringArray()
	for p in parts:
		ids.append("%d:%d" % [(p[0] as Mesh).get_instance_id(), int(p[1])])
	var gk := key + "#" + ",".join(ids)
	if geo_cache and _geo.has(gk):
		geo_hits += 1
		return (_geo[gk] as Array).duplicate()      # cópia rasa: trocar o ARRAY_COLOR não mexe no guardado (arrays empacotados copiam ao escrever)
	var t0 := Time.get_ticks_usec()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p in parts:
		st.append_from(p[0], p[1], Transform3D.IDENTITY)
	var arrs := st.commit_to_arrays()
	_prof_add("geo_montar", t0)
	if _geo.size() >= GEO_CACHE_MAX:
		_geo.clear()
	_geo[gk] = arrs.duplicate()
	geo_builds += 1
	return arrs

func _remerge() -> void:
	_merge_queued = false
	var t0 := Time.get_ticks_usec()
	if not merge or skeleton == null or not is_instance_valid(skeleton):
		return
	var groups := {}           # chave -> [material, [[mesh, surface, cor]]]
	var order: Array = []
	var alpha := 0.0
	for n in _nodes:
		var mi: MeshInstance3D = _nodes[n]
		if not _vis.get(n, false) or mi.get_parent() == null or mi.mesh == null:
			continue
		alpha = mi.transparency
		for si in range(mi.mesh.get_surface_count()):
			var m := mi.get_active_material(si)
			if m == null:
				continue
			var col := Color.WHITE
			var key: String
			if vcol_merge and m is ShaderMaterial and (m as ShaderMaterial).shader == Materials.toon_shader() and mi.mesh is ArrayMesh:
				key = "v" + _shared_key(m)
				col = (m as ShaderMaterial).get_shader_parameter("albedo")
				var spec = (m as ShaderMaterial).get_shader_parameter("spec_strength")
				col.a = float(spec) if spec != null else 0.1     # padrão do toon_light
			else:
				key = _mat_key(m)
			if not groups.has(key):
				groups[key] = [m, []]
				order.append(key)
			groups[key][1].append([mi.mesh, si, col, m])
		mi.visible = false
	var am := ArrayMesh.new()
	for key in order:
		var arrs := _group_arrays(key, groups[key][1])
		var mat: Material = groups[key][0]
		if key.begins_with("v"):
			var cols := _vertex_colors(groups[key][1], (arrs[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(), arrs[Mesh.ARRAY_COLOR])
			if cols.is_empty():
				# contagem de vértices não bateu (não deveria): uma superfície por peça, cada uma com o seu material
				for p in groups[key][1]:
					var one := SurfaceTool.new()
					one.begin(Mesh.PRIMITIVE_TRIANGLES)
					one.append_from(p[0], p[1], Transform3D.IDENTITY)
					am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, one.commit_to_arrays())
					am.surface_set_material(am.get_surface_count() - 1, p[3])
				continue
			arrs[Mesh.ARRAY_COLOR] = cols
			mat = _shared_mat(key, mat as ShaderMaterial)
		var tu := Time.get_ticks_usec()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrs)
		_prof_add("enviar", tu)
		am.surface_set_material(am.get_surface_count() - 1, mat)
	if _merged == null:
		_merged = MeshInstance3D.new()
		_merged.name = "KitMerged"
		skeleton.add_child(_merged)
		_merged.skeleton = NodePath("..")
	var any_src: MeshInstance3D = _nodes[_nodes.keys()[0]]
	_merged.skin = any_src.skin
	_merged.mesh = am
	_merged.transparency = alpha
	_prof_add("fundir", t0)

func _notification(what: int) -> void:
	if what == NOTIFICATION_PARENTED and shield_ground:
		shield_ground.floor_node = get_parent_node_3d()     # o chão é o do pai: na sela o kit sobe, o pai fica
	if what == NOTIFICATION_PREDELETE:
		for n in _nodes:                # peças fora da árvore não morrem com o kit
			var mi: MeshInstance3D = _nodes[n]
			if is_instance_valid(mi) and mi.get_parent() == null:
				mi.free()

func _prepare(mi: MeshInstance3D) -> void:
	_prepared[mi.name] = true
	var outline_width := _outline
	for i in range(mi.get_surface_override_material_count()):
		var base := mi.get_active_material(i)
		var col: Color = base.albedo_color if base is BaseMaterial3D else Color(0.8, 0.8, 0.8)
		var mat_name := base.resource_name if base else ""
		if mat_name == "m_contorno":        # escudos trazem o contorno na malha (shield_kit.hull)
			mi.set_surface_override_material(i, Materials.flat(Color(0.12, 0.1, 0.16)))     # mesma cor do outline.gdshader
			continue
		var tm := Materials.toon_unique(col, outline_width)
		if mi.name.begins_with("wpn_off_shield") or DevArgs.has("--no_char_outline"):
			tm.next_pass = null
		tm.set_shader_parameter("paint", 1.0)
		tm.set_shader_parameter("shadow_strength", 0.58)
		tm.set_shader_parameter("rim_strength", 0.4)
		tm.set_shader_parameter("spec_strength", 0.9 if mat_name in ["m_metal", "trim"] else (0.6 if mat_name == "hair" else 0.2))
		if base is BaseMaterial3D and base.emission_enabled:
			tm.set_shader_parameter("emission_amount", minf(base.emission_energy_multiplier, 2.0))
		mi.set_surface_override_material(i, tm)
		mats.append(tm)
		var mname := base.resource_name if base else ""
		if mname == "tint":
			if not _tints.has(mi.name):
				_tints[mi.name] = []
			_tints[mi.name].append(tm)
		elif mname == "tint2":
			if not _accents.has(mi.name):
				_accents[mi.name] = []
			_accents[mi.name].append(tm)
		elif mname == "hair":
			_hair.append(tm)
		elif mname == "beard":
			_beard.append(tm)
		elif mname == "iris":
			_iris.append(tm)
		elif mname == "m_skin":
			_skin.append(tm)
		elif mname == "mark":
			_mark.append(tm)
		elif mname.begins_with("tint_glow"):     # peça acesa na cor do nível do conjunto (Ato II: GearCatalog.set_glow)
			if not _glows.has(mi.name):
				_glows[mi.name] = []
			_glows[mi.name].append(tm)
		if _cols.has(mname):
			tm.set_shader_parameter("albedo", _cols[mname])

## Liga as peças do equipamento e pinta pela cor do item. `bare_body` = cor da roupa simples
## quando não há peça de corpo.
func apply_equipment(eq: Dictionary, bare_body: Color = Color(0.55, 0.42, 0.3), plus: Dictionary = {}) -> void:
	_plus_of.clear()
	_glow_of.clear()
	for sl in eq:
		var pit: ItemDef = eq[sl]
		if pit:
			_plus_of[sl] = maxi(pit.plus, int(plus.get(pit.id, 0)))
	var shown := {}          # prefixo -> cor
	var glow_cols := {}      # prefixo/nó -> cor das peças acesas (alfa 0 = a da malha)
	var acc_cols := {}       # prefixo/nó -> destaque (tint2) escolhido pelo conjunto (Ato II; alfa 0 = derivado da cor)
	var hide_hair := false
	var hide_beard := false
	var slots := {"head": ItemDef.Slot.HEAD, "body": ItemDef.Slot.BODY, "legs": ItemDef.Slot.LEGS, "gloves": ItemDef.Slot.GLOVES,
		"boots": ItemDef.Slot.BOOTS, "cape": ItemDef.Slot.CAPE}
	var body_style := ""
	for slot_name in slots:
		var it: ItemDef = eq.get(slots[slot_name])
		var style := it.armor_style if it else ""
		var col: Color = it.icon_color if it else Color.WHITE
		if it == null and slot_name == "body":
			style = "leather"
			col = bare_body
		if slot_name == "body":
			body_style = style
		if slot_name == "legs":
			if body_style not in ["plate", "leather", "cloth"]:
				continue                 # conjunto com visual próprio: as polainas vêm no corpo
			if it == null:
				style = "leather"        # sem calça: roupa de baixo simples
				col = Color(0.3, 0.27, 0.33)
		if style == "":
			continue
		for _hop in range(4):
			if _has_style(style, slot_name) or (load_addon(addon_suffix_of(style)) and _has_style(style, slot_name)):
				break
			# peça de kit extra e o arquivo não está lá: nível 60 -> malha do 50 -> estilo do Ato II da build -> o do nível 30, na cor do item
			var fb := GearCatalog.act2_fallback_style(style)
			if fb == "":
				break
			style = fb
		shown["arm_%s_%s_" % [style, slot_name]] = col
		glow_cols["arm_%s_%s_" % [style, slot_name]] = GearCatalog.set_glow(it.set_id) if it else Color(0, 0, 0, 0)
		acc_cols["arm_%s_%s_" % [style, slot_name]] = GearCatalog.set_accent(it.set_id) if it else Color(0, 0, 0, 0)
		_glow_of["arm_%s_%s_" % [style, slot_name]] = _plus_of.get(slots[slot_name], 0)
		if slot_name == "head" and style not in ["cloth"]:
			hide_hair = true
		if slot_name == "head":
			hide_beard = style in CLOSED_HELMS
	_hide_hair = hide_hair
	_hide_beard = hide_beard
	var weapons := {}
	var main: ItemDef = eq.get(ItemDef.Slot.WEAPON)
	var off: ItemDef = eq.get(ItemDef.Slot.OFFHAND)
	tall_shield = is_tall_shield(off)
	titan_pair = main != null and off != null and main.weapon_type in Balance.TITAN_WEAPONS and off.weapon_type in Balance.TITAN_WEAPONS
	for w: ItemDef in [main, off]:          # arma que só existe no kit extra (Ato III: armas do 50 no _a3; sem ela, main_node/off_node_of caem na do Ato II/30)
		if w and w.weapon_style != "" and not _addon_tried.has(addon_suffix_of(w.weapon_style)) and GearCatalog.act2_fallback_style(w.weapon_style) != "" \
				and not _nodes.has("wpn_%s_%s_%s" % ["main" if w == main else "off", w.weapon_type, w.weapon_style]):
			load_addon(addon_suffix_of(w.weapon_style))
	if main:
		weapons[main_node(main)] = main.icon_color
		glow_cols[main_node(main)] = GearCatalog.set_glow(main.set_id)
		acc_cols[main_node(main)] = GearCatalog.set_accent(main.set_id)
		_glow_of[main_node(main)] = _plus_of.get(ItemDef.Slot.WEAPON, 0)
	if off:
		if off.weapon_type in ItemDef.TWO_HANDED and off.weapon_type != "shield":
			_ensure_off_twohand(off)          # Empunhadura de Titã: machado de 2 mãos na esquerda
		var off_node := off_node_of(off)
		weapons[off_node] = off.icon_color
		glow_cols[off_node] = GearCatalog.set_glow(off.set_id)
		acc_cols[off_node] = GearCatalog.set_accent(off.set_id)
		_glow_of[off_node] = _plus_of.get(ItemDef.Slot.OFFHAND, 0)
		# escudo: a alça vem soldada na malha dele (chibi_kit.kit_shield), não há suporte à parte para ligar
	_setup_trails(main, off)
	if shield_ground:
		var sh: MeshInstance3D = _nodes.get(off_node_of(off)) if off and off.weapon_type == "shield" else null
		shield_ground.setup(skeleton, sh.mesh if sh else null, sh.skin if sh else null)
	var look_on := _look_wanted(hide_hair)       # antes do laço: anexa as peças do arquivo de aparência que faltam
	for n in _nodes:
		var vis := false
		var col := Color.WHITE
		var tinted := false
		if _is_look_node(n):
			vis = look_on.has(n)
		elif n.begins_with("base_"):
			vis = true
		elif n.begins_with("arm_"):
			for prefix in shown:
				if n.begins_with(prefix):
					vis = true
					col = shown[prefix]
					tinted = true
		elif weapons.has(n):
			vis = true
			col = weapons[n]
			tinted = true
		_show(n, vis)
		if tinted:
			var pl := 0
			for pre in _glow_of:
				if n.begins_with(pre):
					pl = maxi(pl, int(_glow_of[pre]))
			for m in _tints.get(n, []) + _accents.get(n, []):
				m.set_shader_parameter("plus_glow", plus_glow_color(pl))
			for m in _tints.get(n, []):
				m.set_shader_parameter("albedo", col)
			if _glows.has(n):
				for pre in glow_cols:
					var gc: Color = glow_cols[pre]
					if n.begins_with(pre) and gc.a > 0.0:
						for m in _glows[n]:
							m.set_shader_parameter("albedo", Color(gc.r, gc.g, gc.b))
			if _accents.has(n):
				# escudo: painel no tom escuro da própria cor (o contraste vem do aro e da gema)
				var acc: Color = col.darkened(0.4) if n.begins_with("wpn_off_shield") else ItemDef.accent(col)
				for pre in acc_cols:
					var ac: Color = acc_cols[pre]
					if n.begins_with(pre) and ac.a > 0.0:          # destaque escolhido por nível (GearCatalog.ACT2_VISUALS "accents")
						acc = Color(ac.r, ac.g, ac.b)
				for m in _accents[n]:
					m.set_shader_parameter("albedo", acc)

## Aparência (LooksCatalog): liga o cabelo/barba/olhos escolhidos e pinta as cores.
func apply_look(look: Dictionary) -> void:
	_look = {"hair": str(look.get("hair", "")), "beard": str(look.get("beard", "none")), "eyes": str(look.get("eyes", "round")),
		"brows": str(look.get("brows", "none")), "mouth": str(look.get("mouth", "none")), "marks": str(look.get("marks", "none"))}
	if look.has("skin"):
		_cols["m_skin"] = Color.html(str(look["skin"]))
	_cols["mark"] = Color.html(str(look.get("mark_color", "3a66d8")))
	_cols["hair"] = Color.html(str(look.get("hair_color", "3b2a20")))
	_cols["beard"] = Color.html(str(look.get("beard_color", look.get("hair_color", "3b2a20"))))
	_cols["iris"] = Color.html(str(look.get("eye_color", "201828")))
	for pair in [[_skin, "m_skin"], [_mark, "mark"], [_hair, "hair"], [_beard, "beard"], [_iris, "iris"]]:
		if _cols.has(pair[1]):
			for m in pair[0]:
				m.set_shader_parameter("albedo", _cols[pair[1]])
	var look_on := _look_wanted(_hide_hair)
	for n in _nodes:
		if _is_look_node(n):
			_show(n, look_on.has(n))

## Peça de aparência visível?
func _look_shows(n: String, hide_hair: bool) -> bool:
	return _look_wanted(hide_hair).has(n)

## Nomes das peças de aparência que aparecem agora (anexa do arquivo de aparência as que o boneco ainda não tem).
## Cabelo: o escolhido; sem ele (id desconhecido / sem arquivo) o `short`; kit antigo de malha única "base_hair" mostra a dele.
## Olhos: o escolhido ou `round`. Barba/sobrancelha/boca/marcas: a escolhida ("none" = nenhuma); elmo fechado
## (CLOSED_HELMS, apply_equipment) esconde a barba.
func _look_wanted(hide_hair: bool) -> Dictionary:
	var out := {}
	if not hide_hair:
		var h := str(_look["hair"])
		if h == "" or not _ensure_look("base_hair_" + h):
			h = "short"
		if _ensure_look("base_hair_" + h):
			out["base_hair_" + h] = true
		elif _nodes.has("base_hair"):
			out["base_hair"] = true
	var e := "base_eyes_" + str(_look["eyes"])
	if not _ensure_look(e):
		e = "base_eyes_round"
	if _ensure_look(e):
		out[e] = true
	for pre in LOOK_PARTS:
		if pre == "base_eyes_" or (pre == "base_beard_" and _hide_beard):
			continue
		var v := str(_look[LOOK_PARTS[pre]])
		if v != "none" and v != "" and _ensure_look(pre + v):
			out[pre + v] = true
	return out

## Malhas do arquivo de aparência de um sexo (lidas uma vez e guardadas). {} = sem arquivo ou sem skin.
static func look_library(body: String) -> Dictionary:
	if _look_lib.has(body):
		return _look_lib[body]
	var lib := {}
	_look_lib[body] = lib
	var path := LOOKS_PATH % body
	if body == "" or not ResourceLoader.exists(path):
		return lib
	var ps := load(path) as PackedScene
	if ps == null:
		return lib
	looks_loads += 1
	var inst: Node = ps.instantiate()
	var sks := inst.find_children("*", "Skeleton3D", true, false)
	var meshes := {}
	var head := -1
	for c in inst.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		if mi.mesh == null or mi.skin == null or sks.is_empty():
			continue
		var hi := Array(_bind_names(mi.skin, sks[0])).find(LOOK_BONE)
		if hi < 0 or (head >= 0 and hi != head):
			continue                       # todas as peças do arquivo dividem a mesma skin
		head = hi
		meshes[str(mi.name)] = [mi.mesh, mi.transform]
	inst.free()
	if head >= 0:
		lib["head"] = head
		lib["meshes"] = meshes
	return lib

## Ids de um tipo de peça presentes no arquivo de aparência (prefixo "base_hair_" etc.; checks e revisão).
static func look_ids(body: String, prefix: String) -> Array:
	var out: Array = []
	for n in look_library(body).get("meshes", {}):
		if String(n).begins_with(prefix):
			out.append(String(n).trim_prefix(prefix))
	return out

## Garante a peça de aparência `n` no boneco: já existe (kit antigo / anexada antes) ou vem do arquivo de aparência
## com o skin deste kit. false = não há (id desconhecido, sem arquivo ou skin sem o `head` no mesmo índice).
func _ensure_look(n: String) -> bool:
	if _nodes.has(n):
		return true
	if skeleton == null or _look_ok == 0:
		return false
	var lib := look_library(_body)
	var meshes: Dictionary = lib.get("meshes", {})
	if not meshes.has(n):
		return false
	var ref: MeshInstance3D = null
	for k in _nodes:
		if (_nodes[k] as MeshInstance3D).skin != null:
			ref = _nodes[k]
			break
	if _look_ok < 0:
		_look_ok = 1 if ref != null and Array(_bind_names(ref.skin, skeleton)).find(LOOK_BONE) == int(lib["head"]) else 0
		if _look_ok == 0:
			push_warning("arquivo de aparência não serve neste esqueleto (%s)" % _body)
			return false
	var mi := MeshInstance3D.new()
	mi.name = n
	mi.mesh = meshes[n][0]
	mi.transform = meshes[n][1]
	mi.skin = ref.skin                     # mesmo skin do kit: a malha fundida usa um só
	mi.skeleton = NodePath("..")
	mi.visible = false
	_nodes[n] = mi
	_parent_of[n] = skeleton
	_vis[n] = false
	if not prune:                          # modo antigo (fotos de ícone): tudo na árvore, materiais já criados
		skeleton.add_child(mi)
		_prepare(mi)
	return true

func _is_look_node(n: String) -> bool:
	if n.begins_with("base_hair"):
		return true
	for pre in LOOK_PARTS:
		if n.begins_with(pre):
			return true
	return false

## Alguma peça do kit usa o material de origem `mat_name` (antes de virar toon)?
func has_material(mat_name: String) -> bool:
	for n in _nodes:
		var mi: MeshInstance3D = _nodes[n]
		if mi.mesh == null:
			continue
		for i in range(mi.mesh.get_surface_count()):
			var m := mi.mesh.surface_get_material(i)
			if m and m.resource_name == mat_name:
				return true
	return false

## Todas as peças do kit que casam com o padrão (glob), dentro ou fora da árvore.
func pieces(pattern: String) -> Array:
	var out: Array = []
	for n in _nodes:
		if String(n).match(pattern):
			out.append(_nodes[n])
	return out

func set_flash(v: float) -> void:
	for m in mats:
		m.set_shader_parameter("flash", v)

# ---------------------------------------------------------------------------
# rastro das armas
# ---------------------------------------------------------------------------
## Uma fita por arma de golpe (principal; secundária se for arma de 1 mão). Arco não tem rastro.
## Malha da arma na mão: a própria do conjunto (wpn_main_<tipo>_<estilo>) se o kit tiver, senão a comum do tipo.
func main_node(main: ItemDef) -> String:
	var st := _wpn_style("main", main.weapon_type, main.weapon_style)
	return "wpn_main_%s_%s" % [main.weapon_type, st] if st != "" else "wpn_main_" + main.weapon_type

## Malha da mão secundária: escudo nomeado/de conjunto, arma própria de conjunto (wpn_off_<tipo>_<estilo>) ou a comum do tipo.
func off_node_of(off: ItemDef) -> String:
	if off.shield_style != "":
		return "wpn_off_%s_%s" % [off.weapon_type, off.shield_style]
	var st := _wpn_style("off", off.weapon_type, off.weapon_style)
	return "wpn_off_%s_%s" % [off.weapon_type, st] if st != "" else "wpn_off_" + off.weapon_type

## Estilo de arma que o kit tem: o pedido; sem a malha (arma do 50 ainda não feita ou _a3 ausente) o do Ato II da build e
## depois o do 30 (GearCatalog.act2_fallback_style). "" = arma comum do tipo.
func _wpn_style(hand: String, wtype: String, style: String) -> String:
	for _hop in range(3):
		if style == "" or _nodes.has("wpn_%s_%s_%s" % [hand, wtype, style]):
			return style
		style = GearCatalog.act2_fallback_style(style)
	return ""

## Malhas espelhadas já montadas: "<id da malha>_<osso>" -> ArrayMesh (o kit é o mesmo em todos os bonecos).
static var _mirror_cache: Dictionary = {}

## O kit não traz arma de 2 mãos na mão esquerda: espelha a da direita (X no espaço do esqueleto, o rig é simétrico) e
## prende no osso hand.L. Vira a peça "wpn_off_<tipo>[_<estilo>]" (off_node_of acha) e entra na fusão como as outras.
func _ensure_off_twohand(off: ItemDef) -> void:
	var nm := "wpn_off_%s_%s" % [off.weapon_type, off.weapon_style] if off.weapon_style != "" else "wpn_off_" + off.weapon_type
	if _nodes.has(nm) or skeleton == null:
		return
	var src_name := main_node(off)
	var src: MeshInstance3D = _nodes.get(src_name)
	if src == null or src.mesh == null or src.skin == null:
		return
	var lbind := -1
	for i in range(src.skin.get_bind_count()):
		var bn := src.skin.get_bind_name(i)
		if bn == "" and src.skin.get_bind_bone(i) >= 0:
			bn = skeleton.get_bone_name(src.skin.get_bind_bone(i))
		if bn == "hand.L":
			lbind = i
	if lbind < 0:
		return
	var key := "%d_%d" % [src.mesh.get_instance_id(), lbind]
	if not _mirror_cache.has(key):
		_mirror_cache[key] = _mirrored(src.mesh, lbind)
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = _mirror_cache[key]
	mi.skin = src.skin
	var parent: Node = src.get_parent() if src.get_parent() != null else _parent_of.get(src_name)
	if parent == null:
		return
	parent.add_child(mi)
	mi.skeleton = mi.get_path_to(skeleton)
	_nodes[nm] = mi
	_show(nm, false)

static func _mirrored(src: Mesh, bind: int) -> ArrayMesh:
	var am := ArrayMesh.new()
	for si in range(src.get_surface_count()):
		var arr: Array = src.surface_get_arrays(si)
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		for i in range(vs.size()):
			vs[i].x = -vs[i].x
		arr[Mesh.ARRAY_VERTEX] = vs
		if arr[Mesh.ARRAY_NORMAL] != null:
			var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			for i in range(ns.size()):
				ns[i].x = -ns[i].x
			arr[Mesh.ARRAY_NORMAL] = ns
		arr[Mesh.ARRAY_TANGENT] = null
		var flags: int = src.surface_get_format(si) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		var per := 8 if flags != 0 else 4
		var bones := PackedInt32Array()
		var weights := PackedFloat32Array()
		bones.resize(vs.size() * per)
		weights.resize(vs.size() * per)
		for i in range(vs.size()):
			bones[i * per] = bind
			weights[i * per] = 1.0
		arr[Mesh.ARRAY_BONES] = bones
		arr[Mesh.ARRAY_WEIGHTS] = weights
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(vs.size()))
		for t in range(0, idx.size() - 2, 3):          # espelhar inverte a ordem dos triângulos
			var a := idx[t + 1]
			idx[t + 1] = idx[t + 2]
			idx[t + 2] = a
		arr[Mesh.ARRAY_INDEX] = idx
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, flags)
		am.surface_set_material(si, src.surface_get_material(si))
	return am

func _setup_trails(main: ItemDef, off: ItemDef) -> void:
	_trails.clear()
	if skeleton == null:
		return
	if main and main.weapon_type != "bow":
		_add_trail(main_node(main), "hand.R", main.icon_color, main.weapon_type in THIN_TRAIL_WEAPONS)
	if off and (off.weapon_type in ItemDef.ONE_HANDED_MELEE or off.weapon_type in Balance.TITAN_WEAPONS):
		_add_trail(off_node_of(off), "hand.L", off.icon_color)

## Cajado/foice/cetro: fita fina só na cabeça da arma (V5); as outras armas seguem a fita larga.
const THIN_TRAIL_WEAPONS := ["staff", "scythe", "scepter"]
const THIN_TRAIL_BASE := 0.72

func _add_trail(node_name: String, bone: String, col: Color, thin := false) -> void:
	var mi: MeshInstance3D = _nodes.get(node_name)
	var idx := skeleton.find_bone(bone)
	if mi == null or idx < 0:
		return
	# ponta = vértice mais longe da mão na pose de repouso (a malha está no espaço do esqueleto)
	var rest := skeleton.get_bone_global_rest(idx)
	var far := rest.origin
	var best := -1.0
	for si in range(mi.mesh.get_surface_count()):
		for v in mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]:
			var d: float = (v as Vector3).distance_squared_to(rest.origin)
			if d > best:
				best = d
				far = v
	var tip := rest.affine_inverse() * far
	_trails.append({"bone": idx, "tip": tip * 1.05, "base": tip * (THIN_TRAIL_BASE if thin else 0.18), "color": col.lerp(Color(0.85, 0.95, 1.0), 0.35) * 1.6, "samples": []})

func _process(delta: float) -> void:
	_time += delta
	if _trails.is_empty() or _trail_mesh == null:
		return
	var any := false
	for tr in _trails:
		var samples: Array = tr["samples"]
		if trail_on and is_visible_in_tree():
			var bx := skeleton.global_transform * skeleton.get_bone_global_pose(tr["bone"])
			samples.append([bx * (tr["base"] as Vector3), bx * (tr["tip"] as Vector3), _time])
		while samples.size() > 0 and _time - float(samples[0][2]) > TRAIL_TIME:
			samples.pop_front()
		any = any or samples.size() > 1
	if not any:
		if _trail_drawn:
			_trail_mesh.clear_surfaces()      # só limpa se desenhou (cada clear é uma atualização no render)
			_trail_drawn = false
		return
	_trail_mesh.clear_surfaces()
	_trail_drawn = true
	for tr in _trails:
		var samples: Array = tr["samples"]
		if samples.size() < 2:
			continue
		var col: Color = tr["color"] if trail_tint.a <= 0.0 else trail_tint * 1.4
		_trail_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, _trail_mat)
		for smp in samples:
			var k := 1.0 - (_time - float(smp[2])) / TRAIL_TIME     # mais velho = mais apagado
			_trail_mesh.surface_set_color(Color(col.r, col.g, col.b, 0.15 * k))
			_trail_mesh.surface_add_vertex(smp[0])
			_trail_mesh.surface_set_color(Color(col.r, col.g, col.b, 0.9 * k))
			_trail_mesh.surface_add_vertex(smp[1])
		_trail_mesh.surface_end()
