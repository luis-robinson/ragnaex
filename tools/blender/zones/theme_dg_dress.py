"""Acabamento das Masmorras Temáticas (build_theme_dg.py; GDD design/gdd/masmorras-tematicas.md §1): uma classe por tema,
todas sobre o mesmo roteiro (`_Theme.run`): reservas (bandos, pousos de chefe, pontos de mecânica), portas que a sim fecha
(atalhos, Selo, porta secreta), o que todo salão tem, beira dos corredores, hub (largo de chegada + estrado do eco), salões
de bando (um motivo por salão), o evento, o objeto secreto, e as seis arenas com os pontos de `boss_hint` pintados.

  * frost   (dg_frost_abbey)     mosteiro gelado: claustros de arcos, sinos que balançam, criptas, gelo e neve;
  * ship    (dg_ghost_ship)      A Viúva de Breu: conveses de tábuas sobre o mar escuro, cascos, mastros, lanternas-fantasma;
  * library (dg_veiled_library)  biblioteca arcana: estantes (algumas flutuam), mesas de leitura, portais, livros no chão;
  * temple  (dg_drowned_temple)  santuário afogado: colunas na água rasa, coral, poças de ácido do Enxame;
  * deep    (dg_dwarf_deep)      mina e forja anã: trilhos, vagonetes, canais de lava, fornalhas, o elevador.

Regras (zonas.md "Cor do chão"): tinta de chão só em tons do PRÓPRIO chão; nada vermelho/laranja saturado no chão; lava =
plano `glow_lava`. Dentro de 0,85 do raio de uma arena de chefe nada colide; onde nasce bando nada colide.
"""
import math

from mathutils import Vector

import act3_dress as a3
import act5_dress as a5
import rift_dress as rd
from act3_dress import P, stains
from act4_dress import loc
from zone_lib import along, disc, mat

wtang = a3.tang
Y_PAD, Y_LINE = rd.Y_PAD, 0.0229
CLEAR = 0.85


def _adiff(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


class _Theme:
    seed = 1
    key = "tdg"
    STONE, STONE_D, STONE_L = (0.5, 0.5, 0.52), (0.36, 0.36, 0.4), (0.66, 0.66, 0.68)
    hub_gap = 0.34

    # ------------------------------------------------------------------ roteiro
    def run(self, z, halls, edges, ctx):
        self.z, self.halls, self.edges, self.ctx = z, halls, edges, ctx
        self.d, self.h, self.T = rd.begin(z, halls, edges, self.seed)
        d = self.d
        self.rnd = d.rnd
        self.glow = ctx["glow"]
        self.m_st, self.m_std, self.m_stl = d.m(self.key + "_pedra", self.STONE), d.m(self.key + "_pedra_e", self.STONE_D), d.m(self.key + "_pedra_c", self.STONE_L)
        self.setup()
        # reservas: onde nasce bando, onde anda patrulha, pousos de chefe, pontos de mecânica, evento, objeto, chegada
        for p in ctx["packs"]:
            d.reserve(p["pos"][0], p["pos"][1], 5.5)
            for q in p.get("route", ()):
                d.reserve(q[0], q[1], 2.5)
        for b in ctx["bosses"]:
            d.reserve(b["pos"][0], b["pos"][1], 3.0)
        for pts in self._hint_lists():
            for q in pts:
                if len(q) == 2:
                    d.reserve(q[0], q[1], 1.8)
        d.reserve(ctx["entry"][0], ctx["entry"][1], 3.5)
        d.reserve(ctx["exit"][0], ctx["exit"][1], 3.0)
        d.reserve(ctx["echo"][0], ctx["echo"][1], 2.2)
        d.reserve(ctx["object"][0], ctx["object"][1], 2.6)
        for door in ctx["doors"]:
            near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(door["pos"])).length - halls[n]["r"])
            self.gate(door, self.T[near][1])
        big = ("boss", "hall", "final", "secret")
        for name, room in halls.items():
            stains(d, self.h, name, room, int(room["r"] * (0.4 if room["role"] in big else 0.8)), self.key, 0.06, 1.0, 2.4)
            self.shell(name, room)
        self.h.corridor(self.side, every=3.2)
        self.corridors()
        self.hub("hub", halls["hub"])
        trash = [n for n, r in halls.items() if r["role"] in ("trash", "antechamber")]
        for i, name in enumerate(trash):
            self.trash(name, halls[name], i)
        self.event(ctx["event"], halls[ctx["event"]["hall"]])
        self.secret_object(ctx["object"], ctx["object_ang"], halls[ctx["object_hall"]])
        for slot, hint in ctx["hints"].items():
            name = hint["hall"]
            room = halls[name]
            self.h.rings(name, self.T[name], (0.3, 0.55, 0.8) if slot == "final" else (0.5, 0.8), y=a3.RING_Y, w=0.3)
            self.paint_hint(name, hint)
            self.arena(slot, name, room, hint, math.radians(hint["back"]))
        self.finish()
        bad = a5.red_conflicts((d,), z.M)
        for nm, col in bad:
            print("RED_CONFLICT %s: %s %s" % (z.zone, nm, col))
        print("RED_CHECK %s: conflitos %d" % (z.zone, len(bad)))
        d.flush()

    def _hint_lists(self):
        for hint in self.ctx["hints"].values():
            for k, v in hint.items():
                if isinstance(v, list) and v and isinstance(v[0], list):
                    yield v
        for k, v in self.ctx["event"].items():
            if isinstance(v, list) and v and isinstance(v[0], list):
                yield v

    # ------------------------------------------------------------------ ajuda
    def wall(self, name, n, off=1.6, gap=0.42):
        """[(ponto, ângulo)] na parede do salão (por fora do chão), fora das bocas."""
        r = self.halls[name]["r"]
        k = (r + off) / r
        return self.h.rim(name, n, k, k, self.hub_gap if name == "hub" else gap)

    def rim(self, name, n, k0, k1, gap=0.5):
        return self.h.rim(name, n, k0, k1, self.hub_gap if name == "hub" else gap)

    def arcs(self, name, gap=0.36):
        """Trechos (a0, a1) da borda do salão entre as bocas."""
        ms = sorted(m % math.tau for m in self.h.mouths(name))
        if not ms:
            return [(0.0, math.tau)]
        out = []
        for i, m in enumerate(ms):
            nx = ms[(i + 1) % len(ms)] + (math.tau if i == len(ms) - 1 else 0.0)
            if nx - m > 2 * gap + 0.1:
                out.append((m + gap, nx - gap))
        return out

    def free(self, p, r=0.8):
        return self.h.put(p, r)

    def solid(self, p, s=1.0, hh=2.0):
        self.d.solid(p[0], p[1], s, s, hh)

    def pad(self, name, q, r=1.6, g="pouso"):
        rd.pads(self.d, self.T[name], [tuple(q)], r, g=g)

    def lane(self, name, q, w=0.3):
        a, b = Vector(q[:2]), Vector(q[2:])
        self.d.strip("faixa", self.T[name][1], [a, (a + b) * 0.5, b], w, Y_LINE, 0.1)

    def paint_hint(self, name, hint):
        for k, v in hint.items():
            if not (isinstance(v, list) and v and isinstance(v[0], list)):
                continue
            for q in v:
                if len(q) == 4:
                    self.lane(name, q)
                elif k != "council":
                    self.pad(name, q, 1.5)
                else:
                    self.pad(name, q, 2.0, "pouso_conselho")

    def gate(self, door, floor_dark, hh=3.0, L=8.0):
        """Porta que a sim fecha: dois batentes + colisor oculto para dentro da parede; o vão de `width` m é a única
        passagem. O Selo é mais alto e aceso; a porta secreta tem batentes baixos, da cor da parede (não chama a atenção)."""
        d, z = self.d, self.z
        kind = door["kind"]
        pos, width = door["pos"], door["width"]
        t = Vector(door["t"])
        n = Vector((-t.y, t.x))
        rot = along(n.x, n.y)
        if kind == "seal":
            hh = 3.8
        elif kind == "secret":
            hh = 2.2
        jamb = d.m(self.key + "_rocha", tuple(z.M["cliff_rock_d"].diffuse_color[:3])) if kind == "secret" else self.m_std
        for s in (-1, 1):
            inner = Vector(pos) + n * s * (width * 0.5 + 0.6)
            d.box("porta", jamb, (inner.x, inner.y), (1.2, hh, 1.6), rot, 0.0)
            if kind != "secret":
                d.box("porta", self.m_stl, (inner.x, inner.y), (1.5, 0.26, 1.9), rot, hh)
                self.gate_top((inner.x, inner.y), hh + 0.26, kind)
            far = Vector(pos) + n * s * (width * 0.5 + L * 0.5)
            d.box("porta", jamb, (far.x, far.y), (L, hh * 0.8, 1.2), rot, 0.0)
            z.ob("wall", round(far.x, 2), round(far.y, 2), (L, hh, 1.8), rot, visible=False)
            d.reserve(inner.x, inner.y, 2.0)
        a, b = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
        d.strip("porta_soleira", floor_dark, [a, Vector(pos), b], 0.8, rd.Y_CRACK, 0.15)
        d.reserve(pos[0], pos[1], width * 0.5 + 0.5)

    def gate_top(self, p, y, kind):
        self.d.cyl("porta", self.d.m("glow_" + self.key + "_porta", self.glow), p, 0.24 if kind != "seal" else 0.36, 0.0, 0.6 if kind != "seal" else 1.0, y, 5)

    def echo_pad(self):
        e = self.ctx["echo"]
        self.d.blob("eco", self.T["hub"][0], e, 1.9, Y_PAD, 0.06, 20)
        self.d.arc("eco", self.T["hub"][1], e, 1.9, 0.0, math.tau, 0.24, Y_PAD + 0.0003, 0.1, 1.0)
        x = self.ctx["exit"]
        self.d.arc("saida", self.T["hub"][1], x, 2.2, 0.0, math.tau, 0.3, Y_PAD + 0.0003, 0.1, 1.0)

    def ring_props(self, name, n, k0, k1, fn, r=0.9, gap=0.5, solid=None):
        """fn(p, a, j) em pontos livres da borda; em arena de chefe o colisor só sai fora do raio livre."""
        room = self.halls[name]
        for j, (p, a) in enumerate(self.rim(name, n, k0, k1, gap)):
            if not self.free(p, r):
                continue
            fn(p, a, j)
            if solid:
                self.solid(p, solid[0], solid[1])

    # ------------------------------------------------------------------ o que cada tema troca
    def setup(self):
        pass

    def shell(self, name, room):
        pass

    def side(self, q, ang):
        pass

    def corridors(self):
        pass

    def hub(self, name, room):
        self.echo_pad()

    def trash(self, name, room, i):
        pass

    def event(self, ev, room):
        pass

    def secret_object(self, q, ang, room):
        pass

    def arena(self, slot, name, room, hint, back):
        pass

    def finish(self):
        pass


