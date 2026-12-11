"""Monta o banco de efeitos sonoros do RagnaEx em assets/audio/sfx/.

Misto (decisão de 2026-11-09):
- CC0 (OpenGameArt, domínio público): golpes, impactos, bloqueio, monstros, itens, poção, interface.
- Sintetizado aqui (só biblioteca padrão, semente fixa = sempre o mesmo som): magias por tema,
  preparação de magia, esquiva, crítico, nível, quest, volta à cidade, arco/tiro, abrir/fechar janela.

Nome no banco: <evento>_<n>.<ogg|wav> — game/audio/sfx.gd acha as variações pelo prefixo.
WAVs saem mono 16 bits (os dos pacotes vinham estéreo 24 bits); OGGs são copiados como vieram.

Uso: python tools/audio/build_sfx.py [--cache <pasta dos pacotes>] [--only=<nome>,<nome>]
(--only refaz só esses nomes e não mexe no resto do banco nem no CREDITS.md)
Depois: godot --headless --path . --import
"""
import io, math, os, random, shutil, struct, sys, urllib.request, wave, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "audio", "sfx")
SR = 44100

# Pacotes CC0 (página → arquivo). Todos com licença CC0 conferida na página em 2026-11-09.
PACKS = {
	"oga80": ("https://opengameart.org/content/80-cc0-rpg-sfx", "https://opengameart.org/sites/default/files/80-CC0-RPG-SFX_0.zip", "80 CC0 RPG SFX (rubberduck)"),
	"kenney": ("https://opengameart.org/content/50-rpg-sound-effects", "https://opengameart.org/sites/default/files/RPGsounds_Kenney.zip", "50 RPG sound effects (Kenney)"),
	"rpgpack": ("https://opengameart.org/content/rpg-sound-pack", "https://opengameart.org/sites/default/files/rpg_sound_pack.zip", "RPG Sound Pack (artisticdude)"),
	"ui": ("https://opengameart.org/content/51-ui-sound-effects-buttons-switches-and-clicks", "https://opengameart.org/sites/default/files/UI_SFX_Set.zip", "51 UI sound effects (Kenney)"),
}

# evento -> [(pacote, caminho dentro do zip)]
CC0 = {
	"swing": [("rpgpack", "RPG Sound Pack/battle/swing.wav"), ("rpgpack", "RPG Sound Pack/battle/swing2.wav"), ("rpgpack", "RPG Sound Pack/battle/swing3.wav")],
	"hit": [("oga80", "blade_01.ogg"), ("oga80", "blade_02.ogg"), ("oga80", "blade_03.ogg"), ("kenney", "OGG/chop.ogg")],
	"block": [("oga80", "metal_01.ogg"), ("oga80", "metal_02.ogg"), ("oga80", "metal_03.ogg")],
	"parry": [("rpgpack", "RPG Sound Pack/inventory/metal-ringing.wav")],
	"fire": [("oga80", "spell_fire_01.ogg"), ("oga80", "spell_fire_02.ogg"), ("oga80", "spell_fire_06.ogg"), ("oga80", "spell_fire_07.ogg")],
	"arcane": [("oga80", "spell_01.ogg"), ("oga80", "spell_02.ogg"), ("rpgpack", "RPG Sound Pack/battle/magic1.wav")],
	"die_monster": [("oga80", "creature_die_01.ogg")] + [("rpgpack", "RPG Sound Pack/NPC/gutteral beast/mnstr%d.wav" % i) for i in (2, 3, 4, 8, 12)],
	"die_boss": [("rpgpack", "RPG Sound Pack/NPC/giant/giant%d.wav" % i) for i in (1, 2, 3, 5)],
	"pickup": [("oga80", "item_misc_0%d.ogg" % i) for i in (1, 2, 3, 4, 5)],
	"coins": [("oga80", "item_coins_01.ogg"), ("oga80", "item_coins_03.ogg"), ("kenney", "OGG/handleCoins2.ogg")],
	"gem": [("oga80", "item_gem_0%d.ogg" % i) for i in (1, 2, 3, 4)],
	"potion": [("rpgpack", "RPG Sound Pack/inventory/bottle.wav"), ("rpgpack", "RPG Sound Pack/inventory/bubble.wav"), ("rpgpack", "RPG Sound Pack/inventory/bubble2.wav")],
	"equip": [("rpgpack", "RPG Sound Pack/inventory/armor-light.wav"), ("rpgpack", "RPG Sound Pack/inventory/chainmail1.wav"), ("rpgpack", "RPG Sound Pack/inventory/cloth-heavy.wav")],
	"craft": [("kenney", "OGG/metalPot2.ogg"), ("kenney", "OGG/metalPot3.ogg")],
	"gather": [("oga80", "item_wood_02.ogg"), ("oga80", "item_stone_02.ogg"), ("oga80", "item_stone_04.ogg")],
	"door": [("kenney", "OGG/doorOpen_1.ogg")],
	"click": [("ui", "click1.wav"), ("ui", "click3.wav"), ("ui", "mouseclick1.wav")],
	"page": [("kenney", "OGG/bookFlip2.ogg"), ("kenney", "OGG/bookFlip3.ogg")],
	# Ato II (A Horda): vozes gravadas dos mesmos pacotes
	"orc": [("rpgpack", "RPG Sound Pack/NPC/ogre/ogre%d.wav" % i) for i in (1, 2, 5)],
	"wolf_snarl": [("rpgpack", "RPG Sound Pack/NPC/misc/wolfman.wav"), ("oga80", "creature_roar_01.ogg")],
	# trolls das Estepes: rugido ao ver você, grunhido na skill, queda pesada
	"troll_growl": [("oga80", "creature_roar_02.ogg"), ("oga80", "creature_roar_03.ogg"), ("rpgpack", "RPG Sound Pack/NPC/gutteral beast/mnstr6.wav")],
	"troll_grunt": [("rpgpack", "RPG Sound Pack/NPC/ogre/ogre3.wav"), ("rpgpack", "RPG Sound Pack/NPC/ogre/ogre4.wav"), ("oga80", "creature_monster_02.ogg")],
	"troll_die": [("rpgpack", "RPG Sound Pack/NPC/giant/giant4.wav"), ("oga80", "creature_monster_04.ogg")],
}


# ---------------------------------------------------------------- pacotes
def fetch(cache):
	os.makedirs(cache, exist_ok=True)
	zips = {}
	for key, (_page, url, _name) in PACKS.items():
		p = os.path.join(cache, key + ".zip")
		if not os.path.exists(p):
			print("baixando", url)
			with urllib.request.urlopen(url) as r, open(p, "wb") as f:
				shutil.copyfileobj(r, f)
		zips[key] = zipfile.ZipFile(p)
	return zips


def zip_member(z, inner):
	for n in z.namelist():
		if n.endswith(inner) and "__MACOSX" not in n:
			return n
	raise KeyError(inner)


def wav_to_mono16(data):
	"""WAV PCM 16/24 bits, 1-2 canais -> amostras float mono (taxa original)."""
	w = wave.open(io.BytesIO(data))
	ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
	raw = w.readframes(n)
	out = []
	step = ch * sw
	for i in range(0, len(raw) - step + 1, step):
		acc = 0.0
		for c in range(ch):
			b = raw[i + c * sw:i + (c + 1) * sw]
			if sw == 2:
				v = struct.unpack("<h", b)[0] / 32768.0
			elif sw == 3:
				v = int.from_bytes(b, "little", signed=True) / 8388608.0
			else:
				v = (b[0] - 128) / 128.0
			acc += v
		out.append(acc / ch)
	return out, rate


# ---------------------------------------------------------------- síntese
def write_wav(path, s, rate=SR, peak=0.85):
	m = max(1e-9, max(abs(x) for x in s))
	g = peak / m
	fade = min(len(s), int(rate * 0.004))      # sem estalo no fim
	with wave.open(path, "wb") as w:
		w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
		buf = bytearray()
		for i, x in enumerate(s):
			if i >= len(s) - fade:
				x *= (len(s) - i) / fade
			buf += struct.pack("<h", int(max(-1.0, min(1.0, x * g)) * 32767))
		w.writeframes(bytes(buf))


def n_of(dur):
	return int(SR * dur)


def zeros(dur):
	return [0.0] * n_of(dur)


def add(dst, src, at=0.0, gain=1.0):
	o = n_of(at)
	for i, x in enumerate(src):
		if o + i < len(dst):
			dst[o + i] += x * gain
	return dst


def tone(dur, f0, f1=None, kind="sine", decay=6.0, attack=0.004, harm=None):
	"""Tom com glissando exponencial f0->f1 e envelope de ataque + queda exponencial."""
	f1 = f0 if f1 is None else f1
	n = n_of(dur)
	out, ph = [], 0.0
	for i in range(n):
		t = i / SR
		f = f0 * (f1 / f0) ** (i / max(1, n - 1))
		ph += 2 * math.pi * f / SR
		if kind == "sine":
			v = math.sin(ph)
		elif kind == "tri":
			v = 2 / math.pi * math.asin(math.sin(ph))
		else:                                    # "saw" suave (5 harmônicos)
			v = sum(math.sin(ph * k) / k for k in range(1, 6)) * 0.6
		if harm:
			v += sum(a * math.sin(ph * k) for k, a in harm)
		env = min(1.0, t / attack) * math.exp(-decay * t)
		out.append(v * env)
	return out


def noise(dur, rng, decay=8.0, attack=0.002):
	return [rng.uniform(-1, 1) * min(1.0, (i / SR) / attack) * math.exp(-decay * i / SR) for i in range(n_of(dur))]


def lowpass(s, cut0, cut1=None):
	cut1 = cut0 if cut1 is None else cut1
	out, y, n = [], 0.0, len(s)
	for i, x in enumerate(s):
		c = cut0 * (cut1 / cut0) ** (i / max(1, n - 1))
		a = 1 - math.exp(-2 * math.pi * c / SR)
		y += a * (x - y)
		out.append(y)
	return out


def highpass(s, cut):
	lp = lowpass(s, cut)
	return [x - y for x, y in zip(s, lp)]


def bandpass(s, lo, hi):
	return highpass(lowpass(s, hi), lo)


def swell(s, peak_at=0.4):
	n = len(s)
	return [x * (math.sin(math.pi * min(1.0, (i / n) / peak_at) / 2) if i / n < peak_at else math.cos(math.pi / 2 * ((i / n) - peak_at) / (1 - peak_at))) for i, x in enumerate(s)]


def pluck(dur, f, rng, damp=0.996):
	"""Karplus-Strong: corda de arco."""
	p = max(2, int(SR / f))
	buf = [rng.uniform(-1, 1) for _ in range(p)]
	out = []
	for i in range(n_of(dur)):
		a = buf[i % p]
		b = buf[(i + 1) % p]
		buf[i % p] = damp * 0.5 * (a + b)
		out.append(a)
	return out


def bell(dur, f, decay=3.5):
	return tone(dur, f, decay=decay, attack=0.003, harm=[(2.0, 0.35), (2.76, 0.22), (5.4, 0.08)])


NOTE = lambda semis: 523.25 * 2 ** (semis / 12.0)     # 0 = C5


def s_ice(rng):
	out = zeros(0.7)
	add(out, highpass(noise(0.12, rng, decay=30), 3000), 0, 0.5)
	for _ in range(7):
		add(out, tone(0.5, rng.uniform(2200, 5200), decay=rng.uniform(7, 12)), rng.uniform(0, 0.18), rng.uniform(0.25, 0.5))
	return out


def s_fish_cast(rng):
	# Pesca: assobio da linha + plop da boia na água
	out = zeros(0.9)
	add(out, highpass(noise(0.35, rng, decay=6), 2500), 0, 0.25)
	add(out, tone(0.25, 900, 380, decay=14), 0.45, 0.5)
	add(out, lowpass(noise(0.2, rng, decay=18), 900), 0.45, 0.6)
	return out


def s_fish_bite(rng):
	# Fisgou!: dois blub fundos e um tlim alto (tem de se ouvir no meio da cidade)
	out = zeros(0.6)
	add(out, tone(0.18, 260, 140, decay=16), 0, 0.8)
	add(out, tone(0.18, 300, 160, decay=16), 0.12, 0.7)
	add(out, tone(0.3, 1760, decay=10, harm=[(2, 0.4), (3, 0.2)]), 0.05, 0.45)
	return out


def s_fish_catch(rng):
	# puxou: espirro d'água + gota
	out = zeros(0.8)
	add(out, lowpass(noise(0.45, rng, decay=7), 2600), 0, 0.7)
	add(out, tone(0.15, 1200, 600, decay=20), 0.25, 0.35)
	return out


