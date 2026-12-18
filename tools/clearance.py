import sys
sys.path.insert(0,'/home/user/hotline-game/tools')
import bedrock_world as W

def analyse(w, x0, x1, z0, z1, ground=78, air_top=88):
    """Return dict (x,z) -> (ground_name, ground_y, free_height)."""
    out = {}
    for z in range(z0, z1+1):
        for x in range(x0, x1+1):
            gy = None; gn = None
            for y in range(air_top, ground-6, -1):
                b = w.block(x, y, z)
                if b and b[0] != 'minecraft:air':
                    gy = y; gn = b[0]; break
            fh = 0
            if gy is not None:
                for y in range(gy+1, air_top+1):
                    b = w.block(x, y, z)
                    if b is None or b[0] == 'minecraft:air':
                        fh += 1
                    else:
                        break
            out[(x, z)] = (gn, gy, fh)
    return out

def report(w, x0, x1, z0, z1, ground=78, air_top=88, want=('minecraft:snow',)):
    a = analyse(w, x0, x1, z0, z1, ground, air_top)
    print('ground types:', {})
    import collections
    c = collections.Counter(v[0] for v in a.values())
    print('ground histogram:', c.most_common(12))
    hmap = collections.Counter(v[1] for v in a.values())
    print('ground height histogram:', sorted(hmap.items(), key=lambda t: -t[1])[:8])
