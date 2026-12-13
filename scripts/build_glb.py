"""Generate outfit.glb (mannequin + kemeja mandarin + rok tenun) tanpa Blender.

Semua geometri parametrik: lathe (revolusi elips) untuk badan/rok/kerah, tube untuk lengan.
Tekstur: masterJPG2.jpg diposterize -> textile.png, di-repeat 4x keliling rok.
Jalankan: python3 scripts/build_glb.py
"""
import json
import math
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TAU = math.tau


# ---------------------------------------------------------------- geometry ---
class Part:
    def __init__(self, material: str, texcoord: bool = False):
        self.material = material
        self.texcoord = texcoord
        self.pos: list[tuple[float, float, float]] = []
        self.uv: list[tuple[float, float]] = []
        self.hint: list[tuple[float, float, float]] = []
        self.idx: list[int] = []

    def add(self, p, uv=(0.0, 0.0), hint=(0.0, 0.0, 1.0)):
        self.pos.append(p)
        self.uv.append(uv)
        self.hint.append(hint)
        return len(self.pos) - 1

    def tri(self, a, b, c):
        self.idx += [a, b, c]

    def quad(self, a, b, c, d):
        self.tri(a, b, c)
        self.tri(a, c, d)

    def finish(self):
        return sum(p[0] * h[0] + p[1] * h[1] + p[2] * h[2] for p, h in zip(self.pos, self.hint))


def lathe(part, profile, segs=64, u_rep=1.0, a0=0.0, a1=TAU, closed=True, r_off=0.0,
          v_top_zero=False, hint_center=(0.0, 0.0)):
    """profile: [(y, rx, rz), ...] urut bawah->atas."""
    # panjang busur profil untuk v yang tidak melar
    cum = [0.0]
    for i in range(1, len(profile)):
        y0, rx0, rz0 = profile[i - 1]
        y1, rx1, rz1 = profile[i]
        cum.append(cum[-1] + math.hypot(y1 - y0, (rx1 - rx0 + rz1 - rz0) / 2))
    total = cum[-1] or 1.0

    n = segs + 1 if closed else segs + 1
    rings = []
    for i, (y, rx, rz) in enumerate(profile):
        rx += r_off
        rz += r_off
        t = 0.0 if total == 0 else cum[i] / total
        v = 1.0 - t if v_top_zero else t
        ring = []
        for j in range(n):
            f = j / segs
            a = a0 + (a1 - a0) * f
            x, z = math.cos(a) * rx, math.sin(a) * rz
            ring.append(part.add((x, y, z), (f * u_rep, v),
                                 (x - hint_center[0], 0.0, z - hint_center[1])))
        rings.append(ring)

    for i in range(len(rings) - 1):
        lo, hi = rings[i], rings[i + 1]
        for j in range(n - 1):
            part.quad(lo[j], lo[j + 1], hi[j + 1], hi[j])
    return rings


def ellipsoid(part, center, radii, segs=32, rings=20):
    cx, cy, cz = center
    rx, ry, rz = radii
    ring_list = []
    for k in range(rings):
        phi = -math.pi / 2 + math.pi * k / (rings - 1)
        dy, r = math.sin(phi) * ry, math.cos(phi)
        ring = []
        for j in range(segs + 1):
            a = TAU * j / segs
            x, z = math.cos(a) * rx * r, math.sin(a) * rz * r
            ring.append(part.add((cx + x, cy + dy, cz + z), (j / segs, 1 - k / (rings - 1)),
                                 (x, dy, z)))
        ring_list.append(ring)
    for k in range(rings - 1):
        lo, hi = ring_list[k], ring_list[k + 1]
        for j in range(segs):
            part.quad(lo[j], lo[j + 1], hi[j + 1], hi[j])


