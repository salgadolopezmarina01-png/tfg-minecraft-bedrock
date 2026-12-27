import json, os, zipfile

SRC_ZIP = os.path.expanduser("~/APDMinigames_Resources_1.21.8.zip")
MAP_DIR = os.path.expanduser("~/MinecraftServer_1.21.8/plugins/Geyser-Spigot/custom_mappings")
MAP_FILE = os.path.join(MAP_DIR, "apd_discs.json")

with zipfile.ZipFile(SRC_ZIP, "r") as zin:
    item_def = json.loads(zin.read("assets/minecraft/items/music_disc_far.json").decode("utf-8"))

print("=== Contenido de music_disc_far.json ===")
print(json.dumps(item_def, indent=2))

definitions = []
for i in range(1, 16):
    definitions.append({
        "type": "definition",
        "model": "minecraft:music_disc_far",
        "bedrock_identifier": f"apd_custom:disc_{i}",
        "bedrock_options": {
            "icon": f"apd_disc_{i}"
        },
        "predicate": {
            "type": "match",
            "property": "custom_model_data",
            "value": f"disc-{i}"
        }
    })

mapping = {
    "format_version": 2,
    "items": {
        "minecraft:music_disc_far": definitions
    }
}

os.makedirs(MAP_DIR, exist_ok=True)
with open(MAP_FILE, "w", encoding="utf-8") as f:
    json.dump(mapping, f, indent=2)

print(f"\nGenerado {MAP_FILE} con {len(definitions)} discos.")
