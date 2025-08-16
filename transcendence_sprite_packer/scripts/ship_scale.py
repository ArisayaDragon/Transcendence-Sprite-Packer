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
from transcendence_sprite_packer.utils.ship_scale import m_to_p, p_to_m

if __name__ == '__main__':
    import sys

    try:
        try:
            _, value, units = sys.argv
            est = False
        except:
            _, value, units, est = sys.argv
            est = float(est)
        value = float(value)
    except:
        print('Usage: python ship_scale.py [size] [units] [opt:est], where units is the desired output units in px or meters, when giving the opposite input')
        print('value may be non-integer, but must be a real number')
        print('est must be a positive real number, or omitted (Default=1.0). It specifies the expected fraction of the widest frame that the ship occupies width-wise.')
        quit()
        
    if units in ['px', 'p', 'pixels']:
        print(m_to_p(value) if not est else m_to_p(value, est))
    elif units in ['m', 'meters']:
        print(p_to_m(value) if not est else p_to_m(value, est))
    else:
        print('Units must be px, p, or pixels for pixels, or m or meters for meters')

