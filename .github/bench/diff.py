"""Lists the bytes in which the index records of two .mobi files differ."""
import struct, sys
def recs(p):
    d = open(p, 'rb').read(); n, = struct.unpack_from('>H', d, 76)
    o = [struct.unpack_from('>L', d, 78 + 8 * i)[0] for i in range(n)] + [len(d)]
    return [d[o[i]:o[i + 1]] for i in range(n)]
a, b = recs(sys.argv[1]), recs(sys.argv[2])
print('DIFF counts', len(a), len(b))
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        at = [k for k in range(min(len(x), len(y))) if x[k] != y[k]]
        print('DIFF rec', i, x[:4], len(x), len(y), 'bytes', len(at), [(k, x[k], y[k]) for k in at[:12]])
        if i and x[:4] not in (b'INDX',) and len(x) != len(y): break
