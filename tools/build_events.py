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

OUT = '/home/user/hotline-game/plugins/KubixEvents/schematics/'

LOG_Y = pillar(OAK_LOG, 'y')[1]



# ------------------------------------------------------------------ helpers --
def jitter(x, z, seed=0):
    """Deterministic per-cell noise in -0.5 .. 0.5."""
    h = (x * 73856093) ^ (z * 19349663) ^ (seed * 83492791)
    return ((h >> 5) % 100) / 100.0 - 0.5


# ===================================================== 1. ЛЕДЯНОЙ СХРОН ====
# A frozen chapel, not a plate: a ragged ring wall three courses high, a
# crenellated crown on top of it, and a crystal column climbing out of the
# middle of the vault to the very top of the box.  The chest pocket sits in
# the vault beside the column.  Y is used all the way from 0 to 6.
ICE_SX, ICE_SY, ICE_SZ = 11, 7, 11
ICE_CX, ICE_CZ = 5.0, 5.0

# the chest owns its two cells and the air above them, nothing else
ICE_HOLE = [(5, 5), (6, 5)]
ICE_RESERVE = [(x, y, z) for (x, z) in ICE_HOLE for y in range(1, ICE_SY)]


def ice_r(x, z):
    """Radius of the ring, torn so it is never a clean circle."""
    d = ((x - ICE_CX) ** 2 + (z - ICE_CZ) ** 2) ** 0.5
    d += jitter(x, z, 1) * 0.9
    if z < 3:                       # the ring pushes out towards the gate
        d -= 0.35
    return d


def ice_cache():
    v = Voxel(ICE_SX, ICE_SY, ICE_SZ, reserve=ICE_RESERVE)

    # --- the plinth: a ragged disc, one course of blue ice -------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            if ice_r(x, z) <= 4.7:
                v.set(x, 0, z, BLUE_ICE)

    # --- the vault floor: one course up, and bright blue --------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            d = ice_r(x, z)
            if d <= 2.7:
                v.set(x, 1, z, BLUE_ICE)

    # --- the ring wall: three courses, thicker at the base ------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            d = ice_r(x, z)
            if not (2.5 < d <= 4.5):
                continue
            # a gate through the wall on the north face
            gate = (z <= 2 and 4 <= x <= 6)
            for h in range(1, 4):
                if gate and h <= 2:
                    continue
                # alternate the courses so the wall has a banded rhythm
                mat = (PACKED_ICE, BLUE_ICE, PACKED_ICE)[h - 1]
                v.set(x, h, z, mat, force=True)

    # --- buttresses: four piers that climb out of the wall ------------
    for (bx, bz) in ((1, 4), (8, 1), (9, 8), (3, 9)):
        if ice_r(bx, bz) > 5.4:
            continue
        base = v.top(bx, bz)
        if base < 1:
            continue
        for h in range(1, 3):
            v.set(bx, base + h, bz, BLUE_ICE, force=True)
        v.set(bx, base + 3, bz, crystal(BUD, 'up'), force=True)

    # --- the crown: crenellations, uneven, some lost -----------------
    for z in range(ICE_SZ):
        for x in range(ICE_SX):
            d = ice_r(x, z)
            if not (2.5 < d <= 4.5):
                continue
            if (x * 5 + z * 7) % 5 == 0:
                continue                    # a gap, so the crown is broken
            v.set(x, 4, z, SNOW if (x + z) % 4 == 0 else SNOW_LAYER, force=True)

    # --- the crystal column: the spine of the whole build -------------
    col = [(6, 6, 4), (6, 5, 3), (7, 5, 2)]   # (x, z, height)
    for (cx, cz, h) in col:
        base = v.top(cx, cz)
        if base < 0:
            base = 1
        for i in range(h):
            v.set(cx, base + 1 + i, cz,
                  PACKED_ICE if i < h - 1 else BLUE_ICE, force=True)
        v.set(cx, base + 1 + h, cz, crystal(BUD, 'up'), force=True)

    # --- the gate posts, and the broken arch over the gate -----------
    for (px, pz) in ((3, 1), (7, 1)):
        base = v.top(px, pz)
        v.set(px, base + 1, pz, PACKED_ICE, force=True)
        v.set(px, base + 2, pz, BLUE_ICE, force=True)
    v.set(4, 5, 1, PACKED_ICE, force=True)
    v.set(6, 5, 1, BLUE_ICE, force=True)      # the middle of the arch is gone

    # --- souls on the crown, and a hanging cluster inside -------------
    for (lx, lz) in ((0, 4), (2, 9), (9, 2), (10, 6)):
        top = v.top(lx, lz)
        if 0 <= top < ICE_SY - 1:
            v.set(lx, top + 1, lz, SOUL_LANTERN, force=True)
    v.set(3, 3, 4, crystal(CLUSTER, 'east'), force=True)
    v.set(6, 3, 2, crystal(CLUSTER, 'north'), force=True)

    # --- amethyst footing at the vault mouth -------------------------
    v.set(3, 1, 2, AMETHYST, force=True)
    v.set(7, 1, 2, AMETHYST, force=True)

    return v


