"""Encodeur / décodeur du format SmoothGrid (terrain Roblox).
Spécification : rojo-rbx/rbx-dom, PR 444, docs/smooth-grid.md"""
import numpy as np
C = 32
def decoder(b):
    assert b[0] == 1 and b[1] == 5, b[:2]
    i, pos, out = 2, np.zeros(3, np.int64), {}
    while i < len(b):
        raw = np.frombuffer(b[i:i+12], np.uint8).reshape(4, 3).T; i += 12
        d = [int.from_bytes(bytes(r), 'big', signed=True) for r in raw]
        pos = pos + d
        mat = np.zeros(C**3, np.uint8); occ = np.zeros(C**3, np.uint8); eau = np.zeros(C**3, np.uint8); n = 0
        while n < C**3:
            f = b[i]; i += 1; m = f & 63; o = 255; c = 0; w = 0
            if f & 64: o = b[i]; i += 1
            if f & 128:
                c = b[i]; i += 1
                if c == 0: w = b[i]; i += 1
            if m == 0 and not f & 64: o = 0
            mat[n:n+c+1] = m; occ[n:n+c+1] = o; eau[n:n+c+1] = w; n += c + 1
        assert n == C**3, n
        out[tuple(int(v) for v in pos)] = (mat, occ, eau)   # ordre Y, Z, X (X le plus rapide)
    return out
def encoder(chunks):
    out = bytearray(b'\x01\x05'); prec = np.zeros(3, np.int64)
    for k in sorted(chunks):
        mat, occ, eau = (a.reshape(-1) for a in chunks[k])
        d = np.array(k) - prec; prec = np.array(k)
        out += np.frombuffer(b''.join(int(v).to_bytes(4, 'big', signed=True) for v in d), np.uint8).reshape(3, 4).T.tobytes()
        cle = mat.astype(np.uint32) | occ.astype(np.uint32) << 8 | eau.astype(np.uint32) << 16
        deb = np.flatnonzero(np.r_[True, cle[1:] != cle[:-1]]); fin = np.r_[deb[1:], C**3]
        for a, z in zip(deb.tolist(), fin.tolist()):
            m, o, w = int(mat[a]), int(occ[a]), int(eau[a])
            po = m != 0 and o != 255
            n = z - a
            while n > 0:
                if w: q = 1
                else: q = min(n, 256)
                f = m | (64 if po else 0) | (128 if (q > 1 or w) else 0)
                out.append(f)
                if po: out.append(o)
                if w: out += bytes((0, w))
                elif q > 1: out.append(q - 1)
                n -= q
    return bytes(out)
if __name__ == '__main__':
    import re, base64, sys
    s = open(sys.argv[1]).read()
    for m in re.finditer(r'<BinaryString name="SmoothGrid">(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</BinaryString>', s, re.S):
        b = base64.b64decode(m.group(1)); print('taille', len(b), b[:20].hex())
        c = decoder(b); print(len(c), 'chunks', list(c)[:6])
        tot = np.concatenate([v[0] for v in c.values()]); print('matières', dict(zip(*[x.tolist() for x in np.unique(tot, return_counts=True)])))
        print('eau partielle', sum(int((v[2] > 0).sum()) for v in c.values()))
        print('aller-retour identique :', encoder(c) == b)
        # où est la surface ? vérifie l'ordre des axes
        for k, v in list(c.items())[:3]: 
            g = v[0].reshape(32, 32, 32); print(k, 'par couche Y', [(int((g[y] > 0).sum())) for y in range(0, 32, 4)])
