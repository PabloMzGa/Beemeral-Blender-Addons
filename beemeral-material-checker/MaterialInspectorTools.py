import bpy
import re

def is_texture_node(node):
    return (node.type in {'TEX_IMAGE', 'TEX_ENVIRONMENT'}
            and getattr(node, 'image', None) is not None
            and node.image.name != '')


def get_principled_bsdf_node(material):
    if material is None:
        return None
    if material.node_tree is None or len(material.node_tree.nodes) == 0:
        return None
    for node in material.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            return node
    return None


def get_connected_textures(principled_node, nodes):
    textures = {}
    for input in principled_node.inputs:
        if input.is_linked:
            for link in input.links:
                if is_texture_node(link.from_node):
                    textures[input.name] = link.from_node.image.name
                elif link.from_node.type == 'NORMAL_MAP' and input.name == 'Normal':
                    normal_map_node = link.from_node
                    normal_map_input = normal_map_node.inputs['Color']
                    if normal_map_input.is_linked:
                        for normal_map_link in normal_map_input.links:
                            if is_texture_node(normal_map_link.from_node):
                                textures[input.name] = normal_map_link.from_node.image.name
    return textures

def get_object_materials_textures(obj):
    result = {}
    if obj.type == 'MESH' and obj.data.materials:
        for mat_slot in obj.material_slots:
            material = mat_slot.material
            principled_node = get_principled_bsdf_node(material)
            if principled_node:
                nodes = material.node_tree.nodes
                textures = get_connected_textures(principled_node, nodes)
                result[material.name] = textures
    return result

def is_texture_data_color(material, texture_type):
    """
    Checks if a specific texture is configured as sRGB (color data).

    Returns:
        True: If configured as sRGB
        False: If configured as Non-Color
        None: If it cannot be determined or the texture does not exist
    """
    if not material or not material.node_tree:
        return None

    principled_node = get_principled_bsdf_node(material)
    if not principled_node:
        return None

    for input in principled_node.inputs:
        if input.identifier == texture_type and input.is_linked:
            for link in input.links:
                node = link.from_node

                # Handle Normal Maps
                if node.type == 'NORMAL_MAP':
                    color_input = node.inputs.get('Color')
                    if color_input and color_input.is_linked:
                        node = color_input.links[0].from_node

                # Verify if it's an image node
                if node.type == 'TEX_IMAGE' and hasattr(node, 'image') and node.image:
                    return node.image.colorspace_settings.name == 'sRGB'

    return None


def get_texture_node(material, texture_type):
    principled_node = get_principled_bsdf_node(material)
    if not principled_node:
        return None

    for input in principled_node.inputs:
        if input.identifier == texture_type and input.is_linked:
            for link in input.links:
                node = link.from_node
                if node.type == 'NORMAL_MAP':
                    try:
                        node = node.inputs['Color'].links[0].from_node
                        return node
                    except:
                        continue
                if node.type == 'TEX_IMAGE':
                    return node
    return None


def extractNumbers(s):
    numbers = ''
    for c in s:
        if c.isdigit():
            numbers += c
        else:
            break
    return int(numbers) if numbers else None

def extractName(s):
    """Extract the name part from a material/texture name, handling edge cases"""
    if not s:
        return ""

    parts = s.split('_')

    # If only one part, return it (no underscores)
    if len(parts) == 1:
        return parts[0]

    # Check if first part is a number (ID)
    first_is_number = parts[0].isdigit()

    if first_is_number:
        # Format: ID_Name or ID_Name_Name2 or ID_Name_Name2_TextureType
        if len(parts) == 2:
            return parts[1] if parts[1] else ""  # ID_Name
        else:
            # For materials: ID_Name_Name2 -> return Name_Name2 (all after ID)
            # For textures: ID_Name_Name2_TextureType -> return Name_Name2 (exclude last)
            # We need to detect if this is likely a texture (has known texture type at end)
            common_texture_types = {'BaseColor', 'Normal', 'Roughness', 'Metallic', 'Specular',
                                  'Emission', 'Alpha', 'Height', 'Displacement', 'Subsurface'}

            if parts[-1] in common_texture_types:
                # Likely a texture: exclude the texture type
                name_parts = parts[1:-1]
                return '_'.join(name_parts) if name_parts else ""
            else:
                # Likely a material: include all parts after ID
                name_parts = parts[1:]
                return '_'.join(name_parts) if name_parts else ""
    else:
        # WARNING: This case should mainly apply to materials only
        # Textures should ALWAYS have ID, but we handle this case for materials
        if len(parts) == 2:
            return parts[0]  # Return the first part as the name
        else:
            # Multiple parts without ID - for materials with complex names
            return '_'.join(parts)
def isFirstLetterUpper(s):
    if not s:
        return False
    words = s.split("_")

    for word in words:
        if not word:  # Skip empty words
            continue
        if not word[0].isupper():
            return False
        # For single character words, just check if it's uppercase
        if len(word) == 1:
            continue
        # For multi-character words, check if rest is lowercase
        if not word[1:].islower():
            return False
    return True


