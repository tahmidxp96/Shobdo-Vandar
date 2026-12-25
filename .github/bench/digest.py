"""Prints the size of each part of a .mobi and a digest of what a Kindle reads."""
import hashlib, struct, sys
d = open(sys.argv[1], 'rb').read()
n, = struct.unpack_from('>H', d, 76)
o = [struct.unpack_from('>L', d, 78 + 8 * i)[0] for i in range(n)] + [len(d)]
recs = [d[o[i]:o[i + 1]] for i in range(n)]
text_records, = struct.unpack_from('>H', recs[0], 8)
size = lambda rs: sum(map(len, rs))
sha = lambda rs: hashlib.sha256(b''.join(rs)).hexdigest()[:12]
text = recs[1:text_records + 1]
index = [r for r in recs if r[:4] == b'INDX']
src = [r for r in recs if r[:4] == b'SRCS']
print(f'total {len(d)} records {n} comp {struct.unpack_from(">H", recs[0])[0]} textlen {struct.unpack_from(">L", recs[0], 4)[0]} '
      f'text {size(text)} {sha(text)} index {size(index)} {sha(index)} source {size(src)}')
