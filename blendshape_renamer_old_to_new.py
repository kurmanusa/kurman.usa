bl_info = {
    "name": "iClone Blendshape Renamer (Old → New)",
    "author": "Kurman + ChatGPT",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "Properties > Object Data > Shape Keys",
    "description": "Rename old iClone blendshape names to new profile names",
    "category": "Object",
}

import bpy

# ------------------ МАППИНГ СТАРОЕ → НОВОЕ ------------------

OLD_TO_NEW = {
    # ---------- VISEMES ----------
    "Ah":         "V_Open",
    "EE":         "V_Wide",
    "Oh":         "V_Tight_O",
    "F_V":        "V_Dental_Lip",
    "S_Z":        "V_Affricate",
    "B_M_P":      "V_Explosive",
    "Er":         "V_Tight",
    "W_OO":       "V_Lip_Open",
    # Остальные viseme не трогаем

    # ---------- BROWS ----------
    "Brow_Raise_Inner_Left":   "Brow_Raise_Inner_L",
    "Brow_Raise_Inner_Right":  "Brow_Raise_Inner_R",
    "Brow_Raise_Outer_Left":   "Brow_Raise_Outer_L",
    "Brow_Raise_Outer_Right":  "Brow_Raise_Outer_R",
    "Brow_Drop_Left":          "Brow_Drop_L",
    "Brow_Drop_Right":         "Brow_Drop_R",

    # ---------- EYES ----------
    "Eye_Blink_L":   "Eye_Blink_L",
    "Eye_Blink_R":   "Eye_Blink_R",
    "Eye_Wide_L":    "Eye_Wide_L",
    "Eye_Wide_R":    "Eye_Wide_R",
    "Eye_Squint_L":  "Eye_Squint_L",
    "Eye_Squint_R":  "Eye_Squint_R",
    # "Eyes_Blink" пропускаем

    # ---------- NOSE ----------
    "Nose_Scrunch":        "Nose_Crease_L",
    "Nose_Flanks_Raise":   "Nose_Nostril_Raise_L",
    "Nose_Flank_Raise_L":  "Nose_Nostril_Raise_L",
    "Nose_Flank_Raise_R":  "Nose_Nostril_Raise_R",
    "Nose_Nostrils_Flare": "Nose_Nostril_Dilate_L",

    # ---------- CHEEKS ----------
    "Cheek_Raise_L":   "Cheek_Raise_L",
    "Cheek_Raise_R":   "Cheek_Raise_R",
    "Cheeks_Suck":     "Cheek_Suck_L",
    "Cheek_Blow_L":    "Cheek_Puff_L",
    "Cheek_Blow_R":    "Cheek_Puff_R",

    # ---------- MOUTH ----------
    "Mouth_Smile_L":   "Mouth_Smile_L",
    "Mouth_Smile_R":   "Mouth_Smile_R",
    "Mouth_Frown_L":   "Mouth_Frown_L",
    "Mouth_Frown_R":   "Mouth_Frown_R",
    "Mouth_Dimple_L":  "Mouth_Dimple_L",
    "Mouth_Dimple_R":  "Mouth_Dimple_R",

    "Mouth_Smile":     "Mouth_Smile_L",
    "Mouth_Frown":     "Mouth_Frown_L",

    "Mouth_Blow":          "Mouth_Blow_L",
    "Mouth_Pucker":        "Mouth_Pucker_Up_L",
    "Mouth_Pucker_Open":   "Mouth_Pucker_Down_L",
    "Mouth_Widen":         "Mouth_Stretch_L",
    "Mouth_Widen_Sides":   "Mouth_Stretch_R",
    "Mouth_Lips_Tight":    "Mouth_Tighten_L",
    "Mouth_Lips_Part":     "V_Lip_Open",

    "Mouth_Bottom_Lip_Down":   "Mouth_Down_Lower_L",
    "Mouth_Top_Lip_Up":        "Mouth_Up_Upper_L",

    "Mouth_Down":   "Mouth_Down",
    "Mouth_Up":     "Mouth_Up",
    "Mouth_L":      "Mouth_L",
    "Mouth_R":      "Mouth_R",

    "Mouth_Bottom_Lip_Bite": "Mouth_Contract",
    "Mouth_Open":            "Jaw_Open",
}

# ------------------ ВСПОМОГАТЕЛЬНОЕ ------------------

def get_active_mesh_with_keys(context):
    obj = context.object
    if not obj or obj.type != 'MESH':
        return None
    sk = getattr(obj.data, "shape_keys", None)
    if not sk or not sk.key_blocks:
        return None
    return obj

# ------------------ ОПЕРАТОР ------------------

class ICLONE_OT_rename_old_to_new(bpy.types.Operator):
    bl_idname = "iclone.rename_old_to_new"
    bl_label = "Rename Old → New"
    bl_description = "Rename old iClone blendshape names to new profile names"
    bl_options = {'UNDO'}

    def execute(self, context):
        obj = get_active_mesh_with_keys(context)
        if obj is None:
            self.report({'ERROR'}, "Select mesh with shape keys.")
            return {'CANCELLED'}

        dry = context.scene.iclone_renamer_dry_run
        sk = obj.data.shape_keys
        blocks = sk.key_blocks

        used_targets = set()
        renamed = []
        skipped_taken = []
        skipped_no_map = []

        for kb in blocks:
            old = kb.name
            if old not in OLD_TO_NEW:
                skipped_no_map.append(old)
                continue

            new = OLD_TO_NEW[old]
            if new in used_targets:
                skipped_taken.append((old, new))
                continue

            if dry:
                print(f"DRY: {old} -> {new}")
            else:
                kb.name = new
                print(f"RENAME: {old} -> {new}")

            used_targets.add(new)
            renamed.append((old, new))

        print("=== iClone Renamer ===")
        print(f"Object: {obj.name}")
        print(f"Dry run: {dry}")
        print(f"Renamed: {len(renamed)}")
        print(f"Skipped (target already used): {len(skipped_taken)}")
        print(f"Skipped (no mapping): {len(set(skipped_no_map) - set(OLD_TO_NEW.keys()))}")

        return {'FINISHED'}

# ------------------ ПАНЕЛЬ ------------------

class ICLONE_PT_renamer_panel(bpy.types.Panel):
    bl_label = "iClone Blendshape Renamer"
    bl_idname = "ICLONE_PT_renamer_panel"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "data"  # Object Data (mesh tab)

    @classmethod
    def poll(cls, context):
        return get_active_mesh_with_keys(context) is not None

    def draw(self, context):
        layout = self.layout
        layout.prop(context.scene, "iclone_renamer_dry_run", text="Dry run (log only)")
        layout.operator("iclone.rename_old_to_new", icon="OUTLINER_DATA_MESH")

# ------------------ РЕГИСТРАЦИЯ ------------------

classes = (
    ICLONE_OT_rename_old_to_new,
    ICLONE_PT_renamer_panel,
)

def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.iclone_renamer_dry_run = bpy.props.BoolProperty(
        name="Dry run",
        description="Only print what would be renamed",
        default=True,
    )

def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    del bpy.types.Scene.iclone_renamer_dry_run

if __name__ == "__main__":
    register()
