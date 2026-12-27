import gzip, os, struct
from PIL import Image

SRC = '/home/usu-tfg/MinecraftServer_1.21.8/Minigames/data/map_46.dat'
OUT_DAT = '/tmp/map_46_painted.dat'
OUT_PNG = '/tmp/map_46_preview.png'

# --- NBT lossless con preservacion de tipos y orden ---
def read_str(f):
    n = struct.unpack('>H', f.read(2))[0]
    return f.read(n).decode('utf-8')

def write_str(buf, s):
    b = s.encode('utf-8')
    buf += struct.pack('>H', len(b)) + b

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
        return (et, [read_val(f, et) for _ in range(max(0, n))])
    if t == 10:
        items = []
        while True:
            b = f.read(1)
            if not b or b[0] == 0:
                break
            k = read_str(f)
            items.append((k, b[0], read_val(f, b[0])))
        return items
    if t == 11:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}i', f.read(4 * n))) if n > 0 else []
    if t == 12:
        n = struct.unpack('>i', f.read(4))[0]
        return list(struct.unpack(f'>{n}q', f.read(8 * n))) if n > 0 else []
    raise ValueError(f'Tipo NBT desconocido: {t}')

def write_val(buf, t, v):
    if t == 1: buf += struct.pack('>b', v)
    elif t == 2: buf += struct.pack('>h', v)
    elif t == 3: buf += struct.pack('>i', v)
    elif t == 4: buf += struct.pack('>q', v)
    elif t == 5: buf += struct.pack('>f', v)
    elif t == 6: buf += struct.pack('>d', v)
    elif t == 7: buf += struct.pack('>i', len(v)) + v
    elif t == 8: write_str(buf, v)
    elif t == 9:
        et, arr = v
        buf += bytes([et]) + struct.pack('>i', len(arr))
        for item in arr:
            write_val(buf, et, item)
    elif t == 10:
        for k, kt, kv in v:
            buf += bytes([kt])
            write_str(buf, k)
            write_val(buf, kt, kv)
        buf += b'\x00'
    elif t == 11:
        buf += struct.pack('>i', len(v)) + (struct.pack(f'>{len(v)}i', *v) if v else b'')
    elif t == 12:
        buf += struct.pack('>i', len(v)) + (struct.pack(f'>{len(v)}q', *v) if v else b'')

def load_nbt(path):
    with gzip.open(path, 'rb') as f:
        raw = f.read()
    import io
    bio = io.BytesIO(raw)
    rt = bio.read(1)[0]
    rn = read_str(bio)
    rv = read_val(bio, rt)
    return raw, rt, rn, rv

def encode_nbt(rt, rn, rv):
    buf = bytearray([rt])
    write_str(buf, rn)
    write_val(buf, rt, rv)
    return bytes(buf)

# --- Fuente pixel art compacta (mayusculas) ---
FONT = {
    'A': (3, 0, ['.#.', '#.#', '###', '#.#', '#.#']),
    'C': (3, 0, ['.##', '#..', '#..', '#..', '.##']),
    'E': (3, 0, ['###', '#..', '##.', '#..', '###']),
    'F': (3, 0, ['###', '#..', '##.', '#..', '#..']),
    'G': (4, 0, ['.###', '#...', '#.##', '#..#', '.###']),
    'H': (3, 0, ['#.#', '#.#', '###', '#.#', '#.#']),
    'I': (1, 0, ['#', '#', '#', '#', '#']),
    'L': (3, 0, ['#..', '#..', '#..', '#..', '###']),
    'M': (5, 0, ['#...#', '##.##', '#.#.#', '#...#', '#...#']),
    'N': (4, 0, ['#..#', '##.#', '#.##', '#..#', '#..#']),
    'Ñ': (4, -3, ['.#.#', '#.#.', '....', '#..#', '##.#', '#.##', '#..#', '#..#']),
    'O': (3, 0, ['.#.', '#.#', '#.#', '#.#', '.#.']),
    'P': (3, 0, ['##.', '#.#', '##.', '#..', '#..']),
    'R': (3, 0, ['##.', '#.#', '##.', '#.#', '#.#']),
    'S': (3, 0, ['.##', '#..', '.#.', '..#', '##.']),
    'T': (3, 0, ['###', '.#.', '.#.', '.#.', '.#.']),
    'U': (3, 0, ['#.#', '#.#', '#.#', '#.#', '###']),
}

# Color ID de mapa = base_id * 4 + shade (2 = tono brillante, 3 = oscuro)
WHITE = 8 * 4 + 2       # 34: (255,255,255)
BLACK = 29 * 4 + 3      # 119: (13,13,13)
BANNER_COLOR = {
    'orange':  15 * 4 + 2,  # 62
    'magenta': 16 * 4 + 2,  # 66
    'yellow':  18 * 4 + 2,  # 74
    'lime':    19 * 4 + 2,  # 78
    'pink':    20 * 4 + 2,  # 82
    'brown':   26 * 4 + 2,  # 106
}

# Ajustes manuales suaves (center_x, text_y, banner_top_y) para evitar solapes y borde
LAYOUT = {
    'Piña':      (105, 91, 80),
    'Tomate':    (78,  91, 82),
    'Lechuga':   (47,  98, 89),
    'Pimiento':  (107, 111, 102),
    'Principal': (74,  120, 110),
    'Fresa':     (28,  121, 112),
}

