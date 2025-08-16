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
from transcendence_sprite_packer.utils.coord import Coord, AXIS
from transcendence_sprite_packer.config.assembly_data import RowEntry
import transcendence_sprite_packer.utils.primes as primes
from transcendence_sprite_packer.utils.anim import get_fps

class SpriteCropper:
    def __init__(self, im_path: str, radial:bool=False):
        '''worker class that handles a lot of basic image tasks'''
        self.im_path = im_path
        self.im = None
        self.radial = radial
    def _load_im(self):
        if self.im is None:
            self.im = imageio.imread(self.im_path, pilmode='RGBA')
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
        imageio.imwrite(im_out, self.im[y1:y2+1,x1:x2+1,:])
        self._unload_im()
        if not dat_out is None:
            with open(dat_out, 'w') as f:
                f.write('w,h,cx,cy\n')
                f.write(f'{size.x},{size.y},{c.x},{c.y}')
        return size, c

    