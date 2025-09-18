# Beemeral Material Configurator

A comprehensive material validation and configuration tool for Blender that ensures materials and textures follow Beemeral platform naming conventions and quality standards.

## 🚀 Features Overview

The Beemeral Material Configurator provides two main analysis categories:
- **Material Analysis**: Detailed material properties and validation
- **Object Materials Info**: Interactive material inspection and error correction tools

## 🎨 Material Analysis Panel
![MaterialCheckerScreenshot](../media/MaterialCheckerScreenshot.png)

### Material Detection and Validation
- **Object Selection**: Analyzes materials from currently selected object
- **Material Discovery**: Automatically detects all materials assigned to object slots
- **Automatic Updates**: Interface updates automatically when materials change
- **Real-time Validation**: Errors are detected and displayed instantly
- **Error Highlighting**: Visual indicators for naming convention violations

### Key Features
- **Material Name Validation**: Ensures compliance with Beemeral naming standards
- **Texture Type Detection**: Identifies Base Color, Metallic, Roughness, and Normal textures
- **Color Space Validation**: Verifies correct sRGB/Non-Color texture settings
- **ID Management**: Tools for setting and correcting material ID prefixes

## 📊 Object Materials Info Panel

### Material Properties Display

#### Material Naming Convention
- **Format**: `[ID]_[MaterialName]`
- **ID Requirements**: Must be numeric prefix
- **Separator**: Underscore required after ID
- **Naming Rules**:
  - Each word starts with uppercase letter
  - Only words and underscores allowed (except ID)
  - No consecutive underscores
  - Cannot end with underscore

### Texture Analysis

#### Base Color Textures
- **Purpose**: Diffuse/albedo color information
- **Color Space**: Must be set to **sRGB**
- **Naming**: Should match material name + `_BaseColor` suffix
- **Validation**: Checks for proper ID matching and naming conventions

#### Metallic Textures
- **Purpose**: Metallic/non-metallic surface definition
- **Color Space**: Must be set to **Non-Color**
- **Naming**: Should match material name + `_Metallic` suffix
- **Validation**: Ensures proper data interpretation for PBR workflow

#### Roughness Textures
- **Purpose**: Surface roughness/glossiness control
- **Color Space**: Must be set to **Non-Color**
- **Naming**: Should match material name + `_Roughness` suffix
- **Validation**: Critical for realistic material appearance

#### Normal Textures
- **Purpose**: Surface detail through normal mapping
- **Color Space**: Must be set to **Non-Color**
- **Naming**: Should match material name + `_Normal` suffix
- **Connection**: Must be connected through Normal Map node

## 📋 Usage Workflow

### Simple Material Validation Process
1. **Select Object**: Choose object with materials in viewport
2. **Click "Print Materials Info"**: Refreshes material analysis
3. **Review Errors**: Validation happens automatically - errors show immediately
4. **Fix Issues**: Use "Set ID" tools or rename materials/textures manually
5. **Verify Results**: Interface updates automatically as you fix errors

### 🔄 Automatic Updates

**Unlike other diagnostic tools, this addon updates automatically!**

✅ **No manual re-execution needed** - The interface updates instantly when you:
- Add or remove materials
- Rename materials or textures
- Change texture assignments
- Modify color space settings
- Use the "Set ID" tools
- Switch between objects

✅ **Real-time validation** - Errors appear and disappear as you make changes

❗ **Only "Print Materials Info" needed** when first selecting a new object

### Quality Assurance Checklist
- ✅ All materials have proper numeric ID prefix (format: `##_MaterialName`)
- ✅ Material names follow PascalCase convention
- ✅ No naming convention violations
- ✅ Base Color textures set to sRGB color space
- ✅ Metallic/Roughness/Normal textures set to Non-Color space
- ✅ Texture names match material names with proper suffixes
- ✅ All texture types use correct naming: `_BaseColor`, `_Metallic`, `_Roughness`, `_Normal`

### Perfect Material Example
```
Material: 07_MetalCopperOld
├── 07_MetalCopperOld_BaseColor.png (sRGB)
├── 07_MetalCopperOld_Metallic.png (Non-Color)
├── 07_MetalCopperOld_Roughness.png (Non-Color)
└── 07_MetalCopperOld_Normal.png (Non-Color)
```

## ✅ Complete Error Reference & Examples

### Material Naming Errors

| Error Message | Rule | Wrong Example | Correct Example |
|---------------|------|---------------|-----------------|
| "ERROR: Material name must start with an ID" | Material must start with numeric ID | `WoodPlanks` | `01_WoodPlanks` |
| "ERROR: ID must be followed by underscore" | ID must be followed by underscore separator | `01WoodPlanks` | `01_WoodPlanks` |
| "ERROR: Each word should only start with upper letters" | Each word must start with uppercase letter (PascalCase) | `01_woodPlanks` | `01_WoodPlanks` |
| "ERROR: Only words and underscores allowed except for ID" | Only alphanumeric characters and underscores allowed | `01_Wood-Planks` | `01_WoodPlanks` |
| "ERROR: There are two consecutives underscores" | No double underscores allowed | `01_Wood__Planks` | `01_Wood_Planks` |
| "ERROR: The material end with an underscore" | Material name cannot end with underscore | `01_WoodPlanks_` | `01_WoodPlanks` |