def tube(part, path, radii, segs=20):
    """path: [p0, p1, ...]; radii: radius per path point."""
    rings = []
    for i, p in enumerate(path):
        prev = path[max(i - 1, 0)]
        nxt = path[min(i + 1, len(path) - 1)]
        t = (nxt[0] - prev[0], nxt[1] - prev[1], nxt[2] - prev[2])
        ln = math.dist((0, 0, 0), t) or 1.0
        t = (t[0] / ln, t[1] / ln, t[2] / ln)
        up = (0.0, 1.0, 0.0) if abs(t[1]) < 0.9 else (1.0, 0.0, 0.0)
        n1 = (t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0])
        ln1 = math.dist((0, 0, 0), n1) or 1.0
        n1 = (n1[0] / ln1, n1[1] / ln1, n1[2] / ln1)
        n2 = (t[1] * n1[2] - t[2] * n1[1], t[2] * n1[0] - t[0] * n1[2], t[0] * n1[1] - t[1] * n1[0])
        r = radii[i]
        ring = []
        for j in range(segs + 1):
            a = TAU * j / segs
            d = (math.cos(a) * n1[0] + math.sin(a) * n2[0],
                 math.cos(a) * n1[1] + math.sin(a) * n2[1],
                 math.cos(a) * n1[2] + math.sin(a) * n2[2])
            ring.append(part.add((p[0] + d[0] * r, p[1] + d[1] * r, p[2] + d[2] * r),
                                 (j / segs, i / (len(path) - 1)), d))
        rings.append(ring)
    for i in range(len(rings) - 1):
        lo, hi = rings[i], rings[i + 1]
        for j in range(segs):
            part.quad(lo[j], lo[j + 1], hi[j + 1], hi[j])


def mirror_x(part):
    for i, (x, y, z) in enumerate(part.pos):
        part.pos[i] = (-x, y, z)
    for i, (x, y, z) in enumerate(part.hint):
        part.hint[i] = (-x, y, z)


def normals(part):
    n = [(0.0, 0.0, 0.0)] * len(part.pos)
    acc = [[0.0, 0.0, 0.0] for _ in part.pos]
    for i in range(0, len(part.idx), 3):
        a, b, c = part.idx[i], part.idx[i + 1], part.idx[i + 2]
        pa, pb, pc = part.pos[a], part.pos[b], part.pos[c]
        e1 = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        e2 = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nx = e1[1] * e2[2] - e1[2] * e2[1]
        ny = e1[2] * e2[0] - e1[0] * e2[2]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        if nx * part.hint[a][0] + ny * part.hint[a][1] + nz * part.hint[a][2] < 0:
            part.idx[i + 1], part.idx[i + 2] = c, b
            nx, ny, nz = -nx, -ny, -nz
            b, c = c, b
        for k in (a, b, c):
            acc[k][0] += nx
            acc[k][1] += ny
            acc[k][2] += nz
    out = []
    for x, y, z in acc:
        ln = math.sqrt(x * x + y * y + z * z) or 1.0
        out.append((x / ln, y / ln, z / ln))
    return out


