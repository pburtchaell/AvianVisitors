import sys, os, io
from PIL import Image
from rembg import remove, new_session

# usage: cutout-model.py <model> <max_side> <src> <dst>
model, max_side, src, dst = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
im = Image.open(src).convert("RGB")
im.thumbnail((max_side, max_side), Image.LANCZOS)
buf = io.BytesIO()
im.save(buf, format="PNG")
session = new_session(model)
out = remove(buf.getvalue(), session=session)
with open(dst, "wb") as f:
    f.write(out)
print("wrote", dst, len(out), "bytes")
