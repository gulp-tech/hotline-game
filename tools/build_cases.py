"""Build the case showcase deck (V32) west of the central plaza."""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W

# Existing tile palette (world uses legacy ids, all at Y=78 with air above)
SNOW = 'minecraft:snow'
PLANKS = 'minecraft:spruce_planks'
DARK = 'minecraft:dark_oak_planks'
SLAB = ('minecraft:spruce_slab', {'minecraft:vertical_half': 'bottom'})
LIGHT = 'minecraft:sea_lantern'
BARRIER = 'minecraft:barrier'

# Deck footprint: low platform with wide steps on all four sides.
# Z = -3..+7 is the flat polished slab area; X = -20..-6.
X0, X1 = -20, -6
Z0, Z1 = -3, 7
Y = 79

def entry(name, states=None):
    return W.block_entry(name, states or {})


def build(world, air):
    placed = 0
    def put(x, y, z, name, states=None):
        nonlocal placed
        world.set_block(x, y, z, entry(name, states), air)
        placed += 1

    # clear the volume above the deck first (nothing should live there, but be safe)
    for z in range(Z0 - 3, Z1 + 4):
        for x in range(X0 - 3, X1 + 4):
            for y in range(Y, Y + 4):
                cur = world.block(x, y, z)
                if cur and cur[0] != 'minecraft:air':
                    put(x, y, z, 'minecraft:air')

    # --- deck surface: two-tone planks, embedded lanterns on a regular beat
    for z in range(Z0, Z1 + 1):
        for x in range(X0, X1 + 1):
            edge = (x in (X0, X1)) or (z in (Z0, Z1))
            if edge:
                put(x, Y, z, DARK)
            else:
                put(x, Y, z, PLANKS)
    # lantern insets inside the deck (not glowing through snow, just accents)
    for (lx, lz) in [(-18, -1), (-18, 5), (-8, -1), (-8, 5)]:
        put(lx, Y, lz, LIGHT)

    # --- one central marker block for a case (no hologram, no mechanics)
    cx, cz = (X0 + X1) // 2, (Z0 + Z1) // 2
    put(cx, Y + 1, cz, PLANKS)
    put(cx, Y + 2, cz, LIGHT)
    put(cx, Y + 3, cz, SLAB[0], SLAB[1])

    # --- wide steps: two tiers on every side, one block lower each
    # north side (towards the plaza)
    for step, (za, zb) in enumerate([(Z1 + 1, Z1 + 1), (Z1 + 2, Z1 + 2)]):
        yy = Y - (step + 1)
        for x in range(X0, X1 + 1):
            for z in (za, zb):
                put(x, yy, z, PLANKS)
                put(x, yy - 1, z, DARK)
    # south side
    for step, (za, zb) in enumerate([(Z0 - 1, Z0 - 1), (Z0 - 2, Z0 - 2)]):
        yy = Y - (step + 1)
        for x in range(X0, X1 + 1):
            for z in (za, zb):
                put(x, yy, z, PLANKS)
                put(x, yy - 1, z, DARK)
    # west side
    for step, (xa, xb) in enumerate([(X0 - 1, X0 - 1), (X0 - 2, X0 - 2)]):
        yy = Y - (step + 1)
        for z in range(Z0, Z1 + 1):
            for x in (xa, xb):
                put(x, yy, z, PLANKS)
                put(x, yy - 1, z, DARK)
    # east side
    for step, (xa, xb) in enumerate([(X1 + 1, X1 + 1), (X1 + 2, X1 + 2)]):
        yy = Y - (step + 1)
        for z in range(Z0, Z1 + 1):
            for x in (xa, xb):
                put(x, yy, z, PLANKS)
                put(x, yy - 1, z, DARK)

    # step corners get a dark oak riser so the stair line reads continuously
    for (sx, sz) in [(X0, Z1 + 1), (X1, Z1 + 1), (X0, Z0 - 1), (X1, Z0 - 1),
                     (X0 - 1, Z0), (X0 - 1, Z1), (X1 + 1, Z0), (X1 + 1, Z1)]:
        put(sx, Y, sz, DARK)

    return placed
