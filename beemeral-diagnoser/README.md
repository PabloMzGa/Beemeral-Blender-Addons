# Beemeral Diagnoser

A comprehensive 3D object analysis tool for Blender that provides detailed diagnostics for mesh quality, properties, and optimization recommendations.

## 🚀 Features Overview

The Beemeral Diagnoser provides three main analysis categories:
- **Object Info**: Detailed mesh statistics and properties
- **Object Checks**: Automated validation of common 3D modeling standards
- **Tools**: Interactive utilities for mesh visualization and correction

## 📊 Object Info Panel

![DiagnoserScreenshot](../media/DiagnoserScreenshot.png)
### Mesh Statistics
- **Object Name**: Currently selected object identifier
- **Basic Vert Count**: Raw vertex count from mesh geometry
- **Split Normal Vert Count**: Vertices with custom split normals
- **UV Vert Count**: Unique UV coordinate vertices
- **Total Vert Count**: Combined split normals + UV vertices
- **Size Magnitude**: 3D diagonal size `√(x² + y² + z²)`
- **Triangle Count**: Total triangulated face count
- **Triangle Density**: Triangles per unit size (optimization metric)

### Key Metrics Explained

#### Triangle Density
- **Purpose**: Measures mesh complexity relative to object size
- **Calculation**: `triangle_count / size_magnitude`
- **Warning Threshold**: >700 (shown with error icon)
- **Interpretation**:
  - Low density: Optimized for performance
  - High density: May cause performance issues

#### Vertex Counts
- **Basic Verts**: Core mesh topology
- **Split Normals**: Additional vertices for hard edges/custom normals
- **UV Verts**: Unique texture coordinate points
- **Total**: Actual memory footprint for rendering

## ✅ Object Checks Panel

### Origin Position Validation

#### Bottom Origin Check
- **Function**: `check_origin_at_bottom(obj, margin=0.001)`
- **Purpose**: Validates object origin is at the base (Z-axis minimum)
- **Logic**: Compares object location Z with bounding box minimum Z
- **States**:
  - ❌ "Origin isn't at the bottom (Z axis)!" - Needs correction
  - ✅ "Origin is at the bottom (Z axis)" - Properly positioned

#### Horizontal Centering Check
- **Function**: `check_origin_at_center(obj, margin=0.001)`
- **Purpose**: Validates object origin is horizontally centered (X/Y axes)
- **Logic**: Compares object location with bounding box center in X/Y
- **States**:
  - ❌ "Origin isn't centered horizontally (X/Y)!" - Needs correction
  - ✅ "Origin is centered horizontally (X/Y)" - Properly positioned

#### Origin Correction Tool
- **Operator**: `OriginBottomCenterOperator`
- **Action**: Automatically moves origin to bottom-center position
- **Process**:
  1. Calculates optimal origin: `(center_x, center_y, min_z)`
  2. Moves mesh geometry to align with new origin
  3. Updates object transformation matrix
  4. Maintains visual object position

### N-gon Detection

#### N-gon Analysis
- **Function**: `count_ngons(obj)`
- **Purpose**: Identifies polygons with more than 4 vertices
- **Problem**: N-gons can cause rendering/animation issues
- **States**:
  - ✅ "No Ngons detected" - Clean topology
  - ❌ "[X] Ngons detected" - Shows count with selection tool

#### N-gon Selection Tool
- **Operator**: `NgonOperator`
- **Action**: Enters Edit mode and selects all N-gons
- **Usage**: Allows manual cleanup of problematic polygons

### Naming Validation

#### Mesh Name Consistency
- **Function**: `check_mesh_have_same_name(obj)`
- **Purpose**: Ensures object and mesh data have matching names
- **Problem**: Different names can cause confusion in complex scenes
- **States**:
  - ❌ "The mesh name is different from the object!" - Inconsistent naming
  - ✅ "The mesh name is the same as the object name" - Consistent naming

#### Name Synchronization Tool
- **Operator**: `MeshNameOperator`
- **Action**: `obj.data.name = obj.name`
- **Result**: Synchronizes mesh data name with object name

