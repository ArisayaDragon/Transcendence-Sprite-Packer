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
import rpack
import shutil
import time

from multiprocessing.pool import Pool
from transcendence_sprite_packer.utils.coord import Coord, CropCoords
from transcendence_sprite_packer.utils.fs import get_immediate_files_by_ext
from transcendence_sprite_packer.sheet_generator.sheet_dims import get_classic_dims
from transcendence_sprite_packer.config.assembly_data import RowEntry
from transcendence_sprite_packer.config.exr_config import EXRConfig, DEFAULT_EXR_CONFIG
from transcendence_sprite_packer.sheet_generator.worker_tasks import (
    worker_build_classic_sheet,
    worker_build_packed_sheet,
    worker_exr_to_png,
    worker_gen_crop,
    worker_gen_hero_im,
    worker_get_im_dims,
    worker_get_sprite_bounds,
    worker_resize_img,
    worker_spin_anim_gif,
    worker_spin_anim_mp4
)

class SpriteAssembler:
    def __init__(
            self,
            pool: Pool,
            config_row:RowEntry,
            im_source_dir: str,
            work_temp_dir: str='.TEMP',
            im_copy_dir: str='copy',
            im_png_dir: str='png',
            im_res_dir: str='res',
            im_crop_dir: str='crop',
            im_final_dir: str='outputs',
            async_worker_poll_rate_s: int=1,
            exr_config: EXRConfig = DEFAULT_EXR_CONFIG
            ):
        self.async_poll_rate = async_worker_poll_rate_s
        self.pool = pool
        self.config = config_row
        dir_in = config_row.f_in
        name_out = config_row.f_out
        self.im_dir = os.path.join(im_source_dir, dir_in)
        self.work_dir = work_temp_dir
        self.im_copy_dir = os.path.join(work_temp_dir, im_copy_dir, name_out)
        #check if we have png or exr
        if get_immediate_files_by_ext(self.im_dir, '.exr'):
            self.im_png_dir = os.path.join(work_temp_dir, im_png_dir, name_out)
            self._log('exr detected')
        else:
            self.im_png_dir = self.im_copy_dir
            self._log('png detected, using im_copy_dir as im_png_dir')
        self.im_res_dir = os.path.join(work_temp_dir, im_res_dir, name_out)
        self.im_crop_dir = os.path.join(work_temp_dir, im_crop_dir, name_out)
        self.im_final_dir = im_final_dir
        self.im_out_pfx = os.path.join(im_final_dir, name_out)
        self.exr_config = exr_config
        self.crop_data = None
        self.map_data = None
        self.source_dims: Coord|None = None
        self.out_dims: Coord|None = None
        self.pending_async: dict[str, asyncio.Task|None] = {
            'hero': None,
            'mp4': None,
            'gif': None,
            'sheet_classic': None,
            'sheet_packed': None,
        }
        self.start = 0.0
        self.ready_to_check_pending = False
        
    def _log(self, *args, **kwargs):
        print(f'{self.im_dir}: ', *args, **kwargs)

    def _copy_source_to_copy_dir(self):
        ext = '.png' if self.im_copy_dir == self.im_png_dir else '.exr'
        src_files = [os.path.join(self.im_dir, f) for f in get_immediate_files_by_ext(self.im_dir, ext)]
        dst_files = [os.path.join(self.im_copy_dir, f'{i:0{4}}{ext}') for i in range(len(src_files))]
        for i in range(len(src_files)):
            shutil.copyfile(src_files[i], dst_files[i])

    def _get_source_dims(self):
        im_file = os.path.join(self.im_png_dir, get_immediate_files_by_ext(self.im_png_dir, '.png')[0])
        self.source_dims = self.pool.apply(worker_get_im_dims, [im_file])

    def _determine_scale_factor(self):
        im_files = [os.path.join(self.im_png_dir, f) for f in get_immediate_files_by_ext(self.im_png_dir, '.png')]
        widths = self.pool.map(worker_get_sprite_bounds, im_files)
        if self.config.radial:
            least = -1
            greatest = 0
            for width_params in widths:
                width_least = width_params[0]
                width_greatest = width_params[1]
                if width_least < least or least == -1:
                    least = width_least
                if width_greatest > greatest:
                    greatest = width_greatest
            width = greatest - least
        else:
            widest = 0
            for width_params in widths:
                width = width_params[1] - width_params[0]
                if width > widest:
                    widest = width
            width = widest
        ratio = width/self.source_dims.x
        self._log(f'recomputing target size for config "{self.config.x}{"x" if self.config.locked else ","}{self.config.y}{self.config.units}" with ratio: {ratio}')
        self.config.recompute_x_y(ratio)
        self._log(f'recomputed target size: "{self.config.x}{"x" if self.config.locked else ","}{self.config.y}p"')
        #check if we can bypass rescaling because the width doesnt change:
        if width == self.config.x:
            self.im_res_dir = self.im_copy_dir

    async def _generate_rescale(self):
        im_files = get_immediate_files_by_ext(self.im_png_dir, '.png')
        job_params = [[os.path.join(self.im_png_dir,f), os.path.join(self.im_res_dir,f), self.config.x, self.config.y] for f in im_files]
        res = self.pool.starmap_async(worker_resize_img, job_params)
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('rescale completed')

    async def _exr_to_png(self):
        exrs = get_immediate_files_by_ext(self.im_copy_dir, '.exr')
        im_exrs = [os.path.join(self.im_copy_dir, f) for f in exrs]
        im_pngs = [os.path.join(self.im_png_dir, f[:-4] + '.png') for f in exrs]
        res = self.pool.starmap_async(worker_exr_to_png, [(im_exrs[i], self.exr_config, im_pngs[i]) for i in range(len(exrs))])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('exr to png completed')

    async def _generate_classic_sheet(self):
        res_files = get_immediate_files_by_ext(self.im_res_dir, '.png')
        if res_files is None:
            self._log('classic sprite sheet skipped: no files found')
            return
        dims = Coord(self.config.x, self.config.y)
        num_frames = self.config.num_facings
        #skip cases where we do not need to do anything
        if num_frames <= 0 or num_frames == len(res_files):
            pass
        elif len(res_files) % num_frames:
            #cannot divide evenly into this
            self._log(f'classic sprite sheet skipped: cannot split {len(res_files)} sprites evenly into the requested {num_frames} facings')
        else:
            reduction_factor = len(res_files) / num_frames
            res_files = [res_files[i] for i in range(len(res_files)) if not i % reduction_factor]
        pos_dims = get_classic_dims(len(res_files))
        #self._log(f'pos_dims is {type(pos_dims)} with val {pos_dims} for {len(res_files)} files')
        res = self.pool.apply_async(worker_build_classic_sheet, [[os.path.join(self.im_res_dir, f) for f in res_files], dims, pos_dims, self.im_out_pfx + '.png'])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('classic sprite sheet complete')
    
    def _copy_scale_samples(self, scale_samples: list[int]):
        png_files = get_immediate_files_by_ext(self.im_res_dir, '.png')
        deg_per_face = 360/len(png_files)
        scale_samples = [int(i/deg_per_face) for i in scale_samples]
        sel_files = [(os.path.join(self.im_res_dir, png_files[i]), self.im_out_pfx + f'__{png_files[i]}_sample.png') for i in scale_samples]
        for f in sel_files:
            self._log(f'copying scale image from {f[0]} to {f[1]}')
            shutil.copyfile(f[0], f[1])

    async def _generate_hero_im(self):
        im_file = os.path.join(self.im_png_dir, get_immediate_files_by_ext(self.im_png_dir, '.png')[0])
        im_out = self.im_out_pfx + '_hero.png'
        self._log(f'making hero image from {im_file} to {im_out}')
        res = self.pool.apply_async(worker_gen_hero_im, [im_file, im_out])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('hero image complete')
    
    async def _generate_spin_anim_mp4(self):
        im_out = self.im_out_pfx + '.mp4'
        res = self.pool.apply_async(worker_spin_anim_mp4, [self.im_res_dir, self.source_dims, im_out])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('spin anim (mp4) complete')
    
    async def _generate_spin_anim_gif(self):
        im_out = self.im_out_pfx + '.gif'
        res = self.pool.apply_async(worker_spin_anim_gif, [self.im_res_dir, im_out])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('spin anim (gif) complete')
    
    async def _generate_crops(self):
        im_files = get_immediate_files_by_ext(self.im_res_dir, '.png')
        crop_sizes_res = self.pool.starmap_async(
            worker_gen_crop,
            [[
                os.path.join(self.im_res_dir, f), 
                os.path.join(self.im_crop_dir,f ), 
                os.path.join(self.im_crop_dir, f[:-4] + '__cropped.csv')
            ] for f in im_files])
        while not crop_sizes_res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('crop data generated')
        crop_sizes = crop_sizes_res.get()
        return crop_sizes, [os.path.join(self.im_crop_dir,f) for f in im_files]
    
    def _compute_packing(self, crop_sizes: list[tuple[Coord, Coord]]) -> list[CropCoords]:
        rect_sizes = [(cs[0].x,cs[0].y) for cs in crop_sizes]
        classic_dims = get_classic_dims(len(rect_sizes))
        max_x = classic_dims.x * self.config.x
        max_y = classic_dims.y * self.config.y
        packed_locations = rpack.pack(rect_sizes, max_width=max_x, max_height=max_y) #gil is released during this
        density = rpack.packing_density(rect_sizes, packed_locations)
        self._log(f'packing density achieved: {density}')
        cropped_data: list[CropCoords] = []
        for i in range(len(packed_locations)):
            pl = packed_locations[i]
            cs = crop_sizes[i]
            cropped_data.append(CropCoords(Coord(pl[0], pl[1]), cs[0], cs[1]))
        with open(self.im_out_pfx + '__packed.csv', 'w') as f:
            f.write('x,y,w,h,cx,cy\n')
            for crop in cropped_data:
                f.write(f'{crop.pos.x},{crop.pos.y},{crop.size.x},{crop.size.y},{crop.center_offset.x},{crop.center_offset.y}\n')
        return cropped_data
    
    async def _generate_packed_sheet(self, packed_crops: list[CropCoords]):
        crop_files = [os.path.join(self.im_crop_dir, f) for f in get_immediate_files_by_ext(self.im_crop_dir, '.png')]
        res = self.pool.apply_async(worker_build_packed_sheet, [crop_files, packed_crops, self.im_out_pfx + '__packed.png'])
        while not res.ready():
            await asyncio.sleep(self.async_poll_rate)
        self._log('packed sprite complete')
    
    def check_pending(self) -> int:
        '''
        check if async tasks have completed yet. Returns a count of pending tasks.
        '''
        pending = len(self.pending_async)
        if not self.ready_to_check_pending: return pending
        future_hero: asyncio.Task = self.pending_async['hero']
        future_mp4: asyncio.Task = self.pending_async['mp4']
        future_gif: asyncio.Task = self.pending_async['gif']
        future_sheet_classic: asyncio.Task = self.pending_async['sheet_classic']
        future_sheet_packed: asyncio.Task = self.pending_async['sheet_packed']
        if future_hero is None:
            pending -= 1
        elif future_hero.done():
            self.pending_async['hero'] = None
            pending -= 1
            self._log('hero image registered complete')
        else:
            self._log('hero image still pending')
        if future_mp4 is None:
            pending -= 1
        elif future_mp4.done():
            self.pending_async['mp4'] = None
            pending -= 1
            self._log('spin anim (mp4) registered complete')
        else:
            self._log('spin anim (mp4) still pending')
        if future_gif is None:
            pending -= 1
        elif future_gif.done():
            self.pending_async['gif'] = None
            pending -= 1
            self._log('spin anim (gif) registered complete')
        else:
            self._log('spin anim (gif) still pending')
        if future_sheet_classic is None:
            pending -= 1
        elif future_sheet_classic.done():
            self.pending_async['sheet_classic'] = None
            pending -= 1
            self._log('classic sprite sheet registered complete')
        else:
            self._log('classic sprite sheet still pending')
        if future_sheet_packed is None:
            pending -= 1
        elif future_sheet_packed.done():
            self.pending_async['sheet_packed'] = None
            pending -= 1
            self._log('packed sprite registered complete')
        else:
            self._log('packed sprite still pending')
        if pending == 0:
            elapsed = time.time() - self.start
            self._log(f'All pending tasks completed! Time elapsed = {elapsed}')
        return pending
        
    async def make_sprite(self,
            pack_sprite: bool = False,
            classic_sprite: bool = True,
            hero_im: bool = True,
            scale_samples: list[int]|None = None,
            anim_mp4: bool = True,
            anim_gif: bool = True
            ) -> dict[str, asyncio.Task]:
        '''
        This function is designed to make sprite sheets and various supplementary material.
        It returns a list of coroutines for any potentially pending async tasks.
        '''
        self.start = time.time()
        #these are the coroutines that we might need to await for
        future_hero = None
        future_sheet_classic = None
        future_mp4 = None
        future_gif = None
        future_sheet_packed = None
        self._log('starting...')
        os.makedirs(self.im_copy_dir, exist_ok=True)
        if not self.im_png_dir == self.im_copy_dir:
            os.makedirs(self.im_png_dir, exist_ok=True)
        self._copy_source_to_copy_dir()
        self._log('copied all source files to working dir')
        if self.im_copy_dir != self.im_png_dir:
            #we need to generate the pngs first
            await self._exr_to_png()
            self._log('converted all exr to png')
        self._get_source_dims()
        self._determine_scale_factor()
        if self.im_res_dir != self.im_copy_dir: #need to rescale
            os.makedirs(self.im_res_dir, exist_ok=True)
            await self._generate_rescale()
            self._log('rescale generated')
            self.out_dims = Coord(self.config.x, self.config.y)
        else:
            self.out_dims = self.source_dims
        os.makedirs(self.im_final_dir, exist_ok=True)
        if scale_samples: #ignore if none or []
            self._copy_scale_samples(scale_samples)
            self._log('scale samples copied')
        if hero_im:
            future_hero = asyncio.create_task(self._generate_hero_im()) #, loop=asyncio_loop)
            self._log('hero image queued') #even this is asynced - we have people using early intel atoms
        if classic_sprite:
            future_sheet_classic = asyncio.create_task(self._generate_classic_sheet()) #, loop=asyncio_loop)
            self._log('classic sprite sheet queued')
        if anim_mp4:
            future_mp4 = asyncio.create_task(self._generate_spin_anim_mp4()) #, loop=asyncio_loop)
            self._log('spin anim (mp4) queued')
        if anim_gif:
            future_gif = asyncio.create_task(self._generate_spin_anim_gif()) #, loop=asyncio_loop)
            self._log('spin anim (gif) queued')
        if pack_sprite:
            os.makedirs(self.im_crop_dir, exist_ok=True)
            self._log('making crops...')
            crop_sizes, _ = await self._generate_crops()
            self._log('crops generated')
            crop_dat = self._compute_packing(crop_sizes) #has native C++ code that release GIL
            self._log('packed sprite mapping generated')
            future_sheet_packed = asyncio.create_task(self._generate_packed_sheet(crop_dat)) #, loop=asyncio_loop)
            self._log('packed sprite queued')
        self._log('Initial prep completed, use check_pending to ensure all tasks complete')
        if not future_hero is None:
            self.pending_async['hero'] = future_hero
        if not future_sheet_classic is None:
            self.pending_async['sheet_classic'] = future_sheet_classic
        if not future_gif is None:
            self.pending_async['gif'] = future_gif
        if not future_mp4 is None:
            self.pending_async['mp4'] = future_mp4
        if not future_sheet_packed is None:
            self.pending_async['sheet_packed'] = future_sheet_packed
        self.ready_to_check_pending = True
        return self.pending_async
