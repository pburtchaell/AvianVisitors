import sys, os
from PIL import Image
import io
from rembg import remove, new_session
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
# Downscale to 1024 max side to keep memory down; Theodore cutouts are similar scale
im.thumbnail((1024, 1024), Image.LANCZOS)
buf = io.BytesIO()
im.save(buf, format="PNG")
session = new_session("u2net")
out = remove(buf.getvalue(), session=session)
with open(dst, "wb") as f:
    f.write(out)
print("wrote", dst, len(out), "bytes")
