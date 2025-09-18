bl_info = {
    "name": "Beemeral Diagnoser",
    "description": "Diagnoses the selected object and returns a report",
    "author": "Pablo Martínez",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Object > Diagnose",
    "category": "Object",
    "doc_url": "https://github.com/PabloMzGa/Beemeral-Blender-Addons/blob/main/beemeral-diagnoser/README.md",
}


print("Beemeral Diagnoser: Registering...")
# When bpy is already in local, we know this is not the initial import...
if "bpy" in locals():
    print("Beemeral Diagnoser: Reloading submodules...")
    # ...so we need to reload our submodule(s) using importlib
    import importlib
    if "ControlPanel" in locals():
        print("Beemeral Diagnoser: Reloading ControlPanel...")
        importlib.reload(ControlPanel)

    if "Diagnoser" in locals():
        print("Beemeral Diagnoser: Reloading Diagnoser...")
        importlib.reload(Diagnoser)

import bpy
from . import ControlPanel, Diagnoser
def register():
    ControlPanel.register()
    #Diagnoser.register()

def unregister():

    ControlPanel.unregister()
    #Diagnoser.unregister()
