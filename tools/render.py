"""Simple orthographic renderer for the Bedrock spawn world."""
import colorsys, sys, collections
import numpy as np

PALETTE = {
    'minecraft:air': None,
    'minecraft:oxidized_cut_copper': (82, 162, 132),
    'minecraft:waxed_cut_copper': (192, 116, 66),
    'minecraft:dark_prismarine': (51, 92, 74),
    'minecraft:light_blue_stained_glass': (130, 200, 240),
    'minecraft:white_stained_glass_pane': (230, 238, 245),
    'minecraft:blue_wool': (44, 60, 145),
    'minecraft:cyan_wool': (25, 140, 155),
    'minecraft:magenta_wool': (178, 76, 178),
    'minecraft:purple_wool': (122, 62, 176),
    'minecraft:light_blue_wool': (116, 172, 214),
    'minecraft:lime_wool': (124, 189, 57),
    'minecraft:green_wool': (84, 118, 40),
    'minecraft:yellow_wool': (248, 198, 40),
    'minecraft:purpur_block': (170, 120, 170),
    'minecraft:purpur_pillar': (164, 114, 164),
    'minecraft:podzol': (94, 65, 30),
    'minecraft:moss_block': (74, 116, 52),
    'minecraft:brown_terracotta': (77, 51, 35),
    'minecraft:red_terracotta': (143, 61, 46),
    'minecraft:blue_terracotta': (74, 60, 92),
    'minecraft:cyan_terracotta': (87, 91, 91),
    'minecraft:yellow_terracotta': (186, 133, 35),
    'minecraft:green_terracotta': (76, 82, 42),
    'minecraft:white_terracotta': (210, 178, 161),
    'minecraft:black_terracotta': (37, 22, 16),
    'minecraft:chiseled_stone_bricks': (122, 122, 124),
    'minecraft:tuff_bricks': (105, 110, 104),
    'minecraft:cut_sandstone': (214, 201, 152),
    'minecraft:birch_planks': (196, 179, 123),
    'minecraft:spruce_planks': (114, 84, 48),
    'minecraft:bookshelf': (150, 120, 76),
    'minecraft:gold_ore': (145, 130, 100),
    'minecraft:emerald_ore': (110, 130, 110),
    'minecraft:sea_pickle': (86, 122, 68),
    'minecraft:seagrass': (70, 130, 80),
    'minecraft:water': (60, 110, 200),
    'minecraft:rail': (140, 130, 120),
    'minecraft:lectern': (150, 116, 70),
    'minecraft:cauldron': (72, 72, 76),
    'minecraft:smithing_table': (66, 60, 56),
    'minecraft:composter': (140, 108, 62),
    'minecraft:iron_trapdoor': (180, 180, 186),
    'minecraft:spruce_trapdoor': (98, 72, 42),
    'minecraft:red_carpet': (160, 40, 40),
    'minecraft:dark_prismarine_stairs': (51, 92, 74),
    'minecraft:stone_brick_wall': (110, 110, 112),
    'minecraft:cobblestone_wall': (120, 120, 122),
    'minecraft:sea_lantern': (200, 240, 235),
    'minecraft:lantern': (255, 190, 80),
    'minecraft:soul_lantern': (120, 220, 220),
    'minecraft:glowstone': (255, 220, 140),
    'minecraft:snow': (245, 248, 252),
    'minecraft:snow_layer': (250, 252, 255),
    'minecraft:powder_snow': (235, 242, 250),
    'minecraft:ice': (150, 200, 240),
    'minecraft:blue_ice': (110, 170, 235),
    'minecraft:packed_ice': (140, 190, 235),
    'minecraft:water': (55, 110, 200),
    'minecraft:flowing_water': (60, 120, 205),
    'minecraft:lava': (230, 120, 30),
    'minecraft:grass_block': (110, 180, 90),
    'minecraft:podzol': (120, 90, 50),
    'minecraft:dirt': (140, 100, 60),
    'minecraft:dirt_with_roots': (130, 95, 60),
    'minecraft:coarse_dirt': (130, 95, 60),
    'minecraft:stone': (140, 140, 142),
    'minecraft:cobblestone': (125, 125, 128),
    'minecraft:mossy_cobblestone': (105, 125, 100),
    'minecraft:smooth_stone': (160, 160, 162),
    'minecraft:andesite': (135, 135, 137),
    'minecraft:diorite': (205, 205, 205),
    'minecraft:granite': (165, 115, 95),
    'minecraft:tuff': (105, 110, 105),
    'minecraft:deepslate': (85, 85, 90),
    'minecraft:polished_deepslate': (95, 95, 100),
    'minecraft:deepslate': (78, 78, 84),
    'minecraft:deepslate_tiles': (96, 98, 108),
    'minecraft:deepslate_bricks': (80, 81, 87),
    'minecraft:tuff': (128, 133, 126),
    'minecraft:tuff_bricks': (120, 126, 120),
    'minecraft:chiseled_stone_bricks': (138, 138, 140),
    'minecraft:cobblestone_slab': (125, 125, 128),
    'minecraft:amethyst_block': (150, 110, 190),
    'minecraft:amethyst_cluster': (176, 140, 220),
    'minecraft:large_amethyst_bud': (168, 128, 210),
    'minecraft:calcite': (222, 220, 214),
    'minecraft:iron_chain': (110, 110, 116),
    'minecraft:lantern': (255, 190, 80),
    'minecraft:snow_layer': (248, 250, 255),
    'minecraft:smooth_stone': (160, 160, 162),
    'minecraft:polished_deepslate_slab': (90, 90, 95),
    'minecraft:polished_andesite': (145, 145, 148),
    'minecraft:polished_diorite': (200, 200, 200),
    'minecraft:polished_granite': (170, 120, 100),
    'minecraft:blackstone': (50, 40, 45),
    'minecraft:polished_blackstone': (60, 50, 58),
    'minecraft:polished_blackstone_bricks': (58, 50, 56),
    'minecraft:gilded_blackstone': (90, 70, 45),
    'minecraft:basalt': (70, 70, 75),
    'minecraft:obsidian': (25, 20, 40),
    'minecraft:crying_obsidian': (45, 25, 90),
    'minecraft:purpur_block': (170, 120, 170),
    'minecraft:purpur_pillar': (180, 130, 180),
    'minecraft:end_stone': (220, 220, 160),
    'minecraft:end_stone_bricks': (215, 215, 155),
    'minecraft:end_portal': (15, 10, 30),
    'minecraft:end_portal_frame': (110, 125, 100),
    'minecraft:barrier': (200, 40, 40),
    'minecraft:bedrock': (40, 40, 40),
    'minecraft:gold_block': (250, 210, 60),
    'minecraft:raw_gold_block': (220, 175, 70),
    'minecraft:waxed_cut_copper': (160, 110, 80),
    'minecraft:copper_block': (190, 120, 90),
    'minecraft:waxed_copper_block': (190, 120, 90),
    'minecraft:spruce_planks': (115, 85, 55),
    'minecraft:spruce_slab': (105, 78, 50),
    'minecraft:spruce_stairs': (112, 82, 54),
    'minecraft:dark_oak_slab': (64, 44, 28),
    'minecraft:oak_slab': (160, 132, 85),
    'minecraft:stone_brick_slab': (150, 150, 152),
    'minecraft:stone_bricks': (150, 150, 152),
    'minecraft:stone_slab': (142, 142, 144),
    'minecraft:polished_deepslate_slab': (90, 90, 95),
    'minecraft:polished_andesite_slab': (140, 140, 143),
    'minecraft:stripped_spruce_log': (150, 110, 70),
    'minecraft:spruce_log': (75, 55, 35),
    'minecraft:moss_block': (95, 130, 60),
    'minecraft:azalea_leaves': (80, 120, 55),
    'minecraft:azalea_leaves_flowered': (120, 140, 80),
    'minecraft:spruce_leaves': (60, 95, 65),
    'minecraft:grass_path': (150, 125, 80),
    'minecraft:brick_block': (150, 95, 80),
    'minecraft:red_terracotta': (140, 75, 60),
    'minecraft:yellow_terracotta': (180, 150, 60),
    'minecraft:cyan_terracotta': (90, 125, 125),
    # --- explicit colours for the event schematics ---------------------
    # the hash fallback below turns sand turquoise and wool green, which
    # makes a preview lie about the build
    'minecraft:sand': (219, 207, 163),
    'minecraft:sandstone': (216, 203, 155),
    'minecraft:smooth_sandstone': (222, 210, 168),
    'minecraft:cut_sandstone': (214, 201, 152),
    'minecraft:sandstone_slab': (216, 203, 155),
    'minecraft:sandstone_stairs': (216, 203, 155),
    'minecraft:red_sand': (190, 102, 33),
    'minecraft:gravel': (135, 128, 122),
    'minecraft:mangrove_leaves': (74, 108, 56),
    'minecraft:oak_planks': (170, 140, 90),
    'minecraft:dark_oak_planks': (70, 48, 30),
    'minecraft:dark_oak_slab': (64, 44, 28),
    'minecraft:dark_oak_fence': (70, 48, 30),
    'minecraft:oak_log': (105, 80, 50),
    'minecraft:spruce_log': (78, 58, 38),
    'minecraft:red_wool': (160, 40, 40),
    'minecraft:gold_block': (250, 210, 60),
    'minecraft:emerald_block': (42, 203, 112),
    'minecraft:diamond_block': (110, 230, 225),
    'minecraft:lantern': (255, 190, 80),
    'minecraft:soul_lantern': (120, 220, 220),
    'minecraft:iron_chain': (110, 110, 116),
    'minecraft:crying_obsidian': (45, 25, 90),
    'minecraft:andesite': (135, 135, 137),
    'minecraft:tuff': (128, 133, 126),
    'minecraft:smooth_stone': (160, 160, 162),
    'minecraft:dripstone_block': (134, 105, 90),
    'minecraft:ochre_froglight': (240, 220, 150),
    'minecraft:shroomlight': (240, 146, 70),
    'minecraft:blue_ice': (110, 170, 235),
    'minecraft:packed_ice': (140, 190, 235),
    'minecraft:snow': (245, 248, 252),
    'minecraft:snow_layer': (248, 250, 255),
    'minecraft:amethyst_block': (150, 110, 190),
    'minecraft:amethyst_cluster': (176, 140, 220),
    'minecraft:large_amethyst_bud': (168, 128, 210),
    'minecraft:oxidized_cut_copper': (82, 162, 132),
    'minecraft:waxed_cut_copper': (192, 116, 66),
    'minecraft:dark_prismarine': (51, 92, 74),
    'minecraft:light_blue_stained_glass': (130, 200, 240),
    'minecraft:white_stained_glass_pane': (230, 238, 245),
    'minecraft:blue_wool': (44, 60, 145),
    'minecraft:cyan_wool': (25, 140, 155),
    'minecraft:magenta_wool': (178, 76, 178),
    'minecraft:purple_wool': (122, 62, 176),
    'minecraft:light_blue_wool': (116, 172, 214),
    'minecraft:lime_wool': (124, 189, 57),
    'minecraft:green_wool': (84, 118, 40),
    'minecraft:yellow_wool': (248, 198, 40),
    'minecraft:purpur_block': (170, 120, 170),
    'minecraft:purpur_pillar': (164, 114, 164),
    'minecraft:podzol': (94, 65, 30),
    'minecraft:moss_block': (74, 116, 52),
    'minecraft:brown_terracotta': (77, 51, 35),
    'minecraft:red_terracotta': (143, 61, 46),
    'minecraft:blue_terracotta': (74, 60, 92),
    'minecraft:cyan_terracotta': (87, 91, 91),
    'minecraft:yellow_terracotta': (186, 133, 35),
    'minecraft:green_terracotta': (76, 82, 42),
    'minecraft:white_terracotta': (210, 178, 161),
    'minecraft:black_terracotta': (37, 22, 16),
    'minecraft:chiseled_stone_bricks': (122, 122, 124),
    'minecraft:tuff_bricks': (105, 110, 104),
    'minecraft:cut_sandstone': (214, 201, 152),
    'minecraft:birch_planks': (196, 179, 123),
    'minecraft:spruce_planks': (114, 84, 48),
    'minecraft:bookshelf': (150, 120, 76),
    'minecraft:gold_ore': (145, 130, 100),
    'minecraft:emerald_ore': (110, 130, 110),
    'minecraft:sea_pickle': (86, 122, 68),
    'minecraft:seagrass': (70, 130, 80),
    'minecraft:water': (60, 110, 200),
    'minecraft:rail': (140, 130, 120),
    'minecraft:lectern': (150, 116, 70),
    'minecraft:cauldron': (72, 72, 76),
    'minecraft:smithing_table': (66, 60, 56),
    'minecraft:composter': (140, 108, 62),
    'minecraft:iron_trapdoor': (180, 180, 186),
    'minecraft:spruce_trapdoor': (98, 72, 42),
    'minecraft:red_carpet': (160, 40, 40),
    'minecraft:dark_prismarine_stairs': (51, 92, 74),
    'minecraft:stone_brick_wall': (110, 110, 112),
    'minecraft:cobblestone_wall': (120, 120, 122),
    'minecraft:sea_lantern': (200, 240, 235),
    'minecraft:white_wool': (235, 235, 235),
    'minecraft:green_wool': (60, 110, 45),
    'minecraft:crimson_planks': (100, 55, 65),
    'minecraft:umbrella_block': (200, 200, 200),
    'minecraft:dark_oak_planks': (70, 48, 30),
    'minecraft:oak_planks': (170, 140, 90),
    'minecraft:birch_planks': (200, 180, 130),
    'minecraft:spruce_log': (60, 42, 25),
    'minecraft:dark_oak_log': (50, 35, 22),
    'minecraft:oak_log': (105, 80, 50),
    'minecraft:stripped_spruce_log': (105, 78, 50),
    'minecraft:stripped_dark_oak_log': (70, 50, 32),
    'minecraft:spruce_leaves': (45, 90, 60),
    'minecraft:oak_leaves': (60, 120, 55),
    'minecraft:hay_block': (200, 175, 60),
    'minecraft:moss_block': (75, 120, 60),
    'minecraft:moss_carpet': (80, 125, 65),
    'minecraft:flower_pot': (150, 100, 80),
    'minecraft:gravel': (135, 128, 122),
    'minecraft:clay': (160, 165, 175),
    'minecraft:calcite': (220, 220, 215),
    'minecraft:mud_brick_wall': (110, 90, 80),
    'minecraft:glass': (180, 220, 240),
    'minecraft:white_stained_glass': (240, 245, 250),
    'minecraft:light_blue_stained_glass': (130, 200, 240),
    'minecraft:sea_pickle': (110, 150, 90),
    'minecraft:chest': (150, 110, 60),
    'minecraft:crafting_table': (140, 105, 65),
    'minecraft:bookshelf': (150, 120, 80),
    'minecraft:iron_block': (215, 215, 215),
    'minecraft:quartz_block': (235, 230, 225),
}

