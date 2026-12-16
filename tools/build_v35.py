"""V35: the case court rebuilt as the Case Rotunda.

The old "площадка кейсов" was a bare sunken slab with four purple boxes and
a lamp-post in each corner - the kind of stub this spawn kept getting called
out for.  It is now a proper pavilion in the spawn's winter-gothic language:

* a star-inlaid floor (polished deepslate, deepslate tile rays, a stone-brick
  border band, amethyst at the four ray heads and sea lanterns further out);
* a crystal throne in the middle: a three-course pedestal whose amethyst
  crown surrounds a chest, with an amethyst cluster above;
* six case stands (amethyst base + chest) on a wide ellipse around the
  throne - these are where the case NPCs / case mechanic drop in;
* a colonnade of six timber columns carrying a hexagonal beam ring with
  seven hanging lanterns;
* a four-tier stepped roof of dark oak, snow-capped on every tier, crowned
  with amethyst over the throne.

The three case NPC markers that already stood on the apron keep their blocks
and their coordinates: yellow terracotta at (-20,0) and (-20,5), cyan
terracotta at (-17,3).  The (-17,3) column sits inside the court, so the
build only writes above Y=82 there - the NPC body space stays empty.

Chest states come from PowerNukkitX BlockChest: 'minecraft:cardinal_direction'
(south/west/north/east).  Every directional block in this file carries its
explicit states; every chest keeps air directly above so it can be opened.

Usage:  python3 tools/build_v35.py _spawncopy/world
"""
import math
import sys

sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W

AIR = 'minecraft:air'

# ---------------------------------------------------------------- palette --
CHISEL = 'minecraft:chiseled_stone_bricks'
DEEPSLATE = 'minecraft:polished_deepslate'
TILES = 'minecraft:deepslate_tiles'
STONE = 'minecraft:stone_bricks'
AMETHYST = 'minecraft:amethyst_block'
CLUSTER = ('minecraft:amethyst_cluster', {'minecraft:block_face': 'up'})
BUD = ('minecraft:large_amethyst_bud', {'minecraft:block_face': 'up'})
LAMP = 'minecraft:sea_lantern'
DARK_PLANKS = 'minecraft:dark_oak_planks'
STRIPPED = ('minecraft:stripped_spruce_log', {'pillar_axis': 'y'})
DARK_SLAB = ('minecraft:dark_oak_slab', {'minecraft:vertical_half': 'bottom'})
STONE_SLAB = ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'bottom'})
CHAIN = ('minecraft:iron_chain', {'pillar_axis': 'y'})
HANG_LANTERN = ('minecraft:lantern', {'hanging': 1})
SNOW = 'minecraft:snow'
SNOW_LAYER = ('minecraft:snow_layer', {'covered_bit': 0, 'height': 0})

# weirdo_direction: 0=east 1=west 2=south 3=north - the direction the stairs
# ascend (checked against the brick stairs already in the save at -33 87 -4).
STAIRS_EAST = ('minecraft:stone_brick_stairs', {'upside_down_bit': 0,
                                                'weirdo_direction': 0})
STAIRS_NORTH = ('minecraft:stone_brick_stairs', {'upside_down_bit': 0,
                                                 'weirdo_direction': 3})


def CHEST(face='east'):
    """Chest block.  PowerNukkitX states: minecraft:cardinal_direction."""
    return ('minecraft:chest', {'minecraft:cardinal_direction': face})


# ------------------------------------------------------------- protection --
# NPC marker columns: the marker block and the NPC body space stay untouched.
# (-17,3) is inside the court; only the beam line at Y>=83 may cross it.
KEEPOUT_ALL = {(-20, 0), (-20, 5)}
KEEPOUT_LOW = {(-17, 3)}          # protected up to Y=82 inclusive
KEEPOUT_LOW_MAX_Y = 82


