bl_info = {
    "name": "Beemeral Material Configurator",
    "description": "Creates the necessary changes for exporting the textures of a material to Beemeral platform",
    "author": "Pablo Martínez",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Beemeral",
    "category": "Material",
    "doc_url": "https://github.com/PabloMzGa/Beemeral-Blender-Addons/blob/main/beemeral-material-checker/README.md",
}


print("Beemeral Material Configurator: Registering...")
# When bpy is already in local, we know this is not the initial import...
if "bpy" in locals():
    print("Beemeral Material Configurator: Reloading submodules...")
    # ...so we need to reload our submodule(s) using importlib
    import importlib
    if "ControlPanel" in locals():
        print("Beemeral Material Configurator: Reloading ControlPanel...")
        importlib.reload(ControlPanel)
    if "MaterialInspectorTools" in locals():
        print("Beemeral Material Configurator: Reloading MaterialInspectorTools...")
        importlib.reload(MaterialInspectorTools)

#Importing bpy will let us know later if this is reloading
import bpy
from . import ControlPanel, MaterialInspectorTools
def register():
    try:
        ControlPanel.register()
    except Exception as e:
        print("Beemeral Material Configurator: Error registering ControlPanel: " + str(e))
        raise e

def unregister():
    try:
        ControlPanel.unregister()
    except Exception as e:
        print("Beemeral Material Configurator: Error unregistering ControlPanel: " + str(e))
        raise e
