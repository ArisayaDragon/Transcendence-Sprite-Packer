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
import imageio
import glob
import os
from transcendence_sprite_packer.utils.coord import Coord
from transcendence_sprite_packer.config.assembly_data import RowEntry

class AXIS:
    x = 'x'
    y = 'y'

def filter_images(path):
    search = os.path.join(path,"*.png")
    return glob.glob(search)

def get_immediate_files_by_ext(path: str, ext: str):
    for r, _, fs in os.walk(path):
        return [f for f in fs if f.lower().endswith(ext.lower())]

class SpriteCropper:
    def __init__(self, im_path: str, radial:bool=False):
        self.im_path = im_path
        self.im = None
        self.radial = radial
    def _load_im(self):
        if self.im is None:
            self.im = imageio.imread(self.im_path)
    def _unload_im(self):
        del self.im
        self.im = None
    def detect_first_occupied(self, increment: int=1, axis: str=AXIS.x) -> int:
        if increment == 0:
            raise ValueError('Increment cannot be 0, this would lead to an infinite loop. Recommended values are 1 or -1.')
        self._load_im()
        x, y, l = self.im.shape
        if axis == AXIS.x:
            for xi in range(0 if increment > 0 else x-1, -1 if increment < 0 else x, increment):
                for yi in range(y):
                    if self.im[yi, xi, 3] > 0:
                        return xi
        elif axis == AXIS.y:
            for yi in range(0 if increment > 0 else y-1, -1 if increment < 0 else y, increment):
                for xi in range(x):
                    if self.im[yi, xi, 3] > 0:
                        return yi
    def get_width_bounds(self) -> tuple[int, int]:
        self._load_im()
        first_x = self.detect_first_occupied(1, AXIS.x)
        last_x = self.detect_first_occupied(-1, AXIS.x)
        return first_x, last_x
    def get_height_bounds(self) -> tuple[int, int]:
        self._load_im()
        first_y = self.detect_first_occupied(1, AXIS.y)
        last_y = self.detect_first_occupied(-1, AXIS.y)
        return first_y, last_y
    def get_local_origin(self) -> Coord:
        self._load_im()
        x, y, l = self.im.shape
        return Coord(x/2, y/2)
    def save_tight_crop(self, im_out: str, dat_out: str|None = None) -> tuple[Coord, Coord]:
        self._load_im()
        x1, x2 = self.get_width_bounds()
        y1, y2 = self.get_height_bounds()
        c_raw = self.get_local_origin()
        size = Coord(x2-x1 + 1, y2-y1 + 1)
        c = Coord(c_raw.x - x1, c_raw.y - y1)
        imageio.imsave(im_out, self.im[x1:x2+1,y1:y2+1,:])
        self._unload_im()
        if not dat_out is None:
            with open(dat_out, 'w') as f:
                f.write('w,h,cx,cy\n')
                f.write(f'{size.x},{size.y},{c.x},{c.y}')
        return size, c

class SpritePacker:
    def __init__(self, config_row: RowEntry, im_dir: str, im_res_dir: str, im_crop_dir: str, im_out: str):
        self.config = config_row
        self.im_dir = im_dir
        self.im_res_dir = im_res_dir
        self.im_crop_dir = im_crop_dir
        self.im_out = im_out
        self.crop_data = None
        self.map_data = None
    def _generate_res_para(self): pass
    def _generate_crops_sync(self):
        im_files = get_immediate_files_by_ext(self.im_dir, '.png')
        for f in im_files:
            SpriteCropper(os.path.join(self.im_dir, f))


def get_width(im_path: str, radial:bool=False):
    print(im_path)
    im = imageio.imread(im_path)
    x, y, l = im.shape
    first_x, last_x = [-1,-1]
    for xi in range(x):
        for yi in range(y):
            if im[yi, xi, 3] > 0:
                first_x = xi
                break
        if first_x >= 0: break
    for xi in range(x):
        for yi in range(y):
            if im[yi, -1*xi-1, 3] > 0:
                last_x = x-xi-1
                break
        if last_x >= 0: break
    if radial:
        print(first_x, last_x, x)
        return first_x, last_x, x
    print(last_x - first_x, x)
    return last_x - first_x, x

def get_widest(path: str, radial:bool=False):
    if not radial:
        widest = 0
        widest_size = 1
        for widths in [get_width(im) for im in filter_images(path)]:
            width, size = widths
            if width > widest:
                widest = width
                widest_size = size
        return widest, widest_size
    if radial:
        least = -1
        greatest = 0
        widest_size = 1
        for widths in [get_width(im, radial) for im in filter_images(path)]:
            width_least, width_greatest, size = widths
            if width_least < least or least == -1:
                least = width_least
                widest_size = size
            if width_greatest > greatest:
                greatest = width_greatest
                widest_size = size
        return greatest-least, widest_size

if __name__ == '__main__':
    import sys
    _, path, output, radial = sys.argv
    radial = int(radial)
    with open(output, 'w') as f: f.write("%s,%s" % get_widest(path, radial))
