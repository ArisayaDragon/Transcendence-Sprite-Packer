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
from transcendence_sprite_packer.utils.coord import Coord
from transcendence_sprite_packer.config.assembly_data import RowEntry
import transcendence_sprite_packer.utils.primes as primes
from transcendence_sprite_packer.utils.anim import get_fps


def get_classic_dims(num_facings: int) -> Coord:
    #well-defined facing counts:
    well_known = {
        360: (20, 18),
        180: (15, 12),
        120: (12, 10),
        90: (10, 9),
        60: (10, 6),
        40: (40, 1),
        20: (20, 1),
    }
    if num_facings in well_known:
        coord = well_known[num_facings]
        return Coord(coord[0], coord[1])
    else:
        return guess_dims(num_facings)

def guess_dims(num_facings: int) -> Coord:
    prime_roots = primes.get_factors(num_facings)
    prime_roots.sort()
    if len(prime_roots) < 2:
        return Coord(1, num_facings)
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
    return Coord(x, y)

