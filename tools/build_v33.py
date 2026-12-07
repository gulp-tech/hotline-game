"""V33 additions: the case terrace and the End portal, both in the spawn's
winter palette.

The reference screenshots show the *language* to use - dark stone, sunken
levels, wide flights of steps, pedestals crowned with amethyst, lamp posts -
while the world itself stays winter: snow, ice, spruce.  So every block used
here is a winter- or stone-family block that already exists in the V31 save
(checked against its own palette), and nothing green or summery is
introduced.

Two sites, both chosen from the real save:

* case terrace  - the flat paved apron at X -19..-5 / Z -1..4, which already
  carries the case markers and opens onto the plaza at Z=5;
* End portal   - the flat snow pocket at X -40..-33 / Z 50..57, clear of the
  trees and of the pavilion, one block sunken so the approach reads as a
  shallow basin rather than a pit.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W

AIR = 'minecraft:air'

# ----- palette, all of it already present in the V31 save ------------------
SNOW = 'minecraft:snow'
SNOW_LAYER = ('minecraft:snow_layer', {'covered_bit': 0, 'height': 0})
DIRT = 'minecraft:dirt'

TILES = 'minecraft:deepslate_tiles'
DEEPSLATE = 'minecraft:polished_deepslate'
TUFF = 'minecraft:tuff'
TUFF_BRICKS = 'minecraft:tuff_bricks'
STONE = 'minecraft:stone_bricks'
CHISEL = 'minecraft:chiseled_stone_bricks'
SMOOTH = 'minecraft:smooth_stone'
COBBLE = 'minecraft:cobblestone'
CALCITE = 'minecraft:calcite'

AMETHYST = 'minecraft:amethyst_block'
CLUSTER = ('minecraft:amethyst_cluster', {'minecraft:block_face': 'up'})
BUD = ('minecraft:large_amethyst_bud', {'minecraft:block_face': 'up'})

PLANKS = 'minecraft:spruce_planks'
DARK = 'minecraft:dark_oak_planks'
STRIPPED = ('minecraft:stripped_spruce_log', {'pillar_axis': 'y'})
SLAB = ('minecraft:spruce_slab', {'minecraft:vertical_half': 'bottom'})
STONE_SLAB = ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'bottom'})
STONE_SLAB_TOP = ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'top'})
DARK_SLAB = ('minecraft:dark_oak_slab', {'minecraft:vertical_half': 'bottom'})
COBBLE_SLAB = ('minecraft:cobblestone_slab', {'minecraft:vertical_half': 'bottom'})

LANTERN = ('minecraft:lantern', {'hanging': 0})
CHAIN = ('minecraft:iron_chain', {'pillar_axis': 'y'})
LAMP = 'minecraft:sea_lantern'

PURPUR = 'minecraft:purpur_block'
PURPUR_PILLAR = ('minecraft:purpur_pillar', {'pillar_axis': 'y'})
CRYING = 'minecraft:crying_obsidian'
OBSIDIAN = 'minecraft:obsidian'
PORTAL = 'minecraft:end_portal'

# stone brick stairs: weirdo_direction 0=east 1=west 2=south 3=north
def STAIRS(direction):
    return ('minecraft:stone_brick_stairs',
            {'upside_down_bit': 0, 'weirdo_direction': direction})


class Painter:
    """Records every change so the build can be inspected or reverted."""

    def __init__(self, world):
        self.w = world
        self.changes = []

    def put(self, x, y, z, name, states=None):
        if isinstance(name, tuple):
            name, states = name
        entry = W.block_entry(name, states or {})
        self.w.set_block(x, y, z, entry)
        self.changes.append((x, y, z, name, states or {}))

    def put_pair(self, x, y, z, pair):
        self.put(x, y, z, pair[0], pair[1])

    def name_at(self, x, y, z):
        b = self.w.block(x, y, z)
        return b[0] if b else None


def clear_volume(p, x0, x1, z0, z1, y0, y1, protect=()):
    """Remove anything inside the box so the new build has clean air.

    Columns listed in ``protect`` are left exactly as the landscape made
    them, which is how overhanging bushes and trees survive.
    """
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if (x, z) in protect:
                    continue
                cur = p.w.block(x, y, z)
                if cur and cur[0] != AIR:
                    p.put(x, y, z, AIR)


LEAFY = ('leaves', 'flower', 'log', 'wood', 'stem', 'root', 'vine', 'grass',
         'fern', 'bush')


def protected_columns(p, x0, x1, z0, z1, y0, y1):
    """Columns that hold a plant above the build level - never clear those."""
    keep = set()
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                n = p.name_at(x, y, z)
                if n and any(t in n for t in LEAFY):
                    keep.add((x, z))
                    break
    return keep


# =========================================================== case terrace ==
# One shallow sunken court: the walking level stays at the old grade (Y=78),
# the deck itself is Y=77 - exactly one step down, so nobody can be trapped.
# A wide flight on every side leads in, and four lamp posts frame it.
CASE_X0, CASE_X1 = -18, -4
CASE_Z0, CASE_Z1 = 0, 5
GRADE = 78           # surrounding snow / plaza level
FLOOR = 77           # sunken court floor
DECK = 78            # block the markers sit on (== GRADE, so markers survive)


# The three NPC markers that already stood on this apron.  They are moved
# down with the floor so the coordinates in КООРДИНАТЫ.txt stay correct.
# Columns the plaza already uses for NPC markers.  They are never painted over:
# the build steps skip them and only pour a support course underneath, so the
# coordinates in КООРДИНАТЫ.txt keep pointing at the same blocks.
KEEPOUT = {(-20, 0), (-20, 1), (-20, 2), (-20, 3), (-20, 5), (-17, 3)}

MARKERS = {
    (-20, 0): 'minecraft:yellow_terracotta',
    (-20, 5): 'minecraft:yellow_terracotta',
    (-17, 3): 'minecraft:cyan_terracotta',
    (-20, 1): 'minecraft:white_wool',
    (-20, 2): 'minecraft:white_wool',
    (-20, 3): 'minecraft:white_wool',
}


def build_cases(p):
    def put(x, y, z, name, states=None):
        """Never overwrite a marker column."""
        if (x, z) in KEEPOUT and y >= GRADE:
            return
        p.put(x, y, z, name, states)

    def put_pair(x, y, z, pair):
        put(x, y, z, pair[0], pair[1])

    keep = protected_columns(p, CASE_X0 - 4, CASE_X1 + 4, CASE_Z0 - 4, CASE_Z1 + 4,
                             GRADE + 1, GRADE + 10)
    clear_volume(p, CASE_X0 - 4, CASE_X1 + 4, CASE_Z0 - 4, CASE_Z1 + 4,
                 GRADE + 1, GRADE + 9, protect=keep)

    # 1. solid body of the court, so the steps and the sunken floor have a base
    for y in (FLOOR - 2, FLOOR - 1):
        for z in range(CASE_Z0, CASE_Z1 + 1):
            for x in range(CASE_X0, CASE_X1 + 1):
                put(x, y, z, DEEPSLATE)

    # 2. chiselled stone border frames the floor
    for z in range(CASE_Z0, CASE_Z1 + 1):
        for x in range(CASE_X0, CASE_X1 + 1):
            if x in (CASE_X0, CASE_X1) or z in (CASE_Z0, CASE_Z1):
                put(x, FLOOR, z, CHISEL)

    # 2b. the old surface sat one block above the new floor, so clear it; the
    #     court floor is then paved as one dark material so the terrace reads
    #     as a single piece instead of a patchwork of the old tiles
    for z in range(CASE_Z0, CASE_Z1 + 1):
        for x in range(CASE_X0, CASE_X1 + 1):
            if p.name_at(x, GRADE, z) not in (AIR, None):
                put(x, GRADE, z, AIR)
    for z in range(CASE_Z0 + 1, CASE_Z1):
        for x in range(CASE_X0 + 1, CASE_X1):
            put(x, FLOOR, z, TILES)

    # 2c. kept marker columns sit one level above the sunken floor - give them
    #     a solid course so the terrace edge stays clean
    for (mx, mz) in KEEPOUT:
        if CASE_X0 - 2 <= mx <= CASE_X1 + 2 and CASE_Z0 - 2 <= mz <= CASE_Z1 + 2:
            for y in (FLOOR - 1, FLOOR):
                p.put(mx, y, mz, DEEPSLATE)

    # 3. wide flight around the court.  The step ring is dark stone so it
    #    reads against the snow; the outer ring is snow-covered so the terrace
    #    melts into the winter instead of walling itself off.
    for z in range(CASE_Z0 - 1, CASE_Z1 + 2):
        for x in range(CASE_X0 - 1, CASE_X1 + 2):
            if x in (CASE_X0 - 1, CASE_X1 + 1) or z in (CASE_Z0 - 1, CASE_Z1 + 1):
                if (x, z) in keep:
                    continue
                put(x, FLOOR, z, STONE)
                put_pair(x, GRADE, z, STONE_SLAB)
    for z in range(CASE_Z0 - 2, CASE_Z1 + 3):
        for x in range(CASE_X0 - 2, CASE_X1 + 3):
            if x in (CASE_X0 - 2, CASE_X1 + 2) or z in (CASE_Z0 - 2, CASE_Z1 + 2):
                if (x, z) in keep:
                    continue
                put(x, GRADE, z, TILES)
                put_pair(x, GRADE + 1, z, SNOW_LAYER)

    # 4. four lamp posts, one per corner, clear of the walking line
    for (px, pz) in [(CASE_X0 - 2, CASE_Z0 - 2), (CASE_X1 + 2, CASE_Z0 - 2),
                     (CASE_X0 - 2, CASE_Z1 + 2), (CASE_X1 + 2, CASE_Z1 + 2)]:
        for i in range(1, 4):
            put_pair(px, GRADE + i, pz, STRIPPED)
        put(px, GRADE + 4, pz, LAMP)
        put_pair(px, GRADE + 5, pz, SLAB)
        put_pair(px, GRADE + 1, pz, DARK_SLAB)

    # 5. central pedestal: deepslate drum, amethyst core, crystal on top
    cx = (CASE_X0 + CASE_X1) // 2
    cz = (CASE_Z0 + CASE_Z1) // 2
    put(cx, FLOOR, cz, AMETHYST)
    put(cx, FLOOR + 1, cz, DEEPSLATE)
    put_pair(cx, FLOOR + 2, cz, STONE_SLAB)
    put(cx, FLOOR + 3, cz, CLUSTER)

    # 6. four amethyst plinths, one inset from each corner so the row is
    #    symmetric on both axes and never lands on a marker column
    for (px, pz) in [(CASE_X0 + 3, CASE_Z0 + 1), (CASE_X1 - 3, CASE_Z0 + 1),
                     (CASE_X0 + 3, CASE_Z1 - 1), (CASE_X1 - 3, CASE_Z1 - 1)]:
        if (px, pz) in KEEPOUT:
            continue
        put(px, FLOOR, pz, CALCITE)
        put(px, FLOOR + 1, pz, DEEPSLATE)
        put(px, FLOOR + 2, pz, AMETHYST)
        put(px, FLOOR + 3, pz, BUD)

    return p


# ============================================================== End portal ==
# A shallow paved basin, one block below grade: the 4x4 portal sits flush in
# the recessed floor, purpur frames it, crying obsidian marks the corners and
# four purpur posts carry lanterns.  One block deep means the edge can always
# be stepped over, so the basin is never a trap.
PORT_X0, PORT_X1 = -40, -33
PORT_Z0, PORT_Z1 = 50, 57
BASIN_GRADE = 78        # surrounding snow
PORTAL_Y = 77           # portal surface, one block down
PORTAL_MIN_X, PORTAL_MAX_X = -38, -35
PORTAL_MIN_Z, PORTAL_MAX_Z = 52, 55


def build_portal(p):
    ix0, ix1 = PORT_X0 + 1, PORT_X1 - 1
    iz0, iz1 = PORT_Z0 + 1, PORT_Z1 - 1
    fy = PORTAL_Y

    keep = protected_columns(p, PORT_X0 - 3, PORT_X1 + 3, PORT_Z0 - 3, PORT_Z1 + 3,
                             fy + 1, BASIN_GRADE + 8)
    clear_volume(p, PORT_X0 - 3, PORT_X1 + 3, PORT_Z0 - 3, PORT_Z1 + 3,
                 fy, BASIN_GRADE + 7, protect=keep)

    # 1. recessed floor: portal in the middle, purpur frame, tuff elsewhere
    for z in range(iz0, iz1 + 1):
        for x in range(ix0, ix1 + 1):
            in_portal = (PORTAL_MIN_X <= x <= PORTAL_MAX_X
                         and PORTAL_MIN_Z <= z <= PORTAL_MAX_Z)
            in_frame = (PORTAL_MIN_X - 1 <= x <= PORTAL_MAX_X + 1
                        and PORTAL_MIN_Z - 1 <= z <= PORTAL_MAX_Z + 1)
            if in_portal:
                name = PORTAL
            elif in_frame:
                corner = (x in (PORTAL_MIN_X - 1, PORTAL_MAX_X + 1)
                          and z in (PORTAL_MIN_Z - 1, PORTAL_MAX_Z + 1))
                name = CRYING if corner else PURPUR
            else:
                name = TUFF
            p.put(x, fy, z, name)
            p.put(x, fy - 1, z, DEEPSLATE)
            p.put(x, fy - 2, z, DEEPSLATE)

    # 2. paved rim one block wide at grade, then a slab ring that melts into
    #    the snow instead of walling it off
    for z in range(PORT_Z0, PORT_Z1 + 1):
        for x in range(PORT_X0, PORT_X1 + 1):
            if ix0 <= x <= ix1 and iz0 <= z <= iz1:
                continue
            if (x, z) in keep:
                continue
            p.put(x, BASIN_GRADE, z, TUFF_BRICKS)
            p.put(x, BASIN_GRADE - 1, z, DEEPSLATE)
    for z in range(PORT_Z0 - 1, PORT_Z1 + 2):
        for x in range(PORT_X0 - 1, PORT_X1 + 2):
            on_ring = (x in (PORT_X0 - 1, PORT_X1 + 1)
                       or z in (PORT_Z0 - 1, PORT_Z1 + 1))
            if on_ring and (x, z) not in keep:
                p.put_pair(x, BASIN_GRADE, z, STONE_SLAB)

    # 3. purpur posts with lantern caps on the rim corners
    for (px, pz) in [(PORT_X0, PORT_Z0), (PORT_X1, PORT_Z0),
                     (PORT_X0, PORT_Z1), (PORT_X1, PORT_Z1)]:
        if (px, pz) in keep:
            continue
        for i in range(1, 4):
            p.put_pair(px, BASIN_GRADE + i, pz, PURPUR_PILLAR)
        p.put(px, BASIN_GRADE + 4, pz, LAMP)
        p.put_pair(px, BASIN_GRADE + 5, pz, STONE_SLAB)

    # 4. small purpur spires on the middle of each rim, so the pad reads as
    #    one piece from every side
    for (ax, az, dx, dz) in [(PORT_X0, (PORT_Z0 + PORT_Z1) // 2, -1, 0),
                             (PORT_X1, (PORT_Z0 + PORT_Z1) // 2, 1, 0),
                             ((PORT_X0 + PORT_X1) // 2, PORT_Z0, 0, -1),
                             ((PORT_X0 + PORT_X1) // 2, PORT_Z1, 0, 1)]:
        if (ax, az) in keep:
            continue
        for i in range(1, 3):
            p.put_pair(ax, BASIN_GRADE + i, az, PURPUR_PILLAR)
        p.put(ax, BASIN_GRADE + 3, az, LAMP)

    # 5. snow on the outermost slab ring only - the paved rim itself stays
    #    dark so the purpur frame is not lost in white
    for z in range(PORT_Z0 - 3, PORT_Z1 + 4):
        for x in range(PORT_X0 - 3, PORT_X1 + 4):
            if (x, z) in keep:
                continue
            on_ring = (x in (PORT_X0 - 3, PORT_X1 + 3)
                       or z in (PORT_Z0 - 3, PORT_Z1 + 3))
            if not on_ring:
                continue
            below = p.name_at(x, BASIN_GRADE, z)
            if below == AIR:
                p.put(x, BASIN_GRADE, z, SNOW)
            p.put_pair(x, BASIN_GRADE + 1, z, SNOW_LAYER)

    return p


def build(world):
    p = Painter(world)
    build_cases(p)
    build_portal(p)
    return p