def color_for(name, states):
    if name is None or name == 'minecraft:air':
        return None
    # only an explicit air entry may map to None; every other name must
    # always resolve to a real colour, including very dark ones
    if name in PALETTE and PALETTE[name] is not None:
        return PALETTE[name]
    if name not in PALETTE:
        h = 0
        for ch in name:
            h = (h * 131 + ord(ch)) & 0xFFFF
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 0.45, 0.72)
        c = (int(r * 255), int(g * 255), int(b * 255))
        PALETTE[name] = c
    return c


def shade(c, dy, solid):
    f = 1.0 + 0.05 * max(-3, min(3, dy))
    return tuple(max(0, min(255, int(v * f))) for v in c)


def render_top(world, x0, x1, z0, z1, ytop=130, ybot=60, scale=1):
    """Top-down view: highest non-air block of each column, coloured."""
    W = (x1 - x0 + 1) * scale
    H = (z1 - z0 + 1) * scale
    img = np.zeros((H, W, 3), dtype=np.uint8)
    heights = np.zeros((H, W), dtype=np.int16)
    for zi, z in enumerate(range(z0, z1 + 1)):
        for xi, x in enumerate(range(x0, x1 + 1)):
            top = None; topname = None; topy = None
            for y in range(ytop, ybot, -1):
                b = world.block(x, y, z)
                if b and b[0] != 'minecraft:air':
                    top = b; topy = y; break
            if top is None:
                img[zi*scale:(zi+1)*scale, xi*scale:(xi+1)*scale] = (10, 12, 20)
                heights[zi*scale:(zi+1)*scale, xi*scale:(xi+1)*scale] = -999
                continue
            # average height of neighbourhood for relief shading
            c = color_for(top[0], top[1])
            if c is None:
                c = (0, 0, 0)
            img[zi*scale:(zi+1)*scale, xi*scale:(xi+1)*scale] = c
            heights[zi*scale:(zi+1)*scale, xi*scale:(xi+1)*scale] = topy
    # relief shading from the heightmap
    hi = heights.astype(np.float32)
    hi[hi < -100] = np.nan
    gx = np.nan_to_num(np.gradient(np.nan_to_num(hi, nan=np.nanmean(hi)), axis=1))
    gz = np.nan_to_num(np.gradient(np.nan_to_num(hi, nan=np.nanmean(hi)), axis=0))
    light = np.clip(1.0 + 0.09 * (-gx - gz), 0.55, 1.45)
    out = np.clip(img.astype(np.float32) * light[..., None], 0, 255).astype(np.uint8)
    return out, heights
