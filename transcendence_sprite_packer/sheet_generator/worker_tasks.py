'''
   Copyright 2025 Alex "Arisaya" Huitric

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

import imageio.v3 as imageio
import numpy
import os
import rpack
import shutil

from multiprocessing.pool import Pool
from transcendence_sprite_packer.utils.coord import Coord, CropCoords
from transcendence_sprite_packer.sheet_generator.sprite_cropper import SpriteCropper
from transcendence_sprite_packer.utils.anim import get_fps
from transcendence_sprite_packer.config.exr_config import EXRConfig


def worker_get_im_dims(path: str):
    y, x, c = imageio.imread(path, pilmode='RGBA').shape
    return Coord(x, y)

def worker_get_sprite_bounds(path: str):
    sprite = SpriteCropper(path)
    return sprite.get_width_bounds()

def worker_gen_crop(im_src: str, im_out: str, dat_out: str|None=None):
    sprite = SpriteCropper(im_src)
    return sprite.save_tight_crop(im_out, dat_out)

def worker_resize_img(im_src: str, im_out: str, new_x: int, new_y: int):
    import subprocess as sp
    #cmd = f"magick {im_src} -resize {new_x}x{new_y} {im_out}"
    cmd = ['magick', im_src, '-resize', f'{new_x}x{new_y}', im_out]
    sp.call(cmd)#, shell=True)

def worker_exr_to_png(im_src: str, config: EXRConfig, im_out: str):
    import subprocess as sp
    #cmd = f'magick {im_src} -set colorspace RGB -colorspace sRGB {im_out}'
    cmd = ['magick', im_src, '-set', 'colorspace', config.set_colorspace, '-colorspace', config.colorspace, '-evaluate', 'multiply', str(config.multiplier), '-gamma', str(config.gamma), im_out]
    sp.call(cmd)#, shell=True)

def worker_spin_anim_gif(im_dir: str, anim_out: str):
    import subprocess as sp
    fps = get_fps(im_dir)
    #files = [os.path.join(im_dir, f) for f in get_immediate_files_by_ext(im_dir, '.png')]
    cmd = ['magick', '-loop', '0', '-delay', f'{100.0/fps}', '-background', 'none', '-dispose', 'background']
    cmd.append(os.path.join(im_dir,'*.png'))
    cmd.append(anim_out)
    sp.call(cmd)

def worker_spin_anim_mp4(im_dir: str, im_dims: Coord, anim_out: str):
    import subprocess as sp
    fps = get_fps(im_dir)
    if im_dims.x % 2 == 1: im_dims.x += 1
    if im_dims.y % 2 == 1: im_dims.y += 1
    cmd = ['ffmpeg', '-y', '-r', f'{fps}', '-i', os.path.join(im_dir, '%04d.png').replace('\\','/'), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-vf', f'fps=30,scale={im_dims.x}:{im_dims.y}', anim_out]
    sp.call(cmd)

def worker_build_classic_sheet(res_files: list[str], facing_dims: Coord, sprite_array_dims: Coord, out_file: str):
    num_slots = sprite_array_dims.x * sprite_array_dims.y
    if num_slots < len(res_files):
        raise RuntimeError(f'Failed to generate classic sprite sheet: sprite sheet dims calculated as {sprite_array_dims}={num_slots} but got {len(res_files)} facings to insert')
    #compute canvas size
    y = facing_dims.y
    x = facing_dims.x
    #create the canvas
    canvas = numpy.ndarray((y * sprite_array_dims.y, x * sprite_array_dims.x, 4), dtype=numpy.uint8)
    #classic sprite need to be placed in top->bottom then left->right order
    for sxi in range(sprite_array_dims.x):
        if not res_files: break
        for syi in range(sprite_array_dims.y):
            if not res_files: break
            im = imageio.imread(res_files.pop(0), pilmode='RGBA')
            stx = x * sxi
            sty = y * syi
            canvas[sty:sty + y, stx:stx + x, :] = im
    imwrite_all_formats(out_file, canvas)

def imwrite_all_formats(out_file, canvas: numpy.ndarray, png=True, jpg=True, png_mask=True, bmp_mask=False):
    #save png
    if png:
        imageio.imwrite(out_file, canvas)
    #save jpg
    if jpg:
        imageio.imwrite(out_file.replace('.png','.jpg'), canvas[:,:,:3], quality=97)
    #save alpha bmp
    if bmp_mask:
        imageio.imwrite(out_file.replace('.png','-mask.bmp'), canvas[:,:,3])
    #save alpha png
    if png_mask:
        canvas[:,:,0] = canvas[:,:,3]
        canvas[:,:,1] = canvas[:,:,3]
        canvas[:,:,2] = canvas[:,:,3]
        imageio.imwrite(out_file.replace('.png','-mask.png'), canvas)

def worker_gen_hero_im(im_src: str, im_out: str):
    import subprocess as sp
    #cmd = f'magick {im_src} -resize 320x320 {im_out}'
    cmd = ['magick', im_src, '-resize', '320x320', im_out]
    sp.call(cmd)#, shell=True)
    im = imageio.imread(im_out, pilmode='RGBA')
    imwrite_all_formats(out_file=im_out, canvas=im, png=False)

def worker_build_packed_sheet(crop_files: list[str], crop_pos: list[CropCoords], out_file: str):
    #figure out the canvas size
    biggest_x = 0
    biggest_y = 0
    for crop_dat in crop_pos:
        x_lim = crop_dat.pos.x + crop_dat.size.x
        y_lim = crop_dat.pos.y + crop_dat.size.y
        if x_lim > biggest_x:
            biggest_x = x_lim
        if y_lim > biggest_y:
            biggest_y = y_lim
    #create the canvas
    canvas = numpy.ndarray((biggest_y, biggest_x, 4), dtype=numpy.uint8)
    print(f'canvas size is: {canvas.shape}')
    csv_lines = ["i,x,y,w,h,cx,cy"]
    #load each image and insert it
    for i in range(len(crop_files)):
        file = crop_files[i]
        crop_dat = crop_pos[i]
        im = imageio.imread(file, pilmode='RGBA')
        px = crop_dat.pos.x
        py = crop_dat.pos.y
        sx = crop_dat.size.x
        sy = crop_dat.size.y
        pxe = px + sx
        pye = py + sy
        canvas[py:pye, px:pxe, :] = im
        csv_lines.append(f"{i},{px},{py},{sx},{sy},{crop_dat.center_offset.x},{crop_dat.center_offset.y}")
    imageio.imwrite(out_file, canvas)