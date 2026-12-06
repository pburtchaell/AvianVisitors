import sys
import numpy as np
from PIL import Image
from scipy import ndimage

# usage: combine-masks.py <original_rgb> <cutout_a> <cutout_b> <out>
# alpha = max of the two cutout alphas, 1px erosion to kill halo fringe,
# light blur for a soft edge. RGB always from the original.
orig_path, a_path, b_path, out_path = sys.argv[1:5]
orig = np.asarray(Image.open(orig_path).convert("RGB")).astype(np.float32)
a = np.asarray(Image.open(a_path).convert("RGBA"))
b = np.asarray(Image.open(b_path).convert("RGBA"))
assert a.shape[:2] == b.shape[:2], (a.shape, b.shape)
# resize original to cutout size
h, w = a.shape[:2]
orig_img = Image.open(orig_path).convert("RGB").resize((w, h), Image.LANCZOS)
orig = np.asarray(orig_img).astype(np.float32)
alpha = np.maximum(a[:, :, 3].astype(np.float32), b[:, :, 3].astype(np.float32))
# 1px erosion on the opaque region to trim halo fringe from the wider mask
solid = alpha > 128
eroded = ndimage.binary_erosion(solid, structure=np.ones((3, 3)))
alpha = np.where(eroded, alpha, np.minimum(alpha, 64))
alpha = ndimage.gaussian_filter(alpha, sigma=0.8)
out = np.dstack([orig, np.clip(alpha, 0, 255).astype(np.uint8)])
Image.fromarray(out.astype(np.uint8), "RGBA").save(out_path)
print("wrote", out_path, out.shape)
