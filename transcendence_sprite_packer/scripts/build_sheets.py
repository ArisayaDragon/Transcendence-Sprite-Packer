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
import transcendence_sprite_packer.commands.convert_cmds as cc
import transcendence_sprite_packer.scripts.ship_scale as ss
import sys
import subprocess as sp
import time

_, max_workers_assembly, max_workers_measuring = sys.argv

max_workers_assembly = int(max_workers_assembly)
max_workers_measuring = int(max_workers_measuring)

OUT = '../_assembled_frames'

class RowEntry(object):
    def __init__(self, f_in, x, y=None, f_out=None, units=None, est=None, radial=False):
        self.radial = radial
        self.f_in = f_in
        self.f_out = f_out if f_out else f_in
        units = units if units else 'p'
        self.units = units
        self.x = int(x)
        self.y = int(y) if y else int(x)
        est = float(est) if est else 1.0
        if est < 0: est = -1.0/est
        self.est = est
        self.xo = self.x
        self.yo = self.y
        self.recompute_x_y(est)
    def recompute_x_y(self, est):
        self.est = est
        units = self.units
        if units == 'm':
            self.x = int(round(ss.m_to_p(self.xo,est)))
            self.y = int(round(ss.m_to_p(self.yo,est)))
        elif units == 'p': 
            self.x = int(self.xo * est)
            self.y = int(self.yo * est)
        else: raise ValueError('units must start with m or p')

def parse_row(row):
    row = row.strip()
    if not row: return None
    if row[0] == '#': return None
    row = row.split('#')[0].strip()
    if '>' in row:
        row, f_out = row.split('>')
    else:
        f_out = ''
    f_in, dims = row.split('|')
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
    if ',' in dims:
        x, y = dims.split(',')
    else:
        x = dims
        y = x
    return RowEntry(f_in,x,y,f_out,units,est,radial)

def get_width(row):
    proc_list = [[]]

def shell_exec(proc_list): 
    cmd,cwd = proc_list.pop(0)
    print(cmd,cwd)
    proc_list.append(sp.Popen(cmd,cwd=cwd,shell=True))
def shell_chk(proc_list):
    if proc_list[-1].poll() is None: return True
    else:
        proc_list.pop()
        if proc_list:
            shell_exec(proc_list)
            return True
        return False
with open('assembly_data.tsv') as f:
    data = f.read().split('\n')
    data = [parse_row(r) for r in data if r]
    data = [r for r in data if r]
    jobs = [[[' '.join([sys.executable,'measure_frames.py','"'+r.f_in+'"','"'+r.f_in+'.tmp"','1' if r.radial else '0']),'.']] for r in data]
    processing = []
    while jobs or processing:
        #jobs= [j for j in jobs if j.poll() is None]
        processing = [p for p in processing if shell_chk(p)]
        while len(processing) < max_workers_measuring and jobs:
            processing.append(jobs.pop(0))
            shell_exec(processing[-1])
        print('GET WIDTH - pending:', len(jobs), 'running:', len(processing))
        time.sleep(1)
    for r in data:
        with open(r.f_in + '.tmp') as f:
            width, size = f.read().split(',')
            width = float(width)
            size = int(size)
            ratio = width/size
            print(r.f_in, width, size, ratio)
            r.recompute_x_y(ratio)
    #data = [[w.strip() for w in d.split('|')] for d in data if d]
    #SKIP ANY COMMENTED OUT ROWS
    #data = [r for r in data if not r[0][0] == '#']

jobs = []

for r in data:
    jobs.append(cc.gen_maps(OUT,r.f_in,r.x,r.y,r.f_out))


processing = []
while jobs or processing:
    #jobs= [j for j in jobs if j.poll() is None]
    processing = [p for p in processing if shell_chk(p)]
    while len(processing) < max_workers_assembly and jobs:
        processing.append(jobs.pop(0))
        shell_exec(processing[-1])
    print('pending:', len(jobs), 'running:', len(processing))
    time.sleep(1)