def s_lightning(rng):
	out = zeros(0.55)
	nz = noise(0.5, rng, decay=5)
	gate, on, k = [], True, 0
	while len(gate) < len(nz):
		ln = n_of(rng.uniform(0.004, 0.02))
		gate += [1.0 if on else 0.08] * ln
		on = not on if rng.random() < 0.8 else on
	add(out, highpass([a * b for a, b in zip(nz, gate)], 900), 0, 1.0)
	add(out, tone(0.3, 90, 45, decay=10), 0, 0.8)
	return out


def s_holy(rng):
	root = rng.choice([0, 2, 5])
	out = zeros(1.1)
	for k, st in enumerate([0, 4, 7, 12]):
		add(out, bell(1.0, NOTE(root + st), decay=3.0), k * 0.03, 0.35)
	add(out, [x * (0.5 + 0.5 * math.sin(i / SR * 2 * math.pi * 11)) for i, x in enumerate(tone(1.0, NOTE(root + 24), decay=4))], 0.05, 0.12)
	return out


def s_shadow(rng):
	out = zeros(0.8)
	a = rng.uniform(200, 260)
	add(out, lowpass(tone(0.8, a, a * 0.35, kind="saw", decay=3.5, attack=0.03), 900), 0, 0.6)
	add(out, lowpass(tone(0.8, a * 1.02, a * 0.36, kind="saw", decay=3.5, attack=0.03), 900), 0, 0.6)
	add(out, swell(lowpass(noise(0.7, rng, decay=1.5), 1200, 300), 0.3), 0, 0.5)
	return out


def s_poison(rng):
	out = zeros(0.65)
	add(out, lowpass(noise(0.6, rng, decay=5), 2500), 0, 0.15)
	for _ in range(9):
		f = rng.uniform(280, 900)
		add(out, tone(0.06, f, f * 1.8, decay=40), rng.uniform(0, 0.5), rng.uniform(0.4, 0.8))
	return out


def s_nature(rng):
	out = zeros(0.6)
	add(out, tone(0.25, 180, 150, decay=22, harm=[(2.3, 0.4)]), 0, 0.8)
	r = bandpass(noise(0.55, rng, decay=4, attack=0.03), 1500, 6000)
	add(out, [x * (0.6 + 0.4 * math.sin(i / SR * 2 * math.pi * rng.uniform(14, 22))) for i, x in enumerate(r)], 0.02, 0.6)
	return out


def s_wind(rng, dur=0.6):
	nz = noise(dur, rng, decay=0.5)
	return swell(bandpass(lowpass(nz, 400, 3000), 250, 8000), 0.45)


def s_dodge(rng):
	nz = noise(0.24, rng, decay=1.0)
	return swell(lowpass(nz, 600, 5000), 0.35)


def s_earth(rng):
	out = zeros(0.8)
	add(out, tone(0.7, 70, 32, decay=5), 0, 1.0)
	add(out, lowpass(noise(0.7, rng, decay=5), 500), 0, 0.9)
	for _ in range(6):
		add(out, highpass(noise(0.02, rng, decay=120), 1500), rng.uniform(0.02, 0.35), rng.uniform(0.2, 0.4))
	return out


def s_blood(rng):
	out = zeros(0.45)
	add(out, tone(0.35, 130, 50, decay=12), 0, 0.9)
	add(out, lowpass(noise(0.3, rng, decay=14), 1800), 0.005, 0.8)
	return out


def s_lunar(rng):
	out = zeros(1.0)
	f = rng.choice([NOTE(7), NOTE(9), NOTE(12)])
	b = bell(0.95, f * 2, decay=3)
	add(out, [x * (0.7 + 0.3 * math.sin(i / SR * 2 * math.pi * 6)) for i, x in enumerate(b)], 0, 0.5)
	add(out, bell(0.9, f * 3, decay=4), 0.06, 0.25)
	return out


def s_summon(rng):
	out = zeros(1.0)
	add(out, lowpass(tone(0.95, 120, 520, kind="saw", decay=1.6, attack=0.15), 1600), 0, 0.6)
	add(out, swell(bandpass(noise(0.95, rng, decay=0.5), 300, 2500), 0.7), 0, 0.4)
	add(out, bell(0.4, NOTE(7), decay=7), 0.6, 0.3)
	return out


def s_heal(rng):
	out = zeros(1.0)
	base = rng.choice([0, 2])
	for k, st in enumerate([0, 4, 7, 12, 16]):
		add(out, tone(0.6, NOTE(base + st), decay=5, attack=0.02, harm=[(2, 0.15)]), k * 0.07, 0.35)
	add(out, highpass(noise(0.5, rng, decay=6), 5000), 0.1, 0.08)
	return out


def s_bone(rng):
	out = zeros(0.45)
	add(out, tone(0.15, 320, 260, decay=28, harm=[(2.7, 0.3)]), 0, 0.6)
	for _ in range(12):
		add(out, bandpass(noise(0.012, rng, decay=300), 1500, 6000), rng.uniform(0, 0.3), rng.uniform(0.3, 0.7))
	return out


def s_cast(rng):
	out = zeros(0.5)
	f = rng.uniform(260, 340)
	add(out, tone(0.5, f, f * 2.6, kind="tri", decay=1.0, attack=0.12), 0, 0.35)
	add(out, swell(bandpass(noise(0.5, rng, decay=0.3), 800, 5000), 0.85), 0, 0.3)
	return out


def s_crit(rng):
	out = zeros(0.35)
	add(out, tone(0.3, 110, 40, decay=14), 0, 1.0)
	add(out, highpass(noise(0.03, rng, decay=90), 2000), 0, 0.6)
	return out


def s_hurt(rng):
	out = zeros(0.25)
	add(out, tone(0.22, 160, 70, decay=16), 0, 0.9)
	add(out, bandpass(noise(0.12, rng, decay=30), 300, 2000), 0, 0.5)
	return out


def s_bow(rng):
	"""Soltura do arco, quase só ruído (playtest 2026-11-16: o Karplus-Strong antigo soava como nota de teclado).
	Estalo da corda + baque grave + vibração que morre em ~50 ms (áspera, sem nota) + sopro da flecha saindo."""
	out = zeros(0.34)
	snap = bandpass(noise(0.03, rng, decay=140, attack=0.0005), 1800, 7000)          # dedos soltam a corda
	thump = lowpass(lowpass(noise(0.1, rng, decay=50, attack=0.001), 420), 420)       # o arco devolve a energia
	f = rng.uniform(70, 95)
	grit = lowpass(noise(0.08, rng, decay=0.0), 600)
	m = max(1e-9, max(abs(x) for x in grit))
	thr = [a * (0.35 + 0.65 * abs(g) / m) for a, g in zip(tone(0.08, f * 1.7, f, decay=55, attack=0.001), grit)]
	whoosh = swell(bandpass(lowpass(noise(0.26, rng, decay=5), 4500, 900), 350, 9000), 0.22)
	add(out, thump, 0.002, 7.0)
	add(out, snap, 0, 0.6)
	add(out, thr, 0.001, 0.5)
	add(out, whoosh, 0.012, 0.5)
	return out


def s_gun(rng):
	out = zeros(0.6)
	add(out, noise(0.25, rng, decay=22), 0, 1.0)
	add(out, tone(0.4, 120, 45, decay=9), 0, 0.9)
	add(out, lowpass(noise(0.6, rng, decay=4), 600), 0.03, 0.4)     # eco
	return out


def s_level_up(rng):
	out = zeros(1.6)
	for k, st in enumerate([0, 4, 7, 12]):
		add(out, bell(0.5, NOTE(st), decay=6), k * 0.11, 0.45)
	for st in [0, 4, 7, 12, 16]:
		add(out, bell(1.1, NOTE(st), decay=2.5), 0.46, 0.22)
	add(out, highpass(noise(0.8, rng, decay=4), 6000), 0.46, 0.06)
	return out


def s_ult_ready(rng):
	# Carga Suprema cheia (tecla R): acorde que sobe e brilho fino por cima, mais curto que o de subir de nível
	out = zeros(1.1)
	for k, st in enumerate([0, 7, 12]):
	    add(out, bell(0.45, NOTE(st + 2), decay=7), k * 0.07, 0.38)
	for st in [2, 9, 14, 19]:
	    add(out, bell(0.8, NOTE(st), decay=3.2), 0.24, 0.16)
	add(out, highpass(noise(0.6, rng, decay=5), 7000), 0.22, 0.05)
	return out


def s_dash_ready(rng):
	# dash de volta (só o seu): "tic" curto e baixo, sino agudo seco + estalo fino; bem mais discreto que o ult_ready
	out = zeros(0.22)
	add(out, bell(0.18, NOTE(19), decay=26), 0.0, 0.32)
	add(out, bell(0.14, NOTE(26), decay=34), 0.012, 0.12)
	add(out, highpass(noise(0.03, rng, decay=60), 6000), 0.0, 0.06)
	return out


def s_quest_accept(rng):
	out = zeros(0.5)
	add(out, bell(0.3, NOTE(7), decay=9), 0, 0.5)
	add(out, bell(0.4, NOTE(12), decay=7), 0.1, 0.5)
	return out


def s_quest_done(rng):
	out = zeros(1.2)
	for k, st in enumerate([0, 4, 7]):
		add(out, bell(0.3, NOTE(st), decay=8), k * 0.1, 0.45)
	for st in [0, 7, 12, 16]:
		add(out, bell(0.9, NOTE(st), decay=3), 0.32, 0.25)
	return out


def s_recall(rng):
	out = zeros(1.2)
	add(out, swell(bandpass(noise(1.2, rng, decay=0.2), 1500, 7000), 0.9), 0, 0.35)
	for k in range(8):
		add(out, bell(0.4, NOTE(k * 2), decay=8), k * 0.12, 0.18)
	return out


def s_recall_done(rng):
	out = zeros(0.9)
	add(out, s_wind(rng, 0.5), 0, 0.6)
	add(out, bell(0.8, NOTE(12), decay=4), 0.15, 0.4)
	return out


def s_death(rng):
	out = zeros(1.6)
	for k, st in enumerate([7, 3, 0, -5]):
		add(out, tone(0.6, NOTE(st - 12), decay=3.5, attack=0.02, kind="tri"), k * 0.28, 0.4)
	return out


def s_firework(rng):
	"""Assobio de subida (0,55 s, o tempo do foguete no FestivalFx) + estouro + estalos caindo."""
	out = zeros(1.9)
	add(out, tone(0.55, rng.uniform(900, 1100), rng.uniform(2200, 2600), decay=0.6, attack=0.05), 0, 0.18)
	add(out, tone(0.6, 80, 35, decay=7), 0.55, 1.0)
	add(out, lowpass(noise(0.5, rng, decay=9), 2500), 0.55, 0.8)
	for _ in range(26):
		add(out, highpass(noise(0.015, rng, decay=200), 2500), 0.62 + rng.random() * 1.0, rng.uniform(0.15, 0.4))
	return out


# ---- Ato II (A Horda)
def _drum_hit(out, rng, f, at, gain, ring=0.5):
	"""Uma batida de tambor de pele: grave que cai de tom + estalo abafado da baqueta."""
	add(out, tone(ring, f * 1.7, f, decay=7.0 / ring * 0.5, harm=[(1.59, 0.3), (2.14, 0.15)]), at, gain)
	add(out, lowpass(noise(0.1, rng, decay=38), 1100), at, gain * 0.55)


def s_war_drum(rng):
	"""Tambor de guerra grande (skill do Agitador): dum, dum, DUM."""
	out = zeros(1.5)
	f = rng.uniform(58, 70)
	for at, g in ((0.0, 0.65), (0.26, 0.8), (0.52, 1.0)):
		_drum_hit(out, rng, f, at, g, ring=0.9)
	return out


def s_drum_beat(rng):
	"""Pulso da aura do Agitador (o jogo repete enquanto ele vive): uma a três batidas curtas."""
	out = zeros(0.55)
	f = rng.uniform(82, 96)
	for at, g in rng.choice([[(0.0, 1.0)], [(0.0, 1.0), (0.2, 0.6)], [(0.0, 0.8), (0.14, 0.5), (0.28, 1.0)]]):
		_drum_hit(out, rng, f, at, g, ring=0.26)
	return out


def s_net(rng):
	"""Rede arremessada: giro no ar (vupe-vupe) e as cordas esticando ao abrir."""
	out = zeros(0.65)
	nz = swell(bandpass(noise(0.45, rng, decay=0.8), 300, 2600), 0.6)
	rate = rng.uniform(15, 20)
	add(out, [x * (0.55 + 0.45 * math.sin(i / SR * 2 * math.pi * rate)) for i, x in enumerate(nz)], 0, 0.9)
	for _ in range(5):
		add(out, lowpass(pluck(0.12, rng.uniform(140, 260), rng, damp=0.98), 1800), 0.36 + rng.uniform(0, 0.14), 0.35)
	return out