class Painter:
    def __init__(self, world):
        self.w = world
        self.changes = []

    def put(self, x, y, z, name, states=None):
        if isinstance(name, tuple):
            name, states = name
        if (x, z) in KEEPOUT_ALL:
            raise ValueError('KEEPOUT column %d %d' % (x, z))
        if (x, z) in KEEPOUT_LOW and y <= KEEPOUT_LOW_MAX_Y:
            raise ValueError('KEEPOUT column %d %d up to Y%d' % (x, z, KEEPOUT_LOW_MAX_Y))
        self.w.set_block(x, y, z, W.block_entry(name, states or {}))
        self.changes.append((x, y, z, name, states or {}))

    def put_pair(self, x, y, z, pair):
        self.put(x, y, z, pair[0], pair[1])

    def name_at(self, x, y, z):
        b = self.w.block(x, y, z)
        return b[0] if b else None


# ------------------------------------------------------------------ site ---
# The court: interior x -18..-4 / z 0..5, floor blocks at Y77 (walking level
# Y78), rim slabs at Y78 on x=-19 / x=-3 / z=-1 / z=6, walkways outside.
CX, CZ = -11, 2                       # centre of the court and the throne
X0, X1 = -18, -4
Z0, Z1 = 0, 5
FLOOR = 77                            # floor-block layer
BASE = 78                             # bases, plinth, column feet, rim slabs

COLUMNS = [(-15, 0), (-7, 0), (-7, 5), (-15, 5), (-17, 4), (-17, 1)]
# beam ring, in order around the hexagon
RING = [(-15, 0), (-7, 0), (-7, 5), (-15, 5), (-17, 4), (-17, 1)]

PEDESTALS = [(-13, 1), (-13, 4), (-9, 1), (-9, 4), (-5, 1), (-5, 4)]

# lantern hangers along the beam ring (skip (-17,3): NPC marker below)
LANTERNS = [(-13, 0), (-11, 0), (-9, 0), (-13, 5), (-11, 5), (-9, 5), (-17, 2)]


def ell(dx, dz, rx, rz):
    return math.sqrt((dx / rx) ** 2 + (dz / rz) ** 2)


def floor_material(x, z):
    """Star-inlaid floor: rays, amethyst heads, lantern inlays, border band."""
    dx, dz = x - CX, z - CZ
    r = ell(dx, dz, 7.2, 4.0)
    # ray cells: the four axes out of the throne
    on_axis = (x == CX and z != CZ) or (z == CZ and x != CX)
    if on_axis:
        dist = abs(dx) + abs(dz)
        if dist == 2:
            return AMETHYST            # ray head near the throne
        if (x, z) in ((-7, 2), (-17, 2), (-5, 2), (-15, 2)):
            return LAMP               # glowing inlays further out
        return TILES
    if r >= 0.72:
        return STONE                  # light border band, elliptical
    return DEEPSLATE


def clear_court(p):
    """Air over the court interior so the build starts clean.

    The rim slabs (x=-19/-3, z=-1/6) are outside this box and stay; the
    floor layer is rewritten wholesale afterwards.
    """
    for y in range(BASE, 85):
        for z in range(Z0, Z1 + 1):
            for x in range(X0, X1 + 1):
                if (x, z) in KEEPOUT_ALL:
                    continue
                if (x, z) in KEEPOUT_LOW and y <= KEEPOUT_LOW_MAX_Y:
                    continue
                cur = p.w.block(x, y, z)
                if cur and cur[0] != AIR:
                    p.put(x, y, z, AIR)


def build_floor(p):
    for z in range(Z0, Z1 + 1):
        for x in range(X0, X1 + 1):
            if (x, z) in KEEPOUT_LOW:
                continue               # marker column keeps its own blocks
            p.put(x, FLOOR, z, floor_material(x, z))
    # crystal tufts in the four corners of the court
    for (x, z) in ((X0, Z0), (X0, Z1), (X1, Z0), (X1, Z1)):
        p.put_pair(x, BASE, z, BUD)


