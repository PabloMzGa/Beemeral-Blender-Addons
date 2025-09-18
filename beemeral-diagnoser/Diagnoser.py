import bpy
import bmesh
import math
import mathutils
from collections import defaultdict, Counter

# Methods


def check_correct_import(obj):
    """Check if object has been imported and selected."""
    return obj is not None


def count_ngons(obj):
    """Check if there are N-gons."""
    # Go to object mode so that we can select
    bpy.ops.object.mode_set(mode='OBJECT')
    ngon_counter = 0
    for p in obj.data.polygons:
        if len(p.vertices) > 4:
            ngon_counter += 1
    return ngon_counter


def triangulate_object(obj):
    """Triangulate the mesh."""
    me = obj.data
    # Get a BMesh representation
    bm = bmesh.new()
    bm.from_mesh(me)

    bmesh.ops.triangulate(bm, faces=bm.faces[:])

    # Finish up, write the bmesh back to the mesh
    bm.to_mesh(me)
    bm.free()


def count_triangles(obj):
    """Returns how many triangles the mesh has."""
    bpy.ops.object.mode_set(mode='OBJECT')
    counter = 0
    for p in obj.data.polygons:
        if len(p.vertices) == 3:
            counter += 1
        elif len(p.vertices) == 4:
            counter += 2
    return counter


def count_uvs_vertex(obj):
    """Count UV vertices."""
    # Check if the object has UV layers
    if not obj.data.uv_layers or not obj.data.uv_layers.active:
        return 0  # No UV layers, return 0

    # Store all UV vertex locations
    uv_coords = []
    for loop in obj.data.loops:
        uv_loc = obj.data.uv_layers.active.data[loop.index].uv
        uv_coords.append(tuple(map(lambda x: round(x, 3), uv_loc[:])))

    # Keep only the unique ones and count them
    return len(set(uv_coords))


def count_split_vertex(obj):
    """Count split vertices."""
    obj.data.calc_normals_split()
    polygons = obj.data.polygons

    vertex_map = defaultdict(list)
    for poly in polygons:
        for v_ix, l_ix in zip(poly.vertices, poly.loop_indices):
            vertex_map[v_ix].append(l_ix)

    split_counter = 0
    for vertex_id in vertex_map:
        temp_loops = []
        for loop in vertex_map[vertex_id]:
            temp_vector = obj.data.loops[loop].normal
            # Converting this to string is terrible but I can't get the vectors to work
            temp_loops.append(str(temp_vector))

        counter_object = Counter(temp_loops)
        num_values = len(counter_object.keys())
        split_counter += num_values
    return split_counter


def get_object_size_magnitude(obj):
    """Calculate the magnitude of the object's dimensions."""
    return math.sqrt(obj.dimensions[0]**2 + obj.dimensions[1]**2 + obj.dimensions[2]**2)


def get_object_tri_density(obj):
    """Calculate triangle density."""
    magnitude = get_object_size_magnitude(obj)

    # Count the number of triangles in the object
    tri_count = 0
    mesh = obj.data
    for face in mesh.polygons:
        if len(face.vertices) == 3:
            tri_count += 1
        elif len(face.vertices) == 4:
            tri_count += 2

    # Handle edge cases
    if magnitude == 0:
        if tri_count == 0:
            return 0  # No triangles, no size
        else:
            return float('inf')  # Has triangles but no size = infinite density

    # Normal case: divide triangle count by magnitude
    return tri_count / magnitude


def check_origin_at_center(obj, margin=0.001):
    """
    Checks if the origin of the given object is in the middle of its x and y axis.
    Returns True if it is, and False otherwise.
    """
    # Get the local bounding box coordinates of the object
    bounding_box = obj.bound_box

    # Calculate the local center of the bounding box along X and Y axes
    local_center_x = (bounding_box[0][0] + bounding_box[6][0]) / 2
    local_center_y = (bounding_box[0][1] + bounding_box[6][1]) / 2

    # Get the world coordinates of the local center
    world_center = obj.matrix_world @ mathutils.Vector((local_center_x, local_center_y, 0))

    # Compare the world center coordinates with the object's origin
    return (math.isclose(obj.location[0], world_center.x, abs_tol=margin) and
            math.isclose(obj.location[1], world_center.y, abs_tol=margin))


def check_origin_at_bottom(obj, margin):
    """
    Check if the origin of a given object is at the bottom of the z-axis with a given margin.

    :param obj: The object to check.
    :param margin: The margin to add to the bottom of the object's bounding box.
    :return: True if the origin is at the bottom of the z-axis, False otherwise.
    """
    # Get the z-coordinate of the origin
    z = obj.location[2]

    # Get the minimum z-coordinate of the object's bounding box and add the margin
    vertices = [obj.matrix_world @ mathutils.Vector(v) for v in obj.bound_box]
    min_z = min(v.z for v in vertices) + margin

    # Check if the z-coordinate is equal to or less than the minimum z-coordinate of the bounding box
    return z <= min_z


def check_mesh_have_same_name(obj):
    """Check if mesh and object have the same name."""
    return obj.name == obj.data.name


def diagnose(obj):
    """Main diagnostic function."""
    obj_name = obj.name
    basic_vert_count = len(obj.data.vertices)
    split_normal_vert_count = count_split_vertex(obj)
    uv_vert_count = count_uvs_vertex(obj)
    total_vert_count = split_normal_vert_count + uv_vert_count
    size_magnitude = round(get_object_size_magnitude(obj), 2)
    triangle_count = count_triangles(obj)
    triangle_density = get_object_tri_density(obj)

    return {
        "object_name": obj_name,
        "basic_vert_count": basic_vert_count,
        "split_normal_vert_count": split_normal_vert_count,
        "uv_vert_count": uv_vert_count,
        "total_vert_count": total_vert_count,
        "size_magnitude": size_magnitude,
        "triangle_count": triangle_count,
        "triangle_density": triangle_density,
        "origin_at_bottom": check_origin_at_bottom(obj, 0.001),
        "origin_at_center": check_origin_at_center(obj, 0.001),
        "ngons": count_ngons(obj),
        "mesh_have_same_name": check_mesh_have_same_name(obj),
    }
