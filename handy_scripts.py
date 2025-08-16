'''
   Copyright © 2025 Alex "Arisaya" Huitric

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License. 
'''
## handy scripts for blender console

### 360 frames ###


#set currently selected object as target obj
target_obj = C.selected_objects[0]

#set 120 degrees rotation

from math import radians
def set_dummy_anim_rot():
    for i in range(1,361):
        bpy.context.scene.frame_set(i)
        target_obj.location = (0,0,0)
        target_obj.rotation_euler = (radians(90),0,radians((i-1)*-1))
        target_obj.keyframe_insert('location')
        target_obj.keyframe_insert('rotation_euler')
    bpy.context.scene.frame_set(1)

set_dummy_anim_rot()

#set currently selected object as target obj
target_obj = C.selected_objects[0]

#set 120 degrees rotation

from math import radians
def set_dummy_anim_rot():
    for i in range(1,121):
        bpy.context.scene.frame_set(i)
        target_obj.location = (0,0,0)
        target_obj.rotation_euler = (radians(90),0,radians((i-1)*-3))
        target_obj.keyframe_insert('location')
        target_obj.keyframe_insert('rotation_euler')
    bpy.context.scene.frame_set(1)

set_dummy_anim_rot()

#move thing on every frame of animation and set keyframe
def set_dummy_anim_coords(scale_x,scale_y,scale_z):
    for i in range(1,121):
        bpy.context.scene.frame_set(i)
        target_obj.location = (0,0,0)
        target_obj.scale = (scale_x,scale_y,scale_z)
        target_obj.keyframe_insert('location')
        target_obj.keyframe_insert('scale')
    bpy.context.scene.frame_set(1)

set_dummy_anim_coords(

#########################################


from math import radians
def set_dummy_anim_base_rot(x=90,y=0):
    for i in range(1,121):
        bpy.context.scene.frame_set(i)
        target_obj.rotation_euler = (radians(x),y,radians((i-1)*-3))
        target_obj.keyframe_insert('rotation_euler')
    bpy.context.scene.frame_set(1)

set_dummy_anim_base_rot(


#########################################


def set_dummy_anim_offset(x=0,y=0,z=0):
    for i in range(1,121):
        bpy.context.scene.frame_set(i)
        target_obj.location = (x,y,z)
        target_obj.keyframe_insert('location')
    bpy.context.scene.frame_set(1)

set_dummy_anim_offset(


#########################################

def reparent_obj(obj,parent=None):
    if obj.parent:
        matrix_copy = obj.matrix_world.copy()
        obj.parent = parent
        obj.matrix_world = matrix_copy

def delete_and_reparent(obj):
    bpy.ops.object.select_all(action='DESELECT')
    for child in obj.children:
        reparent_obj(child,obj.parent)
    obj.select = True
    bpy.ops.object.delete()

def delete_selected():
    for obj in C.selected_objects:
        delete_and_reparent(obj)

delete_selected()

####

to_parent = [o for o in C.selected_objects]

def parent_obj(obj,parent=None):
    matrix_copy = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = matrix_copy

for o in to_parent: parent_obj(o, target_obj)

#########################################

def remove_child_animations(obj):
    for child in obj.children:
        remove_child_animations(child)
        child.animation_data_clear()


#########################################

def zero_deltas(obj):
    obj.location += obj.delta_location
    obj.delta_location = Vector((0,0,0))
    obj.rotation_quaternion += obj.delta_rotation_quaternion
    obj.delta_rotation_quaternion = Vector((1,0,0,0))
    obj.scale.x *= obj.delta_scale.x
    obj.scale.y *= obj.delta_scale.y
    obj.scale.z *= obj.delta_scale.z
    obj.delta_scale = Vector((1,1,1))

for o in C.selected_objects: zero_deltas(o)

#########################################

from mathutils import Vector, Quaternion, Matrix
import bpy

def clean_rounding(vector, places):
    vector = vector * (10 ** places)
    vector.x = float(int(vector.x)) / (10 ** places)
    vector.y = float(int(vector.y)) / (10 ** places)
    vector.z = float(int(vector.z)) / (10 ** places)
    return vector

def recursive_fix_scaling(parent_obj, skips=None, force=None, closeness_factor = 6):
    if skips is None: skips = {}
    if force is None: force = {}
    local_scale = parent_obj.matrix_local.to_scale()
    if closeness_factor:
        local_Scale = clean_rounding(local_scale, closeness_factor)
    parent_offset = None
    if parent_obj.name in force or not ((local_scale.x == local_scale.y and local_scale.y == local_scale.z) or parent_obj.name in skips):
        if parent_obj.parent:
            parent_offset = parent_obj.matrix_world.to_translation() - parent_obj.parent.matrix_world.to_translation()
        else:
            parent_offset = parent_obj.matrix_world.to_translation()
    for obj in parent_obj.children:
        recursive_fix_scaling(obj, skips, force, closeness_factor)
        if parent_offset:
            child_location = obj.matrix_world.to_translation()
            child_scale = obj.matrix_local.to_scale()
            if closeness_factor:
                child_scale = clean_rounding(child_scale, closeness_factor)
            if not (child_scale.x == child_scale.y and child_scale.y == child_scale.z):
                obj.matrix_world = Matrix.Translation(-0.5 * parent_offset) * obj.matrix_world
                continue
                if obj.name == 'Mesh01':
                    print(child_scale.x, child_scale.y, child_scale.z)
                vt = child_location - parent_offset
                vq = obj.matrix_world.to_quaternion()
                vs = obj.matrix_world.to_scale()
                ml=Matrix.Translation(vt)
                mr=vq.to_matrix().to_4x4()
                ms=Matrix.Scale(vs[0],4,(1,0,0))*Matrix.Scale(vs[1],4,(0,1,0))*Matrix.Scale(vs[2],4,(0,0,1))
                obj.matrix_world=ml*mr*ms

def scan_and_fix_bad_scaling(skips = None, force = None, closeness_factor = 0):
    if skips is None: skips = {}
    if force is None: force = {}
    for obj in bpy.data.objects:
        recursive_fix_scaling(obj, skips, force, closeness_factor)

scan_and_fix_bad_scaling(


def get_relative_world_offset(obj):
    if obj.parent:
        parent_offset = obj.matrix_world.to_translation() - obj.parent.matrix_world.to_translation()
    else:
        parent_offset = obj.matrix_world.to_translation()
    return parent_offset

get_relative_world_offset(C.selected_objects[0])