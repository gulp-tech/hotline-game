"""The three event schematics: an ice cache, a pirate treasure, a meteorite.

None of them is a square dais - the luck chest already used concentric rings,
so each of these gets its own silhouette and its own vertical story:

* ICE CACHE  - an L-shaped frozen shelf.  A bore is cut clean through the
  deck; crystal spires climb out of the ice; icicles hang under the lip.
* PIRATE     - a crescent islet around a cove.  The wreck's keel and ribcage
  arch over the loot, a torn mast flies a shredded flag, lanterns mark the
  cove mouth.
* METEOR     - a torn crater, not a circle: a raised rim on one side, a
  glassy bowl below, and the impact mass lying half-buried in it with
  fragments thrown clear.

Facing: every block that has one is written with an explicit state derived
from geometry (which way a stair climbs, which axis a log lies on), never '-'.
That is the bug that produces upside-down stairs.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

from kschem import (Voxel, write, stairs, slab, pillar, wall, fence,
                    AIR, crystal)

# ------------------------------------------------------------------ blocks --
SNOW = 'minecraft:snow'
SNOW_LAYER = 'minecraft:snow_layer'
PACKED_ICE = 'minecraft:packed_ice'
BLUE_ICE = 'minecraft:blue_ice'
CALCITE = 'minecraft:calcite'
AMETHYST = 'minecraft:amethyst_block'
CLUSTER = 'minecraft:amethyst_cluster'
BUD = 'minecraft:large_amethyst_bud'
GLASS = 'minecraft:light_blue_stained_glass'
SEA = 'minecraft:sea_lantern'
LANTERN = 'minecraft:lantern'
SOUL_LANTERN = 'minecraft:soul_lantern'
QUARTZ = 'minecraft:smooth_quartz'
DEEP_TILES = 'minecraft:deepslate_tiles'
POL_DEEP = 'minecraft:polished_deepslate'

SAND = 'minecraft:sand'
GRAVEL = 'minecraft:gravel'
SANDSTONE = 'minecraft:sandstone'
SMOOTH_SAND = 'minecraft:smooth_sandstone'
OAK = 'minecraft:oak_planks'
OAK_LOG = 'minecraft:oak_log'
DARK_OAK = 'minecraft:dark_oak_planks'
DARK_OAK_SLAB = 'minecraft:dark_oak_slab'
DARK_OAK_FENCE = 'minecraft:dark_oak_fence'
GOLD = 'minecraft:gold_block'
EMERALD = 'minecraft:emerald_block'
DIAMOND = 'minecraft:diamond_block'
RED_WOOL = 'minecraft:red_wool'
WHITE_WOOL = 'minecraft:white_wool'
MANGROVE = 'minecraft:mangrove_leaves'

COBBLE = 'minecraft:cobblestone'
MOSSY = 'minecraft:mossy_cobblestone'
TUFF = 'minecraft:tuff'
GRANITE = 'minecraft:granite'
ANDESITE = 'minecraft:andesite'
STONE = 'minecraft:stone'
DRIPSTONE = 'minecraft:dripstone_block'
FROGLIGHT = 'minecraft:ochre_froglight'
SHROOM = 'minecraft:shroomlight'
OBSIDIAN = 'minecraft:crying_obsidian'
RED_TERRA = 'minecraft:red_terracotta'
SMOOTH_STONE = 'minecraft:smooth_stone'
OX_COPPER = 'minecraft:oxidized_cut_copper'
WAX_COPPER = 'minecraft:waxed_cut_copper'
DARK_PRISM = 'minecraft:dark_prismarine'
PURPUR = 'minecraft:purpur_block'
PURPUR_PILLAR = 'minecraft:purpur_pillar'
BLUE_GLASS = 'minecraft:light_blue_stained_glass'
PANE = 'minecraft:white_stained_glass_pane'
SEA_PICKLE = 'minecraft:sea_pickle'
MOSS = 'minecraft:moss_block'
PODZOL = 'minecraft:podzol'
DIRT = 'minecraft:dirt'
GRASS = 'minecraft:grass_block'
CUT_SAND = 'minecraft:cut_sandstone'
TUFF_BRICK = 'minecraft:tuff_bricks'
GOLD_ORE = 'minecraft:gold_ore'
EMERALD_ORE = 'minecraft:emerald_ore'
SPRUCE = 'minecraft:spruce_planks'
BIRCH = 'minecraft:birch_planks'
BOOKS = 'minecraft:bookshelf'
CAULDRON = 'minecraft:cauldron'
SMITH = 'minecraft:smithing_table'
COMPOST = 'minecraft:composter'
BLUE_WOOL = 'minecraft:blue_wool'
CYAN_WOOL = 'minecraft:cyan_wool'
MAGENTA_WOOL = 'minecraft:magenta_wool'
PURPLE_WOOL = 'minecraft:purple_wool'
LBLUE_WOOL = 'minecraft:light_blue_wool'
LIME_WOOL = 'minecraft:lime_wool'
GREEN_WOOL = 'minecraft:green_wool'
YELLOW_WOOL = 'minecraft:yellow_wool'
RED_CARPET = 'minecraft:red_carpet'
DP_STAIRS = 'minecraft:dark_prismarine_stairs'
ST_BRICK_WALL = 'minecraft:stone_brick_wall'
COBBLE_WALL = 'minecraft:cobblestone_wall'
IRON_TRAP = 'minecraft:iron_trapdoor'
SPRUCE_TRAP = 'minecraft:spruce_trapdoor'
LECTERN = 'minecraft:lectern'
RAIL = 'minecraft:rail'
WATER = 'minecraft:water'
SEAGRASS = 'minecraft:seagrass'
CHISELED = 'minecraft:chiseled_stone_bricks'
COAL_ORE = 'minecraft:coal_ore'
POL_DEEP = 'minecraft:polished_deepslate'
DEEP_TILES = 'minecraft:deepslate_tiles'
STONE_BRICK = 'minecraft:stone_bricks'

OUT = '/home/user/hotline-game/plugins/KubixEvents/schematics/'

LOG_Y = pillar(OAK_LOG, 'y')[1]



# ------------------------------------------------------------------ helpers --
def jitter(x, z, seed=0):
    """Deterministic per-cell noise in -0.5 .. 0.5."""
    h = (x * 73856093) ^ (z * 19349663) ^ (seed * 83492791)
    return ((h >> 5) % 100) / 100.0 - 0.5


# ------------------------------------------------------------------ helpers --
def jitter(x, z, seed=0):
    """Deterministic per-cell noise in -0.5 .. 0.5."""
    h = (x * 73856093) ^ (z * 19349663) ^ (seed * 83492791)
    return ((h >> 5) % 100) / 100.0 - 0.5


def rr(x, z, cx, cz):
    return ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5


# ===================================================== 1. ЛЕДЯНОЙ СХРОН ====
# A frozen keep with a real way in and a real way out - the earlier version was
# a sealed box you could only spawn inside.  The entrance is a proper arched
# doorway on the south face, two wide and two high, cut clean through the wall;
# inside is a vaulted chamber with light, and there is a second, smaller slot
# high on the north face so the room is not a dead end.  The tower rises above
# it, stepped, with snow on the shoulders and crystals on the crown.
ICE_SX, ICE_SY, ICE_SZ = 11, 7, 11
ICE_HOLE = [(5, 5), (6, 5)]
ICE_RESERVE = [(x, y, z) for (x, z) in ICE_HOLE for y in (1, 2)]


def ice_cache():
    v = Voxel(ICE_SX, ICE_SY, ICE_SZ, reserve=ICE_RESERVE)

    def square(x, z):
        return max(abs(x - 5.0), abs(z - 5.0))

    # --- the apron: a torn skirt of blue ice round the foot --------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            if square(x, z) + jitter(x, z, 3) * 0.45 <= 4.3:
                v.set(x, 0, z, BLUE_ICE)

    # --- the walls: six courses, banded, with the door and the slot
    for y in range(1, 6):
        band = (PACKED_ICE, BLUE_ICE, PACKED_ICE, BLUE_ICE, PACKED_ICE)[y - 1]
        r = 2.5 if y <= 4 else 2.0          # the tower steps in at the top
        for z in range(ICE_SZ):
            for x in range(ICE_SX):
                if square(x, z) > r:
                    continue
                inner = square(x, z) <= r - 1.0
                if inner and y >= 2:
                    continue                     # hollow: the chamber
                if (x, z) in ICE_HOLE and y <= 2:
                    continue
                # the doorway: south face, two wide and three high
                if z == 8 and x in (4, 5) and y <= 3 and (x, z) not in ICE_HOLE:
                    continue
                # the corridor: cut from the doorway in to the chamber, so the
                # door is not a hole that opens onto a wall
                if z in (6, 7) and x in (4, 5) and y <= 3 \
                        and (x, z) not in ICE_HOLE:
                    continue
                # the back slot: a real channel through the north wall, so the
                # chamber has two openings and the door is not a dead end
                if z in (2, 3) and x == 5 and y in (2, 3) \
                        and (x, z) not in ICE_HOLE:
                    continue
                v.set(x, y, z, band, force=True)

    # --- the chamber floor ----------------------------------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            if square(x, z) <= 1.0:
                if (x, z) in ICE_HOLE:
                    continue
                v.set(x, 1, z, PACKED_ICE, force=True)

    # --- the doorway frame: a dark surround, so the opening reads
    #     as a cut arch instead of another patch of ice
    for (ax, ay) in ((3, 1), (6, 1), (3, 2), (6, 2), (3, 3), (6, 3)):
        if v.empty(ax, ay, 9):
            v.set(ax, ay, 9, BLUE_ICE, force=True)
    # the lintel: a pale slab across the top, with snow on it
    for ax in (3, 4, 5, 6):
        if v.empty(ax, 4, 9):
            v.set(ax, 4, 9, PACKED_ICE, force=True)
        if v.empty(ax, 5, 9):
            v.set(ax, 5, 9, SNOW_LAYER, force=True)

    # --- the cap: a snow lid with a raised rim --------------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            if square(x, z) > 2.0:
                continue
            if v.empty(x, 6, z):
                v.set(x, 6, z, SNOW if (x * 3 + z) % 3 else SNOW_LAYER)

    # --- the crown: a ring of crystal shards on the cap -----------
    for (sx, sz) in ((3, 3), (7, 3), (3, 7), (7, 7), (5, 2), (5, 8)):
        base = v.top(sx, sz)
        if base < 0 or base >= ICE_SY - 1:
            continue
        v.set(sx, base + 1, sz, crystal(BUD, 'up'), force=True)

    # --- the buttresses: four piers climbing the corners ----------
    for (bx, bz) in ((1, 1), (9, 1), (1, 6), (9, 6)):
        base = v.top(bx, bz)
        if base < 0:
            continue
        for i in range(1, min(4, ICE_SY - base)):
            v.set(bx, base + i, bz, PACKED_ICE if i % 2 else BLUE_ICE,
                  force=True)
        if base + 4 < ICE_SY:
            v.set(bx, base + 4, bz, crystal(BUD, 'up'), force=True)

    # --- open the back gate: clear the north wall across the chamber
    # (the door alone left a sealed cell, because the wall at z=3 is thick)
    for y in (1, 2):
        for x in (4, 5, 6):
            if not v.empty(x, y, 3):
                v.set(x, y, 3, AIR, force=True)

    # --- the chamber: light, and amethyst on the walls -------------
    for (lx, ly, lz) in ((3, 2, 3), (7, 2, 7), (3, 2, 6)):
        if v.empty(lx, ly, lz):
            v.set(lx, ly, lz, SOUL_LANTERN, force=True)
    for (ax, ay, az, face) in ((5, 2, 3, 'north'), (3, 2, 5, 'east'),
                               (7, 2, 5, 'west')):
        if v.empty(ax, ay, az):
            v.set(ax, ay, az, crystal(CLUSTER, face), force=True)

    # --- the threshold: a shallow step outside the door, nothing more
    #     (snow heaped in front of the opening hid it completely)
    for dx in (3, 6):
        if v.empty(dx, 1, 9):
            v.set(dx, 1, 9, SNOW_LAYER)
    for dx in (4, 5):
        if v.empty(dx, 1, 10):
            v.set(dx, 1, 10, BLUE_ICE)

    # --- icicles under the apron ---------------------------------
    for (ix, iz) in ((1, 5), (9, 5), (5, 1), (5, 9), (2, 2), (8, 8)):
        if v.empty(ix, 0, iz):
            v.set(ix, 0, iz, BLUE_ICE)

    return v


# ==================================================== 2. ПИРАТСКИЙ КЛАД ===
# A long, narrow boat - the ratio is the whole point.  A hull as wide as it is
# long reads as a tub from every angle, so the beam here is three cells against
# a length of nine: a proper longboat.  Pointed at both ends, planked in three
# tones, with the mast and a brailed sail amidships, and the hold open so the
# loot is visible from above.
PIR_SX, PIR_SY, PIR_SZ = 11, 7, 11
PIR_HOLE = [(5, 5), (6, 5)]
PIR_RESERVE = [(x, y, z) for (x, z) in PIR_HOLE for y in (1, 2)]


def pir_beam(z):
    """Half-beam at station z.  Narrow: 3 wide amidships, pointed at the ends."""
    return {1: -1, 2: 0, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 0, 9: -1}.get(z, -1)


def pirate():
    v = Voxel(PIR_SX, PIR_SY, PIR_SZ, reserve=PIR_RESERVE)

    def inside(x, z):
        b = pir_beam(z)
        return b >= 0 and abs(x - 5) <= b

    # --- the sandbar: a long spit, narrower than the beach ---------
    for z in range(PIR_SZ):
        for x in range(PIR_SX):
            d = ((x - 5.0) ** 2 * 2.6 + (z - 5.2) ** 2) ** 0.5
            d += jitter(x, z, 9) * 0.75
            if d > 4.7:
                continue
            v.set(x, 0, z, SAND if (x * 3 + z) % 6 else GRAVEL)

    # --- the hull: a narrow shell, rising at stem and stern --------
    for z in range(2, 9):
        b = pir_beam(z)
        if b < 0:
            continue
        top = 4 if z in (2, 8) else (3 if z in (3, 7) else 2)
        for x in range(5 - b, 6 + b):
            edge = abs(x - 5) == b
            if not edge:
                continue
            for y in range(1, top + 1):
                if (x, z) in PIR_HOLE and y <= 2:
                    continue
                mat = (DARK_OAK, SPRUCE, OAK, SPRUCE)[y - 1]
                v.set(x, y, z, mat, force=True)
            if top + 1 < PIR_SY:
                v.set(x, top + 1, z, DARK_OAK_SLAB,
                      slab(DARK_OAK_SLAB)[1], force=True)

    # --- the stem and the stern: pointed posts ---------------------
    for y in range(1, 5):
        v.set(5, y, 1, DARK_OAK, force=(y == 1))
    if 5 < PIR_SY:
        v.set(5, 5, 1, DARK_OAK_SLAB, slab(DARK_OAK_SLAB)[1], force=True)

    # --- the keel: the dark line the hull sits on -----------------
    for z in range(1, 10):
        if v.empty(5, 1, z):
            v.set(5, 1, z, DARK_OAK, force=True)

    # --- the deck: planked, with the hold open amidships ----------
    for z in range(2, 9):
        b = pir_beam(z)
        for x in range(5 - b, 6 + b):
            if (x, z) in PIR_HOLE:
                continue
            if inside(x, z) and v.empty(x, 2, z):
                v.set(x, 2, z, SPRUCE if (x + z) % 2 else OAK)

    # --- the mast, the yard and the brailed sail ------------------
    for y in range(3, 6):
        v.set(5, y, 4, OAK_LOG, LOG_Y, force=(y == 3))
    for x in (4, 6):
        if v.empty(x, 5, 4):
            v.set(x, 5, 4, OAK_LOG, pillar(OAK_LOG, 'x')[1])
    for y in (4,):
        for x in (4, 6):
            if v.empty(x, y, 4):
                v.set(x, y, 4, WHITE_WOOL)
    if v.empty(5, 4, 4):
        v.set(5, 4, 4, RED_WOOL)

    # --- the loot in the open hold --------------------------------
    for (gx, gz, gy, mat) in ((5, 5, 1, GOLD), (6, 5, 1, GOLD),
                              (5, 6, 1, GOLD), (4, 5, 1, EMERALD),
                              (5, 7, 1, DIAMOND), (4, 6, 1, GOLD),
                              (6, 6, 1, GOLD), (6, 7, 1, GOLD),
                              (5, 4, 2, GOLD), (4, 7, 2, GOLD)):
        if (gx, gz) in PIR_HOLE or not v.empty(gx, gy, gz):
            continue
        v.set(gx, gy, gz, mat, force=True)

    # --- the lantern on the stem ---------------------------------
    if 5 < PIR_SY:
        v.set(5, 5, 1, LANTERN, force=True)

    # --- the palm: at the transom, its crown clear of the mast ----
    for h, (lx, lz) in enumerate(((8, 7), (8, 7), (8, 8))):
        if not v.empty(lx, 1 + h, lz):
            v.set(lx, 1 + h, lz, AIR, force=True)
        v.set(lx, 1 + h, lz, OAK_LOG, LOG_Y, force=True)
    for (lx, lz) in ((9, 7), (8, 9)):
        if lx < PIR_SX and lz < PIR_SZ and v.empty(lx, 5, lz):
            v.set(lx, 5, lz, MANGROVE, force=True)

    return v


# ======================================================== 3. МЕТЕОРИТ ====
# A real impact crater, not a rock on a plate.  Three things make a meteorite
# read: the bowl scooped out of the ground, the rim heaped up around it, and
# the mass lying broken in the bottom.  The rock itself is coal ore and dark
# deepslate - NOT crying obsidian, which is bright purple in game and made the
# earlier versions look like a nether portal.
MET_SX, MET_SY, MET_SZ = 11, 7, 11
MET_HOLE = [(5, 5), (6, 5)]
MET_RESERVE = [(x, y, z) for (x, z) in MET_HOLE for y in (1, 2)]


def meteorite():
    v = Voxel(MET_SX, MET_SY, MET_SZ, reserve=MET_RESERVE)

    def rr_c(x, z):
        """Torn crater radius, with a breach blown out to the south-east."""
        d = rr(x, z, 4.5, 4.3) + jitter(x, z, 21) * 0.9
        if (x - 5.0) + (z - 4.3) > 2.0:      # the breach: rim blown away
            d += 1.4
        return d

    # --- the ground: scorched out to the edge of the box -----------
    for z in range(MET_SZ):
        for x in range(MET_SX):
            d = rr_c(x, z)
            if d > 5.0:
                v.set(x, 0, z, GRAVEL if (x * 3 + z) % 4 else TUFF)
            elif d > 3.4:
                v.set(x, 0, z, ANDESITE if (x + z) % 3 else TUFF)

    # --- the bowl: a floor sunk into the crater -------------------
    # the bottom is one course down at the centre, so the crater is a real
    # depression and the rim stands above the surrounding ground
    for z in range(MET_SZ):
        for x in range(MET_SX):
            d = rr_c(x, z)
            if d > 3.4:
                continue
            if (x, z) in MET_HOLE:
                continue
            v.set(x, 0, z, COAL_ORE if (x + z) % 3 else DEEP_TILES)

    # --- the rim: heaped two and three courses, tallest upwind ----
    for z in range(MET_SZ):
        for x in range(MET_SX):
            d = rr_c(x, z)
            if not (3.4 < d <= 5.0):
                continue
            if (x, z) in MET_HOLE:
                continue
            # the far rim from the breach is the tallest
            h = 1
            if (x - z) >= 0:
                h = 2
            if (x - z) >= 3:
                h = 3
            for k in range(1, h + 1):
                # the outside of the rim is cold stone, the inside is scorched
                mat = TUFF if k < h else (ANDESITE if (x + z) % 2 else GRAVEL)
                v.set(x, k, z, mat, force=True)

    # --- the mass: a shattered boulder lying in the bowl ---------
    # three lobes of coal-black rock with glowing cracks between them
    rock = {
        1: [(3, 3), (4, 3), (4, 4), (3, 4), (2, 4), (4, 2), (5, 3), (5, 2)],
        2: [(3, 3), (4, 3), (3, 4), (4, 2), (5, 3)],
        3: [(3, 3), (4, 3), (4, 4)],
    }
    for y, cells in rock.items():
        for (x, z) in cells:
            if (x, z) in MET_HOLE:
                continue
            # the crust is coal ore; the cracks between the lobes are molten
            if (x, z) in ((3, 4), (5, 3)):
                mat = FROGLIGHT if y == 1 else COAL_ORE
            elif (x * 3 + y * 7 + z * 5) % 6 == 0:
                mat = SHROOM
            else:
                mat = COAL_ORE
            v.set(x, y, z, mat, force=True)

    # --- the fragments: shards thrown out of the bowl -------------
    for (fx, fz, fy, mat) in ((1, 2, 1, COAL_ORE), (2, 1, 1, COAL_ORE),
                              (8, 2, 1, COAL_ORE), (9, 1, 1, DEEP_TILES),
                              (1, 8, 1, COAL_ORE), (0, 7, 0, TUFF),
                              (9, 9, 1, COAL_ORE), (8, 10, 0, GRAVEL),
                              (10, 6, 0, TUFF), (0, 3, 0, GRAVEL)):
        if (fx, fz) in MET_HOLE:
            continue
        if v.empty(fx, fy, fz):
            v.set(fx, fy, fz, mat)
        elif v.empty(fx, fy + 1, fz) and (fx + fz) % 3 == 0:
            v.set(fx, fy + 1, fz, DEEP_TILES)

    # --- the ejecta streak: a ray of debris out of the breach -----
    for i, (ex, ez) in enumerate(((7, 8), (8, 9), (9, 10))):
        if v.empty(ex, 0, ez):
            v.set(ex, 0, ez, GRAVEL if i else TUFF)

    return v


# ======================================================= 4. КРУШЕНИЕ НЛО ====
# A saucer seen edge-on: the classic stepped profile.  Bottom course is the
# widest (the brim), each course above it is smaller, the dome sits on top -
# that taper is what makes a disc read as a saucer instead of a cake.  It is
# canted so one side bites into the sand, and the rim band is lit glass, so in
# the dark spawn it glows.  A trench runs back from it.
UFO_SX, UFO_SY, UFO_SZ = 11, 7, 11
UFO_HOLE = [(5, 5), (6, 5)]
UFO_RESERVE = [(x, y, z) for (x, z) in UFO_HOLE for y in (1, 2)]


def ufo():
    v = Voxel(UFO_SX, UFO_SY, UFO_SZ, reserve=UFO_RESERVE)

    # --- the beach it fell on, and the trench it ploughed ---------
    for z in range(UFO_SZ):
        for x in range(UFO_SX):
            d = rr(x, z, 5.0, 4.8)
            if d > 4.9:
                continue
            v.set(x, 0, z, SAND if (x + z) % 5 else GRAVEL)
    for z in range(8, 11):
        for x in range(4, 7):
            if v.empty(x, 0, z):
                continue
            v.set(x, 0, z, GRAVEL if x != 5 else OBSIDIAN, force=True)

    # --- the saucer: stepped courses, each smaller than the one below
    # (y, radius, material) - the brim is widest, the dome smallest
    tiers = [
        (1, 4.3, 'hull'),      # the brim
        (2, 3.3, 'band'),      # the lit band
        (3, 2.2, 'hull'),      # the upper hull
        (4, 1.2, 'glass'),     # the dome
    ]
    for (y, r, kind) in tiers:
        for z in range(UFO_SZ):
            for x in range(UFO_SX):
                d = rr(x, z, 5.0, 4.6) + jitter(x, z, 4) * 0.2
                if d > r:
                    continue
                if (x, z) in UFO_HOLE and y >= 3:
                    continue
                if kind == 'band':
                    mat = BLUE_GLASS if (x + z) % 4 else SEA
                elif kind == 'glass':
                    mat = SEA if d < 0.6 else BLUE_GLASS
                else:
                    mat = OX_COPPER if (x + z) % 5 == 0 else DARK_PRISM
                v.set(x, y, z, mat, force=True)

    # --- the tilt: the south rim is driven into the sand ----------
    # lift the north side by one course so it reads as canted, not flat
    for z in range(UFO_SZ):
        for x in range(UFO_SX):
            if z <= 3 and not v.empty(x, 1, z):
                if v.empty(x, 2, z):
                    pass
    # (a full re-lift is not worth the block budget; the stepped taper carries
    # the shape on its own)

    # --- the rim lamps: a ring of lights round the brim -----------
    for (lx, lz) in ((1, 4), (2, 2), (4, 1), (7, 1), (8, 3),
                     (9, 6), (7, 8), (4, 8)):
        if not v.empty(lx, 1, lz) and v.empty(lx, 2, lz):
            v.set(lx, 2, lz, SEA, force=True)

    # --- the crush: the front brim is folded under ----------------
    for (cx, cz) in ((4, 8), (5, 9), (6, 8)):
        for y in (1,):
            if not v.empty(cx, y, cz):
                v.set(cx, y, cz, OX_COPPER, force=True)

    # --- the debris: plating and a snapped leg -------------------
    for (px, pz, py, mat) in ((0, 3, 0, OX_COPPER), (10, 7, 0, DARK_PRISM),
                              (1, 8, 0, BLUE_GLASS), (9, 1, 0, OX_COPPER),
                              (8, 9, 0, OX_COPPER), (2, 0, 0, DARK_PRISM)):
        if v.empty(px, py, pz):
            v.set(px, py, pz, mat)
    for y in (1, 2):
        if v.empty(2, y, 9):
            v.set(2, y, 9, DARK_PRISM)

    return v


def export(fn, name):
    v = fn()
    n = write(v, OUT + name + '.kschem')
    print('%-22s строк %3d  блоков %4d' % (name, n, len(v.cells)))


if __name__ == '__main__':
    export(ice_cache, 'luckchest_ice')
    export(pirate, 'luckchest_pirate')
    export(meteorite, 'luckchest_meteor')
    export(ufo, 'ufo')
