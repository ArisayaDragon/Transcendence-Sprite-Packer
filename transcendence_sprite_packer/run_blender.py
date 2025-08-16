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

import subprocess as sp
import sys
import time
import platform
import os

os_blen = 'blender.exe' if 'Win' in platform.system() else 'blender'

def make_blender_call(
        f_path,
        frame,
        threads=1,
        silent=True):
    o_dir = f_path.split('\\')[-1].split('/')[-1].split('.')[0]
    o_path = o_dir + '_####'
    o_dir = os.path.join('.',o_dir)
    o_path = os.path.join(o_dir,o_path)
    o_path = os.path.abspath(o_path)
    f_path = os.path.abspath(f_path)
    print('output to:', o_path)
    print('read from:', f_path)
    ret=[os_blen,
        '-b','"'+str(f_path)+'"',
        '-o','"'+str(o_path)+'"',
        '-E','CYCLES',
        '-F','PNG',
        '-x','1',
        '-t',str(threads),
        '-f',str(frame)]
    if silent:
        ret.append('1>')
        ret.append('nul')
    return ret

max_proc = 1
num_threads = 1
num_frames = 120
start_frame = 1
end_frame = None
f_path = None
silent = True

args = sys.argv[1:]
i = 0
while i < len(args):
    arg = args[i]
    if arg == '-f':
        num_frames = int(args[i+1])
        i+=2
        continue
    if arg == '-sf':
        start_frame = int(args[i+1])
        i+=2
        continue
    if arg == '-ef':
        end_frame = int(args[i+1])
        i+=2
        continue
    if arg == '-t':
        max_proc = int(args[i+1])
        i+=2
        continue
    if arg == '-pt':
        num_threads = int(args[i+1])
        i+=2
        continue
    if arg == '-v':
        silent = False
        i+=1
        continue
    f_path = arg
    i+=1
if f_path is None:
    print('blend file not specified, aborting')
    quit()
if num_frames < 1: num_frames = 1
if start_frame < 1: start_frame = 1
if end_frame is None: end_frame = start_frame + num_frames - 1
if end_frame - start_frame + 1 != num_frames:
    print('invalid number of frames specified, aborting')
    quit()

print('Initializing:')
print('Running up to', max_proc, 'concurrent blender jobs')
print('Blender jobs using', num_threads, 'threads')
print('Starting frame', start_frame, 'Ending frame', end_frame, 'Total frames', num_frames)
print('Render source', f_path)


print('Generating Calls...')
calls = [' '.join(make_blender_call(f_path, i, num_threads,silent)) for i in range(start_frame, end_frame+1)]

running_calls = []

total_calls = len(calls)
last_calls = len(calls)
last_running = 0

start_time = time.time()
while calls or running_calls:
    while len(running_calls) < max_proc and calls:
        running_calls.append(sp.Popen(calls.pop(),shell=True))
    if last_calls > len(calls) or last_running != len(running_calls):
        last_running = len(running_calls)
        last_calls = len(calls)
        print('*********************************')
        print('Currently running:', last_running)
        print('Currently waiting:', last_calls)
        print('Done:', total_calls - last_running - last_calls)
        print('*********************************')
    time.sleep(1)
    for p in running_calls: p.poll()
    running_calls = [p for p in running_calls if p.returncode is None]
elapsed_time = time.time()-start_time
print('time elapsed (s):', elapsed_time)
print('DONE!')
