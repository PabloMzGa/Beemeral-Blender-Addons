import bpy
import bmesh
from mathutils import Vector
import os
from bpy.utils import previews
from . import MaterialInspectorTools
import string

##### Global Fields #####
icons_collection = {}
is_density_too_high = False
current_obj = None
materials = set()
MAX_MATERIALS = 32  # Is 32 the maximum number of materials you want to handle? Please confirm.


def register_icons():
    # Get the path to the current script
    script_file = os.path.realpath(__file__)
    addon_directory = os.path.dirname(script_file)

    # Define the path to the icons folder
    icons_dir = os.path.join(addon_directory, "icons")
    icons_collection["custom_icons"] = bpy.utils.previews.new()
    icons_collection["custom_icons"].load("red_error", os.path.join(icons_dir, "Red_error.png"), 'IMAGE')

def unregister_icons():
    bpy.utils.previews.remove(icons_collection["custom_icons"])


###### Operators ######
class PrintMaterialsOperator(bpy.types.Operator):
    """Print all the materials info to the console"""
    bl_idname = "beemeral.print_materials"
    bl_label = "Print Materials Info"

    def execute(self, context):
        global current_obj
        global materials

        if not context.selected_objects:
            self.report({'ERROR'}, "No object selected")
            return {'FINISHED'}

        current_obj = context.selected_objects[0]

        # Clear the materials set to remove any deleted materials
        materials.clear()

        for slot in current_obj.material_slots:
            if slot.material:
                materials.add(slot.material)

        return {'FINISHED'}

# Define an operator called "SetIDOperator" that sets the ID of a material in a specified material slot
class SetIDOperator(bpy.types.Operator):
    # Define the id name and label for the operator
    bl_idname = "beemeral.set_id"
    bl_label = "Set ID"

    # Define the properties for the operator
    material_slot_index: bpy.props.IntProperty(name="Material Slot Index")

    # Define the execute method for the operator
    def execute(self, context):
        # Get the currently selected object
        obj = current_obj

        # Check that the object is not None and is of type 'MESH'
        if obj is not None and obj.type == 'MESH':
            # Get the material slots for the object
            material_slots = obj.material_slots

            # Check that the specified material slot index is within the range of available material slots
            if self.material_slot_index < len(material_slots):
                # Get the material for the specified slot
                material_slot = material_slots[self.material_slot_index]

                # Check that the material is not None
                if material_slot.material is not None:
                    # Get the current value of the "material_prefix" property from the scene
                    # and add it as a prefix to the material name
                    material = material_slot.material
                    for i in material.name:
                        print(i)
                        if i in string.punctuation:
                            print("Punctuation found")
                            material.name = material.name[1:]
                        else:
                            break
                    material.name = context.scene.material_prefix.__str__() + "_" + material.name

        # Return a dictionary indicating that the operator has finished executing
        return {'FINISHED'}



######## Tabs ########
class Beemeral_Material_Configurator_PT_tab(bpy.types.Panel):
    bl_label = "Beemeral Material Configurator"
    bl_idname = "BEEMERAL_MATERIAL_CONFIGURATOR_PT_tab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"

    def draw(self, context):
        layout = self.layout
        row = layout.row()
        row.operator("beemeral.print_materials", text="Print Materials Info")
        row = layout.row()
        if current_obj:
            row.label(text="Object Selected: " + current_obj.name, icon="OBJECT_DATA")
        else:
            row.label(text="No object selected", icon="ERROR")