# ======================================================================================================================
# Mosteiro do Pico Gelado
# ======================================================================================================================
class Frost(_Theme):
    seed, key = 2111, "gelo"
    STONE, STONE_D, STONE_L = (0.58, 0.62, 0.7), (0.42, 0.46, 0.56), (0.76, 0.8, 0.86)
    ICE, ICE_D, SNOW = (0.74, 0.88, 0.97), (0.5, 0.7, 0.88), (0.94, 0.96, 0.99)
    BRONZE, WOOD, CLOTH = (0.62, 0.5, 0.3), (0.36, 0.3, 0.3), (0.34, 0.4, 0.6)
    FLAME = (0.62, 0.88, 1.0)

    def setup(self):
        d = self.d
        self.m_ice, self.m_iced, self.m_snow = d.m("gelo_claro", self.ICE), d.m("gelo_fundo", self.ICE_D), d.m("neve", self.SNOW)
        self.m_bronze, self.m_wood = d.m("sino_bronze", self.BRONZE), d.m("gelo_madeira", self.WOOD)

    def spikes(self, p, s=1.0, n=3):
        rnd = self.rnd
        for i in range(n):
            q = P(p, 0.45 * s * (i > 0), rnd.uniform(0, 360))
            hh = s * (1.9 if i == 0 else rnd.uniform(0.7, 1.3))
            self.d.cyl("gelo", self.m_ice if i % 2 == 0 else self.m_iced, q, 0.34 * s, 0.0, hh, 0.0, 5, rnd.uniform(0, 70), (rnd.uniform(-12, 12), rnd.uniform(-12, 12)))

    def drift(self, p, r=1.2):
        self.d.rock("mini", self.m_snow, p, r, -r * 0.2, 0.3, 1.3, self.rnd.uniform(0, 180))

    def arch(self, p, a, hh=3.2, w=2.6):
        """Arco de claustro encostado na parede: dois pilares, verga e neve em cima."""
        d = self.d
        rot = wtang(a)
        for s in (-1, 1):
            q = loc(p, rot, s * w * 0.5, 0.0)
            d.box("claustro", self.m_std, q, (0.7, hh, 0.7), rot, 0.0)
            d.box("claustro", self.m_stl, q, (0.9, 0.24, 0.9), rot, 0.0)
        d.box("claustro", self.m_st, p, (w + 1.0, 0.5, 0.8), rot, hh)
        d.box("claustro", self.m_snow, p, (w + 0.9, 0.16, 0.9), rot, hh + 0.5)
        d.box("claustro", d.m("gelo_breu", (0.22, 0.26, 0.36)), loc(p, rot, 0.0, -0.3), (w - 0.6, hh - 0.2, 0.12), rot, 0.0)

    def bell(self, p, rot, s=1.0):
        """Sino no cavalete: o sino é peça que balança (Dress.swing)."""
        d = self.d
        hh = 3.0 * s
        for k in (-1, 1):
            d.box("sino", self.m_wood, loc(p, rot, k * 1.1 * s, 0.0), (0.26, hh, 0.26), rot, 0.0)
        d.box("sino", self.m_wood, p, (2.7 * s, 0.26, 0.3), rot, hh)
        d.box("sino", self.m_snow, p, (2.6 * s, 0.1, 0.36), rot, hh + 0.26)
        d.swing(p, hh, "sino")
        d.cyl("sino", self.m_bronze, p, 0.1 * s, 0.1 * s, 0.4 * s, hh - 0.4 * s, 5)
        d.cyl("sino", self.m_bronze, p, 0.7 * s, 0.34 * s, 1.0 * s, hh - 1.4 * s, 8)
        d.cyl("sino", d.m("sino_bronze_e", tuple(c * 0.7 for c in self.BRONZE)), p, 0.78 * s, 0.7 * s, 0.16 * s, hh - 1.5 * s, 8)
        d.swing()

    def monk(self, p, rot):
        """Monge congelado: vulto de gelo de capuz."""
        d = self.d
        d.cyl("monge", self.m_iced, p, 0.5, 0.3, 1.3, 0.0, 6, rot)
        d.rock("monge", self.m_ice, p, 0.3, 1.25, 1.0)
        d.cyl("monge", self.m_ice, p, 0.42, 0.0, 0.5, 1.5, 5, rot)
        d.rock("mini", self.m_snow, p, 0.7, -0.2, 0.3)

    def flame(self, p, s=1.1):
        self.d.brazier(p, s, g="luz", fire="glow_espirito_gelo", color=self.FLAME)

    def shell(self, name, room):
        role = room["role"]
        for j, (p, a) in enumerate(self.wall(name, int(room["r"] * (0.7 if role in ("boss", "hall", "final", "secret") else 0.5)))):
            if j % 2 == 0:
                self.arch(p, a, self.rnd.uniform(3.0, 3.6))
            else:
                self.spikes(P(room["pos"], room["r"] * 1.02, math.degrees(a)), self.rnd.uniform(0.9, 1.5), 4)
        for (p, a) in self.rim(name, int(room["r"] * 0.8), 0.9, 0.98):
            if self.free(p, 0.6):
                self.drift(p, self.rnd.uniform(0.8, 1.5))

    def side(self, q, ang):
        k = self.rnd.random()
        if k < 0.3:
            self.spikes(q, self.rnd.uniform(0.6, 1.0), 3)
        elif k < 0.62:
            self.drift(q, self.rnd.uniform(0.7, 1.2))
        elif k < 0.8:
            rd.soul_candle(self.d, q, self.rnd.uniform(1.4, 1.8), self.FLAME, "gelo")
        else:
            self.monk(q, self.rnd.uniform(0, 360))

    def hub(self, name, room):
        self.echo_pad()
        self.h.rings(name, self.T[name], (0.5,), y=a3.RING_Y, w=0.26)
        x, y = room["pos"]
        self.d.cyl("poco", self.m_std, (x, y), 2.2, 2.0, 0.6, 0.0, 10)             # o poço gelado do claustro
        self.d.cyl("poco", self.m_ice, (x, y), 1.8, 1.8, 0.1, 0.56, 10)
        self.spikes((x, y), 1.2, 4)
        self.solid((x, y), 4.2, 1.5)
        self.ring_props(name, 9, 0.86, 0.9, lambda p, a, j: self.flame(p, 1.0), 0.7, solid=(1.0, 1.5))

    def trash(self, name, room, i):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        kind = ("celas", "cripta", "sineira", "cripta", "capela", "sineira")[i % 6]
        if kind == "celas":                                     # celas dos monges: catres e monges congelados
            def cell(p, a, j):
                rot = wtang(a)
                d.box("cela", self.m_wood, p, (2.0, 0.4, 0.9), rot, 0.0)
                d.box("cela", d.m("gelo_pano", self.CLOTH), p, (1.8, 0.1, 0.8), rot, 0.4)
                if j % 2:
                    self.monk(loc(p, rot, 0.0, 1.3), rot)
            self.ring_props(name, 9, 0.8, 0.86, cell, 1.2, solid=(1.8, 1.0))
        elif kind == "cripta":                                  # cripta de gelo: sarcófagos e blocos de gelo
            def tomb(p, a, j):
                rd.sarcophagus(d, p, wtang(a), 1.0, ajar=j % 3 == 0)
                d.box("cripta_gelo", self.m_ice, p, (2.8, 1.3 if j % 2 else 0.5, 1.5), wtang(a) + 6.0, 0.0)
            self.ring_props(name, 9, 0.78, 0.84, tomb, 1.5, solid=(2.6, 1.2))
        elif kind == "sineira":                                 # sineira: sinos pequenos em roda
            self.ring_props(name, 6, 0.78, 0.82, lambda p, a, j: self.bell(p, wtang(a), 0.8), 1.3, solid=(2.2, 2.4))
        elif name == self.ctx["object_hall"]:                   # a capela do sino mudo: o sino fica no lugar do altar
            self.ring_props(name, 6, 0.6, 0.7, lambda p, a, j: d.box("banco", self.m_wood, p, (2.4, 0.45, 0.6), wtang(a), 0.0), 1.3, solid=(1.6, 0.6))
        else:                                                   # capela: altar no fundo, bancos, flâmulas
            back = self.ctx["back"](name)
            rot = wtang(back)
            q = P((x, y), r * 0.78, math.degrees(back))
            d.box("capela", self.m_std, q, (4.2, 0.3, 2.4), rot, 0.0)
            d.box("capela", self.m_stl, q, (3.0, 1.1, 1.2), rot, 0.3)
            a5.solid_box(self.z, d, q[0], q[1], 4.2, 2.4, 1.4, rot)
            for s in (-1, 1):
                self.flame(loc(q, rot, s * 2.6, 0.2), 1.0)
        for (p, a) in self.wall(name, 5, 1.0):
            d.flag(p, self.CLOTH, 4.6, wtang(a), pole=(0.3, 0.32, 0.4), tatter=True, w=1.1, drop=2.0)
        self.ring_props(name, 4, 0.88, 0.92, lambda p, a, j: self.flame(p, 0.9), 0.6, solid=(0.9, 1.4))

    def event(self, ev, room):                                  # Procissão dos Sinos: o sino grande no fundo do salão
        q = ev["bell"][0]
        back = self.ctx["back"](ev["hall"])
        self.bell(q, wtang(back), 1.5)
        self.solid(q, 3.4, 3.0)
        for p in ev["route"]:
            self.d.blob("procissao", self.T[ev["hall"]][0], p, 0.8, Y_PAD, 0.1, 10)
        for p in ev["spots"]:
            self.pad(ev["hall"], p, 1.3, "pouso_leva")

    def secret_object(self, q, ang, room):                      # o sino mudo: pequeno, atrás de um monte de neve
        self.bell(q, wtang(ang), 0.55)
        self.drift(P(q, 1.6, math.degrees(ang) + 180.0), 1.3)
        self.spikes(P(q, 1.5, math.degrees(ang) + 100.0), 0.8, 3)

    def arena(self, slot, name, room, hint, back):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        bdeg = math.degrees(back)
        self.ring_props(name, 8, 0.93, 0.96, lambda p, a, j: self.flame(p, 1.2), 0.7, solid=(1.0, 1.6))
        for (p, a) in self.wall(name, 8, 1.0):
            d.flag(p, self.CLOTH, 5.4, wtang(a), pole=(0.3, 0.32, 0.4), tatter=True, w=1.2, drop=2.6)
        if slot == "west":                                      # Irmão Sineiro: 4 sinos (pousos) e o sino-mor na parede
            for q in hint["bells"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                w = P((x, y), r * 1.0, math.degrees(ang))
                self.bell(w, wtang(ang), 1.0)
                self.solid(w, 2.4, 3.0)
        elif slot == "east":                                    # Noviça: placas de gelo (ilhas)
            for q in hint["islands"]:
                d.slab("ilha_gelo", self.m_iced, self.m_ice, tuple(q), 2.6, 0.1, 0.16)
            for k in range(5):
                self.spikes(P((x, y), r * 1.02, bdeg + 30.0 + 60.0 * k), 1.6, 4)
        elif slot == "north":                                   # Abade Ossogelo: capítulo (cadeiral no fundo)
            for k in (-1, 0, 1):
                q = P((x, y), r * 0.96, bdeg + 16.0 * k)
                d.box("cadeiral", self.m_wood, q, (1.6, 2.6 + 0.6 * (k == 0), 0.8), wtang(math.radians(bdeg + 16.0 * k)), 0.0)
                self.solid(q, 1.6, 2.6)
        elif slot == "hall":                                    # Guardião do Claustro: monges congelados nos pousos
            for k in range(8):
                self.monk(P((x, y), r * 0.99, bdeg + 22.0 + 45.0 * k), 0.0)
            self.spikes(P((x, y), r * 1.02, bdeg), 2.2, 5)
        elif slot == "final":                                   # Vasthra: covil de gelo no fundo, poleiros, gelo fino
            for q in hint["thin_ice"]:
                d.slab("gelo_fino", self.m_iced, self.m_ice, tuple(q), 2.4, 0.06, 0.2)
            for q in hint["perches"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                w = P((x, y), r * 1.0, math.degrees(ang))
                d.cyl("poleiro", self.m_std, w, 1.5, 1.1, 3.4, 0.0, 7)
                d.cyl("poleiro", self.m_snow, w, 1.2, 1.0, 0.2, 3.4, 7)
                self.solid(w, 3.0, 3.4)
            for k in range(7):
                self.spikes(P((x, y), r * 1.04, bdeg - 36.0 + 12.0 * k), 2.0 + 1.2 * (3 - abs(k - 3)) / 3.0, 4)
            for k in range(6):
                d.bones(P(tuple(hint["lair"][0]), self.rnd.uniform(0.5, 3.0), self.rnd.uniform(0, 360)), 4, 1.0)
        else:                                                   # O Primeiro Abade: o sino antigo e os monges em roda
            q = hint["bell"][0]
            w = P((x, y), r * 0.98, bdeg)
            self.bell(w, wtang(back), 1.4)
            self.solid(w, 3.2, 3.0)
            for k in range(6):
                self.monk(P((x, y), r * 0.99, bdeg + 40.0 + 56.0 * k), 0.0)


# ======================================================================================================================
# A Viúva de Breu (navio fantasma)
# ======================================================================================================================
class Ship(_Theme):
    seed, key = 2237, "navio"
    STONE, STONE_D, STONE_L = (0.34, 0.26, 0.2), (0.22, 0.17, 0.14), (0.5, 0.4, 0.3)       # "pedra" = madeira do casco
    HULL, ROPE, SAIL = (0.17, 0.13, 0.11), (0.6, 0.55, 0.42), (0.5, 0.56, 0.54)
    GHOST = (0.45, 1.0, 0.8)
    SEA = (0.07, 0.15, 0.19)
    IRON = (0.2, 0.2, 0.22)

    def setup(self):
        d, z = self.d, self.z
        self.m_hull, self.m_rope, self.m_iron = d.m("navio_casco", self.HULL), d.m("corda", self.ROPE), d.m("navio_ferro", self.IRON)
        z.M["agua_breu"] = mat("agua_breu", self.SEA)
        disc(z.coll, z.P + "agua_mar", (0.0, 0.0), 216.0, 0.006, z.M["agua_breu"], 72)
        for name, room in self.halls.items():                   # o casco de cada convés: amêndoa escura por baixo, bico para o fundo
            back = self.ctx["back"](name)
            c = Vector(room["pos"])
            u = Vector((math.cos(back), math.sin(back)))
            L = room["r"] * (1.55 if room["role"] != "trash" else 1.35)
            pts = [c - u * L + u * (2.0 * L * i / 12) for i in range(13)]
            d.strip("casco", self.m_hull, pts, room["r"] * 2.25, 0.008, 0.0, taper="point")
            d.arc("casco", self.m_std, room["pos"], room["r"] + 0.35, 0.0, math.tau, 0.7, 0.0085, 0.0, 1.5)

    def lantern(self, p, hh=2.2):
        d = self.d
        d.cyl("luz", self.m_iron, p, 0.08, 0.06, hh, 0.0, 5)
        d.box("luz", self.m_iron, p, (0.5, 0.06, 0.5), 0.0, hh)
        d.box("luz", d.m("glow_lanterna_breu", self.GHOST), p, (0.3, 0.42, 0.3), 0.0, hh + 0.06)
        d.cyl("luz", self.m_iron, p, 0.3, 0.0, 0.22, hh + 0.48, 4, 45.0)

    def rail(self, name, off=0.5):
        """Amurada na borda do convés (fora das bocas): balaústres e corrimão de corda."""
        d = self.d
        room = self.halls[name]
        x, y = room["pos"]
        rr = room["r"] + off
        for (a0, a1) in self.arcs(name, 0.3):
            n = max(2, int((a1 - a0) * rr / 2.4))
            pts = []
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                q = (x + math.cos(a) * rr, y + math.sin(a) * rr)
                d.cyl("amurada", self.m_std, q, 0.13, 0.1, 1.05, 0.0, 5)
                pts.append((q[0], 1.0, q[1]))
            d.tube("amurada", self.m_stl, pts, 0.07, 0.07, 4)

    def mast(self, p, hh=11.0, sail=True, rot=0.0):
        d = self.d
        d.tall(p)
        d.cyl("mastro", self.m_st, p, 0.42, 0.24, hh, 0.0, 7)
        for k, f in enumerate((0.55, 0.86)):
            w = 6.4 - 2.2 * k
            d.box("mastro", self.m_std, p, (w, 0.22, 0.22), rot, hh * f)
            if sail:
                d.cloth("vela", d.m("pano_vela_breu", self.SAIL), p, w * 0.9, hh * 0.26, rot, hh * f - hh * 0.26, -w * 0.45, "teeth", d.m("pano_vela_breu_barra", tuple(c * 0.7 for c in self.SAIL)))
        d.cyl("mastro", self.m_std, p, 0.7, 0.9, 0.6, hh * 0.72, 7)
        d.box("mastro", d.m("glow_lanterna_breu", self.GHOST), p, (0.3, 0.4, 0.3), 0.0, hh + 0.1)
        d.tall()
        self.solid(p, 1.2, hh)

    def cannon(self, p, rot):
        d = self.d
        d.box("canhao", self.m_std, p, (0.9, 0.4, 1.3), rot, 0.0)
        d.cyl("canhao", self.m_iron, loc(p, rot, 0.0, -0.9), 0.26, 0.19, 1.8, 0.62, 7, rot, (-84, 0))
        for s in (-1, 1):
            d.cyl("canhao", self.m_hull, loc(p, rot, s * 0.5, 0.3), 0.3, 0.3, 0.12, 0.3, 7, rot + 90.0, (90, 0))

    def helm(self, p, rot, s=1.0):
        d = self.d
        d.box("timao", self.m_std, p, (0.4 * s, 1.1 * s, 0.4 * s), rot, 0.0)
        c = loc(p, rot, 0.0, 0.3 * s)
        d.cyl("timao", self.m_stl, c, 0.75 * s, 0.75 * s, 0.1 * s, 1.5 * s, 10, rot, (90, 0), cap=True)
        for k in range(4):
            d.box("timao", self.m_st, c, (1.9 * s, 0.09 * s, 0.09 * s), rot, 1.46 * s, (0, 45.0 * k))

    def shell(self, name, room):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        self.rail(name)
        back = self.ctx["back"](name)                           # tábuas do convés: riscos paralelos em tom escuro do chão
        u = Vector((math.cos(back), math.sin(back)))
        v = Vector((-u.y, u.x))
        n = int(r / 1.5)
        for k in range(-n, n + 1):
            o = k * 1.5
            L = math.sqrt(max(0.5, (r * 0.97) ** 2 - o * o))
            a, b = Vector((x, y)) + v * o - u * L, Vector((x, y)) + v * o + u * L
            d.strip("tabuas", self.T[name][1], [a, (a + b) * 0.5, b], 0.12, 0.0221, 0.0)
        for (p, a) in self.rim(name, int(r * 0.6), 0.9, 0.95):
            if self.free(p, 0.9):
                k = self.rnd.random()
                if k < 0.4:
                    d.cargo(p, self.rnd.randint(2, 4), 0.9)
                    self.solid(p, 1.8, 1.4)
                elif k < 0.7:
                    d.barrel(p, self.rnd.uniform(1.0, 1.3))
                    self.solid(p, 0.9, 1.2)
                else:
                    for i in range(4):                          # rolo de corda
                        d.cyl("corda", self.m_rope, p, 0.5 - 0.03 * i, 0.5 - 0.03 * i, 0.1, 0.1 * i, 8)

    def side(self, q, ang):
        k = self.rnd.random()
        if k < 0.45:
            self.lantern(q, self.rnd.uniform(1.8, 2.3))
        elif k < 0.75:
            self.d.cyl("amurada", self.m_std, q, 0.16, 0.12, 1.1, 0.0, 5)
            self.d.cyl("corda", self.m_rope, q, 0.26, 0.26, 0.24, 0.3, 6)
        else:
            self.d.barrel(q, 0.9)

    def corridors(self):                                        # pranchas: tábuas atravessadas e um risco escuro de cada lado
        d = self.d
        for name, poly in self.z.road_polys.items():
            pts = [p for p in poly if all((p - Vector(r["pos"])).length > r["r"] - 1.0 for r in self.halls.values())]
            if len(pts) < 4:
                continue
            for i in range(0, len(pts) - 1, 1):
                t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
                if i % 2 == 0:
                    d.box("prancha", self.m_std if i % 4 else self.m_hull, (pts[i].x, pts[i].y), (0.22, 0.05, 6.9), along(t.x, t.y), 0.0)

    def hub(self, name, room):
        self.echo_pad()
        x, y = room["pos"]
        self.h.rings(name, self.T[name], (0.5,), y=a3.RING_Y, w=0.26)
        d = self.d
        d.cyl("cabrestante", self.m_std, (x, y), 1.4, 1.1, 1.0, 0.0, 8)             # cabrestante no meio do convés
        d.cyl("cabrestante", self.m_stl, (x, y), 1.5, 1.5, 0.2, 1.0, 8)
        for k in range(4):
            d.box("cabrestante", self.m_st, (x, y), (4.4, 0.14, 0.14), 45.0 * k, 0.8)
        self.solid((x, y), 3.0, 1.2)
        self.ring_props(name, 9, 0.88, 0.92, lambda p, a, j: self.lantern(p, 2.4), 0.6, solid=(0.6, 2.0))

    def trash(self, name, room, i):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        kind = ("carga", "canhoes", "cabines", "porao", "carga", "canhoes")[i % 6]
        if kind == "carga":
            def pile(p, a, j):
                d.cargo(p, 5, 1.4)
            self.ring_props(name, 7, 0.72, 0.8, pile, 1.6, solid=(2.6, 1.6))
        elif kind == "canhoes":                                 # bateria: canhões apontados para fora
            def gun(p, a, j):
                self.cannon(p, wtang(a) + 180.0)
                for k in range(3):
                    d.rock("bala", self.m_iron, loc(p, wtang(a), 0.9, 0.2 * k), 0.16, 0.0, 1.0)
            self.ring_props(name, 8, 0.82, 0.86, gun, 1.2, solid=(1.5, 1.2))
        elif kind == "cabines":                                 # cabines: beliches e baús
            def bunk(p, a, j):
                rot = wtang(a)
                d.box("cabine", self.m_std, p, (2.1, 0.5, 0.9), rot, 0.0)
                d.box("cabine", d.m("navio_lencol", (0.5, 0.56, 0.54)), p, (1.9, 0.1, 0.8), rot, 0.5)
                d.box("cabine", self.m_std, p, (2.1, 0.12, 0.9), rot, 1.5)
                for s in (-1, 1):
                    d.box("cabine", self.m_hull, loc(p, rot, s * 1.0, 0.0), (0.12, 1.6, 0.9), rot, 0.0)
            self.ring_props(name, 8, 0.82, 0.86, bunk, 1.3, solid=(2.0, 1.6))
        else:                                                   # porão alagado: poças de água escura e redes
            for (p, a) in self.rim(name, 5, 0.5, 0.75):
                disc(self.z.coll, self.z.P + "agua_poca_%s_%d" % (name, int(p[0] * 10)), p, self.rnd.uniform(1.6, 2.6), 0.0262, self.z.M["agua_breu"], 16, 0.2, int(p[1] * 7))
            self.ring_props(name, 5, 0.84, 0.88, lambda p, a, j: d.net_rack(p, wtang(a), 3.4), 1.6, solid=(2.4, 1.6))
        self.ring_props(name, 4, 0.9, 0.94, lambda p, a, j: self.lantern(p, 2.3), 0.5, solid=(0.6, 2.0))
        if room["role"] == "antechamber":
            self.mast(P((x, y), r * 0.93, math.degrees(self.ctx["back"](name))), 9.0, True, wtang(self.ctx["back"](name)))

    def event(self, ev, room):                                  # Bomba no Porão: 3 rombos (água) e a bomba no meio
        d = self.d
        for q in ev["holes"]:
            disc(self.z.coll, self.z.P + "agua_rombo_%d" % int(q[0] * 10 + q[1]), tuple(q), 1.5, 0.0262, self.z.M["agua_breu"], 14, 0.25, int(q[0]))
            d.arc("rombo", self.m_hull, tuple(q), 1.6, 0.0, math.tau, 0.4, 0.0264, 0.4, 0.8)
            for k in range(3):
                d.box("rombo", self.m_stl, P(tuple(q), 1.9, 120.0 * k + 20.0), (1.3, 0.06, 0.24), self.rnd.uniform(0, 180), 0.03)
        q = ev["pump"][0]
        for p in ev["spots"]:
            self.pad(ev["hall"], p, 1.3, "pouso_leva")

    def secret_object(self, q, ang, room):                      # o timão velho, encostado atrás da carga
        self.helm(q, wtang(ang), 0.7)
        self.d.crate(P(q, 1.5, math.degrees(ang) + 110.0), 1.0, 20.0)
        self.d.barrel(P(q, 1.4, math.degrees(ang) - 110.0), 1.1)

    def arena(self, slot, name, room, hint, back):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        bdeg = math.degrees(back)
        self.ring_props(name, 8, 0.94, 0.97, lambda p, a, j: self.lantern(p, 2.6), 0.6, solid=(0.6, 2.2))
        if slot == "west":                                      # Contramestre: postes de gancho com corrente
            for q in hint["hooks"]:
                p = P((x, y), r * 0.97, math.degrees(math.atan2(q[1] - y, q[0] - x)))
                d.cyl("gancho", self.m_std, p, 0.3, 0.22, 3.6, 0.0, 6)
                d.tube("gancho", self.m_iron, [(p[0], 3.5, p[1]), ((p[0] + q[0]) * 0.5, 2.2, (p[1] + q[1]) * 0.5), (q[0], 0.1, q[1])], 0.06, 0.06, 4)
                self.solid(p, 0.9, 3.6)
            self.mast(P((x, y), r * 0.95, bdeg), 10.0, True, wtang(back))
        elif slot == "east":                                    # Cozinheira: caldeirão e poças
            q = hint["cauldron"][0]
            w = P((x, y), r * 0.96, bdeg)
            d.cyl("caldeirao", self.m_iron, w, 1.3, 1.7, 1.4, 0.3, 9)
            d.cyl("caldeirao", d.m("glow_caldo_breu", (0.5, 0.95, 0.6)), w, 1.5, 1.5, 0.08, 1.6, 9)
            self.solid(w, 3.2, 1.8)
            for p in hint["pools"]:
                d.blob("poca", self.T[name][1], tuple(p), 2.2, Y_PAD + 0.0004, 0.2, 16)
        elif slot == "north":                                   # Canhoneiro: bateria na amurada
            for q in hint["cannons"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.95, math.degrees(ang))
                self.cannon(p, wtang(ang))
                self.solid(p, 1.5, 1.2)
        elif slot == "hall":                                    # Os Três Imediatos: a mesa de cartas e os 3 postos
            for q in hint["posts"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.95, math.degrees(ang))
                d.cargo(p, 4, 1.2)
                self.solid(p, 2.2, 1.4)
            self.mast(P((x, y), r * 0.96, bdeg), 12.0, True, wtang(back))
        elif slot == "final":                                   # Capitão Morwen Breu: o mastro grande, o castelo de popa e o timão
            self.mast(P((x, y), r * 0.94, bdeg + 30.0), 13.0, True, wtang(back))
            self.mast(P((x, y), r * 0.94, bdeg - 30.0), 13.0, True, wtang(back))
            w = P((x, y), r * 1.08, bdeg)
            rot = wtang(back)
            d.box("popa", self.m_std, w, (11.0, 1.6, 5.0), rot, 0.0)
            d.box("popa", self.m_stl, w, (11.4, 0.2, 5.4), rot, 1.6)
            for s in (-1, 1):
                self.lantern(loc(w, rot, s * 4.6, 2.0), 3.4)
            self.helm(loc(w, rot, 0.0, 0.6), rot, 1.3)
            for p in hint["flood_islands"]:
                d.slab("estrado", self.m_std, self.m_stl, tuple(p), 2.6, 0.12, 0.08)
        else:                                                   # A Viúva: o timão no fundo e a figura de proa
            w = P((x, y), r * 0.97, bdeg)
            self.helm(w, wtang(back), 1.4)
            self.solid(w, 2.0, 2.4)
            for p in hint["high_ground"]:
                d.slab("estrado", self.m_std, self.m_stl, tuple(p), 2.2, 0.12, 0.08)
            self.mast(P((x, y), r * 0.95, bdeg + 50.0), 9.0, True, wtang(back))


# ======================================================================================================================
# Biblioteca Velada de Lumeria
# ======================================================================================================================
class Library(_Theme):
    seed, key = 2273, "biblio"
    STONE, STONE_D, STONE_L = (0.52, 0.46, 0.56), (0.36, 0.3, 0.42), (0.7, 0.64, 0.72)
    WOOD, WOOD_D = (0.4, 0.28, 0.24), (0.27, 0.19, 0.19)
    ARCANE, CANDLE = (0.72, 0.56, 1.0), (1.0, 0.84, 0.55)
    BOOKS = [(0.5, 0.26, 0.3), (0.28, 0.38, 0.56), (0.32, 0.48, 0.38), (0.66, 0.56, 0.34), (0.46, 0.34, 0.56), (0.74, 0.7, 0.62)]
    PAGE = (0.9, 0.87, 0.78)
    RUG, RUG_T = (0.4, 0.3, 0.42), (0.56, 0.47, 0.5)

    def setup(self):
        d = self.d
        self.m_wood, self.m_woodd = d.m("biblio_madeira", self.WOOD), d.m("biblio_madeira_e", self.WOOD_D)
        self.m_books = [d.m("livro_%d" % i, c) for i, c in enumerate(self.BOOKS)]
        self.m_page = d.m("livro_pagina", self.PAGE)
        self.m_arc = d.m("glow_runa_velada", self.ARCANE)

    def shelf(self, p, rot, hh=2.8, w=2.6, y0=0.0, tilt=(0, 0)):
        d = self.d
        rnd = self.rnd
        d.box("estante", self.m_woodd, p, (w, hh, 0.7), rot, y0, tilt)
        rows = max(2, int(hh / 0.75))
        for k in range(rows):
            x0 = -w * 0.5 + 0.2
            while x0 < w * 0.5 - 0.3:
                bw = rnd.uniform(0.25, 0.6)
                d.box("estante", rnd.choice(self.m_books), loc(p, rot, x0 + bw * 0.5, 0.3), (bw, hh / rows * 0.62, 0.22), rot, y0 + 0.14 + k * hh / rows, tilt)
                x0 += bw + 0.03
        d.box("estante", self.m_wood, p, (w + 0.2, 0.14, 0.9), rot, y0 + hh, tilt)

    def floating(self, p, rot):
        """Estante que flutua: runa acesa no chão, a estante solta no ar e torta."""
        rnd = self.rnd
        self.d.blob("runa", self.m_arc, p, 0.9, 0.03, 0.08, 12)
        self.shelf(p, rot, 2.2, 2.2, rnd.uniform(0.7, 1.4), (rnd.uniform(-8, 8), rnd.uniform(-12, 12)))
        for k in range(3):
            q = P(p, rnd.uniform(0.9, 1.7), rnd.uniform(0, 360))
            self.d.box("livro_ar", rnd.choice(self.m_books), q, (0.4, 0.1, 0.3), rnd.uniform(0, 180), rnd.uniform(0.9, 2.6), (rnd.uniform(-30, 30), rnd.uniform(-30, 30)))

    def pile(self, p, n=4):
        rnd = self.rnd
        for k in range(n):
            self.d.box("mini", rnd.choice(self.m_books), (p[0] + rnd.uniform(-0.1, 0.1), p[1] + rnd.uniform(-0.1, 0.1)), (0.5, 0.12, 0.36), rnd.uniform(0, 180), 0.12 * k)

    def pages(self, p, n=5, spread=1.4):
        rnd = self.rnd
        for k in range(n):
            q = P(p, rnd.uniform(0.2, spread), rnd.uniform(0, 360))
            self.d.box("mini", self.m_page, q, (0.34, 0.012, 0.26), rnd.uniform(0, 180), 0.026)

    def candle(self, p, hh=1.7):
        d = self.d
        d.cyl("luz", self.m_woodd, p, 0.22, 0.08, 0.14, 0.0, 6)
        d.cyl("luz", self.m_woodd, p, 0.05, 0.05, hh, 0.1, 5)
        for k in range(3):
            q = P(p, 0.22, 120.0 * k)
            d.cyl("luz", self.m_page, q, 0.05, 0.05, 0.26, hh, 4)
            d.cyl("luz", d.m("glow_vela", self.CANDLE), q, 0.07, 0.0, 0.2, hh + 0.26, 4)

    def desk(self, p, rot):
        d = self.d
        d.box("mesa", self.m_wood, p, (2.2, 0.12, 1.1), rot, 0.8)
        for sx in (-1, 1):
            d.box("mesa", self.m_woodd, loc(p, rot, sx * 0.9, 0.0), (0.16, 0.8, 0.9), rot, 0.0)
        d.box("mesa", self.m_page, loc(p, rot, 0.3, 0.0), (0.6, 0.03, 0.44), rot + 12.0, 0.92)
        d.box("mesa", self.rnd.choice(self.m_books), loc(p, rot, -0.5, 0.1), (0.4, 0.14, 0.3), rot - 20.0, 0.92)
        d.cyl("mesa", d.m("glow_vela", self.CANDLE), loc(p, rot, -0.8, -0.3), 0.06, 0.0, 0.3, 1.1, 4)

    def portal(self, p, rot, s=1.0):
        """Portal de leitura: arco de pedra de pé com o véu aceso dentro."""
        d = self.d
        n = 9
        for k in range(n):
            a = math.pi * k / (n - 1)
            q = loc(p, rot, math.cos(a) * 1.5 * s, 0.0)
            d.box("portal", self.m_stl if k % 2 else self.m_std, q, (0.56 * s, 0.56 * s, 0.5), rot, 0.3 + math.sin(a) * 2.6 * s, (0, 0))
        for sx in (-1, 1):
            d.box("portal", self.m_std, loc(p, rot, sx * 1.5 * s, 0.0), (0.6 * s, 0.5, 0.6), rot, 0.0)
        d.box("portal", d.m("glow_veu_leitura", self.ARCANE), p, (2.4 * s, 2.5 * s, 0.06), rot, 0.3)

    def column(self, p, hh=3.4, broken=False):
        d = self.d
        d.cyl("coluna", self.m_stl, p, 0.75, 0.66, 0.4, 0.0, 8)
        d.cyl("coluna", self.m_st, p, 0.5, 0.46, hh if not broken else hh * 0.4, 0.4, 8)
        if not broken:
            d.cyl("coluna", self.m_stl, p, 0.5, 0.76, 0.4, hh + 0.4, 8)
            d.cyl("coluna", self.m_arc, p, 0.24, 0.0, 0.6, hh + 0.8, 4)
        self.solid(p, 1.3, hh)

    def shell(self, name, room):
        r = room["r"]
        for j, (p, a) in enumerate(self.wall(name, int(r * 0.9), 1.3)):
            self.shelf(p, wtang(a), self.rnd.uniform(2.6, 3.6), self.rnd.uniform(2.4, 3.0))
        for (p, a) in self.rim(name, int(r * 0.7), 0.4, 0.93):
            if self.rnd.random() < 0.5:
                self.pages(p, self.rnd.randint(3, 6))
            elif self.free(p, 0.5):
                self.pile(p, self.rnd.randint(2, 5))

    def side(self, q, ang):
        k = self.rnd.random()
        if k < 0.3:
            self.candle(q, self.rnd.uniform(1.5, 1.9))
        elif k < 0.6:
            self.pile(q, self.rnd.randint(2, 6))
        elif k < 0.85:
            self.pages(q, 4, 1.0)
        else:
            self.shelf(q, math.degrees(-ang) + self.rnd.uniform(-20, 20), 1.6, 1.8, 0.0, (self.rnd.choice((-70, 70)), 0))     # estante tombada

    def corridors(self):                                        # passadeira no meio dos corredores
        for name, poly in self.z.road_polys.items():
            pts = [p for p in poly if all((p - Vector(r["pos"])).length > r["r"] + 1.0 for r in self.halls.values())]
            if len(pts) >= 4:
                self.d.strip("passadeira", self.d.m("patch_passadeira_velada", self.RUG), pts, 2.4, 0.0224, 0.0)
                self.d.strip("passadeira", self.d.m("patch_passadeira_velada_m", self.RUG_T), pts, 1.5, 0.0227, 0.0)

    def hub(self, name, room):
        self.echo_pad()
        x, y = room["pos"]
        self.h.rings(name, self.T[name], (0.5,), y=a3.RING_Y, w=0.26)
        d = self.d
        d.cyl("globo", self.m_woodd, (x, y), 1.3, 1.0, 0.7, 0.0, 8)                  # o globo-astrolábio do átrio
        d.rock("globo", d.m("biblio_globo", (0.36, 0.44, 0.6)), (x, y), 1.2, 0.9, 1.0, sub=2)
        d.cyl("globo", d.m("biblio_latao", (0.72, 0.6, 0.34)), (x, y), 1.6, 1.6, 0.08, 1.75, 12, 0.0, (18, 0), cap=False)
        self.solid((x, y), 3.0, 2.4)
        self.ring_props(name, 9, 0.86, 0.9, lambda p, a, j: self.candle(p, 2.0), 0.6, solid=(0.6, 2.0))

    def trash(self, name, room, i):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        kind = ("leitura", "flutuantes", "portais", "arquivo", "leitura", "flutuantes")[i % 6]
        if kind == "leitura":                                   # sala de leitura: mesas em roda e tapete
            d.rug((x, y), 7.0, 5.0, 20.0, self.RUG, self.RUG_T)
            self.ring_props(name, 7, 0.66, 0.74, lambda p, a, j: self.desk(p, wtang(a)), 1.4, solid=(2.0, 1.0))
        elif kind == "flutuantes":                              # estantes que flutuam
            self.ring_props(name, 7, 0.62, 0.8, lambda p, a, j: self.floating(p, wtang(a) + self.rnd.uniform(-30, 30)), 1.5, solid=(1.6, 2.0))
        elif kind == "portais":                                 # portais de leitura na parede
            self.ring_props(name, 5, 0.84, 0.88, lambda p, a, j: self.portal(p, wtang(a)), 1.8, solid=(3.2, 3.0))
        else:                                                   # arquivo: fileiras de estantes baixas
            self.ring_props(name, 8, 0.6, 0.78, lambda p, a, j: self.shelf(p, wtang(a) + 90.0, 1.8, 2.4), 1.5, solid=(2.4, 1.8))
        self.ring_props(name, 4, 0.9, 0.94, lambda p, a, j: self.candle(p, 2.0), 0.5, solid=(0.6, 2.0))
        for k in range(4):
            q = P((x, y), r * self.rnd.uniform(0.75, 0.9), self.rnd.uniform(0, 360))
            if self.free(q, 0.9):
                self.column(q, 3.2, broken=k % 2 == 0)

    def event(self, ev, room):                                  # Leitura em Voz Alta: o púlpito do leitor e as 3 velas do silêncio
        d = self.d
        q = ev["reader"][0]
        back = self.ctx["back"](ev["hall"])
        d.cyl("pulpito", self.m_woodd, tuple(q), 1.5, 1.5, 0.3, 0.0, 8)
        d.box("pulpito", self.m_wood, P(tuple(q), 0.9, math.degrees(back) + 180.0), (1.0, 1.2, 0.5), wtang(back), 0.3)
        d.box("pulpito", self.m_page, P(tuple(q), 0.9, math.degrees(back) + 180.0), (0.8, 0.06, 0.5), wtang(back), 1.5, (20, 0))
        for p in ev["candles"]:
            self.candle(tuple(p), 1.3)
        for p in ev["spots"]:
            self.pad(ev["hall"], p, 1.3, "pouso_leva")

    def secret_object(self, q, ang, room):                      # o livro certo: um tomo aceso numa estante baixa entre pilhas
        rot = wtang(ang)
        self.shelf(P(q, 0.9, math.degrees(ang)), rot, 1.6, 1.8)
        self.d.box("tomo", self.d.m("glow_runa_velada", self.ARCANE), q, (0.36, 0.5, 0.12), rot, 0.5)
        self.pile(P(q, 1.2, math.degrees(ang) + 100.0), 5)
        self.pile(P(q, 1.2, math.degrees(ang) - 100.0), 3)

    def arena(self, slot, name, room, hint, back):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        bdeg = math.degrees(back)
        self.ring_props(name, 8, 0.94, 0.97, lambda p, a, j: self.candle(p, 2.2), 0.6, solid=(0.6, 2.2))
        for k in range(6):
            q = P((x, y), r * 0.93, bdeg + 30.0 + 60.0 * k)
            if self.free(q, 0.9):
                self.column(q, 3.8, broken=False)
        if slot == "west":                                      # Tomo Faminto: o atril no meio (sem colisor) e os pousos seguros
            d.blob("tomo", self.m_arc, (x, y), 1.3, 0.03, 0.06, 14)
        elif slot == "east":                                    # A Leitora Cega: atris nos pousos
            for q in hint["lecterns"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                d.box("atril", self.m_woodd, tuple(q), (0.5, 0.05, 0.5), wtang(ang), 0.0)
        elif slot == "north":                                   # Estantes Vivas: 3 estantes grandes na parede
            for q in hint["shelves"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 1.0, math.degrees(ang))
                self.shelf(p, wtang(ang), 4.2, 4.0)
                self.solid(p, 3.4, 4.0)
        elif slot == "hall":                                    # O Revisor: a escrivaninha enorme no fundo, páginas pelo chão
            w = P((x, y), r * 0.97, bdeg)
            rot = wtang(back)
            d.box("escrivaninha", self.m_wood, w, (6.0, 1.3, 2.2), rot, 0.0)
            d.box("escrivaninha", self.m_woodd, w, (6.4, 0.16, 2.6), rot, 1.3)
            d.box("escrivaninha", self.m_page, w, (2.2, 0.05, 1.5), rot + 8.0, 1.46)
            a5.solid_box(self.z, d, w[0], w[1], 6.0, 2.2, 1.5, rot)
            for k in range(14):
                self.pages(P((x, y), self.rnd.uniform(2.0, r * 0.8), self.rnd.uniform(0, 360)), 4, 1.6)
        elif slot == "final":                                   # Arquimago Selen Vaux: 4 portais na parede, o púlpito alto, estantes no ar
            for q in hint["portals"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.97, math.degrees(ang))
                self.portal(p, wtang(ang), 1.3)
                self.solid(p, 3.6, 3.6)
            w = P((x, y), r * 1.02, bdeg)
            rot = wtang(back)
            for k, (rr, hh) in enumerate(((3.6, 0.3), (2.7, 0.6), (1.8, 0.9))):
                d.cyl("pulpito", self.m_stl if k % 2 else self.m_std, w, rr, rr * 0.94, 0.3, hh - 0.3, 8)
            d.box("pulpito", self.m_wood, w, (1.4, 1.4, 0.7), rot, 0.9)
            d.box("pulpito", self.m_arc, w, (0.9, 0.08, 0.6), rot, 2.34, (20, 0))
            self.solid(w, 4.0, 2.0)
            for k in range(6):
                q = P((x, y), r * 1.04, bdeg + 40.0 + 56.0 * k)
                self.shelf(q, wtang(math.radians(bdeg + 40.0 + 56.0 * k)), 2.4, 2.6, self.rnd.uniform(2.2, 3.4), (self.rnd.uniform(-10, 10), self.rnd.uniform(-14, 14)))
        else:                                                   # O Índice: 5 estantes do catálogo na parede
            for q in hint["shelves"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 1.0, math.degrees(ang))
                self.shelf(p, wtang(ang), 3.4, 3.0)
                self.solid(p, 3.0, 3.4)
            d.blob("indice", self.m_arc, (x, y), 1.0, 0.03, 0.06, 12)


# ======================================================================================================================
# Santuário Afogado
# ======================================================================================================================
class Temple(_Theme):
    seed, key = 2293, "templo"
    STONE, STONE_D, STONE_L = (0.5, 0.62, 0.58), (0.34, 0.46, 0.44), (0.7, 0.8, 0.74)
    WATER, ACID = (0.3, 0.6, 0.6), (0.6, 0.76, 0.3)
    CORALS = [(0.93, 0.6, 0.55), (0.95, 0.78, 0.58), (0.62, 0.46, 0.72), (0.9, 0.86, 0.8)]
    KELP, MOSS = (0.24, 0.46, 0.34), (0.34, 0.5, 0.36)
    AMBER, PEARL = (1.0, 0.72, 0.3), (0.7, 1.0, 0.9)

    def setup(self):
        d, z = self.d, self.z
        z.M["agua_santuario"] = mat("agua_santuario", self.WATER)
        z.M["agua_acida_enxame"] = mat("agua_acida_enxame", self.ACID)
        self.m_corals = [d.m("coral_%d" % i, c) for i, c in enumerate(self.CORALS)]
        self.m_kelp, self.m_moss = d.m("alga", self.KELP), d.m("templo_musgo", self.MOSS)
        self.n_water = 0

    def water(self, c, r, acid=False):
        self.n_water += 1
        disc(self.z.coll, self.z.P + "agua_%s_%d" % ("acida" if acid else "rasa", self.n_water), c, r, 0.0262 + 0.0002 * (self.n_water % 3),
             self.z.M["agua_acida_enxame" if acid else "agua_santuario"], max(14, int(r * 5)), 0.16, self.n_water)

    def acid(self, c, r):
        self.d.blob("acido_borda", self.d.m("templo_crosta", (0.26, 0.32, 0.26)), c, r * 1.25, 0.0258, 0.2, 16)
        self.water(c, r, True)

    def column(self, p, hh=3.8, broken=False, coral=False):
        d = self.d
        d.cyl("coluna", self.m_stl, p, 0.85, 0.75, 0.4, 0.0, 8)
        top = hh if not broken else hh * self.rnd.uniform(0.3, 0.55)
        d.cyl("coluna", self.m_st, p, 0.56, 0.5, top, 0.4, 8)
        d.cyl("coluna", self.m_moss, p, 0.6, 0.58, 0.5, 0.4, 8, cap=False)
        if not broken:
            d.cyl("coluna", self.m_stl, p, 0.5, 0.84, 0.4, hh + 0.4, 8)
        if coral:
            self.coral(P(p, 0.6, self.rnd.uniform(0, 360)), 0.7)
        self.solid(p, 1.4, hh)

    def coral(self, p, s=1.0, n=5):
        rnd = self.rnd
        m = rnd.choice(self.m_corals)
        for k in range(n):
            a = rnd.uniform(0, 360)
            q = P(p, 0.3 * s * (k > 0), a)
            hh = s * rnd.uniform(0.7, 1.5)
            self.d.cyl("coral", m, q, 0.16 * s, 0.09 * s, hh, 0.0, 5, a, (rnd.uniform(-24, 24), rnd.uniform(-24, 24)))
            self.d.rock("coral", m, P(q, hh * 0.2, a), 0.2 * s, hh * 0.92, 0.9)

    def kelp(self, p):
        self.d.tuft("mini", self.m_kelp, p, 0.5, self.rnd.uniform(1.2, 2.0), 5, (0.1, 0.0), 0.14)

    def idol(self, p, rot, s=1.0):
        """Ídolo-peixe de pedra num pedestal."""
        d = self.d
        d.box("idolo", self.m_std, p, (1.6 * s, 0.9 * s, 1.6 * s), rot, 0.0)
        d.rock("idolo", self.m_stl, p, 0.8 * s, 0.9 * s, 1.5)
        d.cyl("idolo", self.m_stl, p, 0.5 * s, 0.0, 0.9 * s, 2.3 * s, 4, rot)
        d.box("idolo", d.m("glow_perola", self.PEARL), loc(p, rot, 0.0, 0.62 * s), (0.2 * s, 0.2 * s, 0.1), rot, 1.9 * s)

    def shell(self, name, room):
        x, y = room["pos"]
        r = room["r"]
        role = room["role"]
        for j, (p, a) in enumerate(self.wall(name, int(r * 0.7), 1.2)):
            self.column(p, self.rnd.uniform(3.4, 4.4), broken=j % 3 == 1, coral=j % 2 == 0)
        n = 3 if role in ("trash", "antechamber", "entry") else 5       # água rasa na beira (anda-se por cima)
        for (p, a) in self.rim(name, n, 0.66, 0.8, 0.3):
            self.water(p, r * self.rnd.uniform(0.22, 0.3))
        for (p, a) in self.rim(name, int(r * 0.7), 0.86, 0.97):
            if self.free(p, 0.5):
                if self.rnd.random() < 0.5:
                    self.coral(p, self.rnd.uniform(0.6, 1.0), 4)
                else:
                    self.kelp(p)

    def side(self, q, ang):
        k = self.rnd.random()
        if k < 0.3:
            self.coral(q, self.rnd.uniform(0.6, 1.0), 4)
        elif k < 0.55:
            self.kelp(q)
        elif k < 0.75:
            self.d.cyl("coluna", self.m_st, q, 0.5, 0.46, self.rnd.uniform(0.6, 1.6), 0.0, 8)
        elif k < 0.9:
            self.d.rock("bolsa", self.d.m("glow_bolsa_santuario", self.AMBER), q, self.rnd.uniform(0.3, 0.5), 0.0, 1.0)
        else:
            self.acid(q, self.rnd.uniform(0.7, 1.0))

    def corridors(self):                                        # filete de água rasa pelos corredores
        for i, (name, poly) in enumerate(self.z.road_polys.items()):
            mid = poly[len(poly) // 2]
            if all((mid - Vector(r["pos"])).length > r["r"] + 2.0 for r in self.halls.values()) and i % 2 == 0:
                self.water((mid.x, mid.y), 2.6)

    def hub(self, name, room):
        self.echo_pad()
        x, y = room["pos"]
        self.h.rings(name, self.T[name], (0.5,), y=a3.RING_Y, w=0.26)
        self.d.cyl("fonte", self.m_std, (x, y), 2.6, 2.4, 0.5, 0.0, 10)             # a fonte seca do átrio, com o ídolo
        self.water((x, y), 2.2)
        self.idol((x, y), 0.0, 1.0)
        self.solid((x, y), 5.0, 2.0)
        self.ring_props(name, 9, 0.86, 0.9, lambda p, a, j: self.d.brazier(p, 1.0, g="luz", fire="glow_espirito_santuario", color=self.PEARL), 0.6, solid=(1.0, 1.5))

    def trash(self, name, room, i):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        kind = ("colunata", "coral", "acido", "idolos", "colunata", "acido")[i % 6]
        if kind == "colunata":
            for k in range(8):
                q = P((x, y), r * 0.72, 45.0 * k + 22.5)
                if self.free(q, 0.9):
                    self.column(q, 3.6, broken=k % 3 == 0, coral=k % 2 == 1)
        elif kind == "coral":                                   # jardim de coral
            self.ring_props(name, 9, 0.6, 0.82, lambda p, a, j: self.coral(p, self.rnd.uniform(1.2, 1.9), 6), 1.1, solid=(1.3, 1.6))
        elif kind == "acido":                                   # poças de ácido do Enxame e bolsas de ovos
            for (p, a) in self.rim(name, 5, 0.62, 0.8, 0.4):
                if self.free(p, 1.2):
                    self.acid(p, self.rnd.uniform(1.3, 1.9))
                    for k in range(3):
                        d.rock("bolsa", d.m("glow_bolsa_santuario", self.AMBER), P(p, 2.3, 120.0 * k + 30.0), self.rnd.uniform(0.3, 0.5), 0.0, 1.0)
        else:                                                   # galeria dos ídolos
            self.ring_props(name, 6, 0.8, 0.84, lambda p, a, j: self.idol(p, wtang(a), 0.9), 1.3, solid=(1.6, 2.4))
        self.ring_props(name, 4, 0.9, 0.94, lambda p, a, j: d.brazier(p, 0.9, g="luz", fire="glow_espirito_santuario", color=self.PEARL), 0.5, solid=(0.9, 1.4))

    def event(self, ev, room):                                  # Comportas: 2 comportas na parede e o canal entre elas
        d = self.d
        name = ev["hall"]
        x, y = room["pos"]
        q = ev["current"][0]
        a, b = Vector(q[:2]), Vector(q[2:])
        d.strip("canal_borda", self.T[name][1], [a, (a + b) * 0.5, b], 3.6, Y_PAD, 0.05)
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x))
        for s in (-1, 1):                                       # o canal: duas faixas de água rasa (plano da zona)
            for k in range(5):
                c = a + (b - a) * ((k + 0.5) / 5.0)
                self.water((c.x, c.y), 1.5)
        for p in ev["sluices"]:
            ang = math.atan2(p[1] - y, p[0] - x)
            rot = wtang(ang)
            w = P((x, y), room["r"] * 1.02, math.degrees(ang))
            for s in (-1, 1):
                d.box("comporta", self.m_std, loc(w, rot, s * 1.3, 0.0), (0.6, 2.6, 0.8), rot, 0.0)
            d.box("comporta", d.m("comporta_bronze", (0.5, 0.56, 0.4)), w, (2.0, 2.0, 0.2), rot, 0.4)
            d.cyl("comporta", d.m("comporta_bronze", (0.5, 0.56, 0.4)), loc(w, rot, 0.0, 0.3), 0.5, 0.5, 0.1, 2.6, 8, rot, (90, 0))
            self.solid(w, 2.4, 2.6)
        for p in ev["spots"]:
            self.pad(name, p, 1.3, "pouso_leva")

    def secret_object(self, q, ang, room):                      # o ídolo caído: pequeno, deitado entre algas e coral
        d = self.d
        d.rock("idolo", self.m_stl, q, 0.5, 0.0, 0.8, 1.6, math.degrees(ang))
        d.box("idolo", d.m("glow_perola", self.PEARL), q, (0.16, 0.16, 0.16), 0.0, 0.5)
        self.kelp(P(q, 1.2, math.degrees(ang) + 90.0))
        self.coral(P(q, 1.3, math.degrees(ang) - 100.0), 0.9, 4)

    def arena(self, slot, name, room, hint, back):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        bdeg = math.degrees(back)
        self.ring_props(name, 8, 0.94, 0.97, lambda p, a, j: d.brazier(p, 1.1, g="luz", fire="glow_espirito_santuario", color=self.PEARL), 0.6, solid=(1.0, 1.6))
        if slot == "west":                                      # Sacerdotisa de Escama: bicas na parede
            for q in hint["spouts"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.99, math.degrees(ang))
                d.box("bica", self.m_std, p, (2.0, 2.2, 1.0), wtang(ang), 0.0)
                d.rock("bica", self.m_stl, p, 0.7, 1.9, 1.0)
                self.water(P((x, y), r * 0.86, math.degrees(ang)), 1.6)
                self.solid(p, 2.0, 2.2)
        elif slot == "east":                                    # O Coral que Come: moitas de coral grande na parede
            for k in range(8):
                self.coral(P((x, y), r * 1.0, bdeg + 45.0 * k + 20.0), 2.2, 7)
            for q in hint["coral"]:
                d.blob("coral_raiz", self.T[name][1], tuple(q), 1.9, Y_PAD + 0.0004, 0.3, 14)
        elif slot == "north":                                   # Tríade da Maré: 3 ídolos no fundo
            for k in (-1, 0, 1):
                p = P((x, y), r * 0.96, bdeg + 22.0 * k)
                self.idol(p, wtang(math.radians(bdeg + 22.0 * k)), 1.3)
                self.solid(p, 2.2, 3.0)
        elif slot == "hall":                                    # Arauto do Enxame: ovos (bolsas) nos pousos e o ninho no fundo
            for q in hint["eggs"]:
                d.rock("bolsa", d.m("glow_bolsa_santuario", self.AMBER), P(tuple(q), 1.9, self.rnd.uniform(0, 360)), 0.4, 0.0, 1.0)
            w = P((x, y), r * 1.0, bdeg)
            for k in range(9):
                d.rock("bolsa", d.m("glow_bolsa_santuario", self.AMBER), P(w, self.rnd.uniform(0.0, 2.6), self.rnd.uniform(0, 360)), self.rnd.uniform(0.4, 0.9), 0.0, 1.0)
            self.solid(w, 4.0, 1.6)
            self.acid(P((x, y), r * 0.9, bdeg + 40.0), 1.6)
            self.acid(P((x, y), r * 0.9, bdeg - 40.0), 1.6)
        elif slot == "final":                                   # Nhaal: colunas em roda, o santuário de coral no fundo, lajes altas
            for q in hint["pillars"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                self.column(P((x, y), r * 0.95, math.degrees(ang)), 5.0, coral=True)
            for q in hint["high_ground"]:
                d.slab("laje_alta", self.m_std, self.m_stl, tuple(q), 2.6, 0.14, 0.1)
            for k in range(7):
                self.coral(P((x, y), r * 1.05, bdeg - 36.0 + 12.0 * k), 2.6 + 1.4 * (3 - abs(k - 3)) / 3.0, 7)
            self.water((x, y), r * 0.3)
        else:                                                   # O Peixe Que Sonha: o altar no fundo e as poças do sonho
            w = P((x, y), r * 0.97, bdeg)
            rot = wtang(back)
            d.box("altar", self.m_std, w, (4.0, 0.4, 2.4), rot, 0.0)
            d.box("altar", self.m_stl, w, (2.6, 1.0, 1.2), rot, 0.4)
            a5.solid_box(self.z, d, w[0], w[1], 4.0, 2.4, 1.4, rot)
            for q in hint["dream_pools"]:
                self.water(tuple(q), 2.0)


# ======================================================================================================================
# Profundas de Durgrim
# ======================================================================================================================
class Deep(_Theme):
    seed, key = 2333, "mina"
    STONE, STONE_D, STONE_L = (0.46, 0.42, 0.4), (0.32, 0.29, 0.28), (0.62, 0.58, 0.54)
    IRON, BRASS, WOOD = (0.3, 0.3, 0.33), (0.72, 0.56, 0.3), (0.42, 0.31, 0.22)
    LAVA, CRUST = (1.0, 0.52, 0.16), (0.2, 0.17, 0.16)
    LAMP = (1.0, 0.8, 0.45)

    def setup(self):
        d = self.d
        self.m_iron, self.m_brass, self.m_wood = d.m("mina_ferro", self.IRON), d.m("mina_latao", self.BRASS), d.m("mina_madeira", self.WOOD)
        self.m_lava, self.m_crust = d.m("glow_lava", self.LAVA), d.m("mina_crosta", self.CRUST)

    def lava_arc(self, c, r, a0, a1, w=1.5):
        """Canal de lava controlada rente à parede: plano `glow_lava` entre duas beiras de crosta escura."""
        self.d.arc("canal", self.m_crust, c, r, a0, a1, w + 0.9, 0.027, 0.1, 1.2)
        self.d.arc("canal", self.m_lava, c, r, a0 + 0.02, a1 - 0.02, w, 0.03, 0.15, 1.2)

    def lamp(self, p, hh=2.2):
        d = self.d
        d.cyl("luz", self.m_iron, p, 0.09, 0.07, hh, 0.0, 5)
        d.box("luz", self.m_iron, p, (0.7, 0.07, 0.07), 0.0, hh)
        d.box("luz", d.m("glow_lanterna_mina", self.LAMP), (p[0] + 0.3, p[1]), (0.24, 0.34, 0.24), 0.0, hh - 0.4)

    def frame(self, p, a, hh=3.2, w=3.0):
        """Escoramento de mina encostado na parede."""
        d = self.d
        rot = wtang(a)
        for s in (-1, 1):
            d.box("escora", self.m_wood, loc(p, rot, s * w * 0.5, 0.0), (0.4, hh, 0.4), rot, 0.0, (0, -s * 4.0))
        d.box("escora", self.m_wood, p, (w + 0.8, 0.4, 0.5), rot, hh)
        d.box("escora", self.m_iron, p, (w + 0.9, 0.1, 0.56), rot, hh + 0.14)

    def gear(self, p, rot, r=1.2, y0=0.0, tilt=(90, 0)):
        d = self.d
        d.cyl("engrenagem", self.m_brass, p, r, r, 0.3, y0, 10, rot, tilt)
        d.cyl("engrenagem", self.m_iron, p, r * 0.3, r * 0.3, 0.4, y0, 6, rot, tilt)
        for k in range(8):
            if tilt[0]:
                d.box("engrenagem", self.m_brass, p, (r * 2.3, 0.26, 0.26), rot, y0 + 0.02, (tilt[0], 22.5 * k))
            else:
                d.box("engrenagem", self.m_brass, p, (r * 2.3, 0.26, 0.26), rot + 22.5 * k, y0 + 0.02)

    def golem(self, p, rot):
        """Carcaça de golem sentada, apagada."""
        d = self.d
        d.box("golem", self.m_std, p, (1.6, 1.3, 1.1), rot, 0.0)
        d.box("golem", self.m_st, p, (1.3, 1.0, 0.9), rot, 1.3)
        d.box("golem", self.m_stl, loc(p, rot, 0.0, 0.1), (0.7, 0.6, 0.7), rot, 2.3)
        d.box("golem", d.m("glow_brasa", (1.0, 0.56, 0.2)), loc(p, rot, 0.0, 0.48), (0.4, 0.1, 0.06), rot, 2.56)
        for s in (-1, 1):
            d.box("golem", self.m_std, loc(p, rot, s * 1.1, 0.3), (0.5, 1.4, 0.6), rot, 0.2, (20, 0))

    def gate_top(self, p, y, kind):
        self.d.box("porta", self.d.m("glow_lanterna_mina", self.LAMP), p, (0.4, 0.5 if kind != "seal" else 0.8, 0.4), 0.0, y)

    def shell(self, name, room):
        r = room["r"]
        for j, (p, a) in enumerate(self.wall(name, int(r * 0.7), 1.2)):
            self.frame(p, a, self.rnd.uniform(3.0, 3.6))
        for (p, a) in self.rim(name, int(r * 0.6), 0.88, 0.96):
            if self.free(p, 0.7):
                if self.rnd.random() < 0.6:
                    self.d.ore_pile(p, self.rnd.randint(3, 6))
                else:
                    self.d.pickaxe(p, self.rnd.uniform(0, 360))
        arcs = self.arcs(name, 0.5)                             # um canal de lava no trecho mais largo da parede
        if arcs and room["role"] != "entry":
            a0, a1 = max(arcs, key=lambda q: q[1] - q[0])
            if a1 - a0 > 1.0:
                m = (a0 + a1) * 0.5
                span = min(a1 - a0, 1.6) * 0.5
                self.lava_arc(room["pos"], r * 0.955, m - span, m + span, 1.1)

    def side(self, q, ang):
        k = self.rnd.random()
        if k < 0.35:
            self.lamp(q, self.rnd.uniform(2.0, 2.4))
        elif k < 0.6:
            self.d.ore_pile(q, self.rnd.randint(3, 5))
        elif k < 0.75:
            self.d.barrel(q, 0.9, color=(0.4, 0.3, 0.24))
        elif k < 0.9:
            self.d.crate(q, 0.9, self.rnd.uniform(0, 90))
        else:
            self.d.pickaxe(q, self.rnd.uniform(0, 360))

    def corridors(self):                                        # trilho pelo meio de todo corredor; um vagonete em alguns
        for i, (name, poly) in enumerate(self.z.road_polys.items()):
            pts = [p for p in poly if all((p - Vector(r["pos"])).length > r["r"] - 2.0 for r in self.halls.values())]
            if len(pts) < 4:
                continue
            t0 = (pts[1] - pts[0]).normalized()
            off = Vector((-t0.y, t0.x)) * 1.9
            self.d.rails([(p.x + off.x, p.y + off.y) for p in pts[::2]])
            if i % 3 == 0:
                q = pts[len(pts) // 3] + off
                self.d.ore_cart((q.x, q.y), along(t0.x, t0.y), full=i % 2 == 0)

    def hub(self, name, room):
        self.echo_pad()
        x, y = room["pos"]
        d = self.d
        self.h.rings(name, self.T[name], (0.5,), y=a3.RING_Y, w=0.26)
        d.cyl("poco", self.m_std, (x, y), 2.6, 2.4, 0.5, 0.0, 8)                    # a boca do poço do elevador de chegada
        d.cyl("poco", self.m_crust, (x, y), 2.1, 2.1, 0.06, 0.5, 8)
        for k in range(4):
            q = P((x, y), 2.3, 45.0 + 90.0 * k)
            d.box("poco", self.m_wood, q, (0.3, 3.6, 0.3), 45.0, 0.0)
        d.box("poco", self.m_wood, (x, y), (4.4, 0.3, 0.4), 45.0, 3.6)
        d.box("poco", self.m_wood, (x, y), (4.4, 0.3, 0.4), -45.0, 3.6)
        self.gear((x, y), 0.0, 1.0, 3.9, (0, 0))
        self.solid((x, y), 5.0, 3.6)
        self.ring_props(name, 9, 0.86, 0.9, lambda p, a, j: self.lamp(p, 2.4), 0.6, solid=(0.6, 2.0))

    def trash(self, name, room, i):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        kind = ("vagonetes", "forja", "golens", "veio", "forja", "vagonetes")[i % 6]
        if kind == "vagonetes":                                 # pátio de manobra: girador de trilhos e vagonetes
            d.cyl("girador", self.m_iron, (x, y), 3.0, 3.0, 0.06, 0.02, 12)
            self.ring_props(name, 7, 0.66, 0.8, lambda p, a, j: d.ore_cart(p, wtang(a) + 90.0, full=j % 2 == 0), 1.2, solid=(1.6, 1.2))
        elif kind == "forja":                                   # forja: fornalhas na parede, bigornas, lingotes
            for j, (p, a) in enumerate(self.rim(name, 4, 0.96, 0.98, 0.6)):
                rd.furnace(self.z, d, p, a, j)
            def anv(p, a, j):
                if j % 2:
                    rd.anvil(d, p, wtang(a))
                else:
                    rd.ingots(d, p, wtang(a), 6)
            self.ring_props(name, 7, 0.6, 0.7, anv, 1.0, solid=(1.1, 1.0))
        elif kind == "golens":                                  # oficina dos golens: carcaças sentadas e engrenagens
            self.ring_props(name, 6, 0.78, 0.84, lambda p, a, j: self.golem(p, wtang(a)), 1.4, solid=(2.0, 2.6))
            for k in range(3):
                self.gear(P((x, y), r * 0.5, 120.0 * k + 40.0), 0.0, 0.9, 0.02, (0, 0))
        else:                                                   # veio de minério: cristais e entulho
            self.ring_props(name, 9, 0.74, 0.88, lambda p, a, j: d.crystal(p, self.rnd.uniform(0.9, 1.5), (1.0, 0.8, 0.4), n=4), 1.0, solid=(1.2, 1.6))
        self.ring_props(name, 4, 0.9, 0.94, lambda p, a, j: self.lamp(p, 2.3), 0.5, solid=(0.6, 2.0))

    def event(self, ev, room):                                  # O Elevador: a plataforma no meio do Salão (a arena cuida do resto)
        for p in ev["spots"]:
            self.pad(ev["hall"], p, 1.3, "pouso_leva")

    def secret_object(self, q, ang, room):                      # a alavanca: num pedestal baixo atrás de um monte de entulho
        d = self.d
        d.box("alavanca", self.m_iron, q, (0.6, 0.4, 0.6), wtang(ang), 0.0)
        d.box("alavanca", self.m_brass, q, (0.1, 1.1, 0.1), wtang(ang), 0.3, (0, 24))
        d.rock("alavanca", self.m_brass, loc(q, wtang(ang), 0.42, 0.0), 0.14, 1.26, 1.0)
        d.ore_pile(P(q, 1.4, math.degrees(ang) + 100.0), 5)
        d.crate(P(q, 1.4, math.degrees(ang) - 100.0), 0.9, 30.0)

    def arena(self, slot, name, room, hint, back):
        d = self.d
        x, y = room["pos"]
        r = room["r"]
        bdeg = math.degrees(back)
        self.ring_props(name, 8, 0.94, 0.97, lambda p, a, j: self.lamp(p, 2.6), 0.6, solid=(0.6, 2.2))
        if slot == "west":                                      # Capataz Autômato: 3 trilhos que atravessam a arena, a chave no fundo
            for q in hint["rails"]:
                d.rails([(q[0], q[1]), ((q[0] + q[2]) * 0.5, (q[1] + q[3]) * 0.5), (q[2], q[3])])
            w = P((x, y), r * 0.97, bdeg)
            d.box("chave", self.m_iron, w, (1.0, 0.5, 1.0), wtang(back), 0.0)
            d.box("chave", self.m_brass, w, (0.12, 1.4, 0.12), wtang(back), 0.4, (0, 20))
            self.solid(w, 1.2, 1.6)
        elif slot == "east":                                    # Golem de Escória: placas de crosta (ilhas) e canais de lava
            for q in hint["islands"]:
                d.slab("ilha_escoria", self.m_crust, self.m_std, tuple(q), 2.6, 0.12, 0.18)
            for (a0, a1) in self.arcs(name, 0.5):
                self.lava_arc((x, y), r * 0.95, a0, a1, 1.4)
        elif slot == "north":                                   # Os Engenheiros: bancadas e torretas na parede
            for q in hint["turrets"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.97, math.degrees(ang))
                d.cyl("torreta", self.m_iron, p, 0.9, 0.7, 1.2, 0.0, 8)
                d.cyl("torreta", self.m_brass, p, 0.2, 0.16, 1.8, 1.1, 6, wtang(ang), (70, 0))
                self.solid(p, 1.8, 1.6)
            self.gear(P((x, y), r * 1.02, bdeg), wtang(back), 2.2, 1.4)
        elif slot == "hall":                                    # O Elevador: plataforma grande, correntes, guinchos na parede
            d.box("elevador", self.m_wood, (x, y), (9.0, 0.06, 9.0), wtang(back), 0.02)
            for k in range(-4, 5):
                d.box("elevador", self.m_iron if k in (-4, 4) else self.m_std, loc((x, y), wtang(back), k * 1.0, 0.0), (0.1, 0.02, 9.0), wtang(back), 0.08)
            for q in hint["chains"]:
                d.cyl("elevador", self.m_iron, tuple(q), 0.3, 0.3, 0.1, 0.02, 8)
            for k in (-1, 1):
                w = P((x, y), r * 0.97, bdeg + 50.0 * k)
                self.gear(w, wtang(math.radians(bdeg + 50.0 * k)), 1.8, 1.0)
                d.box("guincho", self.m_wood, w, (1.2, 1.0, 1.4), wtang(math.radians(bdeg + 50.0 * k)), 0.0)
                self.solid(w, 2.4, 3.0)
        elif slot == "final":                                   # Durgrim: a forja-coração no fundo, bigornas, respiros de lava
            w = P((x, y), r * 1.06, bdeg)
            rot = wtang(back)
            d.box("forja_coracao", self.m_std, w, (10.0, 4.6, 3.6), rot, 0.0)
            d.box("forja_coracao", self.m_brass, w, (10.6, 0.4, 4.0), rot, 4.6)
            d.box("forja_coracao", self.m_lava, loc(w, rot, 0.0, 1.85), (4.4, 2.4, 0.12), rot, 0.5)
            for s in (-1, 1):
                d.cyl("forja_coracao", self.m_std, loc(w, rot, s * 3.6, -0.4), 0.9, 0.6, 3.0, 5.0, 6)
                self.gear(loc(w, rot, s * 6.4, 0.6), rot, 1.6, 1.2)
            for q in hint["anvils"]:
                d.blob("bigorna", self.T[name][0], tuple(q), 2.6, Y_PAD + 0.0003, 0.05, 16)
            for q in hint["vents"]:
                ang = math.atan2(q[1] - y, q[0] - x)
                p = P((x, y), r * 0.955, math.degrees(ang))
                self.lava_arc((x, y), r * 0.955, ang - 0.09, ang + 0.09, 1.3)
        else:                                                   # O Rei Sob a Pedra: o trono de pedra e as duas alavancas
            w = P((x, y), r * 0.98, bdeg)
            rot = wtang(back)
            d.box("trono", self.m_std, w, (3.0, 0.5, 2.6), rot, 0.0)
            d.box("trono", self.m_stl, loc(w, rot, 0.0, 0.2), (1.6, 0.9, 1.4), rot, 0.5)
            d.box("trono", self.m_st, loc(w, rot, 0.0, -0.6), (2.0, 4.0, 0.5), rot, 0.5)
            d.box("trono", self.m_brass, loc(w, rot, 0.0, -0.3), (1.2, 0.3, 0.2), rot, 4.2)
            self.solid(w, 3.0, 4.0)
            for q in hint["levers"]:
                d.box("alavanca", self.m_iron, tuple(q), (0.7, 0.3, 0.7), 0.0, 0.0)
                d.box("alavanca", self.m_brass, tuple(q), (0.1, 1.2, 0.1), 0.0, 0.3, (0, 22))


def _join(z, prefix):
    """Uma malha só para todos os planos de água do mesmo material (um draw em vez de dezenas)."""
    import bpy
    objs = [o for o in z.coll.objects if o.name.startswith(z.P + prefix)]
    if len(objs) < 2:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()


Temple.finish = lambda self: (_join(self.z, "agua_rasa"), _join(self.z, "agua_acida"))
Ship.finish = lambda self: (_join(self.z, "agua_poca"), _join(self.z, "agua_rombo"))

DRESS = {"frost": lambda *a: Frost().run(*a), "ship": lambda *a: Ship().run(*a), "library": lambda *a: Library().run(*a),
         "temple": lambda *a: Temple().run(*a), "deep": lambda *a: Deep().run(*a)}
