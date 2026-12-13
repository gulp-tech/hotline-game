"""Shared machinery for the KUBIXSCHEM event schematics.

Every schematic is built into a Voxel grid first, validated, and only then
written out.  The validator is the important half: it catches duplicate
cells, coordinates outside the box, ids that are not in the server's own
block palette, and - the thing that bites in practice - blocks that need a
directional state but would be written with ``-`` and therefore come out
upside down or facing the wrong way.

A block with no orientation (stone, sand, wool) is written with ``-``.  A
block that *has* orientation is written with an explicit state, and the
state is chosen from the face it is attached to.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE = set(json.load(open(os.path.join(HERE, 'kschem_palette.json'))))

AIR = 'minecraft:air'

# Blocks whose appearance depends on a facing or an axis.  Writing these with
# '-' is what produces the classic upside-down stairs and sideways logs.
DIRECTIONAL = {
    'minecraft:stone_brick_stairs', 'minecraft:oak_stairs',
    'minecraft:spruce_stairs', 'minecraft:dark_oak_stairs',
    'minecraft:sandstone_stairs', 'minecraft:brick_stairs',
    'minecraft:mud_brick_stairs', 'minecraft:smooth_quartz_stairs',
    'minecraft:dark_prismarine_stairs', 'minecraft:stone_brick_slab',
    'minecraft:oak_slab', 'minecraft:spruce_slab', 'minecraft:dark_oak_slab',
    'minecraft:sandstone_slab', 'minecraft:brick_slab',
    'minecraft:cobblestone_slab', 'minecraft:smooth_quartz_slab',
    'minecraft:stone_brick_wall', 'minecraft:cobblestone_wall',
    'minecraft:brick_wall', 'minecraft:mud_brick_wall',
    'minecraft:iron_chain', 'minecraft:oak_log', 'minecraft:spruce_log',
    'minecraft:stripped_oak_log', 'minecraft:stripped_spruce_log',
    'minecraft:stripped_dark_oak_log', 'minecraft:stripped_acacia_log',
    'minecraft:stripped_birch_log', 'minecraft:purpur_pillar',
    'minecraft:dark_oak_fence', 'minecraft:oak_fence', 'minecraft:spruce_fence',
    'minecraft:dark_oak_fence_gate', 'minecraft:spruce_fence_gate',
    'minecraft:ladder', 'minecraft:spruce_door', 'minecraft:dark_oak_trapdoor',
    'minecraft:iron_trapdoor', 'minecraft:mangrove_trapdoor',
    'minecraft:spruce_trapdoor', 'minecraft:anvil', 'minecraft:bell',
    'minecraft:spruce_standing_sign',
    # crystal attachments sprout from one face; '-' would let the game pick
    'minecraft:amethyst_cluster', 'minecraft:large_amethyst_bud',
}

# stairs / fences / gates use Bedrock's weirdo_direction:
#   0 = east, 1 = west, 2 = south, 3 = north
WEIRDO = {'east': 0, 'west': 1, 'south': 2, 'north': 3}


def stairs(name, direction, upside_down=False):
    return (name, 'upside_down_bit=%d;weirdo_direction=%d'
            % (1 if upside_down else 0, WEIRDO[direction]))


def slab(name, top=False):
    return (name, 'minecraft:vertical_half=%s' % ('top' if top else 'bottom'))


# Bedrock facing_direction: 0 = down, 1 = up, 2 = north, 3 = south,
# 4 = west, 5 = east
FACE = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}


def crystal(name, face='up'):
    """An amethyst cluster/bud growing out of a given face."""
    return (name, 'facing_direction=%d' % FACE[face])


def pillar(name, axis='y'):
    return (name, 'pillar_axis=%s' % axis)


def wall(name, n=False, s=False, e=False, w=False, post=True):
    conn = lambda b: 'short' if b else 'none'
    return (name,
            'wall_connection_type_north=%s;wall_connection_type_south=%s;'
            'wall_connection_type_east=%s;wall_connection_type_west=%s;'
            'wall_post_bit=%d' % (conn(n), conn(s), conn(e), conn(w),
                                  1 if post else 0))


fence = wall


class Voxel:
    """A dense 3D canvas with strict write rules and a reserved pocket."""

    def __init__(self, sx, sy, sz, reserve=()):
        self.sx, self.sy, self.sz = sx, sy, sz
        # reserve normally arrives as (x, z) pairs, meaning 'the chest owns
        # this whole column'.  Passing (x, y, z) instead reserves only that
        # cell, which is what lets an arch be built *over* a chest.
        self.reserve = set()
        for r in reserve:
            if len(r) == 2:
                self.reserve |= {(r[0], y, r[1]) for y in range(sy)}
            else:
                self.reserve.add(tuple(r))
        self.cells = {}

    def inside(self, x, y, z):
        return 0 <= x < self.sx and 0 <= y < self.sy and 0 <= z < self.sz

    def set(self, x, y, z, name, props='-', force=False):
        if isinstance(name, tuple):
            name, props = name
        if not self.inside(x, y, z):
            raise ValueError('вне коробки: %s' % ((x, y, z),))
        if name not in PALETTE:
            raise ValueError('ID не из палитры мира: %s' % name)
        if name == AIR:
            self.cells.pop((x, y, z), None)
            return
        if (x, y, z) in self.reserve:
            return                      # the plugin drops the chest here
        if name in DIRECTIONAL and props == '-':
            raise ValueError('направленный блок без состояния: %s в %s'
                             % (name, (x, y, z)))
        if (x, y, z) in self.cells and not force:
            raise ValueError('перезапись блока в %s (%s -> %s)'
                             % ((x, y, z), self.cells[(x, y, z)][0], name))
        self.cells[(x, y, z)] = (name, props)

    def get(self, x, y, z):
        return self.cells.get((x, y, z), (AIR, '-'))[0]

    def empty(self, x, y, z):
        """True if nothing is written there (unwritten cells read as air)."""
        return (x, y, z) not in self.cells

    def top(self, x, z):
        """Highest written y in a column, or -1 when the column is empty."""
        ys = [p[1] for p in self.cells if p[0] == x and p[2] == z]
        return max(ys) if ys else -1

    def fill(self, x0, y0, z0, x1, y1, z1, name, props='-'):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, name, props)


def write(vox, path):
    lines = ['KUBIXSCHEM 1', 'size %d %d %d' % (vox.sx, vox.sy, vox.sz)]
    for (x, y, z) in sorted(vox.cells, key=lambda p: (p[1], p[2], p[0])):
        name, props = vox.cells[(x, y, z)]
        lines.append('block %d %d %d %s %s' % (x, y, z, name, props))
    open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    return len(lines)
