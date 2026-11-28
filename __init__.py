# SPDX-FileCopyrightText: 2026 Nebula Computational Design
#
# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Chain Parent",
    "author": "Nebula Computational Design <info@nblcd.com>",
    "version": (1, 0, 1),
    "blender": (3, 0, 0),
    "location": "3D Viewport > Object > Parent > Chain Parent (Ctrl+Alt+P)",
    "description": "Parent selected objects in a chain: A -> B -> C -> D",
    "doc_url": "https://www.nblcd.com",
    "tracker_url": "mailto:info@nblcd.com",
    "category": "Object",
}

import bpy
from bpy.props import EnumProperty, BoolProperty


def _ordered(objects, mode, active, reverse):
    objs = list(objects)
    if mode == 'NAME':
        objs.sort(key=lambda o: o.name.lower())
    elif mode in {'X', 'Y', 'Z'}:
        i = "XYZ".index(mode)
        objs.sort(key=lambda o: o.matrix_world.translation[i])
    elif mode == 'NEAREST':
        start = active if active in objs else min(objs, key=lambda o: o.name.lower())
        result = [start]
        rest = [o for o in objs if o is not start]
        while rest:
            last = result[-1].matrix_world.translation
            nxt = min(rest, key=lambda o: (o.matrix_world.translation - last).length)
            result.append(nxt)
            rest.remove(nxt)
        objs = result
    if reverse:
        objs.reverse()
    return objs


class OBJECT_OT_chain_parent(bpy.types.Operator):
    """Parent the selected objects in a chain (each object is the parent of the next one)"""
    bl_idname = "object.chain_parent"
    bl_label = "Chain Parent"
    bl_options = {'REGISTER', 'UNDO'}

    order: EnumProperty(
        name="Order",
        description="How to decide the order of the chain",
        items=[
            ('NEAREST', "Nearest (from Active)", "Start from the active object and always link the closest remaining one"),
            ('NAME', "Name", "Alphabetical order of names (Bone.001, Bone.002, ...)"),
            ('X', "X Axis", "Order by world X position"),
            ('Y', "Y Axis", "Order by world Y position"),
            ('Z', "Z Axis", "Order by world Z position"),
        ],
        default='NEAREST',
    )
    reverse: BoolProperty(
        name="Reverse",
        description="Reverse the chain: the last object becomes the root",
        default=False,
    )
    clear_inverse: BoolProperty(
        name="Clear Parent Inverse",
        description="Store the offset in the local transform instead of the parent inverse matrix",
        default=False,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and len(context.selected_objects) >= 2

    def execute(self, context):
        chain = _ordered(context.selected_objects, self.order, context.active_object, self.reverse)
        in_chain = set(chain)

        # Remember the world matrices before changing anything, so nothing moves.
        world = {o: o.matrix_world.copy() for o in chain}

        # The root keeps its current parent, unless that parent is in the chain (would make a loop).
        root = chain[0]
        if root.parent in in_chain:
            root.parent = None
            root.matrix_parent_inverse.identity()
            root.matrix_basis = world[root]

        for parent, child in zip(chain, chain[1:]):
            p_inv = world[parent].inverted()
            child.parent = parent
            child.parent_type = 'OBJECT'
            if self.clear_inverse:
                child.matrix_parent_inverse.identity()
                child.matrix_basis = p_inv @ world[child]
            else:
                # Same behaviour as Ctrl+P > Object
                child.matrix_parent_inverse = p_inv
                child.matrix_basis = world[child]

        context.view_layer.objects.active = root
        names = " → ".join(o.name for o in chain)
        self.report({'INFO'}, f"Chain: {names}")
        return {'FINISHED'}


def menu_func(self, context):
    self.layout.separator()
    self.layout.operator(OBJECT_OT_chain_parent.bl_idname, icon='LINKED')


addon_keymaps = []


def register():
    bpy.utils.register_class(OBJECT_OT_chain_parent)
    bpy.types.VIEW3D_MT_object_parent.append(menu_func)

    # Dedicated shortcut: Ctrl+Alt+P in Object Mode (free in the default keymap).
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="Object Mode", space_type='EMPTY')
        kmi = km.keymap_items.new(OBJECT_OT_chain_parent.bl_idname, 'P', 'PRESS', ctrl=True, alt=True)
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()

    bpy.types.VIEW3D_MT_object_parent.remove(menu_func)
    bpy.utils.unregister_class(OBJECT_OT_chain_parent)


if __name__ == "__main__":
    register()
