"""Write the world config.json that PowerNukkitX needs for a working End portal."""
import json, os, sys

SEED = 3602355445444090637

CONFIG = {
    "format": "leveldb",
    "enable": True,
    "generators": {
        "0": {
            "name": "void",
            "seed": SEED,
            "enableAntiXray": False,
            "antiXrayMode": "LOW",
            "preDeobfuscate": True,
            "dimensionData": {
                "dimensionName": "minecraft:overworld",
                "dimensionId": 0,
                "minHeight": -64,
                "maxHeight": 319,
                "height": 384,
                "chunkSectionCount": 24,
            },
            "preset": {},
        },
        "1": {
            "name": "the_end",
            "seed": SEED,
            "enableAntiXray": False,
            "antiXrayMode": "LOW",
            "preDeobfuscate": True,
            "dimensionData": {
                "dimensionName": "minecraft:the_end",
                "dimensionId": 2,
                "minHeight": 0,
                "maxHeight": 255,
                "height": 256,
                "chunkSectionCount": 16,
            },
            "preset": {},
        },
    },
}


def write(path):
    with open(os.path.join(path, 'config.json'), 'w', encoding='utf-8') as f:
        json.dump(CONFIG, f, indent=2, ensure_ascii=False)
        f.write('\n')


if __name__ == '__main__':
    write(sys.argv[1])
    print('wrote', sys.argv[1])
