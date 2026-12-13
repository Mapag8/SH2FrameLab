"""Prepara un paquete local de shaders para una versión concreta de SH2."""
import argparse
import ctypes as ct
import hashlib
from pathlib import Path
import struct
import sys
import tempfile
import time

CODEC_SHA256 = "f21d70299bbe873f63e8aef778b30f4dee6dec1fc09140c185caf1f8d153f771"

def dec(buf, n):
    assert 0 < n < 64 * 1024 ** 2
    out = ct.create_string_buffer(n + 256)
    assert oodle(buf, len(buf), out, n, 1, 0, 0, None, 0, None, None, None, 0, 3) == n
    return out.raw[:n]

def le(b):
    return int.from_bytes(b, 'little')

def be(b):
    return int.from_bytes(b, 'big')

class Toc:

    def __init__(self, path):
        self.f = path.with_suffix('.ucas').open('rb')
        b = self.b = path.read_bytes()
        h, n, nb, w, nm, m, self.bs = struct.unpack_from('<7I', b, 20)
        assert w == 12 and b[16] == 5 and (not b[80] & 6)
        self.ids = [b[i:i + 12] for i in range(h, h + n * 12, 12)]
        h += n * 12
        self.loc = {id: (be(b[i:i + 5]), be(b[i + 5:i + 10])) for id, i in zip(self.ids, range(h, h + 10 * n, 10))}
        self.start = h + n * 10 + 4 * (le(b[84:88]) + le(b[96:100]))
        self.end = self.start + w * nb
        assert not nm or b[self.end:self.end + 5] == b'Oodle'

    def read(self, id):
        off, n = self.loc[id]
        assert off % self.bs == 0
        out = bytearray()
        for j in range(off // self.bs, (off + n + self.bs - 1) // self.bs):
            a = self.start + j * 12
            p = self.b[a:a + 12]
            self.f.seek(le(p[:5]))
            buf = self.f.read(le(p[5:8]))
            assert p[11] in (0, 1), (p.hex(), self.start, j, off, n, self.end, len(self.b))
            out.extend(dec(buf, le(p[8:11])) if p[11] else buf)
        assert len(out) >= n
        return bytes(out[:n])

def arrays(b):
    p = 4
    assert le(b[:4]) == 1
    for w in [20, 20, 12, 8, 8, 16, 4]:
        n = le(b[p:p + 4])
        p += 4
        assert p + n * w <= len(b)
        yield (p, [b[j:j + w] for j in range(p, p + n * w, w)])
        p += w * n
    assert p == len(b)

def groups(b):
    _, _, (_, ids), _, (_, sh), (pos, desc), (_, idx) = arrays(b)
    for i, (id, g) in enumerate(zip(ids, desc, strict=True)):
        j, k, n, m = struct.unpack('<4I', g)
        members = [le(sh[le(x)]) for x in idx[j:j + k]]
        assert len(members) == k and all((x >> 4 & 1073741823 == i and x >> 34 < n for x in members))
        yield (id, pos + i * 16, n, m, members)

def blake(b):
    state = ct.create_string_buffer(4096)
    out = ct.create_string_buffer(32)
    lib.blake3_hasher_init(state)
    lib.blake3_hasher_update(state, bytes(b), ct.c_size_t(len(b)))
    lib.blake3_hasher_finalize(state, out, ct.c_size_t(32))
    return out.raw
name = 'ZZ_SH2Shaders_1_P'
tocsha = '2891c459fd0d866ea6938dce36fbc406cab04fa3dcca5f18c68324fc77f1c8c4'
S = 65536

def u(n, w=4):
    return n.to_bytes(w, 'little')

def sha(b):
    return hashlib.sha1(b).digest()

def h(key, seed=0):
    v = seed or 0xcbf29ce484222325
    for x in key:
        v = (v * 0x100000001b3 ^ x) & 0xffffffffffffffff
    return v

def lookup(key, seeds, n):
    s = seeds[h(key) % len(seeds)]
    return -s - 1 if s < 0 else h(key, s) % n

def validate(t):
    n = len(t.ids)
    seeds = struct.unpack_from('<%di' % le(t.b[84:88]), t.b, 144 + 22 * n)
    assert len(t.loc) == n and all((lookup(k, seeds, n) == i for i, k in enumerate(t.ids)))
    t.meta = {k: t.b[len(t.b) - 33 * (n - i):len(t.b) - 33 * (n - i) + 20] for i, k in enumerate(t.ids)}

def checked(t, k):
    b = t.read(k)
    assert len(b) == t.loc[k][1] and blake(b)[:20] == t.meta[k]
    return b

def order(keys):
    n = len(keys)
    buckets = [[] for _ in keys]
    seeds = [0] * n
    arr = [None] * n
    for key in keys:
        buckets[h(key) % n].append(key)
    for i in sorted(range(n), key=lambda j: -len(buckets[j])):
        b = buckets[i]
        if len(b) < 2:
            break
        for s in range(1, 100000):
            indices = [h(k, s) % n for k in b]
            if len(set(indices)) == len(b) and all((arr[j] is None for j in indices)):
                seeds[i] = s
                for j, k in zip(indices, b):
                    arr[j] = k
                break
        else:
            raise ValueError('hash')
    free = iter((j for j, k in enumerate(arr) if k is None))
    for i, b in enumerate(buckets):
        if len(b) == 1:
            j = next(free)
            seeds[i] = -1 - j
            arr[j] = b[0]
    assert set(arr) == set(keys)
    return (arr, struct.pack('<%di' % n, *seeds))

def pak():
    mount = u(10) + b'../../../\x00'
    paths = bytes(8)
    directory = u(1) + u(2) + b'/\x00' + u(0)
    ix = mount + bytes(12)
    pos = len(ix) + 2 * 40 + 8
    for block in (paths, directory):
        ix += u(1) + u(pos, 8) + u(len(block), 8) + sha(block)
        pos += len(block)
    ix += bytes(8)
    return ix + paths + directory + bytes(17) + u(1517228769) + u(11) + bytes(8) + u(len(ix), 8) + sha(ix) + bytes(160)

class Writer:

    def __init__(self, path):
        self.path = path
        self.file = path.with_suffix('.ucas').open('xb')
        self.chunks = {}
        self.blocks = bytearray()

    def add(self, k, b):
        assert len(k) == 12 and k not in self.chunks and b
        off = len(self.blocks) // 12 * S
        self.chunks[k] = (off.to_bytes(5, 'big') + len(b).to_bytes(5, 'big'), blake(b)[:20] + bytes(13))
        for j in range(0, len(b), S):
            block = b[j:j + S]
            self.blocks += u(self.file.tell(), 5) + u(len(block), 3) * 2 + b'\x00'
            self.file.write(block)
            self.file.write(bytes(-len(block) % 16))

    def finish(self):
        cid = blake(name.encode())[:8]
        self.add(cid + bytes(3) + b'\x06', b'nCoI' + u(2) + cid + bytes(28))
        self.file.close()
        ids, seeds = order(self.chunks)
        header = b'-==-' * 4 + u(5) + u(144) + u(len(ids)) + u(len(self.blocks) // 12) + u(12) + u(0) + u(32) + u(S) + u(0) + u(1) + cid + bytes(20) + u(len(ids)) + b'\xff' * 8 + bytes(48)
        assert len(header) == 144
        loc, meta = zip(*(self.chunks[k] for k in ids))
        self.path.with_suffix('.utoc').write_bytes(header + b''.join(ids) + b''.join(loc) + seeds + self.blocks + b''.join(meta))
        self.path.with_suffix('.pak').write_bytes(pak())

def build(t, path):
    w = Writer(path)
    chosen = {}
    total = cost = 0
    for key in t.ids:
        if key[-1] != 8:
            continue
        b = bytearray(checked(t, key))
        gid = list(arrays(b))[2][0]
        for i, (k, pos, n, m, shaders) in enumerate(groups(bytes(b))):
            assert m == t.loc[k][1] and n >= m
            if len(shaders) < 16 or n < S or n == m:
                continue
            if k not in chosen:
                raw = dec(checked(t, k), n)
                new = blake(b'SH2Shaders0.1' + k + raw)[:11] + bytes([9])
                assert new not in t.loc
                chosen[k] = new
                w.add(new, raw)
                total += n
                cost += n - m
            b[gid + i * 12:gid + i * 12 + 12] = chosen[k]
            struct.pack_into('<I', b, pos + 12, n)
        w.add(key, b)
    w.finish()
    print('Grupos únicos', len(chosen), 'bytes expandidos', total, 'incremento bruto', cost)

def verify(t, path):
    out = Toc(path.with_suffix('.utoc'))
    validate(out)
    assert path.with_suffix('.pak').read_bytes() == pak()
    cid = out.b[56:64]
    assert checked(out, cid + bytes(3) + b'\x06') == b'nCoI' + u(2) + cid + bytes(28)
    count = 0
    seen = set()
    elapsed = 0
    for key in t.ids:
        if key[-1] != 8:
            continue
        orig = checked(t, key)
        new = checked(out, key)
        undo = bytearray(new)
        gid = list(arrays(orig))[2][0]
        for i, (x, y) in enumerate(zip(groups(orig), groups(new), strict=True)):
            k, pos, n, m, sh = x
            j, p, r, l, sh2 = y
            assert (pos, n, sh) == (p, r, sh2)
            if len(sh) < 16 or n < S or n == m:
                assert k == j and m == l
                continue
            assert n == l and j not in t.loc and (j[-1] == 9)
            buf = checked(t, k)
            start = time.thread_time_ns()
            raw = dec(buf, n)
            elapsed += time.thread_time_ns() - start
            assert checked(out, j) == raw
            seen.add(j)
            count += len(sh)
            undo[gid + i * 12:gid + i * 12 + 12] = k
            struct.pack_into('<I', undo, pos + 12, m)
        assert undo == orig
    assert set(out.ids) == seen | {key for key in t.ids if key[-1] == 8} | {cid + bytes(3) + b'\x06'}
    print('Verificados', len(seen), 'grupos y', count, 'entradas. CPU local una descompresión por referencia de grupo (ms)', round(elapsed / 1000000.0, 1))
    out.f.close()


def main():
    global oodle, lib
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paks", required=True, type=Path, help="Directorio SHProto/Content/Paks")
    parser.add_argument("--codec", required=True, type=Path, help="Biblioteca Oodle local compatible")
    parser.add_argument("--output", type=Path, default=Path("build/shaders"))
    args = parser.parse_args()
    if not __debug__ or sys.platform != "linux":
        parser.error("Usar Python en Linux sin -O ni PYTHONOPTIMIZE")
    folder = args.output.absolute()
    if folder.exists() or folder.is_symlink():
        parser.error("Elegí un directorio de salida nuevo")
    source = args.paks / "SHProto-Windows.utoc"
    if hashlib.sha256(source.read_bytes()).hexdigest() != tocsha:
        parser.error("Índice incompatible. Verificá la versión del juego")
    codec = args.codec.resolve(strict=True)
    if hashlib.sha256(codec.read_bytes()).hexdigest() != CODEC_SHA256:
        parser.error("Biblioteca incompatible")
    lib = ct.CDLL("libblake3.so")
    oodle = ct.CDLL(str(codec)).OodleLZ_Decompress
    oodle.restype = ct.c_ssize_t
    t = Toc(source)
    try:
        assert hashlib.sha256(t.b).hexdigest() == tocsha
        validate(t)
        folder.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
            stage = Path(tmp) / "mod"
            stage.mkdir()
            build(t, stage / name)
            verify(t, stage / name)
            stage.rename(folder)
    finally:
        t.f.close()


if __name__ == "__main__":
    main()
