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
import asyncio

from transcendence_sprite_packer.sheet_generator.sprite_assembler import SpriteAssembler
from transcendence_sprite_packer.sheet_generator.worker_pool import get_global_worker_pool, close_global_worker_pool
from transcendence_sprite_packer.config.assembly_data import parse_row
from transcendence_sprite_packer.config.exr_config import EXRConfig, DEFAULT_EXR_CONFIG

class PresetTest:
    def __init__(self, row: str, im_source: str, exr_config = DEFAULT_EXR_CONFIG):
        self.row = row
        self.im_source = im_source
        self.exr = exr_config

class Presets:
    fast = PresetTest('TSB_Domain_Drone_MicroA|7m', '../Transcendence_Blender_Renders_2.9')
    normal = PresetTest('TSB_VSS_Asp|40m' , '../Transcendence_Blender_Renders_2.9')
    slow = PresetTest('TSB_VSS_Carrier|500m', '../Transcendence_Blender_Renders_2.9')
    extreme = PresetTest('TSB_VSS_Anaconda|3980m', '../Transcendence_Blender_Renders_2.9')
    exr_fast = PresetTest('TSB_Domain_Drone_MicroA|7m', '../Transcendence_Blender_Renders_3.3', EXRConfig(exposure_value=0.5))
    exr_normal = PresetTest('TSB_VSS_Asp|40m' , '../Transcendence_Blender_Renders_3.3', EXRConfig(exposure_value=0.5))
    exr_slow = PresetTest('TSB_VSS_Carrier|500m', '../Transcendence_Blender_Renders_3.3', EXRConfig(exposure_value=0.5))
    exr_extreme = PresetTest('TSB_VSS_Anaconda|3980m', '../Transcendence_Blender_Renders_3.3', EXRConfig(exposure_value=0.5))

async def main(test: PresetTest):
    test_row = test.row
    row_dat = parse_row(test_row)
    sp = SpriteAssembler(
        pool,
        row_dat,
        im_source_dir=test.im_source,
        exr_config=test.exr
    )
    future_sprite = asyncio.create_task(sp.make_sprite(
        pack_sprite=True,
        classic_sprite=True,
        anim_gif=True,
        anim_mp4=True,
        hero_im=True,
        scale_samples=[0,60,240,270,300],
        ))
    while sp.check_pending():
        await asyncio.sleep(1)
    print('===check pending is completed. There should be no further sprite worker messages beyond this point, only a message about asyncio tasks closing out===')
    while not future_sprite.done():
        print('!!!WARNING: This should never print --- this means that sp.check_pending() returned true before make_sprite was done!!!')
        await asyncio.sleep(1)
    print('===all asyncio tasks closed out cleanly===')


if __name__ == '__main__':
    pool = get_global_worker_pool()
    try:
        asyncio.run(main(Presets.exr_slow))
    except KeyboardInterrupt:
        #suppress superfluous stacktrace
        print('Exiting due to keyboard interrupt.')
    except:
        raise #just re-raise
    finally:
        close_global_worker_pool()