def hasInvalidCharacters(s):
    """Returns True if the string contains characters other than letters, numbers, or underscores"""
    for c in s:
        if not (c == '_' or c.isnumeric() or c.isalpha()):
            return True
    return False

def hasTrailingUnderscore(s):
    if s and s[-1] == '_':
        return True
    else:
        return False


def hasConsecutiveUnderscores(s):
    pattern = re.compile(r"_+")
    match = pattern.search(s)
    if match:
        return len(match.group()) > 1
    return False


def textureNameParser(name, texture_type, mat_id, material_name):
    """Parse texture name and return list of error codes"""
    error_codes = []
    material_name = extractName(material_name)

    # Check if name is empty or None
    if not name or len(name) == 0:
        error_codes.append(1)  # No ID Error
        return error_codes

    # Check if starts with a number - THIS IS MANDATORY FOR TEXTURES
    if not name[0].isdigit():
        # No ID Error - ALWAYS required for textures
        error_codes.append(1)
    else:
        # Extract material id
        id = extractNumbers(name)
        if id is None or id != mat_id:
            # Not same ID Error
            error_codes.append(3)

        # Check if there is a _ after the numbers
        is_ = False
        for i in range(1, len(name)):
            if name[i-1].isdigit() and name[i] == "_":
                is_ = True
                break
        if not is_:
            # No _ Error
            error_codes.append(2)

    # Check if name matches the name of a material that is going to be added
    name_in_tex = extractName(name)
    if material_name != name_in_tex:
        # Not same name Error
        error_codes.append(4)

    # Check if texture type is present in name
    texture_type_in_name = name.find(texture_type)
    if texture_type_in_name == -1:
        # Texture type not present Error
        error_codes.append(5)
    elif texture_type_in_name > 0 and name[texture_type_in_name - 1] != "_":
        # No underscore before texture type Error
        error_codes.append(6)

    # Check if name has only letters and underscores - FIXED LOGIC
    if hasInvalidCharacters(name_in_tex):
        # Not only letters Error
        error_codes.append(7)

    # Check if name has consecutive underscores
    if hasConsecutiveUnderscores(name):
        # Consecutive underscores Error
        error_codes.append(8)

    # Check if first letter of each word in name is uppercase
    if not isFirstLetterUpper(name_in_tex):
        # Not uppercase letters Error
        error_codes.append(9)

    # Check if name has trailing underscore
    if hasTrailingUnderscore(name):
        # Trailing underscore Error
        error_codes.append(10)
    return error_codes    # Check if name has only letters and underscores - FIXED LOGIC
    if hasInvalidCharacters(name_in_tex):
        # Not only letters Error
        error_codes.append(7)

    # Check if name has consecutive underscores
    if hasConsecutiveUnderscores(name):
        # Consecutive underscores Error
        error_codes.append(8)

    # Check if first letter of each word in name is uppercase
    if not isFirstLetterUpper(name_in_tex):
        # Not uppercase letters Error
        error_codes.append(9)

    # Check if name has trailing underscore
    if hasTrailingUnderscore(name):
        # Trailing underscore Error
        error_codes.append(10)
    return error_codes

    # Check if texture type is present in name - FIXED PARAMETER NAME
    texture_type_in_name = name.find(texture_type)
    if texture_type_in_name == -1:
        # Texture type not present Error
        error_codes.append(5)
    elif texture_type_in_name > 0 and name[texture_type_in_name - 1] != "_":
        # No underscore before texture type Error
        error_codes.append(6)

    # Check if name has only letters and underscores - FIXED LOGIC
    if hasInvalidCharacters(name_in_tex):
        # Not only letters Error
        error_codes.append(7)

    # Check if name has consecutive underscores
    if hasConsecutiveUnderscores(name):
        # Consecutive underscores Error
        error_codes.append(8)

    # Check if first letter of each word in name is uppercase
    if not isFirstLetterUpper(name_in_tex):
        # Not uppercase letters Error
        error_codes.append(9)

    # Check if name has trailing underscore
    if hasTrailingUnderscore(name):
        # Trailing underscore Error
        error_codes.append(10)
    return error_codes


def materialNameParser(name):
    error_codes = []

    # Check if name is empty or None
    if not name or len(name) == 0:
        error_codes.append(1)  # No ID Error
        return error_codes

    # Check if starts with a number
    if not name[0].isdigit():
        # No ID Error
        error_codes.append(1)

    # Check if there is a _ after the numbers
    is_ = False
    for i in range(1, len(name)):
        if name[i-1].isdigit() and name[i] == "_":
            is_ = True
            break
    if not is_:
        # No _ Error
        error_codes.append(2)
    if(isFirstLetterUpper(extractName(name)) == False):
        # Not upper letters Error
        error_codes.append(3)

    # FIXED: Use corrected function name
    if(hasInvalidCharacters(extractName(name))):
        # Not only letters Error
        error_codes.append(4)

    if(hasConsecutiveUnderscores(name)):
        # Consecutive underscores Error
        error_codes.append(5)

    if(hasTrailingUnderscore(name)):
        # Trailing underscore Error
        error_codes.append(6)
    return error_codes
