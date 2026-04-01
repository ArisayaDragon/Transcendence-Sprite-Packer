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
import sys
import subprocess
import os
import transcendence_sprite_packer.utils.primes as primes

def get_fps(in_dir):
    num_imgs = len([f for f in os.listdir(in_dir) if '.png' in f])
    #min animation len should not be under 3s unless there are too few frames
    #max input fps is 20 (6s for rotation)
    if float(num_imgs)/20 < 3:
        input_fps = max(round(float(num_imgs)/3),1)
    else: input_fps = 20
    return input_fps
CMD_MAKE_VID = '''ffmpeg -y -r %s -i "%s.png" -c:v libx264 -vf "fps=30,scale=%s:%s" "%s.mp4"'''
def make_vid(in_dir, out_path, res_x, res_y):
    return CMD_MAKE_VID % (
        str(get_fps(in_dir)),
        "%04d",
        str(int(res_x)),
        str(int(res_y)),
        out_path)
CMD_MAKE_GIF = '''magick -loop 0 -delay %s -background none -dispose background "%s.png" -resize %s "%s.gif"'''
def make_gif(res, in_dir, out_path):
    delay = 100.0/get_fps(in_dir)
    return CMD_MAKE_GIF % (
        str(delay),
        "*",
        res,
        out_path)


CMD_MAKE = '''magick \
    \\( 0*1.png +append \\) \
    \\( 0*2.png +append \\) \
    \\( 0*3.png +append \\) \
    \\( 0*4.png +append \\) \
    \\( 0*5.png +append \\) \
    \\( 0*6.png +append \\) \
    \\( 0*7.png +append \\) \
    \\( 0*8.png +append \\) \
    \\( 0*9.png +append \\) \
    \\( 0*0.png +append \\) \
    -append -filter Mitchell -resize %s PNG32:"%s.png"'''
def get_facings(in_dir):
    return [f for f in os.listdir(in_dir) if '.png' in f]
def guess_dims(facings):
    num_facings = len(facings)
    prime_roots = primes.get_factors(num_facings)
    prime_roots.sort()
    if len(prime_roots) < 2:
        return 1, len(facings)
    while len(prime_roots) > 2:
        if prime_roots[0] > prime_roots[-1]:
            next_largest = prime_roots.pop(1)
            prime_roots[-1] = prime_roots[-1] * next_largest
        else:
            first = prime_roots.pop(0)
            prime_roots[0] = first * prime_roots[0]
    a, b = prime_roots
    x = min(a,b)
    y = max(a,b)
    return x, y
        




CMD_MAKE_CUST = '''magick \
    %s \
    -append -filter Mitchell -resize %s PNG32:"%s.png"'''
CMD_MAKE_ROW = '''\\( %s +append \\)'''
def make_rows_for_facings(facings, x, y):
    #number of rows is value in x
    #number of images in row is y
    #order is y minor x major
    rows = [CMD_MAKE_ROW for i in range(y)]
    cur_row = 0
    for facing in facings:
        if cur_row >= len(rows):
            cur_row = 0
        rows[cur_row] = rows[cur_row] % (facing + " %s")
        cur_row += 1
    rows = [row % "" for row in rows]
    return rows
def make_autosize(loc, name, tile_x, tile_y):
    facings = get_facings(loc)
    x, y = guess_dims(facings)
    print(x, y, tile_x, tile_y)
    res = str(tile_x*x) + 'x' + str(tile_y*y)
    rows = make_rows_for_facings(facings, x, y)
    row_str = " \\\n ".join(rows)
    return CMD_MAKE_CUST % (row_str, res, name), res

CMD_JPG = '''magick -size %s xc:black %s.png -composite -quality 100 %s.jpg'''
CMD_PNG = '''magick %s.png -background black -alpha remove -alpha off PNG24:%s_srgb.png'''

CMD_MASK_BMP = '''magick %s.png -channel A -separate -colorspace Gray -colors 256 -compress None -type Palette BMP3:%s_mask.bmp'''
CMD_MASK_PNG = '''magick %s.png -channel A -separate PNG24:%s_mask.png'''

def parse_loc(loc):
    loc_parts = loc.replace('\\','/').split('/')
    name = loc_parts[-1]
    return name

def make_cust_cmd(files_row_by_col):
    row_sub_cmds = []
    for row in files_row_by_col:
        row_sub_cmds.append(CMD_MAKE_ROW % ' '.join(row))
    return CMD_MAKE_CUST % (' '.join(row_sub_cmds),'%s','%s')

def custom_make(out, loc, tile_x, tile_y, frame_x=12, frame_y=10, anim_x=0, anim_y=0, frame_ids=None):
    pass


def gen_maps(out, loc, tile_x, tile_y, dest, **custom_make_kwargs):
    print('Processing %s >> %s' % (loc, dest))
    if custom_make_kwargs:
        return custom_make(out, loc, tile_x, tile_y, **custom_make_kwargs)
    name = os.path.join(out,parse_loc(dest).replace(' ','')).replace('\\','/')
    facings = get_facings(loc)
    num_facings = len(facings)
    res = str(tile_x*(num_facings/10)) + 'x' + str(tile_y*10)
    tile_res = str(tile_x) + 'x' + str(tile_y)
    #return subprocess.Popen(CMD_MAKE % (res,name), cwd=loc, shell=True)
    main_facing_cmd = (CMD_MAKE % (res,name),loc)
    if len(facings) % 10 > 0:
        main_facing_cmd, res = make_autosize(loc, name, tile_x, tile_y)
    return [
        (main_facing_cmd,loc),
        (CMD_PNG % (name,name),loc),
        (CMD_MASK_PNG %(name,name),loc),
        (make_vid(loc,name,tile_x,tile_y),loc),
        (make_gif(tile_res,loc,name),loc)]