def s_wolf_howl(rng):
	"""Uivo: sobe, sustenta com tremor e cai."""
	dur = rng.uniform(1.4, 1.7)
	n = n_of(dur)
	lo = rng.uniform(300, 345)
	hi = lo * rng.uniform(1.55, 1.75)
	out, ph = [], 0.0
	for i in range(n):
		u = i / n
		if u < 0.22:
			f = lo * (hi / lo) ** (u / 0.22)
		elif u < 0.7:
			f = hi * (1 + 0.012 * math.sin(2 * math.pi * 5.5 * i / SR))
		else:
			f = hi * 0.72 ** ((u - 0.7) / 0.3)
		ph += 2 * math.pi * f / SR
		v = math.sin(ph) + 0.45 * math.sin(2 * ph) + 0.2 * math.sin(3 * ph) + 0.08 * math.sin(4 * ph)
		out.append(v * min(1.0, u / 0.12) * min(1.0, (1 - u) / 0.3))
	breath = bandpass(noise(dur, rng, decay=0.3), 500, 2500)
	return lowpass([a + 0.15 * b * abs(a) for a, b in zip(out, breath)], 2600)


def s_goblin(rng):
	"""Tagarelar de goblin: quatro a seis guinchos curtos, cada um num tom."""
	out = zeros(0.8)
	at = 0.0
	for _ in range(rng.randint(4, 6)):
		d = rng.uniform(0.05, 0.1)
		f = rng.uniform(380, 640)
		y = tone(d, f, f * rng.choice([0.7, 1.35, 1.5]), kind="saw", decay=6, attack=0.008)
		add(out, bandpass(y, 700, 2600), at, rng.uniform(0.6, 1.0))
		at += d + rng.uniform(0.01, 0.05)
	return out


def s_goblin_shriek(rng):
	"""Guincho de goblin caindo: sobe rápido e desce tremendo."""
	dur = rng.uniform(0.4, 0.5)
	n = n_of(dur)
	f0 = rng.uniform(620, 760)
	out, ph = [], 0.0
	for i in range(n):
		u = i / n
		f = f0 * (2.1 ** (u / 0.3) if u < 0.3 else 2.1 * 0.5 ** ((u - 0.3) / 0.7))
		ph += 2 * math.pi * f / SR
		v = sum(math.sin(ph * k) / k for k in range(1, 6)) * 0.6
		trem = 1.0 if u < 0.3 else 0.65 + 0.35 * math.sin(i / SR * 2 * math.pi * 28)
		out.append(v * trem * min(1.0, u / 0.03) * min(1.0, (1 - u) / 0.25))
	out = bandpass(out, 800, 4500)
	add(out, highpass(noise(dur * 0.7, rng, decay=8), 3000), 0.08, 0.1)
	return out


def s_naga(rng):
	"""Silvo de naga: chiado agudo que treme, com o estalo da língua no começo."""
	dur = rng.uniform(0.65, 0.85)
	nz = highpass(noise(dur, rng, decay=0.4, attack=0.05), 3500)
	rate = rng.uniform(26, 38)
	out = swell([x * (0.75 + 0.25 * math.sin(i / SR * 2 * math.pi * rate)) for i, x in enumerate(nz)], 0.3)
	add(out, tone(0.1, 900, 500, decay=25), 0, 0.12)
	return out


def s_tide(rng):
	"""Maré/respingo: o corpo d'água bate, estoura, recua e pinga."""
	out = zeros(1.1)
	add(out, tone(0.35, 110, 48, decay=10), 0, 0.8)
	add(out, bandpass(noise(0.5, rng, decay=7, attack=0.004), 500, 6000), 0, 0.9)
	add(out, swell(lowpass(noise(1.0, rng, decay=1.6), 2200, 500), 0.25), 0.05, 0.5)
	for _ in range(10):
		f = rng.uniform(900, 2600)
		add(out, tone(0.05, f, f * 1.5, decay=45), rng.uniform(0.15, 0.8), rng.uniform(0.08, 0.2))
	return out


def s_troll_slam(rng):
	"""Pancada de troll: o punho de pedra bate no chão (grave fundo), a terra estala e o cascalho chove."""
	out = zeros(1.0)
	add(out, tone(0.6, 58, 26, decay=6, harm=[(1.5, 0.25)]), 0, 1.0)
	add(out, lowpass(noise(0.25, rng, decay=18, attack=0.001), 900), 0, 1.0)
	add(out, lowpass(noise(0.8, rng, decay=3.5), 380), 0.03, 0.7)
	for _ in range(14):
		add(out, bandpass(noise(0.03, rng, decay=90), 700, 3500), 0.12 + rng.random() * 0.6, rng.uniform(0.12, 0.35))
	return out


def s_troll_regen(rng):
	"""Carne de troll se fechando (pulso da regeneração): borbulho úmido grave e um zumbido verde que sobe."""
	out = zeros(0.75)
	for _ in range(rng.randint(4, 6)):
		f = rng.uniform(90, 180)
		add(out, tone(0.08, f, f * 1.8, decay=30, attack=0.006), rng.uniform(0.0, 0.4), rng.uniform(0.35, 0.6))
	add(out, swell(lowpass(noise(0.6, rng, decay=1.5), 600), 0.35), 0.0, 0.45)
	add(out, swell(tone(0.55, 220, 330, kind="tri", decay=1.2, harm=[(1.5, 0.3)]), 0.6), 0.12, 0.22)
	return out


# ---------------------------------------------------------------- Monte Kharzun (40-45)
def s_lava_bubble(rng):
	"""Lava borbulhando (laço perto da lava): bolhas grossas e lentas que estouram, com chiado de calor por baixo."""
	out = zeros(1.4)
	add(out, swell(lowpass(noise(1.3, rng, decay=0.9), 420), 0.5), 0.0, 0.5)
	for _ in range(rng.randint(3, 5)):
		f = rng.uniform(55, 110)
		at = rng.uniform(0.0, 1.0)
		add(out, tone(0.22, f, f * 2.4, decay=12, attack=0.02, harm=[(2.0, 0.25)]), at, rng.uniform(0.5, 0.8))
		add(out, lowpass(noise(0.05, rng, decay=60), 1500), at + 0.18, 0.35)
	add(out, highpass(noise(1.2, rng, decay=1.2, attack=0.2), 4500), 0.1, 0.05)
	return out


def s_forge_hammer(rng):
	"""Martelo na bigorna: clangue metálico agudo com o zumbido da bigorna; às vezes dois golpes."""
	out = zeros(1.2)
	hits = [(0.0, 1.0)] if rng.random() < 0.5 else [(0.0, 0.8), (0.42, 1.0)]
	for at, g in hits:
		f = rng.uniform(820, 980)
		add(out, bell(0.9, f, decay=5.0), at, g * 0.6)
		add(out, tone(0.6, f * 2.76, decay=7, harm=[(1.47, 0.4)]), at, g * 0.25)
		add(out, highpass(noise(0.04, rng, decay=80, attack=0.0005), 2500), at, g * 0.8)
	return out


def s_enhance_ok(rng):
	"""Refino pronto (forja-e-refino-ui §3.2): duas marteladas na bigorna e um brilho de sino por cima."""
	out = zeros(1.1)
	for at, g, f in [(0.0, 0.7, 900.0), (0.16, 1.0, 960.0)]:
		add(out, bell(0.7, f, decay=6.0), at, g * 0.5)
		add(out, tone(0.5, f * 2.76, decay=8, harm=[(1.47, 0.4)]), at, g * 0.2)
		add(out, highpass(noise(0.04, rng, decay=80, attack=0.0005), 2500), at, g * 0.7)
	for k, st in enumerate([12, 16, 19]):
		add(out, bell(0.7, NOTE(st), decay=4.5), 0.3 + k * 0.06, 0.22)
	return out


def s_chain_break(rng):
	"""Corrente partindo: elo estala, os pedaços tilintam e caem no chão de pedra."""
	out = zeros(1.0)
	add(out, highpass(noise(0.05, rng, decay=70, attack=0.0005), 1800), 0.0, 1.0)
	add(out, bell(0.4, rng.uniform(1300, 1600), decay=9), 0.0, 0.5)
	for _ in range(9):
		f = rng.uniform(1800, 4200)
		add(out, tone(0.08, f, f * 0.97, decay=45), rng.uniform(0.08, 0.7), rng.uniform(0.15, 0.35))
	add(out, lowpass(noise(0.15, rng, decay=25), 900), 0.55, 0.4)
	return out


def s_smoke_vanish(rng):
	"""Bomba de fumaça (Assassino/Matador some ou salta): estalo seco, sopro que se espalha e um assobio que some."""
	out = zeros(0.8)
	add(out, lowpass(noise(0.04, rng, decay=90, attack=0.0005), 2500), 0.0, 0.9)
	add(out, swell(bandpass(noise(0.6, rng, decay=2.5), 300, 2200), 0.15), 0.01, 0.8)
	f = rng.uniform(1600, 2000)
	add(out, tone(0.35, f, f * 0.5, kind="sine", decay=6), 0.05, 0.12)
	return out


def s_dire_howl(rng):
	"""Uivo do lobo atroz: mais grave e mais rouco que o do lobo comum, com rosnado embaixo."""
	dur = rng.uniform(1.6, 1.9)
	n = n_of(dur)
	lo = rng.uniform(190, 220)
	hi = lo * rng.uniform(1.6, 1.8)
	out, ph = [], 0.0
	for i in range(n):
		u = i / n
		if u < 0.25:
			f = lo * (hi / lo) ** (u / 0.25)
		elif u < 0.68:
			f = hi * (1 + 0.018 * math.sin(2 * math.pi * 4.5 * i / SR))
		else:
			f = hi * 0.68 ** ((u - 0.68) / 0.32)
		ph += 2 * math.pi * f / SR
		v = math.sin(ph) + 0.55 * math.sin(2 * ph) + 0.3 * math.sin(3 * ph) + 0.12 * math.sin(5 * ph)
		out.append(v * min(1.0, u / 0.1) * min(1.0, (1 - u) / 0.3))
	growl = lowpass(noise(dur, rng, decay=0.4), 300)
	rate = 38.0
	out = [a + 0.5 * g * (0.5 + 0.5 * math.sin(i / SR * 2 * math.pi * rate)) for i, (a, g) in enumerate(zip(out, growl))]
	return lowpass(out, 2200)


def s_salamander_hiss(rng):
	"""Salamandra de lava: chiado de vapor com estalos de brasa e um gorgolejo grave."""
	dur = rng.uniform(0.6, 0.8)
	out = swell(bandpass(noise(dur, rng, decay=1.0, attack=0.03), 2500, 7000), 0.25)
	for _ in range(8):
		add(out, highpass(noise(0.01, rng, decay=200), 3000), rng.uniform(0.0, dur * 0.9), rng.uniform(0.2, 0.45))
	add(out, tone(0.25, 140, 70, decay=10, harm=[(2.0, 0.3)]), 0.0, 0.35)
	return out


def s_salamander_die(rng):
	"""Salamandra apagando: chiado longo de água em brasa que esfria e um último estalo."""
	out = zeros(1.2)
	add(out, lowpass(highpass(noise(1.1, rng, decay=2.2, attack=0.01), 1800), 9000, 2500), 0.0, 0.8)
	add(out, tone(0.4, 120, 45, decay=6), 0.0, 0.4)
	add(out, highpass(noise(0.02, rng, decay=150), 2500), rng.uniform(0.7, 0.95), 0.4)
	return out


def s_golem_rumble(rng):
	"""Golem de basalto: pedra moendo pedra, ronco grave e fundo."""
	dur = rng.uniform(0.9, 1.1)
	out = swell(lowpass(noise(dur, rng, decay=0.8, attack=0.05), 260), 0.4)
	gr = bandpass(noise(dur, rng, decay=1.2), 400, 1600)
	rate = rng.uniform(11, 15)
	add(out, [x * max(0.0, math.sin(i / SR * 2 * math.pi * rate)) for i, x in enumerate(gr)], 0.0, 0.45)
	add(out, tone(dur, 48, 40, decay=2.0, harm=[(1.5, 0.3)]), 0.0, 0.6)
	return out


def s_golem_crumble(rng):
	"""Golem desmoronando: estalo da rocha partindo e uma avalanche de blocos e cascalho."""
	out = zeros(1.6)
	add(out, lowpass(noise(0.12, rng, decay=30, attack=0.0005), 1400), 0.0, 1.0)
	add(out, tone(0.8, 52, 24, decay=4), 0.0, 0.8)
	for _ in range(10):
		at = rng.uniform(0.1, 1.1)
		add(out, tone(0.25, rng.uniform(60, 120), 35, decay=12), at, rng.uniform(0.3, 0.6))
		add(out, lowpass(noise(0.08, rng, decay=40), 1200), at, rng.uniform(0.2, 0.4))
	for _ in range(18):
		add(out, bandpass(noise(0.03, rng, decay=90), 900, 4000), rng.uniform(0.2, 1.4), rng.uniform(0.08, 0.2))
	return out