# ==================================================== 2. ПИРАТСКИЙ КЛАД ===
# A stranded boat seen in section: a U of dark planks open to the north, its
# bow and stern posts climbing to the top of the box, a broken mast leaning
# out of the waist with a shredded sail, chain rigging, and gold spilling
# through the sprung planking.  The sand is a thin spit, not a beach, so the
# silhouette is all hull.
PIR_SX, PIR_SY, PIR_SZ = 11, 7, 11

PIR_HOLE = [(5, 5), (6, 5)]
PIR_RESERVE = [(x, y, z) for (x, z) in PIR_HOLE for y in range(1, PIR_SY)]


def pirate():
    v = Voxel(PIR_SX, PIR_SY, PIR_SZ, reserve=PIR_RESERVE)

    # --- the sand spit: one course, and only under the stern ----------
    for z in range(PIR_SZ):
        for x in range(PIR_SX):
            d = ((x - 5.0) ** 2 + (z - 7.6) ** 2) ** 0.5
            if d > 3.2 + jitter(x, z, 3) * 0.7:
                continue
            v.set(x, 0, z, SAND)

    # --- the hull: a U open to the north, rising to the four corners --
    # the gunwale height grows towards the bow and the stern posts
    for z in range(4, 9):
        for x in (2, 8):
            edge = z in (4, 8)
            top = 5 if edge else 3
            for h in range(1, top + 1):
                # banded planking: dark courses split by pale ones
                v.set(x, h, z, DARK_OAK if h % 2 else OAK, force=True)
            v.set(x, top + 1, z, DARK_OAK_SLAB,
                  slab(DARK_OAK_SLAB)[1], force=True)
            v.set(x, 0, z, SAND, force=True)
    for x in range(2, 9):
        edge = x in (2, 8)
        top = 5 if edge else 3
        for h in range(1, top + 1):
            v.set(x, h, 8, DARK_OAK if h % 2 else OAK, force=True)
        v.set(x, top + 1, 8, DARK_OAK_SLAB,
              slab(DARK_OAK_SLAB)[1], force=True)
        v.set(x, 0, 8, SAND, force=True)

    # --- the bow and stern posts: the tallest points of the build ----
    for (px, pz) in ((2, 4), (8, 4)):
        base = v.top(px, pz)
        for h in range(1, 7 - base):
            v.set(px, base + h, pz, DARK_OAK, force=True)
        v.set(px, base + 6 - base, pz + 0, DARK_OAK_SLAB,
              slab(DARK_OAK_SLAB)[1], force=True) if False else None

    # --- the inner planking, one course lower ------------------------
    for (ix, iz) in ([(3, z) for z in range(4, 8)] +
                     [(7, z) for z in range(4, 8)] +
                     [(x, 7) for x in range(3, 8)]):
        v.set(ix, 1, iz, DARK_OAK, force=True)
        if (ix, iz) not in PIR_HOLE:
            v.set(ix, 2, iz, OAK, force=True)

    # --- the deck across the waist, with the hold left open ----------
    for z in range(5, 8):
        for x in range(3, 8):
            if (x, z) in PIR_HOLE:
                continue
            if v.empty(x, 2, z):
                v.set(x, 2, z, OAK)

    # --- the mast: stepped amidships, with a yard across it ----------
    for h in range(3, 7):
        v.set(5, h, 6, OAK_LOG, LOG_Y, force=(h == 3))
    v.set(5, 5, 6, DARK_OAK_SLAB, slab(DARK_OAK_SLAB)[1], force=True) if False else None
    # the yard: a short spar across the masthead
    for dx in (-1, 1):
        if v.empty(5 + dx, 6, 6):
            v.set(5 + dx, 6, 6, OAK_LOG, pillar(OAK_LOG, 'x')[1])
    # a shredded sail, hanging in tatters off the yard
    sail = {(4, 6, 5), (5, 6, 5), (6, 6, 5),
            (4, 5, 5), (5, 5, 5),
            (5, 4, 5)}
    for (sx, sy, sz) in sorted(sail):
        if v.empty(sx, sy, sz):
            v.set(sx, sy, sz, WHITE_WOOL)
    v.set(4, 5, 5, RED_WOOL, force=True)
    # chain rigging from the masthead to the bow post
    for (cx, cy, cz) in ((4, 6, 5), (3, 6, 4)):
        if v.empty(cx, cy, cz):
            v.set(cx, cy, cz, 'minecraft:iron_chain', 'pillar_axis=y')

    # --- ribs standing proud of the gunwale -------------------------
    for (rx, rz) in ((3, 8), (7, 8), (2, 6), (8, 6)):
        top = v.top(rx, rz)
        if top + 1 < PIR_SY:
            v.set(rx, top + 1, rz, DARK_OAK_FENCE,
                  'wall_post_bit=1', force=True)

    # --- the loot: in the hold, and burst through the planking -------
    for (gx, gz, gy, mat) in ((5, 5, 1, GOLD), (6, 5, 1, GOLD),
                              (4, 5, 1, GOLD), (7, 5, 1, EMERALD),
                              (4, 4, 1, DIAMOND), (6, 4, 1, GOLD),
                              (3, 4, 2, GOLD), (9, 4, 3, GOLD),
                              (9, 5, 2, GOLD), (1, 7, 1, GOLD),
                              (2, 10, 1, GOLD)):
        if (gx, gz) in PIR_HOLE:
            continue
        v.set(gx, gy, gz, mat, force=True)

    # --- the palm on the spit ---------------------------------------
    for h, (lx, lz) in enumerate(((9, 10), (9, 10), (10, 10))):
        v.set(lx, 1 + h, lz, OAK_LOG, LOG_Y, force=(h == 0))
    for (lx, lz) in ((9, 9), (10, 9), (8, 10)):
        v.set(lx, 4, lz, MANGROVE, force=True)

    # --- lanterns hung on the two bow posts ------------------------
    v.set(2, 6, 4, LANTERN, force=True)
    v.set(8, 6, 4, LANTERN, force=True)

    return v


