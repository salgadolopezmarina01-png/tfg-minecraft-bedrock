import json, os, uuid, zipfile

SRC_ZIP = os.path.expanduser("~/APDMinigames_Resources_1.21.8.zip")
PACK_PATH = os.path.expanduser("~/MinecraftServer_1.21.8/plugins/Geyser-Spigot/packs/APDMinigames_Bedrock.mcpack")
TMP_PATH = PACK_PATH + ".tmp"

texture_data = {
    f"apd_disc_{i}": {"textures": f"textures/items/discs/music_disc_{i}"}
    for i in range(1, 16)
}

item_texture_json = {
    "resource_pack_name": "apd_minigames_bedrock",
    "texture_name": "atlas.items",
    "texture_data": texture_data
}

manifest = {
    "format_version": 2,
    "header": {
        "name": "APDMinigames Resources Bedrock",
        "description": "Audios y discos de colores de los minijuegos TPA",
        "uuid": str(uuid.uuid4()),
        "version": [1, 0, 1],
        "min_engine_version": [1, 20, 0]
    },
    "modules": [{
        "type": "resources",
        "uuid": str(uuid.uuid4()),
        "version": [1, 0, 1]
    }]
}

with zipfile.ZipFile(PACK_PATH, "r") as zold, zipfile.ZipFile(SRC_ZIP, "r") as zjava, zipfile.ZipFile(TMP_PATH, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zold.infolist():
        if item.filename not in ("manifest.json", "textures/item_texture.json") and not item.filename.startswith("textures/items/discs/"):
            zout.writestr(item.filename, zold.read(item.filename))

    zout.writestr("manifest.json", json.dumps(manifest, indent=2))
    zout.writestr("textures/item_texture.json", json.dumps(item_texture_json, indent=2))

    copied = 0
    for i in range(1, 16):
        src_png = f"assets/minecraft/textures/item/discs/music_disc_{i}.png"
        if src_png in zjava.namelist():
            zout.writestr(f"textures/items/discs/music_disc_{i}.png", zjava.read(src_png))
            copied += 1

os.replace(TMP_PATH, PACK_PATH)
print(f"Paquete actualizado con {copied} texturas de discos y audios conservados.")
