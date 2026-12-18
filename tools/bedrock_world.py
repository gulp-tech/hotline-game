"""Read/write the PowerNukkitX (Bedrock) LevelDB world used by this spawn.

Format notes, taken from PowerNukkitX sources:

* Chunk keys are ``int32 x | int32 z | tag | [sectionY]`` little endian.
  Tags: '\x2f' block sections, '\x2b' Data3D (height map + biome palettes),
  '\x2c' legacy version, '\x7d'/'\x7c' PNX extra data, '\x31' block entities.
* A block section value is::

      u8  version (9)
      u8  layerCount
      u8  sectionY
      <layerCount x persistent block palette>

* A persistent block palette is::

      u8  header       (bits << 1) | 0        -- 0 bits means "one entry"
      i32 words[]      n words, n = ceil(4096 / entriesPerWord)
      i32 paletteSize  (absent when bits == 0)
      <paletteSize x little-endian NBT compound>

  Block index inside a section is ``(x << 8) + (z << 4) + y``.
"""
import io, os, struct, zlib, shutil

import nbtlib

from bedrock_db import (load_dir, write_single_sst, read_log, write_log, _varint)

# ---------------------------------------------------------------- constants

EPW = {1: 32, 2: 16, 3: 10, 4: 8, 5: 6, 6: 5, 8: 4, 16: 2}
BITS_FOR_EPW = {v: k for k, v in EPW.items()}
TAG_SECTION = 0x2F
TAG_DATA3D = 0x2B
TAG_LEGACY_VERSION = 0x24
TAG_BLOCK_ENTITY = 0x31
TAG_PNX_EXTRA = 0x7C
TAG_VERSION = 0x2C


def chunk_key(x, z, tag, dim_byte=0):
    """Key for an overworld chunk entry (dimension byte is 0 for overworld)."""
    return struct.pack('<iiB', x, z, tag) + bytes([dim_byte])


def section_key(x, z, sy):
    return struct.pack('<iiBB', x, z, TAG_SECTION, sy & 0xFF)


def index(x, y, z):
    """Bedrock section index order is XZY."""
    return (x << 8) + (z << 4) + y


# ------------------------------------------------------------- nbt helpers

def nbt_len(buf, i):
    """Return the offset just past a little-endian NBT tag starting at ``i``."""
    tag = buf[i]
    i += 1
    if tag == 0:
        return i
    nlen = struct.unpack('<H', buf[i:i + 2])[0]
    i += 2 + nlen
    return _skip_payload(buf, i, tag)


def _skip_payload(b, i, tag):
    if tag == 1:
        return i + 1
    if tag == 2:
        return i + 2
    if tag == 3:
        return i + 4
    if tag == 4:
        return i + 8
    if tag == 5:
        return i + 4
    if tag == 6:
        return i + 8
    if tag == 7:
        return i + 4 + struct.unpack('<i', b[i:i + 4])[0]
    if tag == 8:
        return i + 2 + struct.unpack('<H', b[i:i + 2])[0]
    if tag == 9:
        t = b[i]
        n = struct.unpack('<i', b[i + 1:i + 5])[0]
        i += 5
        for _ in range(n):
            i = _skip_payload(b, i, t)
        return i
    if tag == 10:
        while True:
            t = b[i]
            if t == 0:
                return i + 1
            nl = struct.unpack('<H', b[i + 1:i + 3])[0]
            i += 3 + nl
            i = _skip_payload(b, i, t)
    if tag == 11:
        return i + 4 + 4 * struct.unpack('<i', b[i:i + 4])[0]
    if tag == 12:
        return i + 4 + 8 * struct.unpack('<i', b[i:i + 4])[0]
    raise ValueError('bad NBT tag %d at %d' % (tag, i))


def nbt_read(buf, i):
    f = io.BytesIO(buf[i:])
    tag = nbtlib.File.parse(f, 'little')
    return tag, i + f.tell()


def nbt_write(tag):
    out = io.BytesIO()
    tag.write(out, byteorder='little')
    return out.getvalue()