# ------------------------------------------------------------------ model ---
def build():
    parts = []

    # rok tenun (hem -> pinggang). v=0 di pinggang = baris pertama gambar di atas.
    skirt = Part("textile", texcoord=True)
    lathe(skirt, [(0.06, 0.222, 0.184), (0.25, 0.216, 0.179), (0.45, 0.207, 0.171),
                  (0.65, 0.197, 0.163), (0.85, 0.187, 0.153), (1.00, 0.178, 0.144),
                  (1.02, 0.172, 0.138)], segs=96, u_rep=4.0, v_top_zero=True)
    parts.append(skirt)

    # waistband + tali samping
    band = Part("navy")
    lathe(band, [(1.01, 0.176, 0.142), (1.10, 0.180, 0.146), (1.15, 0.174, 0.141)], segs=96)
    tie = Part("navy")
    lathe(tie, [(0.82, 0.030, 0.004), (1.12, 0.030, 0.004)], segs=6, a0=-0.18, a1=0.18,
          closed=False, r_off=0.0)
    for i, (x, y, z) in enumerate(tie.pos):
        tie.pos[i] = (x * 1.0 + 0.175, y, z * 1.0 - 0.10)
    parts += [band, tie]

    # kemeja
    shirt = Part("white")
    lathe(shirt, [(1.14, 0.170, 0.136), (1.20, 0.172, 0.139), (1.28, 0.181, 0.144),
                  (1.35, 0.189, 0.146), (1.41, 0.195, 0.138), (1.45, 0.170, 0.110),
                  (1.462, 0.090, 0.072), (1.470, 0.070, 0.058)], segs=72)
    parts.append(shirt)

    # lengan dibangun sekali di sisi +x lalu dicerminkan: simetri dijamin, tanpa twist frame
    sleeve = Part("white")
    sleeve_path = [(0.030, 1.398, 0.000), (0.105, 1.400, 0.000), (0.170, 1.390, 0.000),
                   (0.222, 1.348, 0.005), (0.262, 1.290, 0.010), (0.290, 1.212, 0.015),
                   (0.308, 1.128, 0.020), (0.316, 1.055, 0.025), (0.318, 1.030, 0.028)]
    tube(sleeve, sleeve_path, [0.090, 0.090, 0.082, 0.070, 0.062, 0.057, 0.052, 0.047, 0.045],
         segs=24)
    parts.append(sleeve)
    mirrored = Part("white")
    mirrored.pos = list(sleeve.pos); mirrored.uv = list(sleeve.uv)
    mirrored.hint = list(sleeve.hint); mirrored.idx = list(sleeve.idx)
    mirror_x(mirrored)
    parts.append(mirrored)

    for side in (1, -1):
        hand = Part("skin")
        ellipsoid(hand, (side * 0.318, 1.012, 0.030), (0.049, 0.055, 0.049), segs=18, rings=12)
        parts.append(hand)

        foot = Part("skin")
        ellipsoid(foot, (side * 0.080, 0.040, 0.050), (0.048, 0.040, 0.100), segs=18, rings=12)
        parts.append(foot)

        ankle = Part("skin")
        lathe(ankle, [(0.02, 0.033, 0.033), (0.22, 0.036, 0.036)], segs=16)
        for i, (x, y, z) in enumerate(ankle.pos):
            ankle.pos[i] = (x + side * 0.080, y, z + 0.020)
        parts.append(ankle)

    # kerah mandarin, plaket, saku
    collar = Part("white")
    lathe(collar, [(1.432, 0.082, 0.070), (1.462, 0.076, 0.066), (1.492, 0.069, 0.061),
                   (1.512, 0.064, 0.058)], segs=40)
    parts.append(collar)

    placket = Part("white")
    lathe(placket, [(1.16, 0.174, 0.140), (1.30, 0.189, 0.150), (1.42, 0.209, 0.139)],
          segs=4, a0=math.radians(-4.5), a1=math.radians(4.5), closed=False, r_off=0.004)
    parts.append(placket)

    pocket = Part("white")
    lathe(pocket, [(1.255, 0.190, 0.151), (1.330, 0.196, 0.149)],
          segs=4, a0=math.radians(16), a1=math.radians(46), closed=False, r_off=0.003)
    parts.append(pocket)

    # leher + kepala + kancing kecil
    neck = Part("skin")
    lathe(neck, [(1.40, 0.046, 0.046), (1.56, 0.044, 0.044)], segs=20)
    parts.append(neck)

    head = Part("skin")
    ellipsoid(head, (0.0, 1.635, 0.0), (0.083, 0.105, 0.088), segs=32, rings=22)
    parts.append(head)

    return parts


