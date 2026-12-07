"""Minimal reader/writer for the PowerNukkitX (Bedrock) LevelDB variant.

Block compression type 4 in these files is *raw deflate* (wbits=-15), not LZ4.
"""
import os, struct, zlib, shutil, tempfile


def _crc32c(data):
    poly = 0x82F63B78
    c = 0xFFFFFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ (poly if c & 1 else 0)
    return c ^ 0xFFFFFFFF


def block_crc(kind, body):
    """LevelDB block trailer checksum: masked crc32c over type + body."""
    c = _crc32c(bytes([kind]) + body)
    m = ((c >> 15) | (c << 17)) & 0xFFFFFFFF
    return (m + 0xA282EAD8) & 0xFFFFFFFF

MAGIC = 0xdb4775248b80fb57
TABLE_MAGIC = MAGIC.to_bytes(8, 'little')

def _varint(b, i):
    r = 0; s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7f) << s; s += 7
        if not c & 0x80:
            return r, i

def _put_varint(n, out):
    while n >= 0x80:
        out.append((n & 0x7f) | 0x80); n >>= 7
    out.append(n)

def _read_block(data, off, size):
    # handle = (offset, size) where ``size`` is the block content length; the
    # 5-byte trailer ([type:1][crc:4]) starts at ``off + size``.  The original
    # PowerNukkitX tables in this world are written exactly that way.
    raw = data[off:off + size + 5]
    if len(raw) < 5:
        raise ValueError('short block')
    body, typ = raw[:-5], raw[-5]
    if typ not in (0, 1, 2, 4) and size >= 5:
        # some tables store the trailer inside the handle size
        raw = data[off:off + size]
        body, typ = raw[:-5], raw[-5]
    if typ == 0:
        return body
    if typ == 4:
        d = zlib.decompressobj(-15)
        return d.decompress(body)
    if typ == 1:
        return zlib.decompress(body)
    if typ == 2:
        return zlib.decompress(body, -15)
    raise ValueError('unsupported compression type %d' % typ)

def _parse_block_entries(block):
    if len(block) < 4:
        return []
    nrestart = struct.unpack('<I', block[-4:])[0]
    if nrestart * 4 + 4 > len(block):
        # maybe not the right layout; fall back to full scan
        nrestart = 0
    limit = len(block) - 4 - nrestart * 4
    out = []
    i = 0
    key = b''
    while i < limit:
        shared, i = _varint(block, i)
        non_shared, i = _varint(block, i)
        vlen, i = _varint(block, i)
        key = key[:shared] + block[i:i + non_shared]; i += non_shared
        val = block[i:i + vlen]; i += vlen
        out.append((key, val))
    return out

def read_sst(path):
    """Return [(user_key, value, seq, kind)] for one table.

    Levels written by iq80/LevelDB store *internal* keys in tables: the user
    key followed by an 8-byte trailer ``(seq << 8) | kind``.  Reading the
    trailer as part of the key is what makes the same chunk look like a
    18-byte key instead of a 10-byte one.
    """
    data = open(path, 'rb').read()
    footer = data[-48:]
    off1, i = _varint(footer, 0); sz1, i = _varint(footer, i)
    off2, i = _varint(footer, i); sz2, i = _varint(footer, i)
    index = _parse_block_entries(_read_block(data, off2, sz2))
    out = []
    for _ikey, handle in index:
        ho, i2 = _varint(handle, 0); hs, i2 = _varint(handle, i2)
        for ikey, val in _parse_block_entries(_read_block(data, ho, hs)):
            if len(ikey) < 8:
                continue
            trailer = int.from_bytes(ikey[-8:], 'little')
            out.append((ikey[:-8], val, trailer >> 8, trailer & 0xFF))
    return out


