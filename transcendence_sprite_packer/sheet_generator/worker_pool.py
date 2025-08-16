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
from xpool import XPool
from multiprocessing  import cpu_count

MAX_POOL_SIZE = cpu_count() #min(cpu_count() if cpu_count() else 1, 60)

_GLOBAL_WORKER_POOL = None

def get_global_worker_pool(force_processes: int|None = None):
    global _GLOBAL_WORKER_POOL
    if force_processes:
        cpus = max(1, min(MAX_POOL_SIZE, force_processes))
    else:
        cpus = MAX_POOL_SIZE
    if not _GLOBAL_WORKER_POOL is None and force_processes:
        raise Exception('Tried forcing process count for the global pool when the global pool already exists')
    if _GLOBAL_WORKER_POOL is None:
        print(f'Creating global pool with {cpus} workers')
        _GLOBAL_WORKER_POOL = XPool(cpus)
    return _GLOBAL_WORKER_POOL

def close_global_worker_pool():
    global _GLOBAL_WORKER_POOL
    _GLOBAL_WORKER_POOL.close()
    _GLOBAL_WORKER_POOL = None