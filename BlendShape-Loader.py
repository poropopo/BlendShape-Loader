import bpy
import json
import os
from bpy.props import StringProperty
from bpy.types import Panel, Operator
from bpy_extras.io_utils import ImportHelper

bl_info = {
    "name": "BlendShape Loader",
    "author": "poropopo",
    "version": (1, 0, 0),
    "blender": (2, 80, 0),
    "location": "View3D > Sidebar > BlendShape Tab",
    "description": "Apply BlendShape values exported from Unity to Blender",
    "category": "Import-Export",
    "doc_url": "",
    "tracker_url": "",
}

def load_multi_mesh_blendshape_data(filepath):
    """Load data from JSON file for multiple meshes"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"File loading error: {e}")
        return None

def load_blendshape_data_from_clipboard():
    """Load JSON data from clipboard"""
    try:
        clipboard_text = bpy.context.window_manager.clipboard
        if not clipboard_text.strip():
            print("Clipboard is empty")
            return None
        
        data = json.loads(clipboard_text)
        return data
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        return None
    except Exception as e:
        print(f"Clipboard loading error: {e}")
        return None

def find_object_by_name_or_path(object_name, object_path=None):
    """Find object by name or hierarchy path"""
    if object_name in bpy.data.objects:
        return bpy.data.objects[object_name]
    
    if object_path:
        path_parts = object_path.split('/')
        target_name = path_parts[-1]
        
        for obj in bpy.data.objects:
            if obj.name == target_name:
                current_path = get_object_hierarchy_path(obj)
                if current_path.endswith(object_path):
                    return obj
    
    return None

def get_object_hierarchy_path(obj):
    """Get object hierarchy path"""
    path = obj.name
    parent = obj.parent
    
    while parent:
        path = parent.name + "/" + path
        parent = parent.parent
    
    return path

def apply_multi_mesh_shape_keys(data):
    """Apply shape key values for multiple meshes (selected meshes only)"""
    if 'meshDataList' not in data:
        print("Invalid data format")
        return False
    
    selected_mesh_objects = [obj for obj in bpy.context.selected_objects if obj.type == 'MESH']
    
    if not selected_mesh_objects:
        print("❌ No mesh objects selected")
        return False
    
    selected_names = [obj.name for obj in selected_mesh_objects]
    print(f"Selected meshes: {', '.join(selected_names)}")
    
    total_applied = 0
    successful_meshes = 0
    
    print(f"Root object: {data.get('rootObjectName', 'Unknown')}")
    print(f"Target mesh count: {len(data['meshDataList'])}")
    print("-" * 50)
    
    for mesh_data in data['meshDataList']:
        object_name = mesh_data.get('objectName', '')
        object_path = mesh_data.get('objectPath', '')
        
        if not object_name:
            print("  ❌ Invalid object name")
            continue
        
        print(f"Processing: {object_name} (Path: {object_path})")
        
        target_object = find_object_by_name_or_path(object_name, object_path)
        
        if target_object is None:
            print(f"  ❌ Object not found: {object_name}")
            continue
        
        if target_object.type != 'MESH':
            print(f"  ❌ Not a mesh object: {object_name}")
            continue
        
        if target_object not in selected_mesh_objects:
            print(f"  ⏭️ Skipped (not selected): {object_name}")
            continue
        
        if not target_object.data.shape_keys:
            print(f"  ❌ No shape keys found: {object_name}")
            continue
        
        shape_keys = target_object.data.shape_keys.key_blocks
        mesh_applied = 0
        
        blend_shapes = mesh_data.get('blendShapes', [])
        for blend_shape in blend_shapes:
            shape_name = blend_shape.get('name', '')
            weight_value = blend_shape.get('weight', 0)
            
            if not shape_name:
                continue
            
            try:
                weight = float(weight_value) / 100.0
                weight = max(0.0, min(1.0, weight))
            except (ValueError, TypeError):
                print(f"    ❌ Invalid weight value: {shape_name} = {weight_value}")
                continue
            
            if shape_name in shape_keys:
                shape_keys[shape_name].value = weight
                mesh_applied += 1
                print(f"    ✅ {shape_name} = {weight:.3f}")
            else:
                print(f"    ❌ Shape key not found: {shape_name}")
        
        total_applied += mesh_applied
        if mesh_applied > 0:
            successful_meshes += 1
        
        print(f"  Applied: {mesh_applied} shape keys")
        print()
    
    print("-" * 50)
    print(f"✅ Processing completed")
    print(f"Successful meshes: {successful_meshes}/{len(data['meshDataList'])}")
    print(f"Total applied shape keys: {total_applied}")
    
    return successful_meshes > 0
class BLENDSHAPE_OT_load_json(Operator, ImportHelper):
    """Load BlendShape JSON file"""
    bl_idname = "blendshape.load_json"
    bl_label = "Select JSON File"
    bl_description = "Load BlendShape JSON file exported from Unity"
    bl_options = {'REGISTER', 'UNDO'}
    
    filename_ext = ".json"
    filter_glob: StringProperty(
        default="*.json",
        options={'HIDDEN'},
        maxlen=255,
    )
    
    def execute(self, context):
        filepath = self.filepath
        
        if not os.path.isfile(filepath):
            self.report({'ERROR'}, "File not found")
            return {'CANCELLED'}
        
        data = load_multi_mesh_blendshape_data(filepath)
        if not data:
            self.report({'ERROR'}, "Failed to load JSON file")
            return {'CANCELLED'}
        
        selected_mesh_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        if not selected_mesh_objects:
            self.report({'ERROR'}, "Please select mesh objects")
            return {'CANCELLED'}
        
        success = apply_multi_mesh_shape_keys(data)
        
        if success:
            context.scene.blendshape_last_json = filepath
            context.scene.blendshape_from_clipboard = False
            selected_names = [obj.name for obj in selected_mesh_objects]
            self.report({'INFO'}, f"Shape keys applied successfully ({len(selected_names)} meshes): {os.path.basename(filepath)}")
            return {'FINISHED'}
        else:
            self.report({'WARNING'}, "Failed to apply shape keys")
            return {'CANCELLED'}

class BLENDSHAPE_OT_load_clipboard(Operator):
    """Load BlendShape JSON data from clipboard"""
    bl_idname = "blendshape.load_clipboard"
    bl_label = "Load from Clipboard"
    bl_description = "Load BlendShape JSON data from clipboard"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        selected_mesh_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        if not selected_mesh_objects:
            self.report({'ERROR'}, "Please select mesh objects")
            return {'CANCELLED'}
        
        data = load_blendshape_data_from_clipboard()
        if not data:
            self.report({'ERROR'}, "Failed to load JSON data from clipboard")
            return {'CANCELLED'}
        
        success = apply_multi_mesh_shape_keys(data)
        
        if success:
            context.scene.blendshape_last_json = ""
            context.scene.blendshape_from_clipboard = True
            selected_names = [obj.name for obj in selected_mesh_objects]
            self.report({'INFO'}, f"Shape keys applied from clipboard successfully ({len(selected_names)} meshes)")
            return {'FINISHED'}
        else:
            self.report({'WARNING'}, "Failed to apply shape keys")
            return {'CANCELLED'}

class BLENDSHAPE_OT_reload(Operator):
    """Reload the last loaded JSON file"""
    bl_idname = "blendshape.reload"
    bl_label = "Reload"
    bl_description = "Reload the last loaded JSON file"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        selected_mesh_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        if not selected_mesh_objects:
            self.report({'ERROR'}, "Please select mesh objects")
            return {'CANCELLED'}
        
        last_json = context.scene.blendshape_last_json
        if not last_json or not os.path.exists(last_json):
            self.report({'ERROR'}, "File to reload not found")
            return {'CANCELLED'}
        
        data = load_multi_mesh_blendshape_data(last_json)
        if not data:
            self.report({'ERROR'}, "Failed to load JSON file")
            return {'CANCELLED'}
        
        success = apply_multi_mesh_shape_keys(data)
        
        if success:
            selected_names = [obj.name for obj in selected_mesh_objects]
            self.report({'INFO'}, f"Shape keys reapplied successfully ({len(selected_names)} meshes)")
            return {'FINISHED'}
        else:
            self.report({'WARNING'}, "Failed to apply shape keys")
            return {'CANCELLED'}

class BLENDSHAPE_OT_reset(Operator):
    """Reset all shape keys"""
    bl_idname = "blendshape.reset"
    bl_label = "Reset"
    bl_description = "Reset all shape keys of selected mesh objects to 0"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        selected_mesh_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        
        if not selected_mesh_objects:
            self.report({'ERROR'}, "Please select mesh objects")
            return {'CANCELLED'}
        
        reset_count = 0
        processed_meshes = 0
        
        for obj in selected_mesh_objects:
            if obj.data.shape_keys:
                mesh_reset_count = 0
                for key_block in obj.data.shape_keys.key_blocks:
                    if key_block.name != "Basis":
                        key_block.value = 0.0
                        reset_count += 1
                        mesh_reset_count += 1
                
                if mesh_reset_count > 0:
                    processed_meshes += 1
                    print(f"Reset {mesh_reset_count} shape keys in {obj.name}")
        
        if reset_count > 0:
            self.report({'INFO'}, f"Reset {reset_count} shape keys in {processed_meshes} meshes")
        else:
            self.report({'INFO'}, "No shape keys found to reset in selected meshes")
        
        return {'FINISHED'}

# UI Panel
class BLENDSHAPE_PT_main_panel(Panel):
    """Main panel for BlendShape Loader"""
    bl_label = "BlendShape Loader"
    bl_idname = "BLENDSHAPE_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'BlendShape'
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        box = layout.box()
        box.label(text="📖 Usage:", icon='INFO')
        box.label(text="1. Export blend shape values as JSON from Unity")
        box.label(text="2. Import mesh in Blender")
        box.label(text="3. Select target mesh in outliner")
        box.label(text="4. Load from file or clipboard")
        
        box = layout.box()
        box.label(text="📁 File Loading:", icon='FILE_FOLDER')
        box.operator("blendshape.load_json", text="Select JSON File", icon='FILE_FOLDER')
        
        if hasattr(scene, 'blendshape_from_clipboard') and not scene.blendshape_from_clipboard:
            if hasattr(scene, 'blendshape_last_json') and scene.blendshape_last_json:
                box.operator("blendshape.reload", text="Reload", icon='FILE_REFRESH')
        
        box = layout.box()
        box.label(text="📋 Clipboard Loading:", icon='COPYDOWN')
        box.operator("blendshape.load_clipboard", text="Load from Clipboard", icon='COPYDOWN')
        box.label(text="• Copy JSON from Unity and use")
        box.label(text="• Reload function unavailable")
        
        layout.separator()
        layout.operator("blendshape.reset", text="Reset Shape Keys", icon='LOOP_BACK')
        
        if hasattr(scene, 'blendshape_last_json') and scene.blendshape_last_json:
            layout.separator()
            layout.label(text=f"Last loaded: {os.path.basename(scene.blendshape_last_json)}")
        elif hasattr(scene, 'blendshape_from_clipboard') and scene.blendshape_from_clipboard:
            layout.separator()
            layout.label(text="Last loaded: Clipboard")

# Property definitions
def init_properties():
    """Initialize scene properties"""
    from bpy.props import BoolProperty
    
    bpy.types.Scene.blendshape_last_json = StringProperty(
        name="Last JSON File",
        description="Path of the last loaded JSON file",
        default="",
        subtype='FILE_PATH'
    )
    
    bpy.types.Scene.blendshape_from_clipboard = BoolProperty(
        name="From Clipboard",
        description="Whether the last load was from clipboard",
        default=False
    )

def clear_properties():
    """Clear scene properties"""
    try:
        del bpy.types.Scene.blendshape_last_json
    except AttributeError:
        pass  # Ignore if property doesn't exist
    
    try:
        del bpy.types.Scene.blendshape_from_clipboard
    except AttributeError:
        pass  # Ignore if property doesn't exist

# Classes to register
classes = [
    BLENDSHAPE_OT_load_json,
    BLENDSHAPE_OT_load_clipboard,
    BLENDSHAPE_OT_reload,
    BLENDSHAPE_OT_reset,
    BLENDSHAPE_PT_main_panel,
]

def register():
    """Register the add-on"""
    try:
        for cls in classes:
            bpy.utils.register_class(cls)
        init_properties()
        print("BlendShape Loader add-on registered successfully")
    except Exception as e:
        print(f"Failed to register add-on: {e}")

def unregister():
    """Unregister the add-on"""
    try:
        clear_properties()
        for cls in reversed(classes):
            bpy.utils.unregister_class(cls)
        print("BlendShape Loader add-on unregistered successfully")
    except Exception as e:
        print(f"Failed to unregister add-on: {e}")

if __name__ == "__main__":
    register()