def block_entry(name, states=None, version=0):
    """Build a little-endian NBT compound describing one block state."""
    states = states or {}
    tag = nbtlib.Compound({
        'name': nbtlib.String(name),
        'states': nbtlib.Compound({k: _nbt_val(v) for k, v in states.items()}),
        'version': nbtlib.Int(version),
    })
    return nbt_write(nbtlib.File(tag))


def _nbt_val(v):
    if isinstance(v, bool):
        return nbtlib.Byte(1 if v else 0)
    if isinstance(v, int):
        return nbtlib.Int(v)
    if isinstance(v, float):
        return nbtlib.Float(v)
    return nbtlib.String(v)


def entry_name(entry_bytes):
    """Return (name, states dict) for a stored palette entry."""
    tag, _ = nbt_read(entry_bytes, 0)
    states = {k: int(v) if not isinstance(v, nbtlib.String) else str(v)
              for k, v in tag.get('states', {}).items()}
    return str(tag['name']), states


# -------------------------------------------------------------- subchunks

def parse_section(val):
    """Decode a section value into (subY, layers).

    Each layer is (bits, words, [entry bytes]) with ``words`` None for the
    single-entry case.
    """
    i = 0
    ver = val[i]; i += 1
    if ver not in (8, 9):
        raise ValueError('unsupported section version %d' % ver)
    layers_n = val[i]; i += 1
    if ver == 9:
        sub_y = val[i]; i += 1
    else:
        sub_y = None
    layers = []
    for _ in range(layers_n):
        hdr = val[i]; i += 1
        bits = hdr >> 1
        if bits == 0:
            j = nbt_len(val, i)
            layers.append((0, None, [val[i:j]]))
            i = j
        else:
            nw = (4096 + EPW[bits] - 1) // EPW[bits]
            words = list(struct.unpack('<%di' % nw, val[i:i + 4 * nw]))
            i += 4 * nw
            psz = struct.unpack('<i', val[i:i + 4])[0]; i += 4
            entries = []
            for _ in range(psz):
                j = nbt_len(val, i)
                entries.append(val[i:j])
                i = j
            layers.append((bits, words, entries))
    if i != len(val):
        raise ValueError('section did not consume its value (%d of %d)'
                         % (i, len(val)))
    return sub_y, layers


def build_section(sub_y, layers):
    out = bytearray([9, len(layers), sub_y & 0xFF])
    for bits, words, entries in layers:
        out.append((bits << 1) & 0xFF)
        if bits:
            out += struct.pack('<%dI' % len(words),
                               *[w & 0xFFFFFFFF for w in words])
            out += struct.pack('<i', len(entries))
        for e in entries:
            out += e
    return bytes(out)


def layer_values(bits, words, entries):
    """Expand one layer into 4096 palette indexes."""
    if bits == 0:
        return [0] * 4096
    epw = EPW[bits]
    mask = (1 << bits) - 1
    vals = [0] * 4096
    for wi, w in enumerate(words):
        if w == 0:
            continue
        base = wi * epw
        u = w & 0xFFFFFFFF
        for e in range(epw):
            idx = base + e
            if idx >= 4096:
                break
            vals[idx] = (u >> (e * bits)) & mask
    return vals


def pack_layer(values, bits):
    """Pack 4096 palette indexes into words for ``bits`` bits per entry."""
    epw = EPW[bits]
    nw = (4096 + epw - 1) // epw
    words = [0] * nw
    for i, v in enumerate(values):
        if not v:
            continue
        wi, ei = divmod(i, epw)
        words[wi] |= (v & ((1 << bits) - 1)) << (ei * bits)
    return words


def fit_bits(max_index):
    """Smallest supported bit width that can address ``max_index``."""
    if max_index <= 0:
        return 0
    for bits in (1, 2, 3, 4, 5, 6, 8, 16):
        if (1 << bits) - 1 >= max_index:
            return bits
    raise ValueError('palette too large: %d' % max_index)


