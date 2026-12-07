import sys
sys.path.insert(0,'/home/user/hotline-game/tools')
import bedrock_world as W

ABBR = {
 'minecraft:air':'.','minecraft:snow_block':'S','minecraft:snow':'S','minecraft:snow_layer':'s',
 'minecraft:grass_block':'G','minecraft:dirt_path':'P','minecraft:stone':'T','minecraft:smooth_stone':'t',
 'minecraft:cobblestone':'c','minecraft:mossy_cobblestone':'m','minecraft:andesite':'a',
 'minecraft:polished_andesite':'A','minecraft:barrier':'#','minecraft:water':'~','minecraft:ice':'I',
 'minecraft:blue_ice':'B','minecraft:packed_ice':'p','minecraft:sea_lantern':'L','minecraft:lantern':'l',
 'minecraft:purpur_block':'U','minecraft:purpur_pillar':'u','minecraft:spruce_planks':'W',
 'minecraft:dark_oak_planks':'D','minecraft:oak_planks':'O','minecraft:spruce_log':'J',
 'minecraft:spruce_leaves':'V','minecraft:oak_leaves':'v','minecraft:blackstone':':',
 'minecraft:polished_blackstone':';','minecraft:polished_blackstone_bricks':'b',
 'minecraft:gilded_blackstone':'g','minecraft:gold_block':'@','minecraft:raw_gold_block':'%',
 'minecraft:waxed_cut_copper':'w','minecraft:end_stone':'E','minecraft:end_stone_bricks':'e',
 'minecraft:end_portal':'0','minecraft:end_portal_frame':'F','minecraft:obsidian':'X',
 'minecraft:crying_obsidian':'x','minecraft:bedrock':'1','minecraft:deepslate':'d',
 'minecraft:polished_deepslate':'D2','minecraft:tuff':'u2','minecraft:diorite':'i',
 'minecraft:polished_diorite':'i2','minecraft:granite':'n','minecraft:moss_block':'M',
 'minecraft:moss_carpet':'r','minecraft:gravel':',','minecraft:clay':'-','minecraft:calcite':'C',
 'minecraft:quartz_block':'Q','minecraft:iron_block':'H','minecraft:bookshelf':'K',
 'minecraft:chest':'h','minecraft:crafting_table':'f','minecraft:hay_block':'y',
 'minecraft:glass':'=', 'minecraft:white_stained_glass':'=',
}

def abbr(name):
    if name in ABBR: return ABBR[name][:1]
    if name is None: return ' '
    return '?' if not name.startswith('minecraft:') else name[10:11].upper()

def map_layer(w, x0, x1, z0, z1, yfun, label=''):
    print(label)
    hdr = '     ' + ''.join(str(abs(x) % 10) for x in range(x0, x1+1))
    print(hdr)
    for z in range(z0, z1+1):
        row = []
        for x in range(x0, x1+1):
            b = w.block(x, yfun(x, z), z)
            row.append(abbr(b[0] if b else None))
        print(f'{z:>4} ' + ''.join(row))