class Beemeral_Material_Configurator_PT_object_materials_info_subtab(bpy.types.Panel):
    bl_label = "Object Materials Info"
    bl_idname = "BEEMERAL_MATERIAL_CONFIGURATOR_PT_object_materials_info_subtab"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Beemeral"
    bl_parent_id = "BEEMERAL_MATERIAL_CONFIGURATOR_PT_tab"

    def draw(self, context):
        layout = self.layout
        global materials
        scene = context.scene

        if materials and current_obj:
            # Filter materials to only show those that are still present in the current object
            current_materials = set()
            material_slot_map = {}  # Map material to slot index

            if current_obj.material_slots:
                for slot_index, slot in enumerate(current_obj.material_slots):
                    if slot.material:
                        current_materials.add(slot.material)
                        material_slot_map[slot.material] = slot_index

            # Only show materials that exist in both the stored set and the current object
            valid_materials = materials.intersection(current_materials)

            for material in valid_materials:
                material_slot_index = material_slot_map.get(material, 0)
                row = layout.row(align=True)
                row.label(text=material.name, icon="MATERIAL")

                mat_error_code = MaterialInspectorTools.materialNameParser(material.name)
                if 1 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: Material name must start with an ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                    row = layout.row(align=True)
                    row.prop(context.scene, "material_prefix", text="ID", emboss=False)
                    row.operator("beemeral.set_id", text="Set ID").material_slot_index = material_slot_index
                if 2 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: ID must be followed by underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                if 3 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: Each word should only start with upper letters", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                if 4 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: Only words and underscores allowed except for ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                if 5 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: There are two consecutives underscores", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                if 6 in mat_error_code:
                    row = layout.row(align=True)
                    row.label(text="ERROR: The material end with an underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)

                if scene.collapsible_bools[material_slot_index]:
                    row.prop(scene, "collapsible_bools", index=material_slot_index, text="", icon="DOWNARROW_HLT", emboss=False)
                else:
                    row.prop(scene, "collapsible_bools", index=material_slot_index, text="", icon="RIGHTARROW_THIN", emboss=False)

                if scene.collapsible_bools[material_slot_index]:
                    box = layout.box()
                    texture_info = MaterialInspectorTools.get_object_materials_textures(current_obj)
                    base_color_text = None
                    metallic_text = None
                    roughness_text = None
                    normal_text = None
                    mat_id = MaterialInspectorTools.extractNumbers(material.name)
                    for material_name, textures in texture_info.items():
                        if textures:

                            for input_name, texture_name in textures.items():
                                if input_name == "Base Color":
                                    base_color_text = texture_name
                                elif input_name == "Metallic":
                                    metallic_text = texture_name
                                elif input_name == "Roughness":
                                    roughness_text = texture_name
                                elif input_name == "Normal":
                                    normal_text = texture_name
                                else:
                                    print("ERROR: Unknown input name: " + input_name)



                    box.separator()

#region Base Color messages
                    if(base_color_text != None):
                        error_codes = MaterialInspectorTools.textureNameParser(base_color_text, "BaseColor", mat_id, material.name)
                        isRGB = MaterialInspectorTools.is_texture_data_color(material, "Base Color")
                        box.label(text="Base Color: " + base_color_text, icon="COLOR")
                        if(1 in error_codes):
                            box.label(text="ERROR: No ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(2 in error_codes):
                            box.label(text="ERROR: No Underscore after ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(3 in error_codes):
                            box.label(text="ERROR: ID Doesn't Match Material ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(4 in error_codes):
                            box.label(text="ERROR: Texture Name Doesn't Match Material Name", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(5 in error_codes):
                            box.label(text="ERROR: No Correct Texture Type Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(6 in error_codes):
                            box.label(text="ERROR: No Underscore Found Before Texture Type", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(7 in error_codes):
                            box.label(text="ERROR: Only words and underscores allowed except for ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(8 in error_codes):
                            box.label(text="ERROR: There are two consecutives underscores", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(9 in error_codes):
                            box.label(text="ERROR: Each word should only start with upper letters", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(10 in error_codes):
                            box.label(text="ERROR: The texture end with an underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(not isRGB):
                            box.label(text="ERROR: Texture node is not set to sRGB", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                    else:
                        box.label(text="Base Color: Not Found!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
#endregion
                    box.label(text="----------------------------------------------------------------------------------------------------------------------------------------------------------------")
#region Metallic messages
                    if(metallic_text != None):
                        error_codes = MaterialInspectorTools.textureNameParser(metallic_text, "Metallic", mat_id, material.name)
                        isRGB = MaterialInspectorTools.is_texture_data_color(material, "Metallic")
                        box.label(text="Metallic: " + metallic_text, icon="SHADING_SOLID")
                        if(1 in error_codes):
                            box.label(text="ERROR: No ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(2 in error_codes):
                            box.label(text="ERROR: No Underscore after ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(3 in error_codes):
                            box.label(text="ERROR: ID Doesn't Match Material ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(4 in error_codes):
                            box.label(text="ERROR: Texture Name Doesn't Match Material Name", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(5 in error_codes):
                            box.label(text="ERROR: No Correct Texture Type Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(6 in error_codes):
                            box.label(text="ERROR: No Underscore Found Before Texture Type", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(7 in error_codes):
                            box.label(text="ERROR: Only words and underscores allowed except for ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(8 in error_codes):
                            box.label(text="ERROR: There are two consecutives underscores", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(9 in error_codes):
                            box.label(text="ERROR: Each word should only start with upper letters", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(10 in error_codes):
                            box.label(text="ERROR: The texture end with an underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(isRGB):
                            box.label(text="ERROR: Texture node is not set to NonColor", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                    else:
                        box.label(text="Metallic: Not Found!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
#endregion
                    box.label(text="----------------------------------------------------------------------------------------------------------------------------------------------------------------")
#region Roughness messages
                    if(roughness_text != None):
                        error_codes = MaterialInspectorTools.textureNameParser(roughness_text, "Roughness", mat_id, material.name)
                        isRGB = MaterialInspectorTools.is_texture_data_color(material, "Roughness")
                        box.label(text="Roughness: " + roughness_text, icon="SHADING_RENDERED")
                        if(1 in error_codes):
                            box.label(text="ERROR: No ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(2 in error_codes):
                            box.label(text="ERROR: No Underscore after ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(3 in error_codes):
                            box.label(text="ERROR: ID Doesn't Match Material ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(4 in error_codes):
                            box.label(text="ERROR: Texture Name Doesn't Match Material Name", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(5 in error_codes):
                            box.label(text="ERROR: No Correct Texture Type Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(6 in error_codes):
                            box.label(text="ERROR: No Underscore Found Before Texture Type", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(7 in error_codes):
                            box.label(text="ERROR: Only words and underscores allowed except for ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(8 in error_codes):
                            box.label(text="ERROR: There are two consecutives underscores", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(9 in error_codes):
                            box.label(text="ERROR: Each word should only start with upper letters", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(10 in error_codes):
                            box.label(text="ERROR: The texture end with an underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(isRGB):
                            box.label(text="ERROR: Texture node is not set to NonColor", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                    else:
                        box.label(text="Roughness: Not Found!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
#endregion
                    box.label(text="----------------------------------------------------------------------------------------------------------------------------------------------------------------")
#region Normal messages
                    if(normal_text != None):
                        error_codes = MaterialInspectorTools.textureNameParser(normal_text, "Normal", mat_id, material.name)
                        isRGB = MaterialInspectorTools.is_texture_data_color(material, "Normal")
                        box.label(text="Normal: " + normal_text, icon="ORIENTATION_LOCAL")
                        if(1 in error_codes):
                            box.label(text="ERROR: No ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(2 in error_codes):
                            box.label(text="ERROR: No Underscore after ID Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(3 in error_codes):
                            box.label(text="ERROR: ID Doesn't Match Material ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(4 in error_codes):
                            box.label(text="ERROR: Texture Name Doesn't Match Material Name", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(5 in error_codes):
                            box.label(text="ERROR: No Correct Texture Type Found", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(6 in error_codes):
                            box.label(text="ERROR: No Underscore Found Before Texture Type", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(7 in error_codes):
                            box.label(text="ERROR: Only words and underscores allowed except for ID", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(8 in error_codes):
                            box.label(text="ERROR: There are two consecutives underscores", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(9 in error_codes):
                            box.label(text="ERROR: Each word should only start with upper letters", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(10 in error_codes):
                            box.label(text="ERROR: The texture end with an underscore", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                        if(isRGB):
                            box.label(text="ERROR: Texture node is not set to NonColor", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
                    else:
                        box.label(text="Normal: Not Found!", icon_value=icons_collection["custom_icons"]["red_error"].icon_id)
#endregion
                    box.separator()



classes = (Beemeral_Material_Configurator_PT_tab, Beemeral_Material_Configurator_PT_object_materials_info_subtab, PrintMaterialsOperator, SetIDOperator)


def register():
    register_icons()
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.collapsible_bools = bpy.props.BoolVectorProperty(size=MAX_MATERIALS, name="Collapsible Bool Vector", default=[False]*MAX_MATERIALS)
    bpy.types.Scene.material_slot_index = bpy.props.IntProperty(
        name="Material Slot Index",
        default=0,
        min=0,
        max=99,
        description="The index of the material slot to rename"
    )

    bpy.types.Scene.material_prefix = bpy.props.IntProperty(
        name="Material Prefix",
        default=0,
        min=0,
        description="The prefix to add to the material name"
    )

def unregister():
    unregister_icons()
    for cls in classes:
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.collapsible_bools
    del bpy.types.Scene.material_slot_index
    del bpy.types.Scene.material_prefix