class Section:
    """Mutable block layer of one 16x16x16 chunk section."""

    def __init__(self, sub_y, entries, values):
        self.sub_y = sub_y
        self.entries = list(entries)     # list of entry bytes
        self.values = list(values)       # 4096 palette indexes
        self._lookup = {}
        for i, e in enumerate(self.entries):
            self._lookup.setdefault(e, i)

    @classmethod
    def from_value(cls, val):
        sub_y, layers = parse_section(val)
        bits, words, entries = layers[0]
        return cls(sub_y, entries, layer_values(bits, words, entries))

    def index_of(self, entry_bytes):
        i = self._lookup.get(entry_bytes)
        if i is None:
            i = len(self.entries)
            self.entries.append(entry_bytes)
            self._lookup[entry_bytes] = i
        return i

    def get(self, x, y, z):
        return entry_name(self.entries[self.values[index(x, y, z)]])

    def set(self, x, y, z, entry_bytes):
        self.values[index(x, y, z)] = self.index_of(entry_bytes)

    def to_value(self):
        bits = fit_bits(len(self.entries) - 1)
        if bits == 0:
            return build_section(self.sub_y, [(0, None, [self.entries[0]])])
        return build_section(
            self.sub_y, [(bits, pack_layer(self.values, bits), self.entries)])


class Chunk:
    def __init__(self, cx, cz):
        self.cx = cx
        self.cz = cz
        self.sections = {}

    @classmethod
    def from_records(cls, records, cx, cz):
        c = cls(cx, cz)
        for key, val in records.items():
            if (len(key) == 10 and key[8] == TAG_SECTION
                    and struct.unpack('<i', key[0:4])[0] == cx
                    and struct.unpack('<i', key[4:8])[0] == cz):
                sy = key[9] - 256 if key[9] > 127 else key[9]
                c.sections[sy] = Section.from_value(val)
        return c

    def section(self, sy):
        return self.sections.get(sy)

    def value_at(self, x, y, z):
        sy = y >> 4
        sec = self.sections.get(sy)
        if sec is None:
            return None
        return sec.get(x & 15, y & 15, z & 15)

    def set_at(self, x, y, z, entry_bytes, air_entry=None):
        sy = y >> 4
        sec = self.sections.get(sy)
        if sec is None:
            air = air_entry or block_entry('minecraft:air')
            sec = Section(sy, [air], [0] * 4096)
            self.sections[sy] = sec
        sec.set(x & 15, y & 15, z & 15, entry_bytes)

    def apply(self, records, dirty):
        for sy, sec in sorted(self.sections.items()):
            key = section_key(self.cx, self.cz, sy)
            val = sec.to_value()
            if records.get(key) != val:
                records[key] = val
                dirty[key] = val


# ---------------------------------------------------------------- the world

class World:
    def __init__(self, path):
        self.path = path
        self.records = load_dir(os.path.join(path, 'db'))
        self._chunks = {}

    def chunk(self, cx, cz):
        k = (cx, cz)
        c = self._chunks.get(k)
        if c is None:
            c = Chunk.from_records(self.records, cx, cz)
            self._chunks[k] = c
        return c

    def block(self, x, y, z):
        c = self.chunk(x >> 4, z >> 4)
        return c.value_at(x, y, z)

    def set_block(self, x, y, z, entry_bytes, air_entry=None):
        c = self.chunk(x >> 4, z >> 4)
        c.set_at(x, y, z, entry_bytes, air_entry)

    def save(self, dst_dir=None, log_seq=13319):
        """Commit the changed sections to the world's write-ahead log.

        Tables are left exactly as PowerNukkitX wrote them and so is the
        MANIFEST, which already declares the log; appending one atomic write
        batch to that log is the one write path the engine is guaranteed to
        replay, and the batch's sequence numbers win over the old values.
        """
        dst_dir = dst_dir or self.path
        dirty = {}
        for c in self._chunks.values():
            c.apply(self.records, dirty)
        if not dirty:
            return []
        db = os.path.join(dst_dir, 'db')
        files, last_seq = _manifest_state(os.path.join(db, 'MANIFEST-000002'))
        seq = max(log_seq, last_seq) + 1
        # Bedrock's log stores plain user keys; the sequence lives in the
        # batch header, which read_log already reads separately
        items = [(key, val) for key, val in sorted(dirty.items())]
        write_log(os.path.join(db, '000014.log'), items, seq)
        return sorted(dirty)


