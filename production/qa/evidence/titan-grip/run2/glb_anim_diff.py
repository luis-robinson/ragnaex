"""glb_anim_diff.py <a.glb> <b.glb>: clipes cujas curvas diferem (por nome) + se o resto do arquivo (malhas, nós) é igual."""
import hashlib
import json
import struct
import sys


def load(p):
    b = open(p, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + n])
    bin_ = b[20 + n + 8:]
    return js, bin_


def acc(js, bin_, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "VEC2": 2, "MAT4": 16}[a["type"]] * {5126: 4, 5123: 2, 5121: 1, 5125: 4}[a["componentType"]]
    return bin_[o:o + size * a["count"]]


def anims(p):
    js, bin_ = load(p)
    out = {}
    for an in js["animations"]:
        h = hashlib.md5()
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            h.update(("%s/%s" % (js["nodes"][ch["target"]["node"]]["name"], ch["target"]["path"])).encode())
            h.update(acc(js, bin_, s["input"]))
            h.update(acc(js, bin_, s["output"]))
        out[an["name"]] = h.hexdigest()
    mesh = hashlib.md5()
    for m in js["meshes"]:
        mesh.update(m["name"].encode())
        for pr in m["primitives"]:
            for k in sorted(pr["attributes"]):
                mesh.update(acc(js, bin_, pr["attributes"][k]))
            mesh.update(acc(js, bin_, pr["indices"]))
    return out, mesh.hexdigest(), len(js["meshes"])


a, ma, na = anims(sys.argv[1])
b, mb, nb = anims(sys.argv[2])
print("clipes", len(a), len(b), "malhas", na, nb, "malhas iguais:", ma == mb)
print("diferentes:", sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)))
