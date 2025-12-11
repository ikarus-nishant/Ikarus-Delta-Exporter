bl_info = {
    "name": "Ikarus Delta Exporter",
    "author": "Nishant",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Life_Saver",
    "description": "Renames meshes/materials and batch exports GLBs",
    "warning": "",
    "doc_url": "",
    "category": "Import-Export",
}

import bpy
import os

# ==============================================================================
# 1. THE RENAMER OPERATOR
# ==============================================================================
class OBJECT_OT_rename_data_to_match(bpy.types.Operator):
    """Renames Mesh and Materials to match Object Name"""
    bl_idname = "object.rename_data_match"
    bl_label = "Sync Names to Object"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        count = 0
        for obj in context.selected_objects:
            # Rename Mesh Data
            if obj.type == 'MESH' and obj.data:
                obj.data.name = obj.name
                count += 1
                
            # Rename Materials
            if obj.material_slots:
                for i, slot in enumerate(obj.material_slots):
                    if slot.material:
                        # Single material: Name_Mat
                        # Multiple materials: Name_Mat_01, Name_Mat_02
                        if len(obj.material_slots) == 1:
                            slot.material.name = f"{obj.name}_Mat"
                        else:
                            slot.material.name = f"{obj.name}_Mat_{i+1:02d}"
                            
        self.report({'INFO'}, f"Renamed data for {count} objects.")
        return {'FINISHED'}


# ==============================================================================
# 2. THE BATCH EXPORTER OPERATOR
# ==============================================================================
class EXPORT_OT_batch_gltf(bpy.types.Operator):
    """Exports all meshes as individual GLB files to //exports"""
    bl_idname = "export.batch_gltf_scene"
    bl_label = "Batch Export GLBs"
    bl_options = {'REGISTER'}

    def execute(self, context):
        # 1. Check if file is saved
        if not bpy.data.is_saved:
            self.report({'ERROR'}, "Please save your .blend file first to establish an export path!")
            return {'CANCELLED'}

        # 2. Set export folder
        export_path = os.path.join(bpy.path.abspath("//"), "exports")
        os.makedirs(export_path, exist_ok=True)

        # 3. Store selection state
        original_active = context.view_layer.objects.active
        original_selected = context.selected_objects

        # 4. Deselect everything
        bpy.ops.object.select_all(action='DESELECT')

        exported_count = 0

        # 5. Loop through ALL mesh objects
        for obj in bpy.data.objects:
            if obj.type == 'MESH':
                # Select only current object
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                context.view_layer.objects.active = obj

                # Define file path
                filename = f"{obj.name}.glb"
                file_path = os.path.join(export_path, filename)

                # Export
                bpy.ops.export_scene.gltf(
                    filepath=file_path,
                    use_selection=True,
                    export_format='GLB',
                    export_apply=True,
                    
                    # Compression
                    export_draco_mesh_compression_enable=True,
                    export_draco_mesh_compression_level=6,
                    
                    # Images
                    export_image_format='JPEG',
                    export_jpeg_quality=90,
                    
                    # Mesh Data
                    export_tangents=True,
                    export_normals=True
                )
                print(f"Exported: {filename}")
                exported_count += 1

        # 6. Restore original selection
        if original_selected:
            bpy.ops.object.select_all(action='DESELECT')
            for obj in original_selected:
                obj.select_set(True)
            context.view_layer.objects.active = original_active

        self.report({'INFO'}, f"✅ Export complete! {exported_count} files created in /exports")
        return {'FINISHED'}


# ==============================================================================
# 3. THE UI PANEL
# ==============================================================================
class VIEW3D_PT_Life_Saver_panel(bpy.types.Panel):
    """Creates a Panel in the View3D Sidebar"""
    bl_label = "Cleanup & Export"
    bl_idname = "VIEW3D_PT_Life_Saver_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Life_Saver' 

    def draw(self, context):
        layout = self.layout
        
        # Section 1: Naming
        box = layout.box()
        box.label(text="Step 1: Cleanup", icon="OUTLINER_DATA_MESH")
        row = box.row()
        row.scale_y = 1.2
        row.operator("object.rename_data_match", text="Sync Names")

        layout.separator()

        # Section 2: Exporting
        box = layout.box()
        box.label(text="Step 2: Export", icon="EXPORT")
        row = box.row()
        row.scale_y = 1.5
        row.operator("export.batch_gltf_scene", text="Batch Export All")


# ==============================================================================
# 4. REGISTRATION
# ==============================================================================
classes = (
    OBJECT_OT_rename_data_to_match,
    EXPORT_OT_batch_gltf,
    VIEW3D_PT_Life_Saver_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()