def _crc32c(data):
    poly = 0x82F63B78
    c = 0xFFFFFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ (poly if c & 1 else 0)
    return c ^ 0xFFFFFFFF


def _log_crc(data):
    """LevelDB log/manifest checksum: masked crc32c, mask fixed up."""
    c = _crc32c(data)
    m = ((c >> 15) | (c << 17)) & 0xFFFFFFFF
    return (m + 0xA282EAD8) & 0xFFFFFFFF


def _manifest_state(path):
    """Replay a MANIFEST into its live table set.

    Returns ``(files, last_seq)`` where ``files`` maps a file name to the
    level it sits on.
    """
    files = {}
    last_seq = 0
    if not os.path.exists(path):
        return files, last_seq
    d = open(path, 'rb').read()
    i = 0
    while i + 7 <= len(d):
        ln = struct.unpack('<H', d[i + 4:i + 6])[0]
        typ = d[i + 6]
        pay = d[i + 7:i + 7 + ln]
        i += 7 + ln
        if typ != 1 or not pay:
            continue
        j = 0
        while j < len(pay):
            tag = pay[j]; j += 1
            if tag == 1:                       # comparator, ignore
                n, j = _rd_vint(pay, j); j += n
            elif tag == 2:                     # log number
                _, j = _rd_vint(pay, j)
            elif tag == 9:                     # previous log
                _, j = _rd_vint(pay, j)
            elif tag == 3:                     # next file number
                _, j = _rd_vint(pay, j)
            elif tag == 4:                     # last sequence
                last_seq, j = _rd_vint(pay, j)
            elif tag == 7:                     # new file
                lvl, j = _rd_vint(pay, j)
                num, j = _rd_vint(pay, j)
                _, j = _rd_vint(pay, j)        # size
                k, j = _rd_vint(pay, j); j += k   # smallest
                k, j = _rd_vint(pay, j); j += k   # largest
                files['%06d.ldb' % num] = lvl
            elif tag == 6:                     # deleted file
                lvl, j = _rd_vint(pay, j)
                num, j = _rd_vint(pay, j)
                files.pop('%06d.ldb' % num, None)
            else:
                break
    return files, last_seq


def _rd_vint(buf, i):
    r = 0
    s = 0
    while True:
        b = buf[i]
        i += 1
        r |= (b & 0x7F) << s
        s += 7
        if not b & 0x80:
            return r, i


def _wr_vint(buf, n):
    while n >= 0x80:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    buf.append(n)


def _write_manifest(path, files, next_file, last_seq):
    """Write a MANIFEST that declares ``files`` (name -> level) as live."""
    def record(payload):
        out = bytearray()
        out += struct.pack('<I', _log_crc(b'\x01' + payload))
        out += struct.pack('<H', len(payload))
        out += b'\x01'
        out += payload
        return bytes(out)

    name = b'leveldb.BytewiseComparator'
    edit = bytearray()
    _wr_vint(edit, 1); _wr_vint(edit, len(name)); edit += name
    _wr_vint(edit, 3); _wr_vint(edit, next_file)
    _wr_vint(edit, 4); _wr_vint(edit, last_seq)

    body = bytearray(record(bytes(edit)))
    for fname, lvl in sorted(files.items(), key=lambda kv: (kv[1], kv[0])):
        num = int(fname.split('.')[0])
        size = os.path.getsize(os.path.join(os.path.dirname(path), fname))
        rec = bytearray()
        _wr_vint(rec, 7)
        _wr_vint(rec, lvl)
        _wr_vint(rec, num)
        _wr_vint(rec, size)
        _wr_vint(rec, 0)
        _wr_vint(rec, 0)
        body += record(bytes(rec))
    with open(path, 'wb') as fh:
        fh.write(bytes(body))


def _rd_vint(buf, i):
    r = 0
    s = 0
    while True:
        b = buf[i]
        i += 1
        r |= (b & 0x7F) << s
        s += 7
        if not b & 0x80:
            return r, i


def _wr_vint(buf, n):
    while n >= 0x80:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    buf.append(n)


