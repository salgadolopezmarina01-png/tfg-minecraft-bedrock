import json, os, uuid, zipfile

SRC_ZIP = os.path.expanduser("~/APDMinigames_Resources_1.21.8.zip")
OUT_PACK = os.path.expanduser("~/MinecraftServer_1.21.8/plugins/Geyser-Spigot/packs/APDMinigames_Bedrock.mcpack")

with zipfile.ZipFile(SRC_ZIP, "r") as zin:
    java_sounds = json.loads(zin.read("assets/minecraft/sounds.json").decode("utf-8"))
    sound_defs = {}

    for event_name, cfg in java_sounds.items():
        clean_event = event_name.replace("minecraft:", "", 1)
        sound_list = []
        for s in cfg.get("sounds", []):
            raw_path = (s["name"] if isinstance(s, dict) else s).replace("minecraft:", "", 1)
            sound_list.append({"name": f"sounds/{raw_path}", "stream": True})
        entry = {"category": "neutral", "sounds": sound_list}
        sound_defs[clean_event] = entry
        sound_defs[f"minecraft:{clean_event}"] = entry

    manifest = {
        "format_version": 2,
        "header": {
            "name": "APDMinigames Sounds Bedrock",
            "description": "Audios de los minijuegos TPA adaptados para Bedrock",
            "uuid": str(uuid.uuid4()),
            "version": [1, 0, 0],
            "min_engine_version": [1, 20, 0]
        },
        "modules": [{
            "type": "resources",
            "uuid": str(uuid.uuid4()),
            "version": [1, 0, 0]
        }]
    }

    os.makedirs(os.path.dirname(OUT_PACK), exist_ok=True)
    with zipfile.ZipFile(OUT_PACK, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("manifest.json", json.dumps(manifest, indent=2))
        zout.writestr(
            "sounds/sound_definitions.json",
            json.dumps({"format_version": "1.14.0", "sound_definitions": sound_defs}, indent=2)
        )
        if "pack.png" in zin.namelist():
            zout.writestr("pack_icon.png", zin.read("pack.png"))

        ogg_count = 0
        for item in zin.infolist():
            if item.filename.startswith("assets/minecraft/sounds/") and item.filename.endswith(".ogg"):
                rel_path = item.filename.replace("assets/minecraft/", "", 1)
                zout.writestr(rel_path, zin.read(item.filename))
                ogg_count += 1

print(f"Generado {OUT_PACK} con {ogg_count} audios y {len(java_sounds)} eventos.")
