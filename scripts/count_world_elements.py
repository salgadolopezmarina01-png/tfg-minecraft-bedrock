import glob, os, struct, sys, zlib

def read_tag(t, buf, p):
    if t == 0: return None, p
    if t == 1: return struct.unpack(">b", buf[p:p+1])[0], p + 1
    if t == 2: return struct.unpack(">h", buf[p:p+2])[0], p + 2
    if t == 3: return struct.unpack(">i", buf[p:p+4])[0], p + 4
    if t == 4: return struct.unpack(">q", buf[p:p+8])[0], p + 8
    if t == 5: return struct.unpack(">f", buf[p:p+4])[0], p + 4
    if t == 6: return struct.unpack(">d", buf[p:p+8])[0], p + 8
    if t == 7:
        n = struct.unpack(">i", buf[p:p+4])[0]
        return buf[p+4:p+4+n], p + 4 + n
    if t == 8:
        n = struct.unpack(">H", buf[p:p+2])[0]
        return buf[p+2:p+2+n].decode("utf-8", "replace"), p + 2 + n
    if t == 9:
        sub_t = buf[p]
        n = struct.unpack(">i", buf[p+1:p+5])[0]
        p += 5
        items = []
        for _ in range(n):
            v, p = read_tag(sub_t, buf, p)
            items.append(v)
        return items, p
    if t == 10:
        d = {}
        while True:
            sub_t = buf[p]
            p += 1
            if sub_t == 0: break
            name, p = read_tag(8, buf, p)
            val, p = read_tag(sub_t, buf, p)
            d[name] = val
        return d, p
    if t == 11:
        n = struct.unpack(">i", buf[p:p+4])[0]
        return list(struct.unpack(f">{n}i", buf[p+4:p+4+4*n])), p + 4 + 4*n
    if t == 12:
        n = struct.unpack(">i", buf[p:p+4])[0]
        return list(struct.unpack(f">{n}q", buf[p+4:p+4+8*n])), p + 4 + 8*n
    raise ValueError(f"Tag desconocido: {t}")

def parse_mca_folder(folder, key):
    records = []
    for path in glob.glob(os.path.join(folder, "*.mca")):
        data = open(path, "rb").read()
        for i in range(1024):
            off = struct.unpack(">I", b"\x00" + data[i*4:i*4+3])[0] * 4096
            if off and off + 5 < len(data):
                ln, comp = struct.unpack(">IB", data[off:off+5])
                if comp == 2 and off + 5 + ln - 1 <= len(data):
                    raw = zlib.decompress(data[off+5:off+5+ln-1])
                    if raw[0] == 10:
                        root, _ = read_tag(10, raw, 1)
                        records.extend(root.get(key, []))
    return records

world_dir = os.path.expanduser(sys.argv[1])
block_entities = parse_mca_folder(os.path.join(world_dir, "region"), "block_entities")
entities = parse_mca_folder(os.path.join(world_dir, "entities"), "Entities")

cmd_blocks = [b for b in block_entities if "command_block" in b.get("id", "")]
cmd_non_empty = [b for b in cmd_blocks if b.get("Command", "").strip()]
signs = [b for b in block_entities if "sign" in b.get("id", "")]
frames = [e for e in entities if "item_frame" in e.get("id", "")]
stands = [e for e in entities if e.get("id", "") == "minecraft:armor_stand"]

print(f"=== AUDITORÍA MUNDO JAVA: {os.path.basename(world_dir)} ===")
print(f"Bloques de comandos totales: {len(cmd_blocks)} (con comando escrito: {len(cmd_non_empty)})")
for b in cmd_non_empty:
    print(f"  - [{b.get('x')}, {b.get('y')}, {b.get('z')}] ({b.get('id')}): {b.get('Command')}")
print(f"Carteles (signs/hanging_signs): {len(signs)}")
print(f"Marcos de ítems (item_frame/glow_item_frame): {len(frames)}")
print(f"Armor stands: {len(stands)}")