### Texture Errors

| Error Message | Rule | Wrong Example | Correct Example |
|---------------|------|---------------|-----------------|
| "ERROR: No ID Found" | Texture must start with numeric ID matching material | `LeatherBrown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: No Underscore after ID Found" | ID must be followed by underscore separator | `03LeatherBrown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: ID Doesn't Match Material ID" | Texture ID must match material ID | `05_LeatherBrown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: Texture Name Doesn't Match Material Name" | Texture name must match material name | `03_WoodPlank_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: No Correct Texture Type Found" | Must use valid texture type suffix | `03_LeatherBrown_Diffuse.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: No Underscore Found Before Texture Type" | Underscore required before texture type | `03_LeatherBrownBaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: Only words and underscores allowed except for ID" | Only alphanumeric and underscores allowed | `03_Leather-Brown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: There are two consecutives underscores" | No double underscores allowed | `03_Leather__Brown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: Each word should only start with upper letters" | Each word must start with uppercase | `03_leatherbrown_BaseColor.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: The texture end with an underscore" | Texture name cannot end with underscore | `03_LeatherBrown_BaseColor_.png` | `03_LeatherBrown_BaseColor.png` |
| "ERROR: Texture node is not set to sRGB" | Base Color textures must be sRGB | Base Color texture set to Non-Color | Base Color texture set to sRGB |
| "ERROR: Texture node is not set to NonColor" | Metallic/Roughness/Normal must be Non-Color | Metallic/Roughness/Normal set to sRGB | Metallic/Roughness/Normal set to Non-Color |


### Color Space Validation

#### Base Color Textures
- **Requirement**: Must be set to **sRGB**
- **Error**: "ERROR: Texture node is not set to sRGB"
- **Why**: Base Color contains color information that needs gamma correction

#### Metallic/Roughness/Normal Textures
- **Requirement**: Must be set to **Non-Color**
- **Error**: "ERROR: Texture node is not set to NonColor"
- **Why**: These contain data values, not color information

## 🔧 Material Configuration Tools

### ID Assignment Tool
- **Operator**: `SetIDOperator`
- **Function**: Adds numeric ID prefix to material names
- **Usage**:
  1. Set desired ID number in "ID" field
  2. Click "Set ID" button for specific material
  3. Automatically formats name as `[ID]_[MaterialName]`
- **Smart Cleanup**: Removes existing punctuation before adding prefix

### Material Analysis Tool
- **Operator**: `PrintMaterialsOperator`
- **Function**: Refreshes material list and analysis
- **Action**:
  - Clears outdated material references
  - Scans current object for materials
  - Updates interface with current state
- **Usage**: Click "Print Materials Info" to refresh analysis


### Beemeral Platform Requirements
- **Material ID Range**: 0-31 (configurable via MAX_MATERIALS)
- **Texture Types**: Base Color, Metallic, Roughness, Normal
- **Naming Convention**: Strict compliance required for platform compatibility
- **Color Space**: Critical for proper rendering in Beemeral engine

## 🔍 Core Functions Reference

### Material Analysis Functions
```python
def materialNameParser(name: str) -> List[int]:
    """
    Validates material name against Beemeral conventions

    Returns:
        List[int]: Error codes for detected violations
    """

def textureNameParser(name: str, texture_type: str,
                     mat_id: int, material_name: str) -> List[int]:
    """
    Validates texture name against conventions

    Args:
        name: Texture filename to validate
        texture_type: Expected texture type (BaseColor, Normal, etc.)
        mat_id: Material ID number that must match texture ID
        material_name: Material name for comparison

    Returns:
        List[int]: Error codes for naming violations
    """

def get_object_materials_textures(obj) -> Dict[str, Dict[str, str]]:
    """
    Extracts all material textures from object

    Returns:
        Dict: Material names mapped to texture assignments
    """

def is_texture_data_color(material, texture_type: str) -> bool:
    """
    Checks texture color space configuration

    Returns:
        bool: True if sRGB, False if Non-Color, None if undetermined
    """
```

### Utility Functions
```python
def extractNumbers(s: str) -> int:
    """Extract numeric ID from material/texture name

    Returns:
        int: Numeric ID found at start of string, or None if not found
    """

def extractName(s: str) -> str:
    """Extract name portion from material/texture string

    Returns:
        str: Name part excluding ID and texture type suffix
    """

def get_principled_bsdf_node(material):
    """Find Principled BSDF node in material node tree"""

def get_connected_textures(principled_node, nodes) -> Dict[str, str]:
    """Map input slots to connected texture names"""
```