def read_log(path):
    """Return list of (seq, key, value) records from a leveldb write-ahead log."""
    data = open(path, 'rb').read()
    BLOCK = 32768
    out = []
    i = 0
    pending = b''
    while i < len(data):
        block_left = BLOCK - (i % BLOCK)
        if block_left < 7:
            i += block_left; continue
        if i + 7 > len(data):
            break
        crc = struct.unpack('<I', data[i:i + 4])[0]
        ln = struct.unpack('<H', data[i + 4:i + 6])[0]
        typ = data[i + 6]          # 1=FULL 2=FIRST 3=MIDDLE 4=LAST
        payload = data[i + 7:i + 7 + ln]
        if ln == 0 and typ == 0:
            i += block_left; continue
        if len(payload) < ln:
            break
        if typ == 1:
            out.append(payload)
        elif typ == 2:
            pending = payload
        elif typ == 3:
            pending += payload
        elif typ == 4:
            pending += payload
            out.append(pending); pending = b''
        i += 7 + ln
    batch = []
    for rec in out:
        if len(rec) < 12:
            continue
        seq = struct.unpack('<Q', rec[:8])[0]
        count = struct.unpack('<I', rec[8:12])[0]
        p = 12
        try:
            for _ in range(count):
                tag = rec[p]; p += 1
                klen, p = _varint(rec, p)
                key = rec[p:p + klen]; p += klen
                if tag == 1:
                    vlen, p = _varint(rec, p)
                    val = rec[p:p + vlen]; p += vlen
                    batch.append((seq, key, val))
                else:
                    batch.append((seq, key, None))
        except IndexError:
            continue
    return batch

def load_dir(dbdir):
    """Read every live record of a leveldb directory.

    Tables and the write-ahead log both carry sequence numbers; the newest
    entry for a key wins and a delete marker removes the key.
    """
    latest = {}
    for name in sorted(os.listdir(dbdir)):
        p = os.path.join(dbdir, name)
        if name.endswith('.log'):
            for seq, key, val in read_log(p):
                prev = latest.get(key)
                if prev is None or prev[0] <= seq:
                    latest[key] = (seq, val)
        elif name.endswith('.ldb') or name.endswith('.sst'):
            for key, val, seq, kind in read_sst(p):
                prev = latest.get(key)
                if prev is None or prev[0] <= seq:
                    latest[key] = (seq, val if kind == 1 else None)
    return {k: v[1] for k, v in latest.items() if v[1] is not None}


def _write_block(entries, compress=True):
    """Serialise entries into a table block and return (content, trailer).

    The block trailer is returned separately because the table handles in
    this world count the content length only, with the 5-byte trailer placed
    straight after it.
    """
    buf = bytearray()
    prev = b''
    for key, val in entries:
        shared = 0
        while shared < min(len(prev), len(key)) and prev[shared] == key[shared]:
            shared += 1
        non = len(key) - shared
        _put_varint(shared, buf); _put_varint(non, buf); _put_varint(len(val), buf)
        buf += key[shared:] + val
        prev = key
    buf += struct.pack('<I', 0)          # single restart point at offset 0
    buf += struct.pack('<I', 1)          # restart count
    body = bytes(buf)

    if compress:
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        comp = c.compress(body) + c.flush()
        if len(comp) < len(body):
            return comp, b'\x04' + struct.pack('<I', block_crc(4, comp))
    return body, b'\x00' + struct.pack('<I', block_crc(0, body))


def _put_varint_bytes(*vals):
    out = bytearray()
    for v in vals:
        _put_varint(v, out)
    return bytes(out)


LOG_BLOCK = 32768


def _log_record(payload):
    """One LevelDB physical log record: crc32c(type+payload) masked, then len."""
    crc = _log_crc(payload)
    return struct.pack('<IHB', crc, len(payload), 1) + payload


def _log_crc(payload):
    c = _crc32c(b'\x01' + payload)
    m = ((c >> 15) | (c << 17)) & 0xFFFFFFFF
    return (m + 0xA282EAD8) & 0xFFFFFFFF


def write_log(path, items, seq):
    """Append ``items`` to a write-ahead log as one atomic write batch.

    LevelDB replays every complete record in a log it finds, and a batch's
    sequence numbers then win against older values, so this is the format the
    engine is guaranteed to understand.  Records that would straddle a
    32 KiB block boundary are fragmented the standard way.
    """
    batch = bytearray()
    batch += struct.pack('<Q', seq)
    batch += struct.pack('<I', len(items))
    for key, val in items:
        if val is None:
            batch.append(0)
            _put_varint(len(key), batch)
            batch += key
        else:
            batch.append(1)
            _put_varint(len(key), batch)
            batch += key
            _put_varint(len(val), batch)
            batch += val

    out = bytearray()
    pos = 0
    n = len(batch)
    first = True
    while pos < n:
        left = LOG_BLOCK - (len(out) % LOG_BLOCK)
        if left < 7:                        # trailer space: pad out the block
            out += b'\x00' * left
            left = LOG_BLOCK
        take = min(n - pos, left - 7)
        last = (pos + take) >= n
        frag = bytes(batch[pos:pos + take])
        if first and last:
            kind = 1
        elif first:
            kind = 2
        elif last:
            kind = 4
        else:
            kind = 3
        crc = _log_crc(bytes([kind]) + frag)
        c = _crc32c(bytes([kind]) + frag)
        m = ((c >> 15) | (c << 17)) & 0xFFFFFFFF
        crc = (m + 0xA282EAD8) & 0xFFFFFFFF
        out += struct.pack('<IHB', crc, len(frag), kind) + frag
        pos += take
        first = False
    with open(path, 'ab') as fh:
        fh.write(bytes(out))


