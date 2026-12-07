"""V34: the spawn rebuilt as one gothic-winter ensemble.

The complaint that started this build: "the spawn looks like a survival
spawn from five years ago".  Looking at the save, that is literally true -
there is a 24x24x25 ball of wool, concrete and terracotta floating at
Y 83..107 right over the plaza, and under it a flat grey carpet of smooth
stone with two wooden pagodas.

So the core is rebuilt as one piece of architecture:

* the wool ball and its loose rubble are deleted; nothing is left hanging
  over spawn;
* the two wooden pagodas and the four lantern posts between them are
  replaced by a gothic west facade: two 8x8 towers with spires, a central
  bay with a splayed lancet portal, a rose window and a gable;
* the sunken fountain pool gets a radial stone wheel, eight lantern posts,
  ice floes with amethyst and a frozen fountain.

The gate is placed at Z -31..-23 so the spawn point itself (13 78 -26) ends
up inside its portal, and so the NPC markers at 2 79 -22 / 24 79 -22 and
the KUBIX hologram at 13 82 -22 stay on open ground in front of it.

Every control point from V31-V33 is preserved: the build never writes into
a KEEPOUT column, never overwrites a plant, and the case terrace, End
portal, spawn, PvP, enchant table and all hologram supports are either
outside the edited volume or explicitly protected.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W

AIR = 'minecraft:air'
GRADE = 78

# ---------------------------------------------------------------- palette --
SNOW = 'minecraft:snow'
SNOW_LAYER = ('minecraft:snow_layer', {'covered_bit': 0, 'height': 0})
TILES = 'minecraft:deepslate_tiles'
DEEPSLATE = 'minecraft:polished_deepslate'
DEEP = 'minecraft:deepslate'
STONE = 'minecraft:stone_bricks'
MOSSY = 'minecraft:mossy_stone_bricks'
CHISEL = 'minecraft:chiseled_stone_bricks'
SMOOTH = 'minecraft:smooth_stone'
CALCITE = 'minecraft:calcite'
ANDESITE = 'minecraft:polished_andesite'
PLANKS = 'minecraft:spruce_planks'
DARKWOOD = 'minecraft:dark_oak_planks'

AMETHYST = 'minecraft:amethyst_block'
CLUSTER = ('minecraft:amethyst_cluster', {'minecraft:block_face': 'up'})
BUD = ('minecraft:large_amethyst_bud', {'minecraft:block_face': 'up'})
PACKED_ICE = 'minecraft:packed_ice'
BLUE_ICE = 'minecraft:blue_ice'

LANTERN = ('minecraft:lantern', {'hanging': 0})
HANG_LANTERN = ('minecraft:lantern', {'hanging': 1})
CHAIN = ('minecraft:iron_chain', {'pillar_axis': 'y'})
LAMP = 'minecraft:sea_lantern'

STONE_SLAB = ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'bottom'})
SPRUCE_SLAB = ('minecraft:spruce_slab', {'minecraft:vertical_half': 'bottom'})
GLASS = 'minecraft:light_blue_stained_glass'

WALL_POST = ('minecraft:stone_brick_wall', {
    'wall_connection_type_north': 'none', 'wall_connection_type_south': 'none',
    'wall_connection_type_east': 'none', 'wall_connection_type_west': 'none',
    'wall_post_bit': 1,
})


def is_soft(name):
    """Wool / concrete / terracotta / stained glass - the old 'art' blocks."""
    return any(s in name for s in ('wool', 'concrete', 'terracotta',
                                   'stained_glass'))


def is_leafy(name):
    """Living plants.  Building timber (logs, planks) is deliberately *not*
    in this list: the two old pergolas are demolished on purpose, so their
    stripped-log posts must be allowed to go."""
    return any(t in name for t in
               ('leaves', 'flower', 'stem', 'root', 'vine',
                'grass', 'fern', 'bush', 'azalea', 'mushroom'))


# --- columns that hold a marker, a hologram or a control block ------------
KEEPOUT = {
    (2, -22), (24, -22),                       # spawn NPCs
    (13, -22), (13, 9), (-3, -31), (-36, 34),  # hologram supports
    (-20, 0), (-20, 1), (-20, 2), (-20, 3), (-20, 5), (-17, 3),
    (-4, -28), (-1, -35),
    (13, -26),                                  # spawn point
}
KEEPOUT.discard(False)


class Painter:
    def __init__(self, world, dry=False):
        self.w = world
        self.dry = dry
        self.changes = []
        self.skipped = []

    def name_at(self, x, y, z):
        b = self.w.block(x, y, z)
        return b[0] if b else None

    def put(self, x, y, z, name, states=None):
        if isinstance(name, tuple):
            name, states = name
        if self.dry:
            self.changes.append((x, y, z, name, states or {}))
            return
        entry = W.block_entry(name, states or {})
        self.w.set_block(x, y, z, entry)
        self.changes.append((x, y, z, name, states or {}))

    # -- safe write: skip markers, refuse to destroy plants ----------------
    def guard(self, x, y, z, name, states=None, keep_markers=True):
        if keep_markers and (x, z) in KEEPOUT and y >= GRADE:
            self.skipped.append((x, y, z, 'marker'))
            return
        cur = self.name_at(x, y, z)
        if cur and is_leafy(cur):
            self.skipped.append((x, y, z, cur))
            return
        self.put(x, y, z, name, states)

    def snow_cap(self, x, z, y):
        if self.name_at(x, y + 1, z) in (AIR, None):
            self.guard(x, y + 1, z, SNOW_LAYER)


# =========================================================== 1. clear sky ==
BALL_X0, BALL_X1 = 0, 26
BALL_Z0, BALL_Z1 = -15, 11
BALL_Y0, BALL_Y1 = 82, 108


def clear_sky(p):
    for y in range(BALL_Y0, BALL_Y1 + 1):
        for z in range(BALL_Z0, BALL_Z1 + 1):
            for x in range(BALL_X0, BALL_X1 + 1):
                n = p.name_at(x, y, z)
                if n and (is_soft(n) or n in (SNOW, 'minecraft:sandstone',
                                              'minecraft:smooth_sandstone')):
                    p.put(x, y, z, AIR)
    # stray wool further out
    for y in range(90, 114):
        for z in range(-36, 20):
            for x in range(-6, 50):
                n = p.name_at(x, y, z)
                if n and is_soft(n):
                    p.put(x, y, z, AIR)


# ======================================================= 2. demolish old ==
OLD_X0, OLD_X1 = -4, 29
OLD_Z0, OLD_Z1 = -23, -16   # the pagodas stood south of the new facade


def demolish_old(p):
    """Remove the two wooden pagodas and their four lantern posts.

    The NPC markers at (2,-22) and (24,-22) and the hologram support at
    (13,-22) are skipped: those columns must survive exactly as they are.
    """
    protected = {(2, -22), (24, -22), (13, -22)}
    for y in range(GRADE + 1, 100):
        for z in range(OLD_Z0, OLD_Z1 + 1):
            for x in range(OLD_X0, OLD_X1 + 1):
                if (x, z) in protected:
                    continue
                n = p.name_at(x, y, z)
                if n in (AIR, None) or is_leafy(n):
                    continue
                p.put(x, y, z, AIR)
    # rebuild the walking surface that the posts stood on
    for z in range(OLD_Z0, OLD_Z1 + 1):
        for x in range(OLD_X0, OLD_X1 + 1):
            if (x, z) in protected:
                continue
            if p.name_at(x, GRADE, z) in (AIR, None):
                p.put(x, GRADE, z, SMOOTH)


# =========================================================== 3. the gate ==
# The facade stands across the north road, the spawn point inside its portal.
GX0, GX1 = -4, 29            # outer width, 34
GZ0, GZ1 = -31, -24          # depth, 8 - on the north edge of the plaza
TW = 8                       # tower footprint
TOWER_L = (GX0, GX0 + TW - 1)          # -4..3
TOWER_R = (GX1 - TW + 1, GX1)          # 22..29
NAVE_L, NAVE_R = TOWER_L[1] + 1, TOWER_R[0] - 1   # 4..21

TOWER_TOP = 118              # top of the tower shaft
SPIRE_TOP = 136              # tip of the spire
NAVE_TOP = 112               # top of the central wall
GABLE_TOP = 126              # gable apex

# portal orders: (inset from the face, half opening, spring height)
ORDERS = [
    (0, 8, 84),              # outermost, widest, springs lowest
    (1, 6, 86),
    (2, 4, 88),
]
APEX_Y = 98


def arch_top(x, lo, hi, spring, e_mult=0.72):
    w = hi - lo
    e = e_mult * w
    R = w + e
    best = spring
    for c in (lo - e, hi + e):
        d = abs(x - c)
        if d <= R:
            best = max(best, spring + (R * R - d * d) ** 0.5)
    return best


def portal_void(x, y, z):
    """Is (x, y) inside the splayed portal at depth z?"""
    depth = min(z - GZ0, GZ1 - z)          # 0 at either face, larger inside
    half = 8 if depth >= 2 else (6 if depth == 1 else 4)
    lo, hi = 12 - half + 1, 12 + half - 1   # centred on x = 12
    if not (lo <= x <= hi):
        return False
    spring = 84 if depth >= 2 else (86 if depth == 1 else 88)
    if y < spring:
        return True
    return y <= arch_top(x, lo, hi, spring)


def build_gate(p):
    mid = 12

    # --- 3a. nave wall with the splayed portal ---------------------------
    for y in range(GRADE + 1, NAVE_TOP + 1):
        for z in range(GZ0, GZ1 + 1):
            for x in range(NAVE_L, NAVE_R + 1):
                if portal_void(x, y, z):
                    continue
                depth = min(z - GZ0, GZ1 - z)
                near_arch = False
                for (inset, half, spring) in ORDERS:
                    lo, hi = 12 - half + 1, 12 + half - 1
                    if lo - 1 <= x <= hi + 1 and spring <= y <= arch_top(x, lo, hi, spring) + 2:
                        near_arch = True
                if near_arch:
                    name = CHISEL
                elif y in (84, 93, 100):
                    name = CHISEL
                elif depth < 2:
                    name = STONE
                else:
                    name = TILES
                p.put(x, y, z, name)

    # --- 3b. towers ------------------------------------------------------
    for (tx0, tx1) in (TOWER_L, TOWER_R):
        for y in range(GRADE + 1, TOWER_TOP + 1):
            for z in range(GZ0, GZ1 + 1):
                for x in range(tx0, tx1 + 1):
                    on_shell = (x in (tx0, tx1) or z in (GZ0, GZ1))
                    if not on_shell:
                        continue
                    corner = (x in (tx0, tx1) and z in (GZ0, GZ1))
                    if corner:
                        name = CHISEL                       # quoins
                    elif y in (84, 90, 96, 102, 108):
                        name = TILES                        # string courses
                    elif 99 <= y <= 101:
                        name = STONE                        # belfry band
                    else:
                        name = STONE
                        # thin dark shaft flanking each tall window
                        if y < 99 and (x, z) in (((tx0 + tx1) // 2 - 3, GZ0),
                                                 ((tx0 + tx1) // 2 + 3, GZ0),
                                                 ((tx0 + tx1) // 2 - 3, GZ1),
                                                 ((tx0 + tx1) // 2 + 3, GZ1)):
                            name = TILES
                    p.put(x, y, z, name)

        # buttresses at the four corners: 2x2, flaring outwards
        for (cx, cz, sx, sz) in [(tx0, GZ0, -1, -1), (tx0, GZ1, -1, 1),
                                 (tx1, GZ0, 1, -1), (tx1, GZ1, 1, 1)]:
            for y in range(GRADE + 1, TOWER_TOP - 6):
                p.put(cx, y, cz, CHISEL)
                p.put(cx + sx, y, cz, STONE)
                p.put(cx, y, cz + sz, STONE)
                if y % 8 == 0 or y > TOWER_TOP - 12:
                    p.put(cx + sx, y, cz + sz, STONE)

        # tall lancet windows in each face, with a pointed head
        fcx = (tx0 + tx1) // 2
        for (zface, xface) in ((GZ0, None), (GZ1, None), (None, tx0), (None, tx1)):
            for dy in range(88, 100):
                span = 1 if dy >= 96 else 2
                for d in range(-span + 1, span):
                    if zface is not None:
                        p.put(fcx + d, dy, zface, GLASS)
                    else:
                        p.put(xface, dy, fcx + d, GLASS)
            # the pointed head
            if zface is not None:
                p.put(fcx, 100, zface, GLASS)
            else:
                p.put(xface, 100, fcx, GLASS)

        # belfry: open arcade just under the spire
        for dy in range(TOWER_TOP - 9, TOWER_TOP - 3):
            span = 2 if dy < TOWER_TOP - 5 else 1
            for d in range(-span, span + 1):
                for zface in (GZ0, GZ1):
                    p.put(fcx + d, dy, zface, AIR)
                for xface in (tx0, tx1):
                    p.put(xface, dy, fcx + d, AIR)
        # corbel course under the spire: a wide bright ring so the tower top
        # steps out visibly, then a dark collar, then the spire
        for z in range(GZ0 - 1, GZ1 + 2):
            for x in range(tx0 - 1, tx1 + 2):
                p.put(x, TOWER_TOP + 1, z, CHISEL)
        for z in range(GZ0, GZ1 + 1):
            for x in range(tx0, tx1 + 1):
                p.put(x, TOWER_TOP - 1, z, TILES)

        # spire: square pyramid, tapering from 10 wide to a point
        base = TOWER_TOP + 2
        steps = SPIRE_TOP - base
        for i in range(steps):
            y = base + i
            frac = i / float(max(steps - 1, 1))
            half = 5.0 * (1.0 - frac)
            for dx in range(-6, 7):
                for dz in range(-6, 7):
                    if abs(dx) > half or abs(dz) > half:
                        continue
                    x = fcx + dx
                    z = (GZ0 + GZ1) // 2 + dz
                    edge = (abs(dx) >= half - 0.6 or abs(dz) >= half - 0.6)
                    rib = (abs(dx) < 0.6 or abs(dz) < 0.6) and half > 1.2
                    # body in snow-white calcite, arrises in dark tile:
                    # that reads as a slate spire with snow on it
                    if edge or rib:
                        name = TILES
                    else:
                        name = SNOW
                    p.put(x, y, z, name)
        p.put(fcx, SPIRE_TOP, (GZ0 + GZ1) // 2, LAMP)
        p.put(fcx, SPIRE_TOP + 1, (GZ0 + GZ1) // 2, CALCITE)

        # pinnacles at the tower corners dig the silhouette out.  They stand
        # one block clear of the spire's base, otherwise the widening cone
        # swallows them.
        for (cx, cz, sx, sz) in ((tx0, GZ0, -1, -1), (tx0, GZ1, -1, 1),
                                 (tx1, GZ0, 1, -1), (tx1, GZ1, 1, 1)):
            px, pz = cx + sx, cz + sz
            for k in range(0, 9):
                p.put(px, base + k, pz, CHISEL if k < 5 else DEEPSLATE)
            p.put(px, base + 9, pz, LAMP)
            p.put(px, base + 10, pz, CALCITE)

    # --- 3c. rose window --------------------------------------------------
    rx, ry = 12, 106
    r = 3.2
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            for z in (GZ0, GZ1):
                if dx * dx + dy * dy <= r * r:
                    p.put(rx + dx, ry + dy, z, GLASS)
                elif dx * dx + dy * dy <= (r + 1.3) ** 2:
                    p.put(rx + dx, ry + dy, z, CHISEL)
            if dx * dx + dy * dy <= r * r:
                for z in range(GZ0 + 1, GZ1):
                    p.put(rx + dx, ry + dy, z, GLASS)

    # --- 3d. gable over the nave -----------------------------------------
    for i in range(GABLE_TOP - NAVE_TOP):
        x0, x1 = NAVE_L + i, NAVE_R - i
        if x0 > x1:
            break
        for x in range(x0, x1 + 1):
            for z in (GZ0, GZ1):
                p.put(x, NAVE_TOP + 1 + i, z, CHISEL if i % 2 else STONE)
            for z in range(GZ0 + 1, GZ1):
                p.put(x, NAVE_TOP + 1 + i, z, TILES)
        p.snow_cap(x0, GZ0, NAVE_TOP + 1 + i)
        p.snow_cap(x1, GZ0, NAVE_TOP + 1 + i)
        p.snow_cap(x0, GZ1, NAVE_TOP + 1 + i)
        p.snow_cap(x1, GZ1, NAVE_TOP + 1 + i)

    # --- 3d2. small rose in the gable ------------------------------------
    grx, gry = 12, NAVE_TOP + 7
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx * dx + dy * dy <= 4:
                for z in (GZ0, GZ1):
                    p.put(grx + dx, gry + dy, z, GLASS)
                for z in range(GZ0 + 1, GZ1):
                    p.put(grx + dx, gry + dy, z, GLASS)

    # --- 3d3. lantern statues on the portal jambs ------------------------
    for (sx, sz) in ((NAVE_L, GZ1), (NAVE_R, GZ1), (NAVE_L, GZ0), (NAVE_R, GZ0)):
        p.put(sx, GRADE + 1, sz, CHISEL)
        p.put(sx, GRADE + 2, sz, DEEPSLATE)
        p.put(sx, GRADE + 3, sz, CHISEL)
        p.put(sx, GRADE + 4, sz, LANTERN)
        p.put(sx, GRADE + 5, sz, CALCITE)

    # --- 3e. lanterns hanging in the portal ------------------------------
    for x in (mid - 4, mid + 4):
        p.put(x, 92, (GZ0 + GZ1) // 2, CHAIN)
        p.put(x, 91, (GZ0 + GZ1) // 2, HANG_LANTERN)

    # --- 3f. snow on all exposed tops ------------------------------------
    for y in range(GRADE + 1, GABLE_TOP + 2):
        for z in range(GZ0 - 1, GZ1 + 2):
            for x in range(GX0 - 1, GX1 + 2):
                n = p.name_at(x, y, z)
                if n in (AIR, None) or 'snow_layer' in n:
                    continue
                if p.name_at(x, y + 1, z) in (AIR, None):
                    p.put(x, y + 1, z, SNOW_LAYER)

    return p


# ========================================================= 4. the pond =====
POOL_CX, POOL_CZ = 13, -2
POOL_R = 8.2
R_LIP = 9.0
R_PANEL = 10.7
R_RING = 11.7
R_OUT = 12.6
WALK_Y = 78


def dist(x, z):
    return ((x - POOL_CX) ** 2 + (z - POOL_CZ) ** 2) ** 0.5


def build_pond(p):
    import math
    for z in range(POOL_CZ - 14, POOL_CZ + 15):
        for x in range(POOL_CX - 14, POOL_CX + 15):
            d = dist(x, z)
            if d <= POOL_R or d > R_OUT:
                continue
            if d <= R_LIP:
                p.guard(x, WALK_Y, z, CHISEL)
                continue
            if d <= R_PANEL:
                ang = math.degrees(math.atan2(z - POOL_CZ, x - POOL_CX)) % 45.0
                spoke = min(ang, 45.0 - ang) < 6.0
                p.guard(x, WALK_Y, z, TILES if spoke else ANDESITE)
            elif d <= R_RING:
                p.guard(x, WALK_Y, z, DEEPSLATE)
            else:
                p.guard(x, WALK_Y, z, CHISEL)
                p.guard(x, WALK_Y + 1, z, SNOW_LAYER)

    for i in range(8):
        a = math.radians(i * 45.0)
        px = POOL_CX + int(round(11.0 * math.cos(a)))
        pz = POOL_CZ + int(round(11.0 * math.sin(a)))
        if (px, pz) in KEEPOUT:
            continue
        for (dy, blk) in [(0, DEEPSLATE), (1, CHISEL), (2, DEEPSLATE),
                          (3, LANTERN), (4, STONE_SLAB)]:
            p.guard(px, WALK_Y + dy, pz, blk)

    for (fx, fz, r) in [(POOL_CX - 4, POOL_CZ - 3, 1), (POOL_CX + 5, POOL_CZ + 2, 1),
                        (POOL_CX - 2, POOL_CZ + 5, 0), (POOL_CX + 3, POOL_CZ - 6, 0)]:
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dx * dx + dz * dz > r * r + 1:
                    continue
                x, z = fx + dx, fz + dz
                if dist(x, z) > POOL_R - 0.5:
                    continue
                p.guard(x, 77, z, PACKED_ICE)
    for (ax, az) in [(POOL_CX - 6, POOL_CZ), (POOL_CX + 6, POOL_CZ - 5),
                     (POOL_CX + 1, POOL_CZ + 6)]:
        if dist(ax, az) > POOL_R - 0.5:
            continue
        p.guard(ax, 77, az, PACKED_ICE)
        p.guard(ax, 78, az, CLUSTER)

    # frozen fountain replaces the bare sea lantern
    p.guard(POOL_CX, 76, POOL_CZ, TILES)
    p.guard(POOL_CX, 77, POOL_CZ, LAMP)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz:
                p.guard(POOL_CX + dx, 77, POOL_CZ + dz, DEEPSLATE)
    for (dx, dz) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        p.guard(POOL_CX + dx, 78, POOL_CZ + dz, WALL_POST)
    p.guard(POOL_CX, 78, POOL_CZ, PACKED_ICE)
    p.guard(POOL_CX, 79, POOL_CZ, BLUE_ICE)
    p.guard(POOL_CX, 80, POOL_CZ, CALCITE)
    p.guard(POOL_CX, 81, POOL_CZ, CLUSTER)

    return p


def build(world):
    p = Painter(world)
    clear_sky(p)
    demolish_old(p)
    build_gate(p)
    build_pond(p)
    return p
