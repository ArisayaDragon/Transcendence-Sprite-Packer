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

class Coord:
    def __init__(self, x: int|float, y:int|float):
        self.x = x
        self.y = y
    def __str__(self):
        return f'<{self.x},{self.y}>'

class CropCoords:
    def __init__(self, crop_pos: Coord, crop_dims: Coord, center_offset: Coord):
        self.pos = crop_pos
        self.size = crop_dims
        self.center_offset = center_offset

class AXIS:
    x = 'x'
    y = 'y'
