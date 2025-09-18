import bpy
import bmesh
from mathutils import Vector
import os
from . import Diagnoser
from bpy.utils import previews

icons_collection = {}

is_density_too_high = False

current_obj = None


def register_icons():
    # Get the path to the current script
    script_file = os.path.realpath(__file__)
    addon_directory = os.path.dirname(script_file)

    # Define the path to the icons folder
    icons_dir = os.path.join(addon_directory, "icons")
    icons_collection["custom_icons"] = bpy.utils.previews.new()
    icons_collection["custom_icons"].load("red_error", os.path.join(icons_dir, "red_error.png"), 'IMAGE')

def unregister_icons():
    bpy.utils.previews.remove(icons_collection["custom_icons"])
###### Operators ######
class DiagnoserOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.diagnoser_operator"
    bl_label = "Execute Diagnoser"
    def execute(self, context):
        try:
            global current_obj
            current_obj = bpy.context.active_object
        except:
            current_obj = None

        bpy.ops.object.mode_set(mode='OBJECT')

        scene = bpy.context.scene
        if current_obj is None:
            self.report({'ERROR'}, "No object selected")
            scene.object_name = "None"
            scene.basic_vert_count = 0
            scene.split_normal_vert_count = 0
            scene.uv_vert_count = 0
            scene.total_vert_count = 0
            magnitude = 0
            scene.size_magnitude = "0"
            scene.triangle_count = 0
            density = 0
            scene.triangle_density = "0"

            scene.origin_at_bottom = 0
            scene.origin_at_center = 0
            scene.has_ngons = False
            scene.ngon_count = 0
            scene.same_mesh_name = 0
            return {'FINISHED'}

        if current_obj.type != "MESH":
            self.report({'ERROR'}, "Selected object is not a mesh")
            return {'FINISHED'}
        """"""
        info = Diagnoser.diagnose(current_obj)


        #Set the custom properties
        scene.object_name = info.get("object_name")
        scene.basic_vert_count = info.get("basic_vert_count")
        scene.split_normal_vert_count = info.get("split_normal_vert_count")
        scene.uv_vert_count = info.get("uv_vert_count")
        scene.total_vert_count = info.get("total_vert_count")
        magnitude = info.get("size_magnitude")
        scene.size_magnitude = round(magnitude, 2).__str__()
        scene.triangle_count = info.get("triangle_count")
        density = info.get("triangle_density")

        # Handle infinite density case
        if density == float('inf'):
            scene.triangle_density = "∞"
        else:
            scene.triangle_density = round(density, 2).__str__()

        if(info.get("origin_at_bottom")):
            scene.origin_at_bottom = 2
        else:
            scene.origin_at_bottom = 1
        if(info.get("origin_at_center")):

            scene.origin_at_center = 2
        else:
            scene.origin_at_center = 1
        if(info.get("ngons") > 0):
            scene.has_ngons = True
            scene.ngon_count = info.get("ngons")
        else:
            scene.has_ngons = False
            scene.ngon_count = 0

        if(info.get("mesh_have_same_name")):
            scene.same_mesh_name = 2
        else:
            scene.same_mesh_name = 1

        #Logic Checks
        global is_density_too_high
        if density == float('inf') or density > 700:
            is_density_too_high = True

        else:
            is_density_too_high = False

        return {'FINISHED'}

class OriginBottomCenterOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.origin_bottom_center_operator"
    bl_label = "Execute Origin Bottom Center Operator"

    def execute(self, context):
        if current_obj is None:
            self.report({'ERROR'}, "No object selected")
            return {'FINISHED'}

        obj = current_obj
        print(current_obj)
        mesh = obj.data
        bm = bmesh.new()
        bm.from_mesh(mesh)

        # Calculate the bounding box of the object
        bbox_min = [min(v.co[i] for v in bm.verts) for i in range(3)]
        bbox_max = [max(v.co[i] for v in bm.verts) for i in range(3)]

        # Calculate the new origin
        new_origin = Vector([(bbox_max[0] + bbox_min[0]) / 2, (bbox_max[1] + bbox_min[1]) / 2, bbox_min[2]])

        # Move the mesh so the new origin is at the world origin
        for v in bm.verts:
            v.co -= new_origin

        # Update the mesh with the new vertex positions
        bm.to_mesh(mesh)
        bm.free()

        context.scene.origin_at_bottom = 2
        context.scene.origin_at_center = 2

        # Maintain the object's visual position and rotation while updating the origin
        obj.matrix_world.translation += obj.matrix_world.to_3x3() @ new_origin

        return {'FINISHED'}

class NgonOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.ngon_operator"
    bl_label = "Execute Ngon Operator"

    def execute(self, context):
        if current_obj is not None:
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_face_by_sides(number=4, type='GREATER')
        return {'FINISHED'}

class MeshNameOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.mesh_name_operator"
    bl_label = "Execute Mesh Name Operator"
    def execute(self, context):
        if current_obj is not None:
            current_obj.data.name = current_obj.name
            if current_obj.data.name == current_obj.name:
                context.scene.same_mesh_name = 2
            else:
                self.report({'ERROR'}, "Mesh name couldn't be changed")
        return {'FINISHED'}

class ToggleSplitNormalsOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.toggle_split_normals_operator"
    bl_label = "Execute Toggle Split Normals Operator"
    def execute(self, context):
        C = bpy.context
        screenIndex = 0
        for i, a in enumerate(C.screen.areas):
            i, a.type
            if a.type == "VIEW_3D":
                screenIndex = i
                break

        space = C.screen.areas[screenIndex].spaces.active

        print(space)
        if space.overlay.show_split_normals:
            space.overlay.show_split_normals = False
        else:
            space.overlay.show_split_normals = True

        return {'FINISHED'}

class ToggleFaceOrientationOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.toggle_face_orientation_operator"
    bl_label = "Execute Toggle Split Normals Operator"
    def execute(self, context):
        C = bpy.context
        screenIndex = 0
        for i, a in enumerate(C.screen.areas):
            i, a.type
            if a.type == "VIEW_3D":
                screenIndex = i
                break

        space = C.screen.areas[screenIndex].spaces.active

        print(space)
        if space.overlay.show_face_orientation:
            space.overlay.show_face_orientation = False
        else:
            space.overlay.show_face_orientation = True

        return {'FINISHED'}