def s_boulder(rng):
	"""Pedregulho do Lança-Pedras caindo: baque surdo pesado e a pedra rolando até parar."""
	out = zeros(1.2)
	add(out, tone(0.5, 70, 32, decay=7, harm=[(1.7, 0.2)]), 0.0, 1.0)
	add(out, lowpass(noise(0.2, rng, decay=22, attack=0.001), 1100), 0.0, 0.9)
	roll = lowpass(noise(0.8, rng, decay=3.0), 500)
	rate = 9.0
	add(out, [x * (0.5 + 0.5 * math.sin(i / SR * 2 * math.pi * rate)) for i, x in enumerate(roll)], 0.15, 0.4)
	return out


def s_banner_plant(rng):
	"""Estandarte fincado no chão: a haste rasga a terra (baque + rangido) e o pano estala ao vento."""
	out = zeros(1.0)
	add(out, tone(0.35, 95, 50, decay=9), 0.0, 0.9)
	add(out, lowpass(noise(0.18, rng, decay=20, attack=0.001), 1300), 0.0, 0.8)
	add(out, bandpass(tone(0.25, 180, 140, kind="saw", decay=8), 300, 1400), 0.05, 0.25)
	for k in range(3):
		add(out, bandpass(noise(0.07, rng, decay=30), 700, 3000), 0.35 + k * 0.14 + rng.uniform(0, 0.04), 0.4)
	return out


def s_sig_warn(rng):
	"""Aviso de assinatura de chefe (o desenho apareceu no chão): gongo grave batido + trompa curta que sobe."""
	out = zeros(1.2)
	f = rng.uniform(150, 170)
	add(out, tone(1.2, f, f * 0.97, decay=2.6, attack=0.002, harm=[(2.41, 0.4), (3.9, 0.18), (5.2, 0.07)]), 0.0, 0.8)
	add(out, lowpass(noise(0.06, rng, decay=60, attack=0.0005), 2200), 0.0, 0.5)
	horn = lowpass(tone(0.55, f * 1.5, f * 2.0, kind="saw", decay=1.5, attack=0.06), 1400)
	add(out, swell(horn, 0.3), 0.08, 0.45)
	return out


def s_drum_tear(rng):
	"""Tambor rasgado (canal do Rufar quebrado): última batida oca, a pele rasgando e o aro chacoalhando."""
	out = zeros(1.1)
	_drum_hit(out, rng, rng.uniform(62, 72), 0.0, 0.9, ring=0.35)
	rip = bandpass(noise(0.45, rng, decay=4.0, attack=0.004), 500, 3200)
	rate = rng.uniform(55, 75)
	add(out, [x * (0.35 + 0.65 * abs(math.sin(i / SR * math.pi * rate))) for i, x in enumerate(lowpass(rip, 3200, 700))], 0.06, 0.8)
	for k in range(4):
		add(out, bandpass(noise(0.05, rng, decay=50), 1500, 5000), 0.45 + k * 0.09 + rng.uniform(0, 0.03), 0.25)
	return out


def _buzz(dur, f, rng, vib=7.0):
	"""Zumbido de asa: dente-de-serra grave com batida rápida (a asa) e vibrato lento."""
	n = n_of(dur)
	out, ph = [], 0.0
	beat = rng.uniform(170, 210)
	for i in range(n):
		t = i / SR
		u = i / n
		ph += 2 * math.pi * f * (1 + 0.04 * math.sin(2 * math.pi * vib * t)) / SR
		v = sum(math.sin(ph * k) / k for k in range(1, 7)) * 0.6
		v *= 0.55 + 0.45 * abs(math.sin(math.pi * beat * t))
		out.append(v * min(1.0, u / 0.12) * min(1.0, (1 - u) / 0.25))
	return bandpass(out, 160, 3200)


def s_wasp_buzz(rng):
	"""Vespa avistando você (Mata dos Zumbidos): zumbido que chega perto e sobe de tom."""
	dur = rng.uniform(0.6, 0.8)
	f = rng.uniform(210, 250)
	out = _buzz(dur, f, rng)
	up = _buzz(0.25, f * 1.35, rng, vib=12.0)
	add(out, up, dur - 0.3, 0.6)
	return out


def s_wasp_die(rng):
	"""Vespa caindo: o zumbido despenca de tom e para com um estalinho."""
	out = zeros(0.55)
	n = n_of(0.45)
	ph, buzz = 0.0, []
	f0 = rng.uniform(230, 260)
	for i in range(n):
		u = i / n
		f = f0 * 0.35 ** u
		ph += 2 * math.pi * f / SR
		buzz.append(sum(math.sin(ph * k) / k for k in range(1, 6)) * 0.6 * (0.55 + 0.45 * abs(math.sin(math.pi * 190 * i / SR))) * (1 - u))
	add(out, bandpass(buzz, 120, 2800), 0.0, 0.9)
	add(out, highpass(noise(0.015, rng, decay=160), 2500), 0.45, 0.5)
	return out


def s_bear_growl(rng):
	"""Urso (Mata dos Zumbidos): rosnado grave e áspero, com o bafo por cima."""
	dur = rng.uniform(0.8, 1.0)
	f = rng.uniform(85, 100)
	body = tone(dur, f, f * 0.85, kind="saw", decay=1.5, attack=0.06)
	rough = lowpass(noise(dur, rng, decay=1.2, attack=0.05), 420)
	rate = rng.uniform(28, 34)
	out = [a + 0.8 * r * (0.5 + 0.5 * math.sin(i / SR * 2 * math.pi * rate)) for i, (a, r) in enumerate(zip(body, rough))]
	add(out, bandpass(noise(dur, rng, decay=2.0, attack=0.04), 600, 2000), 0.0, 0.15)
	return swell(lowpass(out, 1500), 0.3)


def s_bear_roar(rng):
	"""Rugido da Ursa-Mãe (lentidão em área): abre grave, cresce e rasga, com o peito ressoando."""
	dur = rng.uniform(1.3, 1.5)
	n = n_of(dur)
	lo = rng.uniform(95, 110)
	out, ph = [], 0.0
	for i in range(n):
		u = i / n
		f = lo * (1.5 ** (u / 0.3) if u < 0.3 else 1.5 * 0.7 ** ((u - 0.3) / 0.7))
		ph += 2 * math.pi * f / SR
		v = math.sin(ph) + 0.6 * math.sin(2 * ph) + 0.35 * math.sin(3 * ph) + 0.15 * math.sin(5 * ph)
		out.append(v * min(1.0, u / 0.08) * min(1.0, (1 - u) / 0.35))
	rasp = lowpass(noise(dur, rng, decay=0.5, attack=0.08), 900)
	out = [a + 0.9 * r * abs(a) for a, r in zip(out, rasp)]
	add(out, tone(dur, 48, 40, decay=1.5, harm=[(1.5, 0.3)]), 0.0, 0.5)
	return lowpass(out, 2400)


def s_hive_crack(rng):
	"""Colmeia gigante caindo: papel da colmeia rachando, o miolo de cera desabando e um último zumbido que some."""
	out = zeros(1.4)
	for _ in range(12):
		add(out, bandpass(noise(0.05, rng, decay=60), 900, 4500), rng.uniform(0.0, 0.5), rng.uniform(0.3, 0.6))
	add(out, tone(0.6, 75, 38, decay=5), 0.35, 0.8)
	add(out, lowpass(noise(0.3, rng, decay=10, attack=0.002), 900), 0.35, 0.7)
	add(out, _buzz(0.8, rng.uniform(200, 230), rng), 0.5, 0.35)
	return out


def s_ui_open(rng):
	return tone(0.09, 520, 820, decay=30, attack=0.002)


def s_ui_close(rng):
	return tone(0.09, 820, 520, decay=30, attack=0.002)


# ---------------------------------------------------------------- impactos por alvo (plano de combate 2026-11-23, C3d)
# Curtos (<= 0,3 s) e secos: tocam em cada alvo atingido, por cima do som da skill/golpe.
def s_hit_blunt(rng):
	"""Maça/cetro/cajado/punho: baque grave + estalo de madeira/metal abafado."""
	out = zeros(0.26)
	f = rng.uniform(85, 110)
	add(out, tone(0.22, f, f * 0.55, decay=18), 0, 1.0)
	add(out, lowpass(noise(0.08, rng, decay=40), 1800), 0, 0.7)
	add(out, bandpass(noise(0.03, rng, decay=120), 900, 3000), 0.004, 0.35)
	return out


def s_hit_chop(rng):
	"""Machado: corte pesado (ruído médio rasgado) + baque."""
	out = zeros(0.28)
	add(out, bandpass(noise(0.12, rng, decay=22), 500, 4200), 0, 0.9)
	add(out, tone(0.2, rng.uniform(120, 150), 60, decay=16), 0.006, 0.8)
	add(out, highpass(noise(0.02, rng, decay=160), 3500), 0, 0.4)
	return out


def s_hit_pierce(rng):
	"""Flecha/bala/lança: estalo agudo curto + batida seca."""
	out = zeros(0.2)
	add(out, highpass(noise(0.03, rng, decay=140), 2500), 0, 0.8)
	add(out, tone(0.12, rng.uniform(190, 240), 110, decay=30), 0.003, 0.7)
	add(out, bandpass(noise(0.06, rng, decay=55), 700, 2400), 0.004, 0.4)
	return out


def s_impact_fire(rng):
	out = zeros(0.3)
	add(out, lowpass(noise(0.28, rng, decay=12, attack=0.004), 2600, 700), 0, 1.0)
	add(out, tone(0.18, 140, 70, decay=20), 0, 0.5)
	for _ in range(4):
		add(out, highpass(noise(0.01, rng, decay=300), 3000), rng.uniform(0.02, 0.2), rng.uniform(0.2, 0.4))
	return out


def s_impact_ice(rng):
	out = zeros(0.3)
	add(out, highpass(noise(0.05, rng, decay=70), 3000), 0, 0.7)
	for _ in range(4):
		add(out, tone(0.22, rng.uniform(2600, 4800), decay=rng.uniform(16, 24)), rng.uniform(0, 0.05), rng.uniform(0.2, 0.35))
	add(out, tone(0.1, 180, 120, decay=30), 0, 0.4)
	return out


