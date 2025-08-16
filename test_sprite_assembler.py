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

from transcendence_sprite_packer.sheet_generator.assembler_orchestrator import SpriteAssemblerOrchestrator
from transcendence_sprite_packer.sheet_generator.worker_pool import get_global_worker_pool, close_global_worker_pool


async def main(pool):
    sao = SpriteAssemblerOrchestrator(
        pool,
        '../Transcendence_Blender_Renders_4.x/assembly_data.tssd',
        '../Transcendence_Blender_Renders_4.x',
        max_assembly_concurrency=4)
    await sao.run(
        pack_sprite=True,
        classic_sprite=True,
        anim_gif=True,
        anim_mp4=True,
        hero_im=True,
        scale_samples=[0,60,240,270,300],
        cleanup_temp_dirs=True
        )
    print('***All assets should be successfully generated. No additional worker messages or status checks should be getting emitted***')


if __name__ == '__main__':
    pool = get_global_worker_pool()
    try:
        asyncio.run(main(pool))
    except KeyboardInterrupt:
        #suppress superfluous stacktrace
        print('Exiting due to keyboard interrupt.')
    except:
        raise #just re-raise
    finally:
        close_global_worker_pool()
        print('**Worker pool closed gracefully**')