class ToggleUVCheckerMaterialOperator(bpy.types.Operator):
    bl_idname = "diagnoser_panel.toggle_uv_checker_material_operator"
    bl_label = "Toggle UV Checker Material"
    bl_description = "Toggles the UV checker material for the selected object"
    bl_options = {'REGISTER', 'UNDO'}

    def SaveAndChangeMat(self, context):
        # Get the active object
        obj = context.active_object
        if not obj:
            self.report({'ERROR'}, "No object selected")
            return {'FINISHED'}

        # Get all materials of the selected object
        materials = [slot.material for slot in obj.material_slots]

        # Get or create the default material
        default_material_name = "UV_Checker_Material"
        default_material = bpy.data.materials.get(default_material_name)

        if not default_material:
            default_material = bpy.data.materials.new(name=default_material_name)
            default_material.use_nodes = True
            nodes = default_material.node_tree.nodes
            links = default_material.node_tree.links
            nodes.clear()

            # create a new texture node and set its properties
            tex = nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images.new(name="Color Grid", width=2048, height=2048, alpha=False)
            tex.image.generated_color = (1.0, 1.0, 1.0, 1.0)
            tex.image.generated_type = 'COLOR_GRID'

            # create a new diffuse shader node
            diffuse = nodes.new('ShaderNodeBsdfDiffuse')

            # link the texture node output to the diffuse shader node input
            links.new(tex.outputs[0], diffuse.inputs[0])

            # create a new output node
            output = nodes.new('ShaderNodeOutputMaterial')

            # link the diffuse shader node output to the output node input
            links.new(diffuse.outputs[0], output.inputs[0])

        # Check if there are any changes in the materials
        saved_materials_dict = obj.get("_saved_materials_dict", {})
        saved_materials = []
        saved_material_indices = []
        num_saved_materials = 0
        for i, mat in enumerate(materials):
            if mat is None:
                continue
            is_default = (mat.diffuse_color == default_material.diffuse_color)
            if not is_default:
                saved_materials.append(mat)
                saved_material_indices.append(i)
                num_saved_materials += 1

        saved_materials_dict[obj.name] = {
            "materials": saved_materials,
            "UV_Checker_Material": default_material_name,
            "num_saved_materials": num_saved_materials,
            "saved_material_indices": saved_material_indices,
            "empty_slots_indices": [i for i, mat in enumerate(materials) if mat is None],
        }
        obj["_saved_materials_dict"] = saved_materials_dict

        # Assign the default material to all material slots of the selected object
        for slot in obj.material_slots:
            slot.material = default_material

    def RestoreMat(self, context):
        obj = context.active_object

        saved_materials_dict = obj.get("_saved_materials_dict", {})
        if obj.name not in saved_materials_dict:
            return {'FINISHED'}
        saved_materials = saved_materials_dict[obj.name]["materials"]
        default_material_name = saved_materials_dict[obj.name]["UV_Checker_Material"]
        num_saved_materials = saved_materials_dict[obj.name]["num_saved_materials"]
        empty_slots_indices = saved_materials_dict[obj.name]["empty_slots_indices"]
        saved_material_indices = saved_materials_dict[obj.name]["saved_material_indices"]

        for i, mat in enumerate(saved_materials):
            if mat is not None and mat.name in bpy.data.materials:
                saved_materials[i] = bpy.data.materials[mat.name]

        for i in empty_slots_indices:
            obj.material_slots[i].material = None

        for i, mat in zip(saved_material_indices, saved_materials):
            obj.material_slots[i].material = mat

        # Check if the default material is being used by any other objects
        default_material_in_use = False
        for mat in bpy.data.materials:
            if mat.name == default_material_name:
                for other_obj in bpy.data.objects:
                    if other_obj.type == 'MESH' and other_obj != obj:
                        other_saved_materials_dict = other_obj.get("_saved_materials_dict", {})
                        if obj.name in other_saved_materials_dict:
                            if mat in [mat_slot.material for mat_slot in other_obj.material_slots]:
                                default_material_in_use = True
                                break
                        if default_material_in_use:
                            break
                if default_material_in_use:
                    break



        # Remove the saved materials for the current object from the object's dictionary
        if obj.name in saved_materials_dict:
            del saved_materials_dict[obj.name]["materials"]
            del saved_materials_dict[obj.name]["UV_Checker_Material"]
            del saved_materials_dict[obj.name]["num_saved_materials"]
            if empty_slots_indices:
                saved_materials_dict[obj.name]["empty_slots_indices"] = empty_slots_indices
            obj["_saved_materials_dict"] = saved_materials_dict




    def execute(self, context):
        # Get the active object
        obj = context.active_object

        # Check if the UV checker material is already being used by the object
        uv_checker_material_in_use = False
        for mat_slot in obj.material_slots:
            if mat_slot.material is not None and mat_slot.material.name == "UV_Checker_Material":
                uv_checker_material_in_use = True
                break
        if uv_checker_material_in_use:
            print("Restoring material")
            self.RestoreMat(context)
        else:
            print("Saving and changing material")
            self.SaveAndChangeMat(context)
        return {'FINISHED'}

class ImportHumanoidMesh(bpy.types.Operator):
    bl_idname = "diagnoser_panel.import_humanoid_mesh"
    bl_label = "Import Humanoid Mesh"

    def execute(self, context):
        script_file = os.path.realpath(__file__)
        addon_directory = os.path.dirname(script_file)

        # Define the path to the icons folder
        models_dir = os.path.join(addon_directory, "models")


        # Construct the path to the FBX file
        fbx_path = os.path.join(models_dir, "Humanoid.fbx")

        # Get the current 3D cursor location
        cursor_loc = bpy.context.scene.cursor.location

        # Import the FBX file at the 3D cursor location
        imported_object = bpy.ops.import_scene.fbx(
            filepath=fbx_path
        )
        # Move the imported object to the 3D cursor position
        imported_object = bpy.context.selected_objects[0]
        imported_object.location = bpy.context.scene.cursor.location

        # Apply scale
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        return {'FINISHED'}

######## Tabs ########
class Beemeral_Diagnoser_PT_tab(bpy.types.Panel):
    bl_label = "Beemeral Diagnoser"
    bl_idname = "BEEMERAL_DIAGNOSER_PT_tab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"

    def draw(self, context):
        layout = self.layout
        row = layout.row()
        row.operator("diagnoser_panel.diagnoser_operator", text="Execute Diagnoser")