def set_px(colors, x, y, val):
    if 0 <= x < 128 and 0 <= y < 128:
        colors[y * 128 + x] = val

def draw_banner_icon(colors, cx, top_y, color_id):
    x0 = cx - 2
    for dy in range(6):
        for dx in range(5):
            border = (dx in (0, 4) or dy in (0, 5))
            set_px(colors, x0 + dx, top_y + dy, BLACK if border else color_id)
    # Palo inferior del estandarte
    set_px(colors, cx, top_y + 6, BLACK)

def draw_text(colors, text, center_x, top_y):
    s = text.upper()
    total_w = sum(FONT[ch][0] for ch in s) + (len(s) - 1)
    x0 = center_x - total_w // 2
    fg = []
    cur_x = x0
    for ch in s:
        w, yoff, rows = FONT[ch]
        for r_idx, row in enumerate(rows):
            for c_idx, c in enumerate(row):
                if c == '#':
                    fg.append((cur_x + c_idx, top_y + yoff + r_idx))
        cur_x += w + 1
    # Contorno oscuro de 1 px alrededor del texto para alta legibilidad
    for px, py in fg:
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                if ox or oy:
                    set_px(colors, px + ox, py + oy, BLACK)
    for px, py in fg:
        set_px(colors, px, py, WHITE)
    print(f"  Etiqueta '{s}': x=[{x0}..{x0+total_w-1}] y={top_y}")

# Paleta base para la vista previa PNG
BASE_RGB = [
    (0,0,0),(127,178,56),(247,233,163),(199,199,199),(255,0,0),(160,160,255),
    (167,167,167),(0,124,0),(255,255,255),(164,168,184),(151,109,77),(112,112,112),
    (64,64,255),(143,119,72),(255,252,245),(216,127,51),(178,76,216),(102,153,216),
    (229,229,51),(127,204,25),(242,127,165),(76,76,76),(153,153,153),(76,127,153),
    (127,63,178),(51,76,178),(102,76,51),(102,127,51),(153,51,51),(25,25,25),
    (250,238,77),(92,219,213),(74,128,255),(0,217,58),(129,86,49),(112,2,0),
    (209,177,161),(159,82,36),(149,87,108),(112,108,138),(186,133,36),(103,117,53),
    (160,77,78),(57,41,35),(135,107,98),(87,92,92),(122,73,88),(76,62,92),
    (76,50,35),(76,82,42),(142,60,46),(37,22,16),(189,48,49),(148,63,97),
    (92,25,29),(22,126,134),(58,142,140),(86,44,62),(20,180,133),(100,100,100),
    (216,175,147),(127,167,150),
]
SHADE = (180, 220, 255, 135)

def render_png(colors, out_path):
    img = Image.new('RGB', (128, 128))
    px = img.load()
    for y in range(128):
        for x in range(128):
            val = colors[y * 128 + x]
            bid, sh = val >> 2, val & 3
            if bid == 0 or bid >= len(BASE_RGB):
                px[x, y] = (198, 173, 129)
            else:
                r, g, b = BASE_RGB[bid]
                m = SHADE[sh]
                px[x, y] = (r * m // 255, g * m // 255, b * m // 255)
    img.resize((512, 512), Image.NEAREST).save(out_path)

raw, rt, rn, rv = load_nbt(SRC)
assert encode_nbt(rt, rn, rv) == raw, 'El round-trip NBT no coincidio exactamente'
print('Round-trip NBT OK (identico byte por byte)')

# Modificar compound 'data'
new_rv = []
for k, kt, kv in rv:
    if k == 'data' and kt == 10:
        data_dict = {ek: (ekt, ekv) for ek, ekt, ekv in kv}
        cx = data_dict['xCenter'][1]
        cz = data_dict['zCenter'][1]
        colors = bytearray(data_dict['colors'][1])
        banners = data_dict['banners'][1][1]
        print(f"Procesando {len(banners)} estandartes (center=({cx},{cz})):")
        for b_fields in banners:
            bd = {bk: bv for bk, _, bv in b_fields}
            name = bd['name']
            color = bd['color']
            wx, wy, wz = bd['pos']
            px_x = wx - (cx - 64)
            px_z = wz - (cz - 64)
            lcx, ly, btop = LAYOUT[name]
            print(f"  {name} ({color}) world=({wx},{wz}) -> mapa=({px_x},{px_z}) icon_top={btop}")
            draw_banner_icon(colors, px_x, btop, BANNER_COLOR[color])
            draw_text(colors, name, lcx, ly)
        render_png(colors, OUT_PNG)
        new_data = []
        has_locked = False
        for ek, ekt, ekv in kv:
            if ek == 'banners':
                continue  # Evita texto duplicado en Java Edition
            if ek == 'colors':
                new_data.append((ek, ekt, bytes(colors)))
            elif ek == 'locked':
                new_data.append((ek, 1, 1))
                has_locked = True
            else:
                new_data.append((ek, ekt, ekv))
        if not has_locked:
            new_data.append(('locked', 1, 1))
        new_rv.append((k, kt, new_data))
    else:
        new_rv.append((k, kt, kv))

out_raw = encode_nbt(rt, rn, new_rv)
with gzip.open(OUT_DAT, 'wb') as f:
    f.write(out_raw)
print(f"Generado: {OUT_DAT} ({os.path.getsize(OUT_DAT)} bytes)")
print(f"Vista previa: {OUT_PNG}")
