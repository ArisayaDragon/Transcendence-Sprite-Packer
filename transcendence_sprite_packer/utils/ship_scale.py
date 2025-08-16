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

def m_to_p(meters: float, im_sprite_ratio: float=1.0) -> int:
    return round((5 * (meters ** 0.68) * (1 / im_sprite_ratio)) + 0.5)

def p_to_m(pixels: int, im_sprite_ratio: float=1.0) -> float:
    return (pixels / 5) ** (1 / 0.68) * im_sprite_ratio