class Beemeral_Diagnoser_PT_ObjectInfo_subtab(bpy.types.Panel):
    bl_label = "Object Info"
    bl_idname = "BEEMERAL_DIAGNOSER_PT_ObjectInfo_subtab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"
    bl_options = {"DEFAULT_CLOSED"}
    bl_parent_id = "BEEMERAL_DIAGNOSER_PT_tab"

    def draw(self, context):
        layout = self.layout

        # Add rows for the custom properties
        row = layout.row()
        row.label(text="Object Name: " + str(context.scene.object_name), icon = 'MONKEY')
        row = layout.row()
        row.label(text="Basic Vert Count: " + str(context.scene.basic_vert_count), icon='DOT')
        row = layout.row()
        row.label(text="Split Normal Vert Count: " + str(context.scene.split_normal_vert_count), icon='NORMALS_VERTEX_FACE')
        row = layout.row()
        row.label(text="UV Vert Count: " + str(context.scene.uv_vert_count), icon='UV_VERTEXSEL')
        row = layout.row()
        row.label(text="Total Vert Count: " + str(context.scene.total_vert_count), icon='GROUP_VERTEX')
        row = layout.row()
        row.label(text="Size Magnitude: " + str(context.scene.size_magnitude), icon='CON_SIZELIMIT')
        row = layout.row()
        row.label(text="Triangle Count: " + str(context.scene.triangle_count), icon='TRIA_UP')
        row = layout.row()
         # Change appearance of triangle density label if density is too high

        if is_density_too_high:
            row = layout.row()
            row.label(text="Triangle Density: " + str(context.scene.triangle_density), icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
        else:
            row = layout.row()
            row.label(text="Triangle Density: " + str(context.scene.triangle_density), icon ='MOD_DECIM')

class Beemeral_Diagnoser_PT_ObjectChecks_subtab(bpy.types.Panel):
    bl_label = "Object Checks"
    bl_idname = "BEEMERAL_DIAGNOSER_PT_ObjectChecks_subtab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"
    bl_options = {"DEFAULT_CLOSED"}
    bl_parent_id = "BEEMERAL_DIAGNOSER_PT_tab"

    def draw(self, context):
        layout = self.layout
        row = layout.row()
        if context.scene.origin_at_bottom == 0:
            row.label(text="No object selected", icon='MESH_PLANE')
        elif context.scene.origin_at_bottom == 1:
            row.label(text="Origin isn't at the bottom (Z axis)!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
        elif context.scene.origin_at_bottom == 2:
            row.label(text="Origin is at the bottom (Z axis)", icon='CHECKBOX_HLT')
        row = layout.row()
        if context.scene.origin_at_center == 0:
            row.label(text="No object selected", icon='MESH_PLANE')
        elif context.scene.origin_at_center == 1:
            row.label(text="Origin isn't centered horizontally (X/Y axis)!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
        elif context.scene.origin_at_center == 2:
            row.label(text="Origin is centered horizontally (X/Y axis)", icon='CHECKBOX_HLT')

        if context.scene.origin_at_bottom == 1 or context.scene.origin_at_center == 1:
            row = layout.row()
            row.operator("diagnoser_panel.origin_bottom_center_operator", text="Move Origin")


        row = layout.row()
        if(context.scene.has_ngons == False):
            row.label(text="No Ngons detected", icon='CHECKBOX_HLT')
        else:
            row.label(text= str(context.scene.ngon_count) + " Ngons detected", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
            row = layout.row()
            row.operator("diagnoser_panel.ngon_operator", text="Select Ngons")

        row = layout.row()
        if(context.scene.same_mesh_name == 0):
            row.label(text="No object selected", icon='MESH_PLANE')
        elif(context.scene.same_mesh_name == 1):
            row.label(text="The mesh name is different from the object!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
            row = layout.row()
            row.operator("diagnoser_panel.mesh_name_operator", text="Rename Mesh")
        elif(context.scene.same_mesh_name == 2):
            row.label(text="The mesh name is the same as the object name", icon='CHECKBOX_HLT')

class Beemeral_Diagnoser_PT_Tools_subtab(bpy.types.Panel):
    bl_label = "Tools"
    bl_idname = "BEEMERAL_DIAGNOSER_PT_Tools_subtab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"
    bl_options = {"DEFAULT_CLOSED"}
    bl_parent_id = "BEEMERAL_DIAGNOSER_PT_tab"

    def draw(self, context):
        layout = self.layout
        row = layout.row()
        row.operator("diagnoser_panel.toggle_split_normals_operator", text="Toggle Split Normals", icon = 'NORMALS_VERTEX_FACE')
        row = layout.row()
        row.operator("diagnoser_panel.toggle_face_orientation_operator", text="Toggle Face Orientation", icon = 'SNAP_VOLUME')
        row = layout.row()
        row.label(text="CAUTION: Materials can be lost if not restored or saved before closing", icon = 'ERROR')
        row = layout.row()
        row.operator("diagnoser_panel.toggle_uv_checker_material_operator", text="Toggle UV Material", icon = 'MATERIAL')
        row = layout.row()
        row.operator("diagnoser_panel.import_humanoid_mesh", text="Import Humanoid", icon = 'IMPORT')


classes = (Beemeral_Diagnoser_PT_tab, Beemeral_Diagnoser_PT_ObjectInfo_subtab, Beemeral_Diagnoser_PT_ObjectChecks_subtab,
           DiagnoserOperator, NgonOperator, MeshNameOperator, Beemeral_Diagnoser_PT_Tools_subtab, ToggleSplitNormalsOperator,
           ToggleFaceOrientationOperator, ToggleUVCheckerMaterialOperator, OriginBottomCenterOperator, ImportHumanoidMesh)


def register():
    register_icons()

    for cls in classes:
        bpy.utils.register_class(cls)

    #######Object Info#######
    #Object Name
    bpy.types.Scene.object_name = bpy.props.StringProperty(name="Object Name", default="None")

    #Basic Vert Count
    bpy.types.Scene.basic_vert_count = bpy.props.IntProperty(name="Basic Vert Count", default = 0)
    #Split Normal Vert Count
    bpy.types.Scene.split_normal_vert_count = bpy.props.IntProperty(name="Split Normal Vert Count", default=0)
    #Split UV Vert Count
    bpy.types.Scene.uv_vert_count = bpy.props.IntProperty(name="Split UV Vert Count", default=0)
    #Total Vert Count
    bpy.types.Scene.total_vert_count = bpy.props.IntProperty(name="Total Vert Count", default=0)

    #Size Magnitude
    bpy.types.Scene.size_magnitude = bpy.props.StringProperty(name="Size Magnitude", default="0")
    #Triangle count
    bpy.types.Scene.triangle_count = bpy.props.IntProperty(name="Triangle Count", default=0)
    #Triangle Density
    bpy.types.Scene.triangle_density = bpy.props.StringProperty(name="Triangle Density", default="0")

    ########Object Checks########
    #Control the icon. 0 means empty icon, 1 means error icon and 2 means success icon
    bpy.types.Scene.origin_at_bottom = bpy.props.IntProperty(name="Origin at Bottom", default=0)
    bpy.types.Scene.origin_at_center = bpy.props.IntProperty(name="Origin at Center", default=0)
    #Controls if there are any ngons
    bpy.types.Scene.has_ngons = bpy.props.BoolProperty(name="Has N-Gons", default=False)
    #Controls the number of ngons
    bpy.types.Scene.ngon_count = bpy.props.IntProperty(name="N-Gon Count", default=0)
    #Mesh name control, 0 means empty icon, 1 means error icon and 2 means success icon
    bpy.types.Scene.same_mesh_name = bpy.props.IntProperty(name="Same Mesh Name", default=0)

    ########Tools########
    bpy.types.Scene.saved_materials_dict = {}


def unregister():
    unregister_icons()

    for cls in classes:
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.object_name
    del bpy.types.Scene.basic_vert_count
    del bpy.types.Scene.split_normal_vert_count
    del bpy.types.Scene.uv_vert_count
    del bpy.types.Scene.total_vert_count
    del bpy.types.Scene.size_magnitude
    del bpy.types.Scene.triangle_count
    del bpy.types.Scene.triangle_density

    del bpy.types.Scene.origin_at_bottom
    del bpy.types.Scene.origin_at_center
    del bpy.types.Scene.has_ngons
    del bpy.types.Scene.ngon_count
    del bpy.types.Scene.same_mesh_name

    del bpy.types.Scene.saved_materials_dict
