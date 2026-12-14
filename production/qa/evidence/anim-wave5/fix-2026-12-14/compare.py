"""Recorta as folhas de poses de before/ e after/ e empilha (antes em cima, depois embaixo).
  blender -b --factory-startup --python compare.py -- <modelo> <rótulo> <ladrilho,ladrilho,...>"""
import os
import sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
name, tag, tiles = sys.argv[sys.argv.index("--") + 1:][:3]
tiles = [int(t) for t in tiles.split(",")]
W = 420


def load(p):
    img = bpy.data.images.load(p)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    return a


rows = []
for d in ("after", "before"):          # pixels do Blender: linha 0 = base da imagem
    a = load(os.path.join(HERE, d, name + "_poses.png"))
    rows.append(np.concatenate([a[:, t * W:(t + 1) * W] for t in tiles], axis=1))
out = np.concatenate(rows, axis=0)
img = bpy.data.images.new("cmp", out.shape[1], out.shape[0], alpha=True)
img.pixels = out.ravel()
img.filepath_raw = os.path.join(HERE, "compare_%s_%s.png" % (name, tag))
img.file_format = "PNG"
img.save()
