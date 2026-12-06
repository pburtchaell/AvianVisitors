"""Sanitize a cutout PNG: threshold near-zero alpha, zero RGB where alpha is 0,
drop isolated opaque specks <10px far from the main bird. Usage: sanitize-cutout.py <in> <out>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
arr = np.array(im).astype(np.uint8)
a = arr[:, :, 3].astype(int)
# 1. threshold near-zero alpha to 0
a[a < 8] = 0
arr[:, :, 3] = a
# 2. drop isolated opaque specks <10px whose bbox is >30px from the main component bbox
opaq = a > 245
lab, n = ndimage.label(opaq)
sizes = np.bincount(lab.ravel()); sizes[0] = 0
if n > 1:
    main = int(np.argmax(sizes))
    ys, xs = np.where(lab == main)
    mx0, mx1, my0, my1 = xs.min(), xs.max(), ys.min(), ys.max()
    for idx in range(1, n):
        if sizes[idx] < 10:
            ys2, xs2 = np.where(lab == idx)
            # distance from main bbox
            dx = max(mx0 - xs2.max(), xs2.min() - mx1, 0)
            dy = max(my0 - ys2.max(), ys2.min() - my1, 0)
            if dx > 30 or dy > 30:
                arr[lab == idx, 3] = 0
                print(f"  dropped speck {sizes[idx]}px at x{xs2.min()}-{xs2.max()} y{ys2.min()}-{ys2.max()}")
# 3. zero RGB where alpha is 0
zero = arr[:, :, 3] == 0
arr[zero, 0] = 0; arr[zero, 1] = 0; arr[zero, 2] = 0
out = Image.fromarray(arr, 'RGBA')
out.save(dst, format='PNG')
print(f"wrote {dst} {out.size} {out.mode}")