# ======================================================== 3. МЕТЕОРИТ ====
# Thin pan, tall blade.  The mistake in every earlier pass was giving the
# ground as much mass as the rock: eleven by eleven of stone will always read
# as a pie, whatever sits on it.  So the pan is now a torn scatter of slabs
# (holes in it, so it never looks like a floor), and the blade is the only
# solid thing in the box - a black glass spike six courses tall, leaning, with
# molten light in its cracks and a rubble collar where it tore out.
MET_SX, MET_SY, MET_SZ = 11, 7, 11
MET_HOLE = [(5, 5), (6, 5)]
MET_RESERVE = [(x, y, z) for (x, z) in MET_HOLE for y in (1, 2)]


def meteorite():
    v = Voxel(MET_SX, MET_SY, MET_SZ, reserve=MET_RESERVE)

    # --- the pan: torn slabs, with holes torn right through --------
    for z in range(MET_SZ):
        for x in range(MET_SX):
            d = ((x - 5.0) ** 2 + (z - 5.2) ** 2) ** 0.5
            d += jitter(x, z, 11) * 1.6
            if d > 4.7:
                continue
            # tear holes in the pan: it must not read as a floor
            if (x * 5 + z * 11) % 7 == 0:
                continue
            if d > 3.5:
                v.set(x, 0, z, SMOOTH_STONE if (x + z) % 3 else ANDESITE)
            elif d > 2.2:
                v.set(x, 0, z, ANDESITE if (x * 2 + z) % 3 else TUFF)
            else:
                v.set(x, 0, z, OBSIDIAN)

    # --- the blade: six courses, leaning, three cells thick --------
    blade = {
        1: [(4, 5), (4, 6), (5, 4), (5, 5), (5, 6), (6, 5)],
        2: [(4, 5), (4, 6), (5, 4), (5, 5), (5, 6), (5, 7), (6, 5)],
        3: [(4, 5), (4, 6), (5, 5), (5, 6), (5, 7)],
        4: [(4, 5), (5, 5), (5, 6), (5, 4)],
        5: [(4, 5), (5, 5), (5, 4)],
        6: [(4, 5)],
    }
    for y, cells in blade.items():
        for (x, z) in cells:
            if (x, z) in MET_HOLE:
                continue
            c = (x * 2 + z * 3 + y * 5) % 6
            if c in (0, 3) and y >= 2:
                mat = FROGLIGHT          # the seams glow all the way up
            elif c == 2:
                mat = SHROOM
            else:
                mat = OBSIDIAN
            v.set(x, y, z, mat, force=True)

    # --- the collar: rubble heaped where the blade tore out -------
    for (cx, cz) in ((3, 4), (3, 5), (3, 6), (4, 4), (4, 7), (5, 3),
                     (5, 7), (5, 8), (6, 4), (6, 6), (6, 7), (7, 5),
                     (2, 5), (7, 4), (6, 3), (4, 8)):
        if (cx, cz) in MET_HOLE or not v.empty(cx, 1, cz):
            continue
        base = v.top(cx, cz)
        if base < 0:
            continue
        v.set(cx, base + 1, cz, OBSIDIAN if (cx + cz) % 3 else GRANITE,
              force=True)

    # --- the blade's heart: light showing through the cracks ------
    for (hx, hy, hz) in ((4, 1, 6), (5, 2, 7), (6, 4, 5), (4, 3, 5),
                         (5, 5, 5)):
        if v.empty(hx, hy, hz) and (hx, hz) not in MET_HOLE:
            v.set(hx, hy, hz, FROGLIGHT)

    # --- molten light pooling in the tears of the pan ------------
    for (gx, gz) in ((2, 3), (7, 3), (2, 7), (8, 7), (0, 5), (10, 6)):
        if v.empty(gx, 0, gz) and (gx, gz) not in MET_HOLE:
            v.set(gx, 0, gz, FROGLIGHT)

    # --- shards thrown clear ------------------------------------
    for (sx, sz, h) in ((1, 2, 2), (9, 8, 2), (9, 2, 1)):
        base = v.top(sx, sz)
        if base < 0:
            continue
        h = min(h, MET_SY - 1 - base - 1)
        for i in range(1, h + 1):
            v.set(sx, base + i, sz,
                  OBSIDIAN if i < h else FROGLIGHT, force=True)

    return v


def export(fn, name):
    v = fn()
    n = write(v, OUT + name + '.kschem')
    print('%-22s строк %3d  блоков %4d' % (name, n, len(v.cells)))


if __name__ == '__main__':
    export(ice_cache, 'luckchest_ice')
    export(pirate, 'luckchest_pirate')
    export(meteorite, 'luckchest_meteor')
