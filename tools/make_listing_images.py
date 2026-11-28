# SPDX-FileCopyrightText: 2026 Nebula Computational Design
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Render the extensions.blender.org icon (256x256) and featured image (1920x1080).

Usage (from the add-on folder):
    blender -b --factory-startup --python tools/make_listing_images.py

Output: media/icon.png, media/featured.png
"""

import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "media")

BG = "#14171f"
RING = "#2a2f3b"
NODES = ["#ff7a2f", "#ff9e3d", "#ffc04d", "#ffe066"]  # root -> leaf
ARROW = "#8a93a6"
TITLE = "#f4f5f7"
SUB = "#9aa3b5"
LABEL = "#14171f"

FONT_BOLD = ["/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
             "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
FONT_REG = ["/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"]


# ---------------------------------------------------------------- helpers

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(h):
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


_mats = {}


def mat(color):
    if color in _mats:
        return _mats[color]
    m = bpy.data.materials.new(color)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_rgba(color)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    _mats[color] = m
    return m


def poly(name, pts, z, color):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    me.materials.append(mat(color))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def disc(name, cx, cy, r, z, color, n=128):
    pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return poly(name, pts, z, color)


def rounded_rect(name, cx, cy, w, h, r, z, color, n=16):
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + qx * (w / 2 - r), cy + qy * (h / 2 - r)
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return poly(name, pts, z, color)


def arrow(name, p0, p1, gap, z, color, width, head):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    sx, sy = p0[0] + ux * gap, p0[1] + uy * gap
    ex, ey = p1[0] - ux * gap, p1[1] - uy * gap
    bx, by = ex - ux * head, ey - uy * head
    w = width / 2
    poly(name + "_shaft", [(sx + nx * w, sy + ny * w), (bx + nx * w, by + ny * w),
                           (bx - nx * w, by - ny * w), (sx - nx * w, sy - ny * w)], z, color)
    hw = head * 0.62
    poly(name + "_head", [(ex, ey), (bx - nx * hw, by - ny * hw), (bx + nx * hw, by + ny * hw)], z, color)


def load_font(paths):
    for p in paths:
        if os.path.exists(p):
            return bpy.data.fonts.load(p)
    return None  # Blender's built-in font


def text(name, body, x, y, size, z, color, font=None, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    if font:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    ob.location = (x, y, z)
    ob.data.materials.append(mat(color))
    bpy.context.collection.objects.link(ob)
    return ob


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    return sc


def camera(sc, width_units, res_x, res_y):
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = width_units
    ob = bpy.data.objects.new("cam", cam)
    ob.location = (0, 0, 10)
    bpy.context.collection.objects.link(ob)
    sc.camera = ob
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100


def chain(points, radius, ring, arrow_w, arrow_head, labels=None, font=None):
    for i, (x, y) in enumerate(points):
        r = radius * (1.12 if i == 0 else 1.0)  # root slightly bigger
        disc(f"ring{i}", x, y, r + ring, 0.1, RING)
        disc(f"node{i}", x, y, r, 0.2, NODES[i % len(NODES)])
        if labels:
            text(f"lbl{i}", labels[i], x, y - r * 0.04, r * 1.05, 0.3, LABEL, font)
    # Arrows run parent -> child and stop just outside the child's ring.
    for i in range(len(points) - 1):
        arrow(f"arr{i}", points[i], points[i + 1], radius + ring + 0.06, 0.05, ARROW, arrow_w, arrow_head)


def render(sc, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("written:", path)


# ---------------------------------------------------------------- icon 256x256

def make_icon():
    sc = reset_scene()
    camera(sc, 10, 256, 256)
    sc.render.film_transparent = True
    rounded_rect("bg", 0, 0, 10, 10, 2.2, -1, BG)
    # Three nodes in a zig-zag: still readable at small sizes.
    pts = [(-3.0, -1.0), (0.0, 1.0), (3.0, -1.0)]
    chain(pts, radius=0.95, ring=0.2, arrow_w=0.3, arrow_head=0.55)
    render(sc, os.path.join(OUT, "icon.png"))


# ---------------------------------------------------------------- featured 1920x1080

def make_featured():
    sc = reset_scene()
    camera(sc, 19.2, 1920, 1080)
    poly("bg", [(-10, -6), (10, -6), (10, 6), (-10, 6)], -1, BG)
    bold, reg = load_font(FONT_BOLD), load_font(FONT_REG)

    text("title", "Chain Parent", 0, 3.35, 1.45, 0.3, TITLE, bold)
    text("sub", "Parent selected objects in a chain, in one step", 0, 2.1, 0.55, 0.3, SUB, reg)

    pts = [(-6.0, -1.0), (-2.0, -0.1), (2.0, -1.0), (6.0, -0.1)]
    chain(pts, radius=1.05, ring=0.16, arrow_w=0.14, arrow_head=0.42,
          labels=["A", "B", "C", "D"], font=bold)

    text("hint", "Ctrl+Alt+P   ·   Object › Parent › Chain Parent", 0, -3.75, 0.46, 0.3, SUB, reg)
    render(sc, os.path.join(OUT, "featured.png"))


make_icon()
make_featured()
