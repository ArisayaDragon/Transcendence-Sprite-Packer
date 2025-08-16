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

import os

def get_fps(in_dir):
    num_imgs = len([f for f in os.listdir(in_dir) if '.png' in f])
    #min animation len should not be under 3s unless there are too few frames
    #max input fps is 20 (6s for rotation)
    if float(num_imgs)/20 < 3:
        input_fps = max(round(float(num_imgs)/3),1)
    else: input_fps = 20
    return input_fps
