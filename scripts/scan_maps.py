import glob, gzip, os, struct

def read_str(f):
    n = struct.unpack('>H', f.read(2))[0]
    return f.read(n).decode('utf-8', 'replace')

def read_val(f, t):
    if t == 1: return struct.unpack('>b', f.read(1))[0]
    if t == 2: return struct.unpack('>h', f.read(2))[0]
    if t == 3: return struct.unpack('>i', f.read(4))[0]
    if t == 4: return struct.unpack('>q', f.read(8))[0]
    if t == 5: return struct.unpack('>f', f.read(4))[0]
    if t == 6: return struct.unpack('>d', f.read(8))[0]
    if t == 7:
        n = struct.unpack('>i', f.read(4))[0]
        return f.read(n)
    if t == 8: return read_str(f)
    if t == 9:
        et = f.read(1)[0]
        n = struct.unpack('>i', f.read(4))[0]
        return [read_val(f, et) for _ in range(max(0, n))]
    if t == 10:
        d = {}
        while True:
            b = f.read(1)
            if not b or b[0] == 0:
                break
            k = read_str(f)
            d[k] = read_val(f, b[0])
        return d
    if t == 11:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}i', f.read(4 * n))) if n > 0 else []
    if t == 12:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}q', f.read(8 * n))) if n > 0 else []
    raise ValueError(f'Tipo NBT desconocido: {t}')

def load_nbt(path):
    with gzip.open(path, 'rb') as f:
        t = f.read(1)[0]
        read_str(f)
        return read_val(f, t)

meta = []
for p in sorted(glob.glob('/home/usu-tfg/MinecraftServer_1.21.8/Minigames/data/map_*.dat')):
    try:
        d = load_nbt(p).get('data', {})
        meta.append((os.path.basename(p), d))
    except Exception as e:
        print(f"ERROR {os.path.basename(p)}: {e}")

with_banners = [(name, d) for name, d in meta if d.get('banners')]
print(f"Total mapas: {len(meta)} | Con banners: {len(with_banners)}")

for name, d in with_banners:
    s = d.get('scale', 0)
    cx, cz = d.get('xCenter'), d.get('zCenter')
    span = 128 * (1 << s)
    print(f"\n=== {name} | scale={s} center=({cx},{cz}) span={span} locked={d.get('locked')} dim={d.get('dimension')} frames={len(d.get('frames', []))} ===")
    for b in d.get('banners', []):
        print("  banner:", b)
    for n2, d2 in meta:
        if n2 != name and d2.get('scale') == s and d2.get('dimension') == d.get('dimension'):
            dx, dz = abs(d2.get('xCenter', 0) - cx), abs(d2.get('zCenter', 0) - cz)
            if (dx == span and dz == 0) or (dz == span and dx == 0):
                print(f"  VECINO: {n2} center=({d2.get('xCenter')},{d2.get('zCenter')}) locked={d2.get('locked')} banners={len(d2.get('banners', []))} frames={len(d2.get('frames', []))}")

for target in ('map_46.dat', 'map_47.dat'):
    for name, d in meta:
        if name == target:
            print(f"\n[CHECK] {name}: scale={d.get('scale')} center=({d.get('xCenter')},{d.get('zCenter')}) locked={d.get('locked')} dim={d.get('dimension')} banners={len(d.get('banners', []))} frames={len(d.get('frames', []))}")