# ------------------------------------------------------------------- glTF ---
def pack(root: Path):
    img = Image.open(root / "masterJPG2.jpg").convert("RGB")
    tex = img.quantize(colors=16, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    tex_path = root / "textile.png"
    tex.save(tex_path, optimize=True)
    png = tex_path.read_bytes()

    parts = build()
    blob = bytearray()
    views, accessors, primitives = [], [], []
    materials = ["textile", "white", "skin", "navy"]
    mat_index = {name: i for i, name in enumerate(materials)}

    def add_view(data: bytes, target: int | None = None):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data),
                      **({"target": target} if target else {})})
        blob.extend(data)
        return len(views) - 1

    def add_accessor(view, comp, count, typ, minmax=None):
        acc = {"bufferView": view, "componentType": comp, "count": count, "type": typ}
        if minmax:
            acc["min"], acc["max"] = minmax
        accessors.append(acc)
        return len(accessors) - 1

    for part in parts:
        assert part.finish() > 0, f"winding salah di {part.material}"
        nrm = normals(part)
        # POSITION
        pdat = b"".join(struct.pack("<3f", *p) for p in part.pos)
        pv = add_view(pdat, 34962)
        pmin = [min(p[i] for p in part.pos) for i in range(3)]
        pmax = [max(p[i] for p in part.pos) for i in range(3)]
        pos_acc = add_accessor(pv, 5126, len(part.pos), "VEC3", [pmin, pmax])
        # NORMAL
        ndat = b"".join(struct.pack("<3f", *n) for n in nrm)
        nrm_acc = add_accessor(add_view(ndat, 34962), 5126, len(nrm), "VEC3")
        attrs = {"POSITION": pos_acc, "NORMAL": nrm_acc}
        if part.texcoord:
            uvdat = b"".join(struct.pack("<2f", *uv) for uv in part.uv)
            attrs["TEXCOORD_0"] = add_accessor(add_view(uvdat, 34962), 5126, len(part.uv), "VEC2")
        idat = b"".join(struct.pack("<I", i) for i in part.idx)
        idx_acc = add_accessor(add_view(idat, 34963), 5125, len(part.idx), "SCALAR")
        primitives.append({"attributes": attrs, "indices": idx_acc,
                           "material": mat_index[part.material]})

    img_view = add_view(png)

    gltf = {
        "asset": {"version": "2.0", "generator": "tenun procedural build"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "tenun-outfit"}],
        "meshes": [{"name": "outfit", "primitives": primitives}],
        "materials": [
            {"name": "textile", "doubleSided": True, "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.85}},
            {"name": "white", "pbrMetallicRoughness": {
                "baseColorFactor": [0.95, 0.94, 0.92, 1.0], "metallicFactor": 0.0,
                "roughnessFactor": 0.9}},
            {"name": "skin", "pbrMetallicRoughness": {
                "baseColorFactor": [0.88, 0.82, 0.74, 1.0], "metallicFactor": 0.0,
                "roughnessFactor": 0.65}},
            {"name": "navy", "pbrMetallicRoughness": {
                "baseColorFactor": [0.133, 0.125, 0.208, 1.0], "metallicFactor": 0.0,
                "roughnessFactor": 0.9}},
        ],
        "textures": [{"sampler": 0, "source": 0}],
        "images": [{"bufferView": img_view, "mimeType": "image/png"}],
        "samplers": [{"magFilter": 9728, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": 0}],
    }

    while len(blob) % 4:
        blob.append(0)
    gltf["buffers"][0]["byteLength"] = len(blob)

    js = json.dumps(gltf, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "

    total = 12 + 8 + len(js) + 8 + len(blob)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(js), 0x4E4F534A) + js
    out += struct.pack("<II", len(blob), 0x004E4942) + blob
    (root / "outfit.glb").write_bytes(out)

    verts = sum(len(p.pos) for p in parts)
    tris = sum(len(p.idx) for p in parts) // 3
    print(f"outfit.glb  {len(out)/1024:.0f} KB | {len(parts)} primitives | {verts} verts | {tris} tris")
    print(f"textile.png {tex.size[0]}x{tex.size[1]} | 16 warna | {len(png)/1024:.0f} KB")


if __name__ == "__main__":
    pack(ROOT)
