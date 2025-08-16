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

from transcendence_sprite_packer.utils.ship_scale import m_to_p

class ParseException(Exception): pass

class UNITS:
    P = 'p'
    PIXELS = 'p'
    M = 'm'
    METERS = 'm'
    valid = {'p', 'm'}

class RowEntry(object):
    def __init__(self,
            f_in: str,
            x:int,
            y:int|None=None,
            f_out:str|None=None,
            units:str|None=None,
            est:float|None=None,
            radial:bool=False,
            locked:bool=False):
        self.locked = locked
        self.radial = radial
        self.f_in = f_in
        self.f_out = f_out if f_out else f_in
        units = units if units else UNITS.P
        self.units = units
        if not units in UNITS.valid:
            raise ValueError(f'On {f_in}, "{units}" is not a valid unit type. Please use one of: {UNITS.valid}')
        if locked and units != UNITS.P:
            raise ValueError(f'On {f_in}, locked pixel dimensions were provided, but unit type was not set to "p" (pixels)')
        if x != y and units != UNITS.P:
            raise ValueError(f'On {f_in}, non-square dimensions were provided, but unit type was not set to "p" (pixels)')
        self.x = int(x)
        self.y = int(y) if y else int(x)
        est = float(est) if est else 1.0
        if est < 0: est = -1.0/est
        self.est = est
        self.xo = self.x
        self.yo = self.y
        self.recompute_x_y(est)
    def recompute_x_y(self, ratio: float):
        '''recomputes the target x and y dims based on the actual size of the sprite vs its image canvas (ratio=sprite/canvas), unless it is locked.'''
        if self.locked: return
        self.est = ratio
        units = self.units
        if units == UNITS.M:
            self.x = m_to_p(self.xo, ratio)
            self.y = m_to_p(self.yo, ratio)
        elif units == UNITS.P: 
            self.x = int(self.xo * ratio)
            self.y = int(self.yo * ratio)
        else: raise ValueError('units must start with m or p')

def parse_row(row: str, row_num: int=-1) -> RowEntry|None:
    row = row.strip()
    locked = False
    if not row: return None
    if row[0] == '#': return None
    row = row.split('#')[0].strip()
    if '>' in row:
        row, f_out = row.split('>')
    else:
        f_out = ''
    try:
        f_in, dims = row.split('|')
    except:
        raise ParseException(f'Parse error in row {row_num}: "{row}"\n\tDid not contain one "|" separator splitting the sprite source directory and required size data. Ex: My_Ship|100m for a 100m long ship.')
    if 'p' in dims:
        dims, est = dims.split('p')
        units = 'p'
    elif 'm' in dims:
        dims, est = dims.split('m')
        units = 'm'
    else:
        units = 'p'
        est = ''
    if 'r' in dims:
        radial = True
        dims, _ = dims.split('r')
    else:
        radial = False
    if '*' in est:
        _, est = est.split('*')
    else:
        est = ''
    try:
        est = float(est) if est else 1.0
    except:
        raise ParseException(f'Parse error in row {row_num}: "{row}"\n\t"Est" (Estimated Ratio) field specified as "{est}" could not be parsed. This should normally be empty (Ex: My_Ship|100m) so it can be auto-computed from the source images, or specified via: My_Ship|100m*0.9 for a ship that uses 90% (0.9) of the width of the source renders.')
    if ',' in dims:
        try:
            x, y = dims.split(',')
        except:
            raise ParseException(f'Parse error in row {row_num}: "{row}"\n\tx,y coordinate syntax specified as "{dims}" but could not be successfully parsed. This should normally be a single number (Ex: My_Ship|100m) assuming a square source render, specified as a rectangular desired image of size in X,Y pixels (Ex: My_Ship|100,90p), or specified as a locked rectangular image that should not be resized in X,Y pixels (Ex: My_Ship|100x90p)')
    elif 'x' in dims:
        try:
            x, y = dims.split('x')
        except:
            raise ParseException(f'Parse error in row {row_num}: "{row}"\n\tx,y coordinate syntax specified as "{dims}" but could not be successfully parsed. This should normally be a single number (Ex: My_Ship|100m) assuming a square source render, specified as a rectangular desired image of size in X,Y pixels (Ex: My_Ship|100,90p), or specified as a locked rectangular image that should not be resized in X,Y pixels (Ex: My_Ship|100x90p)')           
        locked = True
    else:
        x = dims
        y = x
    try:
        x = int(x)
        assert x > 0
    except:
        raise ParseException(f'Parse error in row {row_num}: "{row}"\n\tx dimension "{x}" could not be parsed to a natural number (whole nubmer > 0)')
    try:
        y = int(y)
        assert y > 0
    except:
        raise ParseException(f'Parse error in row {row_num}: "{row}"\n\ty dimension "{y}" could not be parsed to a natural number (whole nubmer > 0)')
    if x != y and units != 'p':
        raise ParseException(f'Parse error in row {row_num}: "{row}"\n\tWhen a non-square image is specified, the output size must be specified in pixels "p" not meters "m"')
    return RowEntry(f_in,x,y,f_out,units,est,radial,locked)