## 🔧 Tools Panel

### Visualization Tools

#### Split Normals Display
- **Operator**: `ToggleSplitNormalsOperator`
- **Function**: Toggles `space.overlay.show_split_normals`
- **Purpose**: Visualizes custom normal directions as lines
- **Use Cases**: Normal map troubleshooting, hard edge validation

#### Face Orientation Display
- **Operator**: `ToggleFaceOrientationOperator`
- **Function**: Toggles `space.overlay.show_face_orientation`
- **Purpose**: Shows face normals (blue=front, red=back)
- **Use Cases**: Flipped face detection, normal direction validation

#### UV Checker Material
- **Operator**: `ToggleUVCheckerMaterialOperator`
- **Function**: Applies/removes procedural UV checker pattern
- **Features**:
  - Saves original materials before applying checker
  - Generates 2048×2048 COLOR_GRID procedural texture
  - Restores original materials when toggled off
  - **Warning**: Materials can be lost if not properly restored

### Asset Import Tools

#### Humanoid Test Model
- **Operator**: `ImportHumanoidMesh`
- **Function**: Imports reference humanoid FBX model
- **Location**: Imports at 3D cursor position
- **Purpose**: Provides standardized test geometry for diagnostics
- **File**: `beemeral-diagnoser/models/Humanoid.fbx`

## 📋 Usage Workflow

### Basic Diagnostic Workflow
1. **Select Object**: Choose mesh object in viewport
2. **Execute Diagnoser**: Click "Execute Diagnoser" button
3. **Review Object Info**: Check vertex counts, triangle density
4. **Validate Object Checks**: Review origin position, n-gons, naming
5. **Apply Corrections**: Use built-in tools to fix detected issues
6. **Re-diagnose**: **IMPORTANT** - Click "Execute Diagnoser" again after ANY changes

### ⚠️ Important: Manual Re-execution Required

**The diagnoser does NOT automatically update when you modify the mesh.** You must manually click "Execute Diagnoser" after:

- ✅ Using "Move Origin" button
- ✅ Selecting and fixing N-gons in Edit mode
- ✅ Making any mesh modifications (modeling, scaling, etc.)
- ✅ Changing object/mesh names
- ✅ Applying modifiers or transformations
- ✅ Switching to analyze a different object

**Why?** Re-running diagnostics on every mesh change would impact Blender's performance. Manual execution gives you control over when to analyze.

### Quality Assurance Checklist
- ✅ Triangle density < 700
- ✅ No N-gons detected
- ✅ Origin at bottom-center position
- ✅ Consistent object/mesh naming
- ✅ Appropriate vertex counts for use case

### Performance Optimization
- **High Triangle Density**: Consider mesh decimation
- **Excessive Split Normals**: Review hard edge usage
- **High UV Vertex Count**: Optimize UV layout efficiency


## 🔍 Core Functions Reference

### Primary Analysis Function
```python
def diagnose(obj) -> dict:
    """
    Comprehensive object analysis

    Args:
        obj: Blender mesh object

    Returns:
        dict: Complete analysis results including:
            - object_name: str
            - basic_vert_count: int
            - split_normal_vert_count: int
            - uv_vert_count: int
            - total_vert_count: int
            - size_magnitude: float
            - triangle_count: int
            - triangle_density: float
            - origin_at_bottom: bool
            - origin_at_center: bool
            - ngons: int
            - mesh_have_same_name: bool
    """
```

### Geometry Analysis Functions
```python
def count_triangles(obj) -> int:
    """Count triangulated faces (quads = 2 triangles)"""

def count_split_vertex(obj) -> int:
    """Count vertices with split normals"""

def count_uvs_vertex(obj) -> int:
    """Count unique UV coordinate vertices"""

def count_ngons(obj) -> int:
    """Count faces with >4 vertices"""

def get_object_size_magnitude(obj) -> float:
    """Calculate 3D diagonal size"""

def get_object_tri_density(obj) -> float:
    """Calculate triangles per unit size"""
```


