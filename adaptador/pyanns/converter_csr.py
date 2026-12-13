import sys

import numpy as np

entrada, saida = sys.argv[1:3]
limite = int(sys.argv[3]) if len(sys.argv) > 3 else None
a = np.memmap(entrada, dtype=np.uint32, mode="r")
n = int(a[0]) if limite is None else min(limite, int(a[0]))
pos, lens, pos_vec = 1, np.empty(n, np.int64), np.empty(n, np.int64)
for i in range(n):
    k = int(a[pos])
    lens[i], pos_vec[i] = k, pos + 1
    pos += 1 + 2 * k
indptr = np.zeros(n + 1, np.int64)
np.cumsum(lens, out=indptr[1:])
nnz = int(indptr[n])
ind = np.empty(nnz, np.int32)
val = np.empty(nnz, np.float32)
for i in range(n):
    p, k, o = pos_vec[i], lens[i], indptr[i]
    ind[o:o + k] = a[p:p + k].astype(np.int32)
    val[o:o + k] = a[p + k:p + 2 * k].view(np.float32)
m = int(ind.max()) + 1
with open(saida, "wb") as f:
    np.array([n, m, nnz], np.int64).tofile(f)
    indptr.tofile(f)
    ind.tofile(f)
    val.tofile(f)
print(f"{n} vetores, dimensão {m}, {nnz} não nulos -> {saida}")
