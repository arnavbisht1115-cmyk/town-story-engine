#!/usr/bin/env python3
"""Build project-local, restyled copies of the Shadow Rule cast.

The bundled engine assets are left untouched. Custom copies are created under
assets/avatars_classic/*_custom and referenced by the Shadow Rule plan.
"""
from __future__ import annotations
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
AVATARS = ROOT / "assets" / "avatars_classic"


def clone_avatar(source: str, target: str):
    src = AVATARS / source
    dst = AVATARS / target
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    path = dst / "avatar.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["name"] = target
    path.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    return dst, data


def recolor_hsv(path: Path, mask_fn, hue=None, saturation=None, value_fn=None):
    im = Image.open(path).convert("RGBA")
    alpha = im.getchannel("A")
    hsv = np.array(im.convert("RGB").convert("HSV"), dtype=np.uint8)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    mask = mask_fn(h, s, v)
    if hue is not None:
        h[mask] = hue
    if saturation is not None:
        s[mask] = saturation
    if value_fn is not None:
        v[mask] = np.clip(value_fn(v[mask]), 0, 255).astype(np.uint8)
    out = Image.fromarray(hsv, mode="HSV").convert("RGBA")
    out.putalpha(alpha)
    out.save(path)


def front_rect(part, size):
    """UV rectangle of the first (front) quad, converted to image pixels."""
    w, h = size
    pts = [(u * w, (1.0 - v) * h) for u, v in part["uvs"][:4]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))


def heart(draw, cx, cy, r, fill, outline=None):
    # Compact pixel-art heart that stays crisp on the R6 texture.
    pts = [
        (cx, cy + r),
        (cx - 2*r, cy - r//2),
        (cx - 2*r, cy - r),
        (cx - r, cy - 2*r),
        (cx, cy - r),
        (cx + r, cy - 2*r),
        (cx + 2*r, cy - r),
        (cx + 2*r, cy - r//2),
    ]
    draw.polygon(pts, fill=fill, outline=outline)


def kai():
    dst, data = clone_avatar("kai", "kai_custom")
    body = dst / "body.png"
    # Replace the golden hoodie fabric with deep charcoal while retaining its
    # original folds, stitching and zipper detail.
    recolor_hsv(
        body,
        lambda h, s, v: (h >= 15) & (h <= 55) & (s > 65) & (v > 55),
        hue=0, saturation=18,
        value_fn=lambda v: 22 + v.astype(np.float32) * 0.22,
    )
    # Match Kai's fair skin from the approved reference while preserving facial detail.
    for skin_path in (body, dst / "face.png"):
        recolor_hsv(
            skin_path,
            lambda h, sat, v: (h >= 8) & (h <= 30) & (sat > 55) & (v > 35),
            hue=20, saturation=95,
            value_fn=lambda v: 35 + v.astype(np.float32) * 1.38,
        )
    im = Image.open(body).convert("RGBA")
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = front_rect(data["parts"]["Torso"], im.size)
    cyan = (0, 205, 245, 255)
    # Cyan piping and the small chest mark echo Kai's approved black/cyan hoodie.
    inset = max(7, (x1 - x0) // 16)
    d.line([(x0 + inset, y0 + 12), (x0 + inset, y1 - 12)], fill=cyan, width=7)
    d.line([(x1 - inset, y0 + 12), (x1 - inset, y1 - 12)], fill=cyan, width=7)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(28, (x1-x0)//4))
    except OSError:
        font = ImageFont.load_default()
    d.text((x0 + (x1-x0)//2, y0 + (y1-y0)//3), "B", font=font, fill=cyan, anchor="mm",
           stroke_width=1, stroke_fill=(0, 80, 130, 255))
    im.save(body)


def steve():
    dst, data = clone_avatar("jax", "steve_custom")
    # Jax already has the bright blue hoodie and dark pants; deepen the light
    # blond hair into Steve's messy brown hair without changing the mesh.
    for acc in data.get("accessories", []):
        tex = dst / acc["texture"]
        if tex.exists():
            im = Image.open(tex).convert("RGBA")
            alpha = im.getchannel("A")
            gray = ImageOps.grayscale(im.convert("RGB"))
            hair = ImageOps.colorize(gray, black="#21130F", white="#765039").convert("RGBA")
            hair.putalpha(alpha)
            hair.save(tex)


def mira():
    dst, data = clone_avatar("nora", "mira_custom")
    body = dst / "body.png"
    # Nora supplies Mira's long brown hair and face. Re-colour the purple top
    # to white and the denim lower half to pink, preserving fabric shading.
    recolor_hsv(
        body,
        lambda h, s, v: (h >= 165) & (h <= 220) & (s > 35) & (v > 65),
        hue=0, saturation=12,
        value_fn=lambda v: 185 + v.astype(np.float32) * 0.24,
    )
    recolor_hsv(
        body,
        lambda h, s, v: (h >= 135) & (h <= 175) & (s > 45) & (v > 55),
        hue=245, saturation=105,
        value_fn=lambda v: 105 + v.astype(np.float32) * 0.48,
    )
    im = Image.open(body).convert("RGBA")
    d = ImageDraw.Draw(im)
    torso = front_rect(data["parts"]["Torso"], im.size)
    x0, y0, x1, y1 = torso
    # Blue heart pendant and a fine chain on the front of the white top.
    cx = (x0 + x1) // 2
    pendant_y = y0 + (y1-y0)//2
    heart(d, cx, pendant_y, max(9, (x1-x0)//18), (35, 145, 245, 255), (15, 70, 150, 255))
    d.line([(cx, y0 + 8), (cx, pendant_y - 16)], fill=(180, 205, 225, 255), width=4)
    # Larger white heart details on the pink lower garment.
    for part_name in ("Left Leg", "Right Leg"):
        rect = front_rect(data["parts"][part_name], im.size)
        lx0, ly0, lx1, ly1 = rect
        for frac in (0.30, 0.70):
            heart(d, int(lx0 + (lx1-lx0)*frac), (ly0+ly1)//2, max(8, (lx1-lx0)//12),
                  (255, 245, 250, 255), (220, 90, 150, 255))
    im.save(body)

    # Add a small pink bow at the top-centre UV area of Nora's hair accessory.
    for acc in data.get("accessories", []):
        tex = dst / acc["texture"]
        if not tex.exists() or not acc.get("uvs") or not acc.get("verts"):
            continue
        verts, uvs = acc["verts"], acc["uvs"]
        # Aim at the upper-front hair surface, not the back of the head.
        ids = [i for i, vert in enumerate(verts) if vert[1] > 0.8 and vert[2] > 0.2]
        if not ids:
            continue
        u = sum(uvs[i][0] for i in ids) / len(ids)
        v = sum(uvs[i][1] for i in ids) / len(ids)
        hair = Image.open(tex).convert("RGBA")
        bx, by = int(u * hair.width), int((1.0-v) * hair.height)
        bd = ImageDraw.Draw(hair)
        pink = (255, 105, 175, 255)
        dark = (150, 45, 105, 255)
        r = max(14, hair.width // 22)
        bd.ellipse((bx-2*r, by-r, bx, by+r), fill=pink, outline=dark, width=3)
        bd.ellipse((bx, by-r, bx+2*r, by+r), fill=pink, outline=dark, width=3)
        bd.ellipse((bx-r//2, by-r//2, bx+r//2, by+r//2), fill=(255, 190, 220, 255), outline=dark, width=2)
        hair.save(tex)
        break


if __name__ == "__main__":
    kai()
    steve()
    mira()
    print("Created kai_custom, steve_custom and mira_custom from bundled assets.")
