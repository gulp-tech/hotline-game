"""V32 additions: case deck west of the plaza, sunken End portal in the park.

Both sites were picked from the real V31 save (see the render tooling):

* the case pocket is the flat paved apron at X -20..-6 / Z -1..+5, whose slab
  tiles already carry the case markers, and it is open to the plaza on Z=6;
* the portal basin sits in the snow clearing south-west of the pond, around
  X -50..-37 / Z 48..57, which is flat snow with nothing above it.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W

AIR = ('minecraft:air', {})

# ----- palette taken from the existing V31 build -------------------------
SNOW = 'minecraft:snow'
DIRT = 'minecraft:dirt'
PLANKS = 'minecraft:spruce_planks'
DARK = 'minecraft:dark_oak_planks'
SPRUCE_LOG = ('minecraft:spruce_log', {'pillar_axis': 'y'})
STRIPPED = ('minecraft:stripped_spruce_log', {'pillar_axis': 'y'})
SLAB = ('minecraft:spruce_slab', {'minecraft:vertical_half': 'bottom'})
LAMP = 'minecraft:sea_lantern'
SNOW_LAYER = 'minecraft:snow_layer'

STONE = 'minecraft:stone_bricks'
STONE_SLAB = ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'bottom'})
DEEP = 'minecraft:polished_deepslate'
DEEP_SLAB = ('minecraft:polished_deepslate_slab', {'minecraft:vertical_half': 'bottom'})
ANDESITE = 'minecraft:polished_andesite'
PURPUR = 'minecraft:purpur_block'
PURPUR_PILLAR = ('minecraft:purpur_pillar', {'pillar_axis': 'y'})
END_STONE = 'minecraft:end_stone'
END_BRICK = 'minecraft:end_stone_brick_slab'  # fallback if not present
OBSIDIAN = 'minecraft:obsidian'
CRYING = 'minecraft:crying_obsidian'
PORTAL = 'minecraft:end_portal'


class Painter:
    """Records every change so the build can be inspected or reverted."""

    def __init__(self, world):
        self.w = world
        self.changes = []

    def put(self, x, y, z, name, states=None):
        entry = W.block_entry(name, states or {})
        self.w.set_block(x, y, z, entry)
        self.changes.append((x, y, z, name, states or {}))

    def put_pair(self, x, y, z, pair):
        self.put(x, y, z, pair[0], pair[1])

    def fill(self, x0, x1, z0, z1, y, name, states=None):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, z, name, states)

    def name_at(self, x, y, z):
        b = self.w.block(x, y, z)
        return b[0] if b else None


# ---------------------------------------------------------------- cases ---
# Low timber deck on the paved case apron: solid stepped base, wide flights
# on all four sides, one landmark block in the middle.  Nothing is placed
# above head height, so the diagonal walkways stay open.
CASE_X0, CASE_X1 = -19, -5
CASE_Z0, CASE_Z1 = -1, 4
GROUND_Y = 78
DECK_Y = 80            # walking surface of the deck
TOP_Y = DECK_Y + 1     # first free block above the deck


def clear_volume(p, x0, x1, z0, z1, y0, y1):
    """Remove anything inside the box so the new build has clean air."""
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                cur = p.w.block(x, y, z)
                if cur and cur[0] != 'minecraft:air':
                    p.put(x, y, z, 'minecraft:air')


def build_cases(p):
    # 1. clean headroom above the apron
    clear_volume(p, CASE_X0 - 3, CASE_X1 + 3, CASE_Z0 - 3, CASE_Z1 + 3,
                 GROUND_Y + 1, GROUND_Y + 6)

    # 2. solid base: a two-block plinth so the steps have something to climb
    for y in (GROUND_Y + 1, DECK_Y):
        for z in range(CASE_Z0, CASE_Z1 + 1):
            for x in range(CASE_X0, CASE_X1 + 1):
                p.put(x, y, z, DARK if y == GROUND_Y + 1 else PLANKS)

    # 3. deck surface: dark oak rim around a spruce field
    for z in range(CASE_Z0, CASE_Z1 + 1):
        for x in range(CASE_X0, CASE_X1 + 1):
            rim = x in (CASE_X0, CASE_X1) or z in (CASE_Z0, CASE_Z1)
            p.put(x, DECK_Y, z, DARK if rim else PLANKS)

    # 4. lantern insets in the deck field (flat, walkable)
    for (lx, lz) in [(-17, 1), (-17, 3), (-9, 1), (-9, 3)]:
        p.put(lx, DECK_Y, lz, LAMP)

    # 5. single landmark block in the middle: plinth + lantern + slab cap
    cx = (CASE_X0 + CASE_X1) // 2
    cz = (CASE_Z0 + CASE_Z1) // 2
    p.put(cx, TOP_Y, cz, PLANKS)
    p.put(cx, TOP_Y + 1, cz, LAMP)
    p.put_pair(cx, TOP_Y + 2, cz, SLAB)

    # 6. wide flights: each side steps down one block per ring
    def step_ring(grow, y, mat, slab_bottom=False):
        for z in range(CASE_Z0 - grow, CASE_Z1 + grow + 1):
            for x in range(CASE_X0 - grow, CASE_X1 + grow + 1):
                on_ring = (x in (CASE_X0 - grow, CASE_X1 + grow)
                           or z in (CASE_Z0 - grow, CASE_Z1 + grow))
                if not on_ring:
                    continue
                if slab_bottom:
                    p.put_pair(x, y, z, SLAB)
                else:
                    p.put(x, y, z, mat)
                    p.put(x, y - 1, z, DARK)

    # first ring: full-block step at DECK_Y - 1
    step_ring(1, DECK_Y - 1, PLANKS)
    # second ring: slabs at ground level, one ring out from the first step
    for z in range(CASE_Z0 - 2, CASE_Z1 + 3):
        for x in range(CASE_X0 - 2, CASE_X1 + 3):
            on_ring = (x in (CASE_X0 - 2, CASE_X1 + 2)
                       or z in (CASE_Z0 - 2, CASE_Z1 + 2))
            if on_ring:
                p.put_pair(x, GROUND_Y, z, SLAB)

    # 7. four timber posts with lantern caps, clear of the walking line
    for (px, pz) in [(CASE_X0, CASE_Z0), (CASE_X1, CASE_Z0),
                     (CASE_X0, CASE_Z1), (CASE_X1, CASE_Z1)]:
        p.put_pair(px, TOP_Y, pz, STRIPPED)
        p.put_pair(px, TOP_Y + 1, pz, STRIPPED)
        p.put(px, TOP_Y + 2, pz, LAMP)
        p.put_pair(px, TOP_Y + 3, pz, SLAB)

    return p


# --------------------------------------------------------------- portal ---
PORT_X0, PORT_X1 = -40, -33
PORT_Z0, PORT_Z1 = 50, 57
LEAFY = ('leaves', 'flower', 'log', 'wood', 'stem', 'roots', 'vine')

BASIN_Y = 78        # surrounding ground / paved pad level
FLOOR_Y = 77        # basin floor, exactly one block below grade
PORTAL_Y = 77       # the portal blocks sit in that floor

# 4x4 portal slab, one block below the surrounding grade
PORTAL_MIN_X, PORTAL_MAX_X = -38, -35
PORTAL_MIN_Z, PORTAL_MAX_Z = 52, 55


def build_portal(p):
    """Sink a working End portal into a paved stone pad.

    The recess is exactly one block deep, so a player can always step back
    out.  A 4x4 end_portal sits flush in the recessed floor, ringed by purpur
    with crying obsidian corners; purpur pillars with lanterns mark the four
    corners of the pad.
    """
    ix0, ix1 = PORT_X0 + 1, PORT_X1 - 1      # recessed interior
    iz0, iz1 = PORT_Z0 + 1, PORT_Z1 - 1
    fy = FLOOR_Y                              # Y=77

    # 1. clear the volume so no old snow cap stays floating, but never
    #    destroy a bush or tree that overhangs the pad - those columns are
    #    left exactly as the landscape built them and simply skipped.
    keep = set()
    for z in range(PORT_Z0 - 2, PORT_Z1 + 3):
        for x in range(PORT_X0 - 2, PORT_X1 + 3):
            for y in range(fy + 1, BASIN_Y + 6):
                b = p.w.block(x, y, z)
                if b and any(t in b[0] for t in LEAFY):
                    keep.add((x, z))
    for z in range(PORT_Z0 - 2, PORT_Z1 + 3):
        for x in range(PORT_X0 - 2, PORT_X1 + 3):
            if (x, z) in keep:
                continue
            for y in range(fy, BASIN_Y + 6):
                b = p.w.block(x, y, z)
                if b and b[0] != 'minecraft:air':
                    p.put(x, y, z, 'minecraft:air')

    # 2. recessed floor: portal in the middle, purpur frame, andesite elsewhere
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
                name = ANDESITE
            p.put(x, fy, z, name)
            p.put(x, fy - 1, z, DEEP)         # solid sub-base

    # 3. paved rim one block wide around the recessed interior, with a slab
    #    ring outside it so the pad melts into the snow instead of walling it
    for z in range(PORT_Z0, PORT_Z1 + 1):
        for x in range(PORT_X0, PORT_X1 + 1):
            if ix0 <= x <= ix1 and iz0 <= z <= iz1:
                continue
            p.put(x, BASIN_Y, z, STONE)
            p.put(x, BASIN_Y - 1, z, DEEP)
    for z in range(PORT_Z0 - 1, PORT_Z1 + 2):
        for x in range(PORT_X0 - 1, PORT_X1 + 2):
            on_ring = (x in (PORT_X0 - 1, PORT_X1 + 1)
                       or z in (PORT_Z0 - 1, PORT_Z1 + 1))
            if on_ring:
                p.put_pair(x, BASIN_Y, z, STONE_SLAB)

    # 4. purpur pillars with lantern caps on the rim corners
    for (px, pz) in [(PORT_X0, PORT_Z0), (PORT_X1, PORT_Z0),
                     (PORT_X0, PORT_Z1), (PORT_X1, PORT_Z1)]:
        for i in range(1, 4):
            p.put_pair(px, BASIN_Y + i, pz, PURPUR_PILLAR)
        p.put(px, BASIN_Y + 4, pz, LAMP)
        p.put_pair(px, BASIN_Y + 5, pz, STONE_SLAB)

    return p


def build(world):
    p = Painter(world)
    build_cases(p)
    build_portal(p)
    return p