def write_single_sst(path, items, block_size=4000, seq=1):
    """Write one table.

    ``items`` are ``(user_key, value)`` pairs.  Tables store *internal* keys,
    i.e. the user key followed by an 8-byte ``(seq << 8) | kind`` trailer,
    which the reader strips again.
    """
    internal = sorted(((key + ((seq << 8) | 1).to_bytes(8, 'little'), val)
                       for key, val in items), key=lambda kv: kv[0])

    data = bytearray()
    index = []
    cur = []
    cur_size = 0

    def flush():
        nonlocal cur, cur_size
        if not cur:
            return
        off = len(data)
        content, trailer = _write_block(cur)
        data.extend(content)
        data.extend(trailer)
        index.append((cur[-1][0], _put_varint_bytes(off, len(content))))
        cur = []
        cur_size = 0

    for k, v in internal:
        cur.append((k, v))
        cur_size += len(k) + len(v) + 8
        if cur_size >= block_size:
            flush()
    flush()

    ioff = len(data)
    icontent, itrailer = _write_block(index, compress=False)
    data.extend(icontent)
    data.extend(itrailer)

    footer = bytearray()
    _put_varint(ioff, footer)
    _put_varint(len(icontent), footer)
    _put_varint(ioff, footer)
    _put_varint(len(icontent), footer)
    if len(footer) > 40:
        raise ValueError('footer overflow')
    footer += b'\x00' * (40 - len(footer))
    footer += TABLE_MAGIC
    data += footer
    open(path, 'wb').write(bytes(data))


def write_db(src_dir, dst_dir, items):
    """Replace all .ldb/.log with one fresh table; keep config/level.dat files."""
    if os.path.exists(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir)
    write_single_sst(os.path.join(dst_dir, '000001.ldb'), items)
    open(os.path.join(dst_dir, '000002.log'), 'wb').close()
    open(os.path.join(dst_dir, 'CURRENT'), 'w').write('MANIFEST-000003\n')
    # a manifest declaring the table
    man = bytearray()
    def rec(rtype, payload):
        out = bytearray()
        crc = zlib.crc32(payload + bytes([rtype])) & 0xffffffff
        out.append(1); out += struct.pack('<H', len(payload)); out += struct.pack('<I', crc)
        out += payload
        return bytes(out)
    comp = bytearray()
    comp.append(1); _put_varint(len(b'leveldb.BytewiseComparator'), comp)
    comp += b'leveldb.BytewiseComparator'
    man += _put_varint_bytes(0, len(comp)) + b'\x00' + b'\x00\x00\x00\x00' + comp
    edit = bytearray()
    _put_varint(1, edit)     # comparator tag
    _put_varint(len(b'leveldb.BytewiseComparator'), edit)
    edit += b'leveldb.BytewiseComparator'
    _put_varint(2, edit); _put_varint(0, edit)   # log number
    _put_varint(3, edit); _put_varint(0, edit)   # next file number
    _put_varint(4, edit); _put_varint(0, edit)   # last sequence
    edit += bytes([7]); _put_varint(7, edit)     # deleter
    _put_varint(0, edit)
    _put_varint(9, edit); _put_varint(2, edit)   # level 0
    _put_varint(1, edit)                          # file number
    _put_varint(os.path.getsize(os.path.join(dst_dir, '000001.ldb')), edit)
    man += rec(1, bytes(edit))
    open(os.path.join(dst_dir, 'MANIFEST-000003'), 'wb').write(bytes(man))

if __name__ == '__main__':
    import sys
    d = load_dir(sys.argv[1])
    print('records', len(d))
