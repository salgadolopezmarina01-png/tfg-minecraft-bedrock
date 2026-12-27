import gzip, os, struct

ORIG = '/home/usu-tfg/MinecraftServer_1.21.8/Minigames/data/map_46.dat'
PAINTED = '/tmp/map_46_painted.dat'
OUT = '/tmp/map46_overlay.bin'

def read_val(f, t):
    if t == 1: return struct.unpack('>b', f.read(1))[0]
    if t == 2: return struct.unpack('>h', f.read(2))[0]
    if t == 3: return struct.unpack('>i', f.read(4))[0]
    if t == 4: return struct.unpack('>q', f.read(8))[0]
    if t == 5: return struct.unpack('>f', f.read(4))[0]
    if t == 6: return struct.unpack('>d', f.read(8))[0]
    if t == 7: return f.read(struct.unpack('>i', f.read(4))[0])
    if t == 8: return f.read(struct.unpack('>H', f.read(2))[0]).decode('utf-8', 'replace')
    if t == 9:
        et = f.read(1)[0]
        n = struct.unpack('>i', f.read(4))[0]
        return [read_val(f, et) for _ in range(max(0, n))]
    if t == 10:
        d = {}
        while True:
            b = f.read(1)
            if not b or b[0] == 0:
                return d
            k = f.read(struct.unpack('>H', f.read(2))[0]).decode('utf-8', 'replace')
            d[k] = read_val(f, b[0])
    if t == 11:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}i', f.read(4 * n))) if n > 0 else []
    if t == 12:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}q', f.read(8 * n))) if n > 0 else []
    raise ValueError(f'Tipo NBT desconocido: {t}')

def load_colors(path):
    with gzip.open(path, 'rb') as f:
        rt = f.read(1)[0]
        f.read(struct.unpack('>H', f.read(2))[0])
        return read_val(f, rt)['data']['colors']

orig = load_colors(ORIG)
painted = load_colors(PAINTED)
assert len(orig) == 16384 and len(painted) == 16384

out = bytearray()
vals = set()
for i in range(16384):
    if orig[i] != painted[i]:
        out += struct.pack('BBB', i & 127, i >> 7, painted[i])
        vals.add(painted[i])

with open(OUT, 'wb') as f:
    f.write(out)

print(f'Pixeles overlay: {len(out)//3} | Bytes: {len(out)} | Colores min/max: {min(vals)}/{max(vals)}')