def build_throne(p):
    """Three-course pedestal: amethyst crown around a chest, cluster above."""
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            x, z = CX + dx, CZ + dz
            mid = (dx == 0) != (dz == 0)          # the four side cells
            p.put(x, BASE, z, AMETHYST if mid else CHISEL)
            if mid:
                p.put(x, BASE + 1, z, AMETHYST)
                p.put(x, BASE + 2, z, AMETHYST)
                p.put_pair(x, BASE + 3, z, BUD)
    p.put(CX, BASE + 1, CZ, DEEPSLATE)
    p.put_pair(CX, BASE + 2, CZ, CHEST('east'))   # air above: it must open


def build_pedestals(p):
    for (x, z) in PEDESTALS:
        p.put(x, BASE, z, AMETHYST)
        p.put_pair(x, BASE + 1, z, CHEST('east'))


def build_colonnade(p):
    for (x, z) in COLUMNS:
        p.put(x, BASE, z, CHISEL)
        for y in range(BASE + 1, BASE + 5):
            p.put_pair(x, y, z, STRIPPED)
        p.put(x, BASE + 5, z, TILES)              # capital at Y83
    # beam ring at Y84: dark oak slabs between the capitals
    beam = set()
    for i, (ax, az) in enumerate(RING):
        bx, bz = RING[(i + 1) % len(RING)]
        steps = max(abs(bx - ax), abs(bz - az))
        for k in range(steps + 1):
            beam.add((ax + round((bx - ax) * k / steps),
                      az + round((bz - az) * k / steps)))
    for (x, z) in sorted(beam):
        p.put_pair(x, 84, z, DARK_SLAB)
    # hanging lanterns under the beams
    for (x, z) in LANTERNS:
        p.put_pair(x, 83, z, CHAIN)
        p.put_pair(x, 82, z, HANG_LANTERN)


def build_roof(p):
    """Four stepped tiers of dark oak with snow caps, amethyst crown."""
    tiers = [((7.2, 4.0), (5.2, 2.7)),
             ((5.2, 2.7), (3.4, 1.8)),
             ((3.4, 1.8), (1.8, 1.0)),
             ((1.8, 1.0), None)]
    for level, (outer, inner) in enumerate(tiers):
        y = 85 + level
        for z in range(-2, 8):
            for x in range(X0 - 1, X1 + 2):
                dx, dz = x - CX, z - CZ
                r = ell(dx, dz, *outer)
                if r > 1.0:
                    continue
                if inner and ell(dx, dz, *inner) <= 1.0:
                    continue
                p.put(x, y, z, DARK_PLANKS)
                if level < 3:
                    p.put_pair(x, y + 1, z, SNOW_LAYER)
    # crown over the throne: amethyst block, cluster, and buds on the cap
    p.put(CX, 88, CZ, AMETHYST)
    p.put_pair(CX, 89, CZ, CLUSTER)
    for (x, z) in ((CX - 1, CZ), (CX + 1, CZ), (CX, CZ - 1), (CX, CZ + 1)):
        p.put_pair(x, 89, z, BUD)


def build_entries(p):
    """Wide flights on the north and east rims, up to the walking level."""
    for x in range(-13, -8):
        p.put_pair(x, BASE, -1, STAIRS_NORTH)
    for z in range(1, 5):
        p.put_pair(-3, BASE, z, STAIRS_EAST)


def build(world):
    p = Painter(world)
    clear_court(p)
    build_floor(p)
    build_throne(p)
    build_pedestals(p)
    build_colonnade(p)
    build_roof(p)
    build_entries(p)
    return p


def main(world_path):
    world = W.World(world_path)
    p = build(world)
    world.save()
    print('V35 case rotunda: %d blocks written to %s' % (len(p.changes), world_path))
    return p


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '_spawncopy/world')