def s_impact_lightning(rng):
	out = zeros(0.25)
	nz = noise(0.2, rng, decay=16)
	gate = [1.0 if (i // n_of(0.006)) % 2 == 0 or rng.random() < 0.3 else 0.1 for i in range(len(nz))]
	add(out, highpass([a * b for a, b in zip(nz, gate)], 1200), 0, 1.0)
	add(out, tone(0.12, 110, 60, decay=26), 0, 0.5)
	return out


def s_impact_holy(rng):
	out = zeros(0.32)
	r = rng.choice([7, 9, 12])
	add(out, bell(0.3, NOTE(r), decay=11), 0, 0.5)
	add(out, bell(0.3, NOTE(r + 7), decay=13), 0.01, 0.3)
	add(out, tone(0.1, 160, 100, decay=30), 0, 0.5)
	return out


def s_impact_shadow(rng):
	out = zeros(0.3)
	a = rng.uniform(150, 190)
	add(out, lowpass(tone(0.28, a, a * 0.5, kind="saw", decay=10, attack=0.006), 800), 0, 0.8)
	add(out, lowpass(noise(0.2, rng, decay=14), 900), 0, 0.5)
	return out


def s_impact_nature(rng):
	out = zeros(0.28)
	add(out, bandpass(noise(0.16, rng, decay=20), 400, 2600), 0, 0.8)
	for _ in range(3):
		add(out, bandpass(noise(0.03, rng, decay=90), 1200, 4000), rng.uniform(0.0, 0.08), 0.4)
	add(out, tone(0.14, 130, 80, decay=24), 0, 0.5)
	return out


def s_impact_arcane(rng):
	out = zeros(0.28)
	f = rng.uniform(500, 700)
	add(out, tone(0.25, f, f * 0.6, kind="tri", decay=14), 0, 0.6)
	add(out, tone(0.25, f * 1.5, f * 0.9, decay=16), 0.005, 0.3)
	add(out, bandpass(noise(0.08, rng, decay=40), 900, 5000), 0, 0.4)
	return out


def s_whoosh(rng):
	"""Vento da arma ANTES do impacto (pacote V2): cresce e corta seco no fim (o impacto/hit entra em cima)."""
	dur = rng.uniform(0.13, 0.16)
	nz = noise(dur, rng, decay=0.0, attack=0.002)
	body = bandpass(lowpass(nz, 500, 3800), 220, 7000)          # o filtro abre: a lâmina chega perto
	n = len(body)
	env = [(i / n) ** 1.8 * (1.0 if i < n * 0.9 else (n - i) / (n * 0.1)) for i in range(n)]
	out = zeros(dur)
	add(out, [x * a for x, a in zip(body, env)], 0, 1.0)
	add(out, [x * a for x, a in zip(lowpass(noise(dur, rng, decay=0.0), 260), env)], 0, 0.5)     # peso grave
	return out


def s_whoosh_magic(rng):
	"""Magia rápida: sopro aéreo com um brilho que sobe (energia chegando na mão) e corta no impacto."""
	dur = rng.uniform(0.12, 0.15)
	n = n_of(dur)
	nz = bandpass(noise(dur, rng, decay=0.0), 1200, 7000)
	env = [(i / n) ** 1.6 * (1.0 if i < n * 0.88 else (n - i) / (n * 0.12)) for i in range(n)]
	out = zeros(dur)
	add(out, [x * a for x, a in zip(nz, env)], 0, 0.7)
	f = rng.uniform(700, 900)
	sh = tone(dur, f, f * 1.8, kind="sine", decay=0.0, attack=0.02)
	add(out, [x * a for x, a in zip(sh, env)], 0, 0.25)
	return out


# ---------------------------------------------------------------- Ato III parte 1 (O Excesso, WP12)
def _vib(dur, f, rate=5.5, depth=0.012, decay=0.0, attack=0.05, harm=None):
	"""Nota cantada: senoide com vibrato (fase acumulada) e harmônicos leves."""
	out, ph = [], 0.0
	harm = harm or [(2, 0.3), (3, 0.12)]
	for i in range(n_of(dur)):
		t = i / SR
		ph += 2 * math.pi * f * (1 + depth * math.sin(2 * math.pi * rate * t)) / SR
		v = math.sin(ph) + sum(a * math.sin(ph * k) for k, a in harm)
		out.append(v * min(1.0, t / attack) * math.exp(-decay * t))
	return out


def _glass(out, rng, at, n=14, lo=2600, hi=7200, spread=0.45, gain=1.0):
	"""Cacos: estalos agudos que se espalham no tempo e tilintam (sininhos curtos e desafinados)."""
	add(out, highpass(noise(0.03, rng, decay=120, attack=0.0003), 2500), at, 1.0 * gain)
	for _ in range(n):
		t = at + rng.uniform(0.0, 1.0) ** 1.6 * spread
		f = rng.uniform(lo, hi)
		add(out, tone(0.18, f, f * rng.uniform(0.98, 1.01), decay=rng.uniform(18, 40), attack=0.0005), t, rng.uniform(0.15, 0.4) * gain)
		add(out, highpass(noise(0.012, rng, decay=200, attack=0.0002), 3000), t, 0.25 * gain)


def s_bells(rng):
	"""Campanário de Lumeria (L0): três badaladas de sino grande, a 2ª um quarto de tom acima (a cidade desafinou)."""
	out = zeros(4.2)
	f = rng.uniform(196, 208)
	for at, mul in [(0.0, 1.0), (1.25, 2 ** (0.5 / 12)), (2.5, 0.75)]:
		add(out, tone(1.7, f * mul, decay=1.4, attack=0.002, harm=[(2.0, 0.5), (2.4, 0.35), (3.0, 0.2), (4.2, 0.12), (5.4, 0.06)]), at, 0.8)
		add(out, lowpass(noise(0.03, rng, decay=90, attack=0.0004), 3000), at, 0.4)
	return lowpass(out, 5000)


def s_festim_bell(rng):
	"""Sineta do Mestre de Cerimônias (aura do Festim): duas batidas leves de sineta de mão."""
	out = zeros(0.8)
	f = rng.uniform(1250, 1400)
	add(out, bell(0.6, f, decay=7), 0.0, 0.6)
	add(out, bell(0.5, f * 1.06, decay=8), 0.16, 0.45)
	return out


def s_hound_bells(rng):
	"""Guizos dos Galgos de Seda: chacoalhar de guizos de coleira que correm (sininhos fechados)."""
	out = zeros(0.6)
	for k in range(rng.randint(7, 10)):
		t = k * rng.uniform(0.045, 0.06) + rng.uniform(0, 0.015)
		f = rng.uniform(2900, 4300)
		add(out, tone(0.12, f, decay=35, attack=0.0008, harm=[(1.5, 0.4), (2.2, 0.2)]), t, rng.uniform(0.3, 0.55))
		add(out, bandpass(noise(0.02, rng, decay=150), 3000, 8000), t, 0.25)
	return out


def s_fan_open(rng):
	"""Leque-lâmina abrindo (Salto Leque): as varetas de aço estalam em série e o fio canta no fim."""
	out = zeros(0.6)
	n = rng.randint(6, 8)
	for k in range(n):
		add(out, bandpass(noise(0.015, rng, decay=200, attack=0.0002), 1800 + k * 250, 7000), k * 0.022, 0.6)
	f = rng.uniform(2300, 2600)
	add(out, tone(0.4, f, f * 1.02, decay=9, attack=0.002, harm=[(2.7, 0.3), (4.1, 0.1)]), n * 0.022, 0.35)
	add(out, highpass(noise(0.18, rng, decay=18), 4000), n * 0.022, 0.25)
	return out


def s_shrill_note(rng):
	"""Nota aguda do Coro Ferido: soprano estridente, curta, um pouco acima do tom e com vibrato nervoso."""
	f = rng.uniform(1240, 1400)
	out = zeros(0.55)
	add(out, _vib(0.5, f, rate=8.0, depth=0.02, decay=4.0, attack=0.02, harm=[(2, 0.35), (3, 0.25), (4, 0.1)]), 0.0, 0.7)
	add(out, _vib(0.45, f * 1.03, rate=7.0, depth=0.02, decay=5.0, attack=0.03), 0.02, 0.3)
	return highpass(out, 500)


def s_mirror_crack(rng):
	"""Espelho rachando (Condessa: o espelho da cobertura racha): rangido do vidro, a rachadura correndo e os cacos."""
	out = zeros(1.1)
	add(out, bandpass(tone(0.25, rng.uniform(900, 1100), rng.uniform(1500, 1800), kind="saw", decay=6, attack=0.05), 800, 3000), 0.0, 0.25)
	for k in range(6):
		add(out, highpass(noise(0.01, rng, decay=250, attack=0.0002), 2000), 0.2 + k * rng.uniform(0.02, 0.04), 0.6)
	_glass(out, rng, 0.38, n=16)
	return out


def s_mirror_hum(rng):
	"""Espelhos de Pé subindo (Olhar da Condessa): dedo molhado na borda da taça, um acorde de vidro que cresce."""
	out = zeros(1.5)
	f = rng.uniform(820, 900)
	for mul, g in [(1.0, 0.5), (1.5, 0.3), (2.01, 0.2)]:
		add(out, swell(_vib(1.4, f * mul, rate=3.0, depth=0.004, attack=0.3, harm=[(2, 0.1)]), 0.75), 0.0, g)
	return out


def s_mirror_flash(rng):
	"""Lampejo do espelho (o Olhar bate): brilho de vidro que sobe rápido e some."""
	out = zeros(0.7)
	add(out, tone(0.5, 1800, 4200, decay=6, attack=0.01), 0.0, 0.3)
	for _ in range(8):
		add(out, tone(0.25, rng.uniform(3000, 6500), decay=14), rng.uniform(0.05, 0.3), rng.uniform(0.12, 0.25))
	add(out, highpass(noise(0.25, rng, decay=12), 5000), 0.05, 0.2)
	return out


def s_smoke_hiss(rng):
	"""Fumo Doce do Incensário: sopro de brasa que chia baixo e a corrente balançando."""
	out = zeros(1.0)
	add(out, swell(bandpass(noise(0.95, rng, decay=1.2, attack=0.08), 1500, 6500), 0.35), 0.0, 0.7)
	for k in range(2):
		add(out, bandpass(noise(0.02, rng, decay=120), 2500, 6000), 0.1 + k * 0.35 + rng.uniform(0, 0.05), 0.25)
	return out


def s_goblet_break(rng):
	"""Taça quebrando (Folião/Varo atira a taça): o vidro estoura e o vinho respinga."""
	out = zeros(0.9)
	_glass(out, rng, 0.0, n=12, lo=2200, hi=6000, spread=0.3)
	for _ in range(8):
		add(out, lowpass(noise(0.03, rng, decay=60), 1400), rng.uniform(0.08, 0.35), rng.uniform(0.2, 0.4))
	return out


def s_thirst_sigh(rng):
	"""Suspiro da Velada (aura da Matriarca e marca do Eco): respiração rouca que sobe e um sussurro de dois tons."""
	out = zeros(1.2)
	add(out, swell(bandpass(noise(1.1, rng, decay=0.5, attack=0.1), 400, 2400), 0.45), 0.0, 0.7)
	f = rng.uniform(300, 340)
	add(out, swell(lowpass(_vib(1.0, f, rate=4.0, depth=0.01, attack=0.2, harm=[(2, 0.2)]), 900), 0.5), 0.1, 0.2)
	add(out, swell(lowpass(_vib(0.9, f * 1.06, rate=4.5, depth=0.01, attack=0.2), 900), 0.5), 0.2, 0.15)
	return out


def s_thirst_drain(rng):
	"""Sede bebendo (a marca estoura): goles graves e úmidos puxados para baixo."""
	out = zeros(0.8)
	for k in range(3):
		f = rng.uniform(180, 230)
		add(out, lowpass(tone(0.18, f, f * 0.55, decay=14, attack=0.005), 800), k * 0.17, 0.6)
		add(out, bandpass(noise(0.08, rng, decay=30), 300, 1500), k * 0.17, 0.35)
	return out


def s_press_creak(rng):
	"""Prensa da Vindima (aviso): o fuso de madeira rangendo ao baixar."""
	out = zeros(1.2)
	rate = rng.uniform(28, 40)
	cr = bandpass(noise(1.1, rng, decay=0.8, attack=0.05), 300, 2000)
	add(out, [x * (0.2 + 0.8 * max(0.0, math.sin(i / SR * math.pi * rate)) ** 6) for i, x in enumerate(cr)], 0.0, 0.9)
	add(out, lowpass(tone(1.1, 110, 85, kind="saw", decay=1.2, attack=0.1), 500), 0.0, 0.3)
	return out


def s_press_slam(rng):
	"""Prensa caindo: tora de madeira batendo e o mosto esguichando."""
	out = zeros(1.0)
	add(out, tone(0.5, 90, 45, decay=9), 0.0, 0.9)
	add(out, lowpass(noise(0.08, rng, decay=40, attack=0.0005), 1800), 0.0, 0.7)
	for _ in range(10):
		add(out, lowpass(noise(0.04, rng, decay=45), 1600), rng.uniform(0.05, 0.5), rng.uniform(0.2, 0.4))
	return out


def s_gulp(rng):
	"""Banquete do Varo (aviso): três goles fundos de quem bebe direto do barril."""
	out = zeros(1.0)
	for k in range(3):
		f = rng.uniform(140, 170)
		add(out, lowpass(tone(0.16, f * 1.3, f, decay=16, attack=0.01), 700), 0.05 + k * 0.28, 0.8)
		add(out, bandpass(noise(0.06, rng, decay=40), 200, 900), 0.08 + k * 0.28, 0.4)
	return out


def s_toast_clink(rng):
	"""Brinde (o Banquete fecha): duas taças batendo e o tilintar que fica."""
	out = zeros(1.0)
	f = rng.uniform(2100, 2400)
	add(out, bell(0.9, f, decay=4.5), 0.0, 0.5)
	add(out, bell(0.9, f * 1.13, decay=4.5), 0.004, 0.4)
	add(out, highpass(noise(0.01, rng, decay=300), 3000), 0.0, 0.5)
	return out


def s_aria(rng):
	"""Ária da Prima-Donna (aviso): soprano que sobe em três degraus, um para cada anel."""
	out = zeros(1.6)
	f = rng.uniform(620, 680)
	for k, mul in enumerate([1.0, 1.26, 1.5]):
		add(out, _vib(0.6, f * mul, rate=5.5, depth=0.015, decay=1.5, attack=0.06, harm=[(2, 0.25), (3, 0.08)]), k * 0.42, 0.55)
	return lowpass(out, 5000)


def s_canon(rng):
	"""Cânone da Regente (aviso): a mesma frase cantada três vezes, uma voz entrando atrás da outra."""
	out = zeros(1.8)
	f = rng.uniform(440, 480)
	for at, octv in [(0.0, 1.0), (0.3, 1.5), (0.6, 2.0)]:
		for k, mul in enumerate([1.0, 1.125, 1.26, 1.0]):
			add(out, _vib(0.3, f * mul * octv, rate=5.0, depth=0.01, decay=3.0, attack=0.03), at + k * 0.26, 0.35)
	return lowpass(out, 5000)


def s_cortege_horn(rng):
	"""Cortejo da Anfitriã (aviso): fanfarra de metais que sobe e desafina na última nota, com caixa rufando."""
	out = zeros(1.6)
	f = rng.uniform(290, 310)
	for k, mul in enumerate([1.0, 1.335, 1.5, 2.0 * 2 ** (-0.6 / 12)]):
		add(out, lowpass(tone(0.36 if k < 3 else 0.7, f * mul, kind="saw", decay=2.0, attack=0.02), 2200), k * 0.22, 0.45)
	for k in range(18):
		add(out, bandpass(noise(0.03, rng, decay=90), 1500, 6000), k * 0.05, 0.18)
	return out


def s_cortege_march(rng):
	"""Cortejo passando (as faixas batem): passos de marcha pesados, bumbo e guizos."""
	out = zeros(1.2)
	for k in range(4):
		_drum_hit(out, rng, rng.uniform(70, 80), k * 0.24, 0.6, ring=0.25)
		add(out, bandpass(noise(0.05, rng, decay=40), 200, 1200), k * 0.24, 0.4)
	for _ in range(10):
		add(out, tone(0.1, rng.uniform(3000, 4200), decay=35), rng.uniform(0.0, 1.0), 0.15)
	return out


# ---------------------------------------------------------------- Ato IV (O Enxame Vivo, WP12, GDD ato4 §10.2)
# "o campo que respira": zumbido grave, estalos de quitina, chiado úmido. O enxame nunca fala.
def _clicks(out, rng, at, n, spread, lo=1800, hi=6500, gain=0.6):
	"""Rajada de estalos secos (quitina batendo): n cliques curtíssimos espalhados em `spread` s."""
	for _ in range(n):
		add(out, bandpass(noise(0.012, rng, decay=320, attack=0.0003), lo, hi), at + rng.uniform(0, spread), gain * rng.uniform(0.6, 1.0))


def _squelch(out, rng, at, dur=0.12, gain=0.6, lo=180, hi=1300):
	"""Chape úmido: ruído grave com o tom caindo (a carne cedendo)."""
	add(out, lowpass(bandpass(noise(dur, rng, decay=18, attack=0.002), lo, hi), hi, lo * 1.5), at, gain)
	f = rng.uniform(110, 160)
	add(out, lowpass(tone(dur, f * 1.6, f * 0.7, decay=20, attack=0.003), 600), at, gain * 0.6)


def _bubbles(out, rng, at, dur, n, lo=180, hi=700, gain=0.35):
	"""Bolhas estourando: tons curtos que sobem."""
	for _ in range(n):
		f = rng.uniform(lo, hi)
		add(out, lowpass(tone(0.07, f, f * 1.9, decay=35, attack=0.004), 1800), at + rng.uniform(0, dur), gain * rng.uniform(0.5, 1.0))


def s_chitin_click(rng):
	"""Enxame entrando em luta: mandíbulas e placas de quitina estalando em duas rajadas."""
	out = zeros(0.55)
	_clicks(out, rng, 0.0, 9, 0.16)
	_clicks(out, rng, 0.24, 7, 0.14, lo=1400, hi=5200, gain=0.5)
	add(out, lowpass(tone(0.3, rng.uniform(140, 170), decay=12, attack=0.01), 500), 0.0, 0.25)
	return out


def s_swarm_hiss(rng):
	"""Enxame lançando skill: chiado úmido que sobe com estalos de mandíbula por cima."""
	out = zeros(0.6)
	add(out, swell(bandpass(noise(0.55, rng, decay=2.5, attack=0.04), 900, 5200), 0.3), 0.0, 0.8)
	add(out, swell(bandpass(noise(0.5, rng, decay=3, attack=0.03), 250, 900), 0.3), 0.02, 0.35)
	_clicks(out, rng, 0.05, 5, 0.3, gain=0.35)
	return out


def s_wet_squash(rng):
	"""Enxame morrendo: a carapaça racha e a carne esmaga, úmida, com o último estalo."""
	out = zeros(0.7)
	_clicks(out, rng, 0.0, 6, 0.05, lo=1500, hi=5000, gain=0.7)
	_squelch(out, rng, 0.03, dur=0.22, gain=0.9)
	_squelch(out, rng, 0.2, dur=0.14, gain=0.5)
	add(out, tone(0.3, 80, 45, decay=10), 0.02, 0.5)
	return out


def s_synapse_hum(rng):
	"""Elo da Sinapse (laço enquanto liga o bando): zumbido baixo de coral, duas notas batendo devagar."""
	out = zeros(1.4)
	f = rng.uniform(96, 104)
	add(out, swell(lowpass(_buzz(1.35, f, rng, vib=3.0), 700), 0.5), 0.0, 0.7)
	add(out, swell(lowpass(_vib(1.3, f * 1.5 * 1.006, rate=0.8, depth=0.004, attack=0.25, harm=[(2, 0.3)]), 600), 0.5), 0.03, 0.35)
	return out


def s_synapse_silence(rng):
	"""Sinapse morrendo (o som do ferino, "agora!"): o zumbido corta de uma vez e sobra um estalo seco no silêncio."""
	out = zeros(0.8)
	f = rng.uniform(96, 104)
	hum = lowpass(_buzz(0.3, f * 1.1, rng, vib=3.0), 900)
	cut = n_of(0.22)
	hum = [x if i < cut else 0.0 for i, x in enumerate(hum)]        # corta seco, sem cauda
	add(out, hum, 0.0, 0.8)
	add(out, highpass(noise(0.01, rng, decay=500, attack=0.0002), 1500), 0.42, 0.9)
	add(out, tone(0.08, 1900, 900, decay=60, attack=0.0005), 0.42, 0.3)
	return out


def s_node_heartbeat(rng):
	"""Nó da colmeia vivo (laço): coração lento, "tum-tum" grave e abafado, como debaixo da terra."""
	out = zeros(1.0)
	f = rng.uniform(48, 54)
	for at, g in [(0.0, 0.9), (0.24, 0.6)]:
		add(out, lowpass(tone(0.4, f * 1.4, f, decay=9, attack=0.006, harm=[(2, 0.25)]), 260), at, g)
		add(out, lowpass(noise(0.08, rng, decay=40, attack=0.004), 300), at, g * 0.25)
	return out


def s_node_burst(rng):
	"""Nó da colmeia caindo: a bolsa estoura molhada, o tronco racha e o líquido escorre."""
	out = zeros(1.1)
	add(out, tone(0.5, 90, 38, decay=8), 0.0, 0.9)
	_squelch(out, rng, 0.0, dur=0.3, gain=1.0, lo=150, hi=1600)
	_clicks(out, rng, 0.02, 10, 0.2, lo=1200, hi=4500, gain=0.5)
	for _ in range(9):
		add(out, lowpass(noise(0.05, rng, decay=40), 1000), rng.uniform(0.25, 0.9), rng.uniform(0.12, 0.3))
	return out


def s_node_sigh(rng):
	"""A biomassa terminou de recuar: suspiro curto do chão soltando o ar, que cai e some."""
	out = zeros(0.9)
	add(out, swell(lowpass(bandpass(noise(0.85, rng, decay=1.5, attack=0.05), 200, 1600), 1600, 300), 0.25), 0.0, 0.8)
	add(out, swell(lowpass(tone(0.8, rng.uniform(130, 150), 80, kind="tri", decay=2.0, attack=0.05), 400), 0.3), 0.0, 0.3)
	return out


def s_creep_step(rng):
	"""Passo em cima da biomassa: chape úmido e grudento, a sola descolando."""
	out = zeros(0.3)
	_squelch(out, rng, 0.0, dur=0.09, gain=0.8, lo=220, hi=1400)
	add(out, bandpass(noise(0.07, rng, decay=35, attack=0.01), 1200, 3800), 0.09, 0.25)      # descolando
	return out


def s_creep_hiss(rng):
	"""Devorar pegou (uma vez ao pisar): o chão chia e borbulha em volta do pé."""
	out = zeros(0.6)
	add(out, swell(bandpass(noise(0.55, rng, decay=3.5, attack=0.02), 1200, 6000), 0.2), 0.0, 0.6)
	_bubbles(out, rng, 0.02, 0.43, 6, lo=250, hi=500, gain=0.3)
	return out


def s_root_rise(rng):
	"""Raiz Que Sobe (aviso da Debulhadora): a terra trinca e raízes rangem subindo por baixo."""
	out = zeros(1.2)
	add(out, lowpass(noise(1.1, rng, decay=1.2, attack=0.15), 220), 0.0, 0.8)
	rate = rng.uniform(18, 26)
	cr = bandpass(noise(0.9, rng, decay=1.5, attack=0.1), 350, 1800)
	add(out, [x * max(0.0, math.sin(i / SR * math.pi * rate)) ** 4 for i, x in enumerate(cr)], 0.2, 0.7)
	_clicks(out, rng, 0.3, 8, 0.7, lo=900, hi=3000, gain=0.35)
	return out


def s_root_burst(rng):
	"""Raízes rompendo o chão (impacto da Raiz Que Sobe / Maré Viva): terra estourando e o estalo das raízes."""
	out = zeros(0.9)
	add(out, tone(0.45, 85, 40, decay=8), 0.0, 0.8)
	add(out, lowpass(noise(0.25, rng, decay=12, attack=0.001), 1400), 0.0, 0.7)
	_clicks(out, rng, 0.0, 10, 0.18, lo=700, hi=3500, gain=0.6)
	for _ in range(8):
		add(out, lowpass(noise(0.04, rng, decay=50), 900), rng.uniform(0.15, 0.7), rng.uniform(0.15, 0.3))
	return out


def s_egg_hatch(rng):
	"""Eclosão (Avó-Casulo): cascas de ovo rachando em série e o úmido de quem sai de dentro."""
	out = zeros(1.0)
	for k in range(4):
		at = k * 0.18 + rng.uniform(0, 0.05)
		_clicks(out, rng, at, 5, 0.04, lo=1600, hi=5500, gain=0.6)
		_squelch(out, rng, at + 0.04, dur=0.08, gain=0.35, lo=250, hi=1500)
	add(out, swell(bandpass(noise(0.4, rng, decay=4, attack=0.05), 1500, 5000), 0.3), 0.55, 0.3)
	return out


def s_heavy_egg(rng):
	"""Ovo Pesado (aviso da Rainha-Ninhada): o ovo enorme sai com um gemido grave e balança antes de cair."""
	out = zeros(1.2)
	add(out, swell(lowpass(_vib(1.1, rng.uniform(70, 80), rate=2.5, depth=0.03, attack=0.1, harm=[(2, 0.4), (3, 0.15)]), 500), 0.4), 0.0, 0.8)
	add(out, swell(bandpass(noise(1.0, rng, decay=1.2, attack=0.1), 200, 900), 0.4), 0.05, 0.35)
	return out


def s_egg_slam(rng):
	"""Ovo Pesado caindo: baque oco e a casca grossa estourando úmida."""
	out = zeros(0.9)
	add(out, tone(0.5, 70, 35, decay=7, harm=[(1.5, 0.3)]), 0.0, 1.0)
	add(out, lowpass(noise(0.1, rng, decay=30, attack=0.0005), 1200), 0.0, 0.7)
	_clicks(out, rng, 0.02, 9, 0.12, lo=1200, hi=4500, gain=0.55)
	_squelch(out, rng, 0.05, dur=0.25, gain=0.7)
	return out


def s_acid_tide(rng):
	"""Maré Ácida (aviso da Válvula-Mor): o poço enche borbulhando e a onda de ácido vem subindo."""
	out = zeros(1.4)
	add(out, swell(lowpass(noise(1.35, rng, decay=0.6, attack=0.3), 300, 1400), 0.75), 0.0, 0.8)
	_bubbles(out, rng, 0.0, 1.2, 22)
	add(out, swell(bandpass(noise(1.2, rng, decay=0.8, attack=0.2), 2000, 6000), 0.8), 0.1, 0.2)
	return out


def s_acid_splash(rng):
	"""Ácido batendo (impacto da Maré Ácida / fim do Digerir): espirro grosso que chia ao cair."""
	out = zeros(1.0)
	add(out, lowpass(noise(0.2, rng, decay=10, attack=0.002), 1800), 0.0, 0.9)
	add(out, swell(bandpass(noise(0.8, rng, decay=2.5, attack=0.05), 2500, 7000), 0.15), 0.1, 0.45)
	_bubbles(out, rng, 0.1, 0.7, 14, gain=0.25)
	return out


def s_digest(rng):
	"""Digerir (aviso do canal da Válvula-Mor): ronco de estômago enorme, borbulha grave que demora."""
	out = zeros(1.5)
	f = rng.uniform(55, 65)
	add(out, swell(lowpass(_vib(1.4, f, rate=1.6, depth=0.08, attack=0.1, harm=[(2, 0.5), (3, 0.2)]), 400), 0.5), 0.0, 0.8)
	_bubbles(out, rng, 0.1, 1.2, 12, lo=90, hi=300, gain=0.5)
	return out


def s_heart_pulse(rng):
	"""Pulso do Coração (aviso da Mãe-Ninho): batidas que aceleram e o sangue correndo pelas veias do chão."""
	out = zeros(1.4)
	f = rng.uniform(42, 48)
	for k, at in enumerate([0.0, 0.42, 0.72, 0.92]):
		add(out, lowpass(tone(0.4, f * 1.5, f, decay=8, attack=0.005, harm=[(2, 0.3)]), 250), at, 0.6 + 0.12 * k)
	add(out, swell(lowpass(noise(1.3, rng, decay=0.4, attack=0.2), 500, 1800), 0.85), 0.05, 0.35)
	return out


def s_vein_burst(rng):
	"""Veias estourando (impacto do Pulso): batida funda e o chão vivo esguichando em volta."""
	out = zeros(1.0)
	add(out, tone(0.6, 60, 30, decay=6, harm=[(2, 0.3)]), 0.0, 1.0)
	_squelch(out, rng, 0.0, dur=0.3, gain=0.8, lo=150, hi=1400)
	for _ in range(10):
		add(out, lowpass(noise(0.05, rng, decay=45), 1300), rng.uniform(0.05, 0.6), rng.uniform(0.15, 0.3))
	return out


def s_unison_voice(rng):
	"""Uma voz do Uníssono Faminto (um lobo zumbindo): o jogo toca uma por lobo vivo, cada uma numa nota do acorde,
	e sobe o tom até o fim do canal (Sfx.unison_pitch). Quebrar um lobo = o acorde perde uma nota."""
	out = zeros(1.0)
	f = 196.0                                            # sol grave; o acorde sai do pitch_scale
	add(out, swell(lowpass(_buzz(0.98, f, rng, vib=5.0), 1800), 0.5), 0.0, 0.7)
	add(out, swell(lowpass(_vib(0.95, f, rate=5.0, depth=0.006, attack=0.1, harm=[(2, 0.3), (3, 0.12)]), 1500), 0.5), 0.0, 0.5)
	return out


def s_unison_snap(rng):
	"""Uníssono completo (um lobo terminou o canal): o acorde fecha num zumbido agudo que estala no anel."""
	out = zeros(0.9)
	for mul in [1.0, 1.26, 1.5]:
		add(out, lowpass(_buzz(0.45, 392.0 * mul, rng, vib=9.0), 3200), 0.0, 0.35)
	add(out, highpass(noise(0.05, rng, decay=60, attack=0.0005), 2000), 0.42, 0.7)
	add(out, tone(0.4, 110, 55, decay=9), 0.42, 0.6)
	return out


def s_living_tide(rng):
	"""Maré Viva (aviso do Coração do Coro): a biomassa da sala inteira incha, um rugido molhado que cresce."""
	out = zeros(1.6)
	add(out, swell(lowpass(noise(1.55, rng, decay=0.3, attack=0.4), 180, 900), 0.85), 0.0, 0.9)
	add(out, swell(lowpass(tone(1.5, 45, 70, kind="saw", decay=0.4, attack=0.3), 300), 0.85), 0.0, 0.5)
	for k in range(5):
		_squelch(out, rng, 0.2 + k * 0.25, dur=0.1, gain=0.25)
	return out


def s_stake_hammer(rng):
	"""Vida do Forte (S0): maço de madeira cravando estaca da Trincheira, duas pancadas ocas."""
	out = zeros(0.8)
	for at in (0.0, 0.42):
		f = rng.uniform(170, 200)
		add(out, lowpass(tone(0.18, f, f * 0.8, decay=26, attack=0.001, harm=[(2.3, 0.3)]), 1500), at, 0.8)
		add(out, bandpass(noise(0.04, rng, decay=80, attack=0.0005), 500, 2500), at, 0.5)
	return out


def s_cart_creak(rng):
	"""Carroça de sementes do Forte: eixo de madeira rangendo e as rodas batendo na terra."""
	out = zeros(1.0)
	rate = rng.uniform(5, 7)
	cr = bandpass(noise(0.95, rng, decay=0.5, attack=0.1), 500, 2600)
	add(out, [x * max(0.0, math.sin(i / SR * math.pi * rate)) ** 8 for i, x in enumerate(cr)], 0.0, 0.8)
	for k in range(3):
		add(out, lowpass(noise(0.05, rng, decay=40), 500), 0.1 + k * 0.3, 0.3)
	return out


def s_alarm_bell(rng):
	"""Sino de alarme do Forte (leva no mapa): badaladas rápidas e secas de ferro."""
	out = zeros(1.6)
	f = rng.uniform(520, 560)
	for k in range(5):
		add(out, bell(0.9, f, decay=5.0), k * 0.24, 0.55)
		add(out, highpass(noise(0.01, rng, decay=300), 2000), k * 0.24, 0.3)
	return out


# ---- Ato V (O Tributo, WP12, GDD ato5 §10.2): altar, tambor e trompa do Tributo, cão de brasa, grito do Votivo
def s_altar_break(rng):
	"""Altar do Tributo quebrado: sino de bronze rachado (parciais desafinados que batem), estalo do metal e cascalho."""
	out = zeros(2.2)
	f = rng.uniform(210, 235)
	# sino rachado: dois tons quase iguais batendo + parciais fora do lugar (o "rachado" é o batimento e a queda rápida)
	add(out, tone(2.1, f, f * 0.985, decay=2.2, attack=0.002, harm=[(2.03, 0.3), (2.71, 0.25), (4.9, 0.1)]), 0.0, 0.5)
	add(out, tone(2.1, f * 1.018, f * 1.0, decay=2.6, attack=0.002, harm=[(3.17, 0.18)]), 0.0, 0.4)
	add(out, highpass(noise(0.05, rng, decay=60, attack=0.0003), 1800), 0.0, 0.9)     # estalo do bronze
	for k in range(5):                                                                 # a rachadura correndo
		add(out, bandpass(noise(0.012, rng, decay=220, attack=0.0002), 1200, 5000), 0.06 + k * rng.uniform(0.02, 0.05), 0.5)
	for _ in range(14):                                                                # cascalho caindo
		add(out, lowpass(noise(0.03, rng, decay=90), 1400), 0.25 + rng.random() * 0.9, rng.uniform(0.1, 0.3))
	return lowpass(out, 6000)


def s_tribute_drum(rng):
	"""Limiar do Tributo (25/50/75): tambor de guerra LONGE, abafado e com eco (o jogo sobe o tom a cada limiar)."""
	out = zeros(2.4)
	f = rng.uniform(52, 60)
	for at, g in ((0.0, 0.8), (0.34, 0.9), (0.68, 1.0)):
		_drum_hit(out, rng, f, at, g, ring=1.0)
	dry = list(out)
	for d, g in ((0.29, 0.35), (0.61, 0.2), (0.97, 0.1)):                             # eco do vale
		add(out, lowpass(dry, 500), d, g)
	return lowpass(out, 900)


def s_tribute_horn(rng):
	"""O 100 do Tributo e a chegada do Arauto: trompa de guerra distante, grave, que sobe uma quinta e segura."""
	out = zeros(3.0)
	f = rng.uniform(98, 108)
	add(out, lowpass(tone(0.9, f * 0.94, f, kind="saw", decay=0.6, attack=0.12), 900), 0.0, 0.55)
	add(out, lowpass(tone(1.9, f * 1.5, f * 1.48, kind="saw", decay=0.9, attack=0.18), 1100), 0.75, 0.6)
	add(out, lowpass(tone(1.9, f * 0.75, decay=0.9, attack=0.25), 400), 0.75, 0.35)     # bordão embaixo
	dry = list(out)
	add(out, lowpass(dry, 600), 0.42, 0.25)                                            # eco longe
	return lowpass(out, 1400)


def s_hound_howl(rng):
	"""Cão de brasa dos Rubros: uivo curto e áspero com chiado de brasa por cima (diferente do lobo atroz)."""
	dur = rng.uniform(1.0, 1.25)
	n = n_of(dur)
	lo = rng.uniform(300, 340)
	hi = lo * rng.uniform(1.35, 1.5)
	out, ph = [], 0.0
	for i in range(n):
		u = i / n
		f = lo * (hi / lo) ** min(1.0, u / 0.3) * (0.8 ** max(0.0, (u - 0.55) / 0.45))
		f *= 1 + 0.03 * math.sin(2 * math.pi * 9.0 * i / SR)
		ph += 2 * math.pi * f / SR
		v = math.sin(ph) + 0.6 * math.sin(2 * ph) + 0.35 * math.sin(3 * ph) + 0.2 * math.sin(4 * ph)
		out.append(v * min(1.0, u / 0.08) * min(1.0, (1 - u) / 0.35))
	rasp = bandpass(noise(dur, rng, decay=0.8), 900, 3500)
	out = [a * 0.6 + 0.25 * r for a, r in zip(out, rasp)]
	for _ in range(10):                                                                # brasa estalando
		add(out, highpass(noise(0.01, rng, decay=300, attack=0.0002), 3000), rng.random() * dur, rng.uniform(0.1, 0.25))
	return lowpass(out, 3200)


def s_votive_cry(rng):
	"""Votivo entrando em luta: brado de guerra rouco ("ha!") de garganta fechada, com o bronze da armadura batendo."""
	out = zeros(0.75)
	f = rng.uniform(120, 150)
	dur = rng.uniform(0.4, 0.55)
	v = tone(dur, f * 1.25, f * 0.85, kind="saw", decay=3.0, attack=0.03)
	v = bandpass(v, 180, 1600)
	grit = bandpass(noise(dur, rng, decay=3.0, attack=0.03), 500, 2200)
	add(out, [a + 0.35 * b for a, b in zip(v, grit)], 0.0, 0.9)
	add(out, bell(0.3, rng.uniform(1300, 1500), decay=14), 0.02, 0.15)                 # placa de bronze
	add(out, highpass(noise(0.02, rng, decay=150), 2500), 0.02, 0.3)
	return out


# Fendas do 60 (E6): rachar e entrar, eco que fala, missão, selo, vitória, Marcas; Mestre das Fendas
def _jade(out, at, notes, gap, gain, decay=3.0):
	"""Brilho de jade: sinos agudos em escada, levemente desafinados (vidro de pedra)."""
	for k, st in enumerate(notes):
		f = NOTE(st)
		add(out, bell(1.2, f, decay=decay), at + k * gap, gain)
		add(out, bell(1.2, f * 1.006, decay=decay), at + k * gap + 0.004, gain * 0.5)


def s_rift_open(rng):
	"""A Fenda rasga: estalo de pedra/vidro, sopro que puxa para dentro (sobe e corta) e um grave que cai."""
	out = zeros(1.8)
	add(out, bandpass(noise(0.25, rng, decay=18, attack=0.001), 400, 3500), 0.0, 0.9)
	for k in range(4):
		add(out, highpass(noise(0.05, rng, decay=60, attack=0.0005), 2000), 0.02 + k * rng.uniform(0.03, 0.06), 0.5)
	add(out, swell(lowpass(noise(1.3, rng, decay=0.5, attack=0.01), 300, 2600), 0.75), 0.15, 0.7)
	add(out, tone(1.5, 110, 46, decay=2.2, attack=0.02), 0.1, 0.6)
	_jade(out, 0.9, [12, 19], 0.08, 0.12, decay=4.0)
	return out


def s_echo_chime(rng):
	"""O eco fala: sinos fantasmas (pentatônica, desafinados) com eco longo de salão."""
	out = zeros(2.4)
	base = rng.choice([0, 2])
	_jade(out, 0.0, [base + 7, base + 12, base + 9, base + 16], 0.17, 0.2, decay=2.2)
	add(out, swell(lowpass(tone(1.8, NOTE(base - 12), decay=0.4, attack=0.3, harm=[(1.5, 0.3)]), 900), 0.5), 0.0, 0.18)
	dry = list(out)
	for d, g in ((0.23, 0.35), (0.47, 0.2), (0.75, 0.1)):
		add(out, lowpass(dry, 2500), d, g)
	return out


def s_rift_quest(rng):
	"""Missão da Fenda cumprida: duas notas de jade que sobem e um brilho curto."""
	out = zeros(1.2)
	_jade(out, 0.0, [7, 14, 19], 0.09, 0.32, decay=4.0)
	add(out, highpass(noise(0.5, rng, decay=7, attack=0.05), 6000), 0.2, 0.08)
	return out


def s_rift_seal(rng):
	"""O selo se quebra: pedra que arrasta (ronco que pulsa), batida no fim e o brilho de jade se abrindo."""
	out = zeros(2.8)
	grind = lowpass(noise(1.4, rng, decay=0.6, attack=0.08), 180, 420)
	grind = [x * (0.6 + 0.4 * math.sin(2 * math.pi * 11 * i / SR)) for i, x in enumerate(grind)]
	add(out, grind, 0.0, 1.6)
	add(out, tone(1.2, 70, 52, decay=3.0, attack=0.05), 0.0, 0.35)
	_drum_hit(out, rng, 55, 1.3, 0.9, ring=0.7)
	_jade(out, 1.35, [0, 7, 12, 16, 19, 24], 0.07, 0.18, decay=2.6)
	add(out, swell(highpass(noise(1.2, rng, decay=1.5, attack=0.1), 5000), 0.3), 1.35, 0.1)
	return out


def s_rift_victory(rng):
	"""O Guardião caiu: acorde de metal que sobe (fundamental, quinta, oitava) e segura, sinos de jade por cima."""
	out = zeros(2.6)
	f = rng.uniform(146, 150)
	for k, (m, at) in enumerate(((1.0, 0.0), (1.5, 0.16), (2.0, 0.32))):
		add(out, lowpass(tone(2.0 - at, f * m, kind="saw", decay=1.3, attack=0.03), 1800), at, 0.28)
	add(out, lowpass(tone(2.2, f * 0.5, decay=1.4, attack=0.05), 400), 0.0, 0.3)
	_drum_hit(out, rng, 60, 0.0, 0.8, ring=0.6)
	_jade(out, 0.45, [12, 16, 19, 24], 0.09, 0.15, decay=2.5)
	return out


def s_rift_marks(rng):
	"""Marcas da Fenda na bolsa: moedas de pedra tilintando e um brilho de jade."""
	out = zeros(1.2)
	for k in range(6):
		at = k * rng.uniform(0.05, 0.09)
		f = rng.uniform(2200, 3400)
		add(out, tone(0.25, f, decay=22, harm=[(2.76, 0.3)]), at, 0.3)
		add(out, highpass(noise(0.02, rng, decay=120, attack=0.0005), 3000), at, 0.3)
	_jade(out, 0.35, [19, 24], 0.08, 0.12, decay=4.5)
	return out


def s_ancestral_buy(rng):
	"""Compra no Mestre das Fendas: moeda que cai e um acorde de jade (a raridade Ancestral)."""
	out = zeros(1.4)
	add(out, tone(0.3, 2600, decay=18, harm=[(2.76, 0.3)]), 0.0, 0.3)
	_jade(out, 0.08, [0, 4, 7, 12], 0.05, 0.22, decay=2.8)
	add(out, swell(lowpass(tone(1.1, NOTE(-12), decay=0.8, attack=0.05), 700), 0.2), 0.08, 0.15)
	return out


def s_ancestral_forge(rng):
	"""Aprimorar a peça Ancestral: duas marteladas na pedra de jade e a escada que sobe."""
	out = zeros(1.5)
	for at, g, f in [(0.0, 0.7, 700.0), (0.17, 1.0, 760.0)]:
		add(out, bell(0.6, f, decay=7.0), at, g * 0.45)
		add(out, lowpass(noise(0.08, rng, decay=40, attack=0.0005), 1800), at, g * 0.6)
	_jade(out, 0.34, [7, 12, 16, 19, 24], 0.06, 0.2, decay=3.0)
	return out


SYNTH = {
	"fish_cast": (s_fish_cast, 2), "fish_bite": (s_fish_bite, 1), "fish_catch": (s_fish_catch, 2),
	"ice": (s_ice, 3), "lightning": (s_lightning, 3), "holy": (s_holy, 3), "shadow": (s_shadow, 2),
	"poison": (s_poison, 3), "nature": (s_nature, 2), "wind": (s_wind, 2), "earth": (s_earth, 2),
	"blood": (s_blood, 3), "lunar": (s_lunar, 2), "summon": (s_summon, 2), "heal": (s_heal, 2),
	"bone": (s_bone, 3), "cast": (s_cast, 3), "dodge": (s_dodge, 3), "crit": (s_crit, 3),
	"hurt": (s_hurt, 2), "bow": (s_bow, 4), "gun": (s_gun, 2), "level_up": (s_level_up, 1), "ult_ready": (s_ult_ready, 1), "dash_ready": (s_dash_ready, 1),
	"quest_accept": (s_quest_accept, 1), "quest_done": (s_quest_done, 1), "recall": (s_recall, 1),
	"recall_done": (s_recall_done, 1), "death": (s_death, 1), "firework": (s_firework, 3), "ui_open": (s_ui_open, 1), "ui_close": (s_ui_close, 1),
	# Ato II (A Horda)
	"war_drum": (s_war_drum, 2), "drum_beat": (s_drum_beat, 3), "net": (s_net, 2), "wolf_howl": (s_wolf_howl, 3),
	"goblin": (s_goblin, 3), "goblin_shriek": (s_goblin_shriek, 2), "naga": (s_naga, 3), "tide": (s_tide, 3),
	"troll_slam": (s_troll_slam, 3), "troll_regen": (s_troll_regen, 3),
	# Monte Kharzun (40-45): lava, forja, correntes, fumaça dos Assassinos, nativos da montanha, pedregulho, estandarte
	"lava_bubble": (s_lava_bubble, 3), "forge_hammer": (s_forge_hammer, 3), "chain_break": (s_chain_break, 2),
	"smoke_vanish": (s_smoke_vanish, 3), "dire_howl": (s_dire_howl, 3), "salamander_hiss": (s_salamander_hiss, 3),
	"salamander_die": (s_salamander_die, 2), "golem_rumble": (s_golem_rumble, 2), "golem_crumble": (s_golem_crumble, 2),
	"boulder": (s_boulder, 3), "banner_plant": (s_banner_plant, 2),
	# refino pronto no ferreiro (design/gdd/forja-e-refino-ui.md)
	"enhance_ok": (s_enhance_ok, 1),
	# assinaturas dos chefes (design/gdd/act2-boss-signatures.md): aviso do desenho no chão e o tambor que rasga
	"sig_warn": (s_sig_warn, 2), "drum_tear": (s_drum_tear, 2),
	# Mata dos Zumbidos (4-8): vespas, ursos e a colmeia
	"wasp_buzz": (s_wasp_buzz, 3), "wasp_die": (s_wasp_die, 2), "bear_growl": (s_bear_growl, 3),
	"bear_roar": (s_bear_roar, 2), "hive_crack": (s_hive_crack, 2),
	# impactos por alvo (plano de combate 2026-11-23, C3d): golpe físico por família de arma, magia por tema
	"hit_blunt": (s_hit_blunt, 3), "hit_chop": (s_hit_chop, 3), "hit_pierce": (s_hit_pierce, 3),
	"impact_fire": (s_impact_fire, 3), "impact_ice": (s_impact_ice, 3), "impact_lightning": (s_impact_lightning, 3),
	"impact_holy": (s_impact_holy, 3), "impact_shadow": (s_impact_shadow, 3), "impact_nature": (s_impact_nature, 3),
	"impact_arcane": (s_impact_arcane, 3),
	# vento antes do impacto das skills rápidas (pacote V2, 2026-11-23)
	"whoosh": (s_whoosh, 3), "whoosh_magic": (s_whoosh_magic, 3),
	# Ato III parte 1 (O Excesso, WP12): sinos de Lumeria, guizos, leques, coro, espelhos, fumo, taças e as 7 assinaturas
	"bells": (s_bells, 2), "festim_bell": (s_festim_bell, 3), "hound_bells": (s_hound_bells, 3), "fan_open": (s_fan_open, 3),
	"shrill_note": (s_shrill_note, 3), "mirror_crack": (s_mirror_crack, 2), "mirror_hum": (s_mirror_hum, 2), "mirror_flash": (s_mirror_flash, 2),
	"smoke_hiss": (s_smoke_hiss, 3), "goblet_break": (s_goblet_break, 3), "thirst_sigh": (s_thirst_sigh, 2), "thirst_drain": (s_thirst_drain, 2),
	"press_creak": (s_press_creak, 2), "press_slam": (s_press_slam, 2), "gulp": (s_gulp, 2), "toast_clink": (s_toast_clink, 2),
	"aria": (s_aria, 2), "canon": (s_canon, 2), "cortege_horn": (s_cortege_horn, 2), "cortege_march": (s_cortege_march, 2),
	# Ato IV (O Enxame Vivo, WP12): quitina, chiado, esmagar; sinapse, nó, biomassa; as 8 assinaturas; vida do Forte
	"chitin_click": (s_chitin_click, 3), "swarm_hiss": (s_swarm_hiss, 3), "wet_squash": (s_wet_squash, 3),
	"synapse_hum": (s_synapse_hum, 2), "synapse_silence": (s_synapse_silence, 2),
	"node_heartbeat": (s_node_heartbeat, 2), "node_burst": (s_node_burst, 2), "node_sigh": (s_node_sigh, 2),
	"creep_step": (s_creep_step, 4), "creep_hiss": (s_creep_hiss, 2),
	"root_rise": (s_root_rise, 2), "root_burst": (s_root_burst, 2), "egg_hatch": (s_egg_hatch, 2), "heavy_egg": (s_heavy_egg, 2),
	"egg_slam": (s_egg_slam, 2), "acid_tide": (s_acid_tide, 2), "acid_splash": (s_acid_splash, 2), "digest": (s_digest, 2),
	"heart_pulse": (s_heart_pulse, 2), "vein_burst": (s_vein_burst, 2), "unison_voice": (s_unison_voice, 1), "unison_snap": (s_unison_snap, 2),
	"living_tide": (s_living_tide, 2), "stake_hammer": (s_stake_hammer, 2), "cart_creak": (s_cart_creak, 2), "alarm_bell": (s_alarm_bell, 2),
	# Ato V (O Tributo, WP12): altar rachado, tambor e trompa do Tributo, cão de brasa, grito do Votivo (forge_hammer já existia)
	"altar_break": (s_altar_break, 2), "tribute_drum": (s_tribute_drum, 2), "tribute_horn": (s_tribute_horn, 1),
	"hound_howl": (s_hound_howl, 3), "votive_cry": (s_votive_cry, 4),
	# Fendas do 60 (E6): entrar, eco, missão, selo, vitória, Marcas, Mestre das Fendas
	"rift_open": (s_rift_open, 2), "echo_chime": (s_echo_chime, 2), "rift_quest": (s_rift_quest, 2), "rift_seal": (s_rift_seal, 1),
	"rift_victory": (s_rift_victory, 1), "rift_marks": (s_rift_marks, 2), "ancestral_buy": (s_ancestral_buy, 2), "ancestral_forge": (s_ancestral_forge, 2),
}


def main():
	cache = os.path.join(ROOT, ".godot", "sfx_cache")      # .godot/ é ignorado pelo git e pelo export
	if "--cache" in sys.argv:
		cache = sys.argv[sys.argv.index("--cache") + 1]
	only = set()                                            # --only=bow,gun: refaz só esses nomes, o resto fica intacto
	for a in sys.argv:
		if a.startswith("--only="):
			only = {x for x in a[7:].split(",") if x}
	unknown = only - set(CC0) - set(SYNTH)
	if unknown:
		sys.exit("nomes desconhecidos: %s" % ", ".join(sorted(unknown)))
	os.makedirs(OUT, exist_ok=True)
	for f in os.listdir(OUT):                               # o banco é todo gerado aqui
		if f.endswith((".wav", ".ogg")) and (not only or os.path.splitext(f)[0].rsplit("_", 1)[0] in only):
			os.remove(os.path.join(OUT, f))
	zips = fetch(cache) if not only or only & set(CC0) else {}
	count = 0
	for ev, srcs in CC0.items():
		if only and ev not in only:
			continue
		for i, (pk, inner) in enumerate(srcs, 1):
			data = zips[pk].read(zip_member(zips[pk], inner))
			if inner.endswith(".ogg"):
				open(os.path.join(OUT, "%s_%d.ogg" % (ev, i)), "wb").write(data)
			else:
				s, rate = wav_to_mono16(data)
				write_wav(os.path.join(OUT, "%s_%d.wav" % (ev, i)), s, rate, peak=0.9)
			count += 1
	for ev, (fn, n) in SYNTH.items():
		if only and ev not in only:
			continue
		for i in range(1, n + 1):
			rng = random.Random("%s:%d" % (ev, i))
			write_wav(os.path.join(OUT, "%s_%d.wav" % (ev, i)), fn(rng))
			count += 1
	if only:
		print("banco:", count, "arquivos refeitos em", OUT, "(--only)")
		return
	with open(os.path.join(ROOT, "assets", "audio", "CREDITS.md"), "w", encoding="utf-8") as f:
		f.write("# Créditos de áudio\n\nGerado por `tools/audio/build_sfx.py`. Sons sintetizados pelo script são do projeto.\n\n")
		f.write("Pacotes de domínio público (CC0 1.0, sem atribuição obrigatória; creditados por cortesia):\n\n")
		for key, (page, _url, name) in PACKS.items():
			used = sorted({ev for ev, srcs in CC0.items() for pk, _ in srcs if pk == key})
			f.write("- %s — %s — usado em: %s\n" % (name, page, ", ".join(used)))
	print("banco:", count, "arquivos em", OUT)


if __name__ == "__main__":
	main()
