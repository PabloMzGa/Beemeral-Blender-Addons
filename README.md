# Beemeral Blender Addons

A collection of professional Blender addons designed to streamline 3D modeling workflow and quality assurance. This project includes two powerful tools: a comprehensive 3D object diagnostics system and an intelligent material configuration validator.

## 🚀 Features

### 🔍 Beemeral Diagnoser
A comprehensive 3D object analysis tool that provides detailed diagnostics for mesh quality and properties.

**Key Features:**
- **Mesh Analysis**: Vertex counts, triangle counts, and geometry statistics
- **UV Mapping Diagnostics**: UV vertex analysis and mapping validation
- **Origin Validation**: Automatic detection of object origin positioning
- **N-gon Detection**: Identifies problematic polygons with >4 vertices
- **Triangle Density Analysis**: Calculates mesh complexity relative to size
- **Interactive Tools**: Split normals toggle, face orientation display, UV checker materials
- **Quality Assurance**: Automated mesh naming validation

📖 **[Complete Diagnoser Documentation](beemeral-diagnoser/README.md)**

### 🎨 Beemeral Material Configurator
An intelligent material validation system designed for consistent texture naming and configuration, enforcing strict Beemeral platform standards.

**Key Features:**
- **Material Naming Validation**: Enforces strict ID-based naming conventions
- **Texture Analysis**: Comprehensive validation of BaseColor, Metallic, Roughness, and Normal maps
- **Mandatory ID System**: Textures MUST have matching ID with their parent material
- **Colorspace Validation**: Ensures correct sRGB/Non-Color texture settings
- **Real-time Error Detection**: 10 different error codes for comprehensive validation
- **Interactive Correction Tools**: Visual indicators and correction suggestions
- **Batch Material Processing**: Analyze multiple materials simultaneously

📖 **[Complete Material Configurator Documentation](beemeral-material-configurator/README.md)**

## 📋 Requirements

- **Blender**: 3.0.0 or higher
- **Python**: 3.9+ (included with Blender)
- **Platform**: Windows, macOS, Linux

## 🛠️ Installation

### Method 1: Download from Releases (Recommended)

1. **Download Latest Release**:
   - Visit the [Releases page](https://github.com/your-username/Beemeral-Blender-Addons/releases)
   - Download the latest `Beemeral-Blender-Addons.zip` file

2. **Install in Blender**:
   - Open Blender
   - Go to `Edit > Preferences > Add-ons`
   - Click `Install...` and select the downloaded ZIP file
   - Enable "Beemeral Diagnoser" and/or "Beemeral Material Configurator"

### Method 2: Manual Installation

1. **Extract and Copy**:
   - Extract the downloaded ZIP file
   - Copy the addon folders to your Blender addons directory:
     ```
     %APPDATA%/Blender Foundation/Blender/3.x/scripts/addons/  # Windows
     ~/Library/Application Support/Blender/3.x/scripts/addons/  # macOS
     ~/.config/blender/3.x/scripts/addons/                      # Linux
     ```

2. **Enable Addons**:
   - Restart Blender
   - Go to `Edit > Preferences > Add-ons`
   - Search for "Beemeral" and enable the desired addons

## 💡 Usage

### Beemeral Diagnoser

1. **Access the Panel**:
   - In 3D Viewport, press `N` to open side panel
   - Find "Beemeral" tab

2. **Basic Workflow**:
   ```python
   # Select your 3D object
   # Click "Execute Diagnoser"
   # Review analysis results in the panel
   ```

3. **Key Operations**:
   - **Object Analysis**: Get comprehensive mesh statistics
   - **Origin Correction**: Automatically fix object origin positioning
   - **N-gon Selection**: Quickly select problematic polygons
   - **Visual Tools**: Toggle overlays for normals and face orientation

### Beemeral Material Configurator

1. **Setup**:
   - Select object with materials
   - Click "Print Materials Info"

2. **Material Validation**:
   - Review error messages for each material
   - Use "Set ID" to assign material IDs
   - Validate texture naming conventions

3. **Naming Conventions**:
   ```
   Material Format: [ID]_[MaterialName]
   Example: 0_WoodFloor

   Texture Format: [ID]_[MaterialName]_[TextureType]
   Example: 0_WoodFloor_BaseColor

   Requirements:
   - ID must be numeric and match between material and textures
   - Textures MUST have ID (mandatory requirement)
   - Each word must start with uppercase letter
   - Only letters, numbers, and underscores allowed
   ```

## 🏗️ Architecture

### Project Structure
```
Beemeral-Blender-Addons/
├── beemeral-diagnoser/
│   ├── __init__.py          # Addon initialization
│   ├── Diagnoser.py         # Core diagnostic algorithms
│   ├── ControlPanel.py      # UI and operators
│   ├── icons/               # UI icons
│   └── models/              # Test assets
└── beemeral-material-configurator/
    ├── __init__.py          # Addon initialization
    ├── MaterialInspectorTools.py  # Material analysis logic
    ├── ControlPanel.py      # UI and operators
    └── icons/               # UI icons
```

### Key Components

**Diagnoser.py**: Core mesh analysis functions
- `diagnose()`: Main diagnostic function
- `count_triangles()`: Triangle counting algorithm
- `check_origin_at_center()`: Origin validation
- `get_object_tri_density()`: Density calculation

**MaterialInspectorTools.py**: Material validation engine
- `materialNameParser()`: Name validation logic
- `textureNameParser()`: Texture name analysis
- `get_object_materials_textures()`: Material extraction

## 📈 Performance

- **Lightweight**: Minimal memory footprint
- **Efficient**: Optimized algorithms for large meshes
- **Non-destructive**: All analysis operations are read-only
- **Real-time**: Instant feedback and validation

## 🐛 Troubleshooting

**Common Issues:**

1. **"No object selected" error**: Ensure a mesh object is selected
2. **UV analysis fails**: Verify object has UV unwrapping
3. **Material validation errors**: Check material naming follows conventions

**Debug Mode**: Enable Developer Extras in Blender preferences for detailed error messages.

## 📄 License

This project is licensed under the **GNU General Public License v3.0** - see the [LICENSE](LICENSE) file for details.

### License Summary
- ✅ **Commercial use** - You may use this software commercially
- ✅ **Distribution** - You may distribute this software
- ✅ **Modification** - You may modify this software
- ✅ **Patent use** - This license provides an express grant of patent rights from contributors
- ✅ **Private use** - You may use this software privately

**Requirements:**
- 📋 **License and copyright notice** - Include the original license and copyright notice
- 📋 **State changes** - Document any changes made to the original source
- 📋 **Disclose source** - Source code must be made available when distributing
- 📋 **Same license** - Derivative works must be under the same license

For more information about GPL v3.0, visit: https://www.gnu.org/licenses/gpl-3.0.html

---

**Made with ❤️ for the Blender community**
