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
import asyncio
import os
import shutil
from multiprocessing.pool import Pool
from transcendence_sprite_packer.sheet_generator.sprite_assembler import SpriteAssembler
from transcendence_sprite_packer.config.exr_config import EXRConfig, DEFAULT_EXR_CONFIG
from transcendence_sprite_packer.config.assembly_data import parse_row
from transcendence_sprite_packer.utils.fs import clean_dir

class SpriteAssemblerOrchestrator:
    def __init__(
            self,
            pool: Pool,
            config_file: str,
            sprite_dir: str,
            temp_dir: str='.TEMP',
            outputs_dir: str='outputs',
            max_assembly_concurrency: int=1,
            exr_config: EXRConfig=DEFAULT_EXR_CONFIG
            ):
        os.makedirs(temp_dir, exist_ok=True)
        os.makedirs(outputs_dir, exist_ok=True)
        self.temp_dir = temp_dir
        self.max_concurrency = max_assembly_concurrency
        self.exr_config = exr_config
        self.assemblers: list[SpriteAssembler] = []
        with open(config_file) as f:
            for l in f.readlines():
                row = parse_row(l)
                if row is None: pass
                else:
                    self.assemblers.append(SpriteAssembler(
                        pool=pool,
                        config_row=row,
                        im_source_dir=sprite_dir,
                        work_temp_dir=temp_dir,
                        im_final_dir=outputs_dir,
                        exr_config=self.exr_config,
                    ))
    async def run(
            self,
            pack_sprite: bool = False,
            classic_sprite: bool = True,
            hero_im: bool = True,
            scale_samples: list[int]|None = None,
            anim_mp4: bool = True,
            anim_gif: bool = True,
            cleanup_temp_dirs: bool = True,
            ):
        pending: list[SpriteAssembler] = [assembler for assembler in self.assemblers]
        running: list[SpriteAssembler] = []
        make_sprite_tasks: list[asyncio.Task] = []
        while pending:
            while len(running) < self.max_concurrency and pending:
                assembler = pending.pop(0)
                # we only care about concurrency for the tasks monitored in check_pending
                # as a result, we can skip awaiting for make_sprite
                future_make_sprite = asyncio.create_task(assembler.make_sprite(
                    pack_sprite=pack_sprite,
                    classic_sprite=classic_sprite,
                    hero_im=hero_im,
                    scale_samples=scale_samples,
                    anim_mp4=anim_mp4,
                    anim_gif=anim_gif,
                ))
                running.append(assembler)
                make_sprite_tasks.append(future_make_sprite)
            await asyncio.sleep(1)
            cur_running: list[SpriteAssembler] = running
            running = []
            for assembler in cur_running:
                if assembler.check_pending():
                    running.append(assembler)
            print(f'Current status:\n\tPending: {len(pending)}\n\tRunning: {len(running)}/{self.max_concurrency}\n\tCompleted: {len(self.assemblers) - len(pending) - len(running)}')
        make_sprite_subtasks: list[asyncio.Task] = []
        print(f'Remaining sprite tasks: {len(make_sprite_tasks)} - Remaining sprite subtasks: {len(make_sprite_subtasks)}')
        while make_sprite_tasks or make_sprite_subtasks:
            next_remaining_tasks: list[asyncio.Task] = []
            for task in make_sprite_tasks:
                if task.done():
                    result = task.result()
                    if isinstance(result, dict):
                        result_tasks = [e for e in [result[k] for k in result] if not e is None]
                        make_sprite_subtasks.extend(result_tasks) #grab all the subtasks
                    else:
                        print(f'Something went wrong: got a non-list result in make_sprite_tasks: {result}')
                else:
                    next_remaining_tasks.append(task)
            make_sprite_tasks = next_remaining_tasks
            make_sprite_subtasks = [task for task in make_sprite_subtasks if not task.done()]
            print(f'Remaining sprite tasks: {len(make_sprite_tasks)} - Remaining sprite subtasks: {len(make_sprite_subtasks)}')
            if make_sprite_tasks or make_sprite_subtasks:
                await asyncio.sleep(1)
        print(f'This text should only run once: Remaining sprite tasks: {len(make_sprite_tasks) + len(make_sprite_subtasks)}')
        if cleanup_temp_dirs:
            clean_dir(self.temp_dir)
        print(f'===Run completed===\n!!!Report any subsequent sprite worker output after this message as a bug!!!')
