"""Small CPU-only feature extraction, with no learned model downloads."""
import hashlib
import re
import numpy as np
from PIL import Image, ImageOps

STOP = set("a an the i my it is was lost found near at in on of to and this that have had with for item please missing".split())
ALIASES = {"purse":"wallet", "earbuds":"earphones", "smartphone":"phone", "mobile":"phone", "bottles":"bottle", "keys":"key", "controllers":"controller", "bags":"bag", "colour":"color"}

def text_vector(text):
    v = np.zeros(384, dtype=np.float32)
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        if token in STOP: continue
        token = ALIASES.get(token, token)
        idx = int.from_bytes(hashlib.blake2b(token.encode(), digest_size=8).digest(), "big") % len(v)
        v[idx] += 1
    n = np.linalg.norm(v)
    return v / n if n else v

# Equivalent to imagehash.phash's default 32x32 DCT and 8x8 low frequencies.
_DCT = 2 * np.cos(np.pi * np.arange(8)[:, None] * (2*np.arange(32)[None,:]+1)/64)
def image_hash(image):
    gray = ImageOps.exif_transpose(image).convert("L").resize((32,32), Image.Resampling.LANCZOS)
    low = _DCT @ np.asarray(gray, dtype=np.float64) @ _DCT.T
    bits = (low > np.median(low)).ravel()
    return format(int("".join("1" if b else "0" for b in bits), 2), "016x")

def compare_hashes(a,b):
    if not a or not b or len(a)!=16 or len(b)!=16: return None
    try: distance = (int(a,16)^int(b,16)).bit_count()
    except ValueError: return None
    return {"hamming_distance":distance,"similarity":round(1-distance/64,4),"possible_duplicate":distance<=6}

def hash_similarity(a,b):
    result = compare_hashes(a,b)
    # Random unrelated hashes are often around 50% similar; remove that baseline.
    return max(0., 2*result["similarity"]-1) if result else None

def colors(image):
    small = ImageOps.exif_transpose(image).convert("RGB")
    small.thumbnail((96,96))
    quant = small.quantize(colors=5)
    palette = quant.getpalette()
    counts = sorted(quant.getcolors(), reverse=True)
    total = sum(n for n,_ in counts)
    return [{"name":"dominant color", "rgb":palette[i*3:i*3+3], "hex":"#{:02x}{:02x}{:02x}".format(*palette[i*3:i*3+3]), "percentage":round(n/total*100,2)} for n,i in counts]

def color_similarity(a,b):
    if not a or not b: return None
    x=np.asarray([c["rgb"] for c in a],dtype=float); y=np.asarray([c["rgb"] for c in b],dtype=float)
    wa=np.asarray([c["percentage"] for c in a]); wb=np.asarray([c["percentage"] for c in b])
    if not wa.sum() or not wb.sum(): return None
    s=np.exp(-np.linalg.norm(x[:,None,:]-y[None,:,:],axis=2)/85)
    return float(((wa/wa.sum())@s.max(axis=1)+(wb/wb.sum())@s.max(axis=0))/2)

def extract(description,image=None):
    return {"semantic_embedding":None,"clip_text_embedding":None,"image_embedding":None,"colors":colors(image) if image is not None else [],"image_hash":image_hash(image) if image is not None else None,"ocr_text":"","detections":[],"suggested_categories":[]}
