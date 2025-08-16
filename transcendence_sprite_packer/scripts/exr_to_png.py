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
import sys
import subprocess as sp
import time

if __name__ =='__main__':
    try:
        _, max_workers = sys.argv
    except:
        max_workers = os.cpu_count()
    max_workers = int(max_workers)
    for r,ds,_ in os.walk('.'):
        exr_dirs = [d for d in ds if d.endswith('_exr')]
        break
    job_pairs = []
    for d_exr in exr_dirs:
        d_png = d_exr[:-4]
        if not os.path.isdir(d_png):
            os.mkdir(d_png)
        for r,_,fs in os.walk(d_exr):
            f_exr = [f for f in fs if f.endswith('.exr')]
            f_png = [f.replace('.exr', '.png') for f in f_exr]
            f_exr = [os.path.join(r,f) for f in f_exr]
            r_png = r.replace(d_exr, d_png)
            f_png = [os.path.join(r_png,f) for f in f_png]
            for i in range(len(f_exr)):
                job_pairs.append((f_exr[i], f_png[i]))
    pending_jobs = []
    running_jobs = []
    while pending_jobs:
        while running_jobs < max_workers and pending_jobs:
            f_exr, f_png = pending_jobs.pop(0)
            worker = sp.Popen(f'convert {f_exr} -set colorspace RGB -colorspace sRGB {f_png}', shell=True)
            running_jobs.append(worker)
        time.sleep(1)
        running_jobs = [j for j in running_jobs if j.poll() is None]
        print(f'number of pending jobs: {len(pending_jobs)} number of running jobs: {len(running_jobs)}')
    print('completed!')
            

