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

import multiprocessing as mp
import os
import math
import time

DEFAULT_MAX_POOL_SIZE = 60

def chunk_iterable(iterable, pool_sizes):
    try:
        iter_len = len(iterable)
    except:
        iterable = [e for e in iterable] #sigh
        iter_len = len(iterable)
    num_full_pools = len(pool_sizes)-1
    smallest_pool = pool_sizes[-1]
    normal_pool = pool_sizes[0]
    total_workers = num_full_pools * normal_pool + smallest_pool
    smallest_ratio = smallest_pool / total_workers
    normal_ratio = normal_pool / total_workers
    worker_chunk = math.floor(iter_len / total_workers)
    worker_remainder = iter_len % total_workers
    normal_remainder = round(worker_remainder * normal_ratio)
    chunks = []
    last_index = 0
    for _ in range(num_full_pools):
        cur_index = last_index
        last_index = cur_index+worker_chunk*normal_pool+normal_remainder
        chunks.append(iterable[cur_index:last_index])
    chunks.append(iterable[last_index:])
    return chunks

class XAsyncResults():
    def __init__(self, async_results):
        self.async_results = async_results
    def get(self, timeout=None):
        '''timeout in seconds'''
        actual_results = []
        start_time = time.time()
        for res in self.async_results:
            if timeout:
                actual_results.extend(res.get(timeout - time.time() + start_time))
            else:
                actual_results.extend(res.get())
        return actual_results
    def wait(self, timeout=None):
        start_time = time.time()
        for res in self.async_results:
            if timeout:
                res.wait(timeout - time.time() + start_time)
            else:
                res.wait()
    def ready(self):
        return all([res.ready() for res in self.async_results])
    def successful(self):
        for res in self.async_results:
            res.successful()
        return True

class XPool():
    def __new__(cls, *args, **kwargs):
        '''This ensures that XPool is created only if someone actually needs it (Pool size > 60 AND running windows)'''
        processes = kwargs.get('processes', None)
        try:
            processes = args[0]
        except IndexError:
            pass
        processes = processes if processes else os.cpu_count()
        if kwargs.get('force_xpool', False) or (os.name == 'nt' and processes > kwargs.get('max_pool_size',DEFAULT_MAX_POOL_SIZE)):
            return super(XPool, cls).__new__(cls)
        if 'max_pool_size' in kwargs:
            del kwargs['max_pool_size']
        return mp.Pool(*args, **kwargs)
    def __init__(
            self, 
            processes=None, 
            initializer=None, 
            initargs=None, 
            maxtasksperchild=None, 
            context=None, 
            max_pool_size=DEFAULT_MAX_POOL_SIZE):
        '''A wrapper for standard Pool class for windows. Creates subpools up to DEFAULT_MAX_POOL_SIZE (60)
        See documentation: https://docs.python.org/3/library/multiprocessing.html#multiprocessing.pool.Pool
        Only functions that have an Async version are supported
        '''
        if context:
            raise RuntimeWarning('context is not currently supported')
        if initializer:
            raise RuntimeWarning('initializer will run for each subpool')
        processes = processes if processes else os.cpu_count()
        self.max_pool_size = max_pool_size
        self._closed = False
        self._pool_sizes = [max_pool_size for i in range(math.ceil(processes/max_pool_size))]
        self._pool_sizes[-1] = processes-sum(self._pool_sizes[:-1])
        self._pools = [mp.Pool(n, initializer=initializer, initargs=initargs, maxtasksperchild=maxtasksperchild) for n in self._pool_sizes]
    ## context manager magic functions
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.terminate()
        return False
    ## async control functions
    def close(self):
        self._closed = True
        [p.close() for p in self._pools]
    def terminate(self):
        self._closed = True
        [p.terminate() for p in self._pools]
    def join(self):
        if not self._closed:
            raise ValueError('XPool is still running')
        [p.join() for p in self._pools]
    ## wrappers
    def map(self, func, iterable, chunksize=None):
        async_results = self.map_async(func, iterable, chunksize)
        return async_results.get()
    def map_async(self, func, iterable, chunksize=None, callback=None, error_callback=None):
        if callback:
            raise RuntimeWarning('Specifying callback when using XPool may not work correctly if the callback cannot handle being triggered multiple times by each subpool')
        subiterables = chunk_iterable(iterable, self._pool_sizes)
        pairs = []
        for i in range(len(self._pools)):
            pairs.append([self._pools[i],subiterables[i]])
        return XAsyncResults([pool.map_async(func, chunk, chunksize, callback, error_callback) for pool, chunk in pairs])
    def starmap(self, func, iterable, chunksize=None):
        async_results = self.starmap_async(func, iterable, chunksize)
        return async_results.get()
    def starmap_async(self, func, iterable, chunksize=None, callback=None, error_callback=None):
        if callback:
            raise RuntimeWarning('Specifying callback when using XPool may not work correctly if the callback cannot handle being triggered multiple times by each subpool')
        subiterables = chunk_iterable(iterable, self._pool_sizes)
        pairs = []
        for i in range(len(self._pools)):
            pairs.append([self._pools[i],subiterables[i]])
        return XAsyncResults([pool.starmap_async(func, chunk, chunksize, callback, error_callback) for pool, chunk in pairs])
    def apply(self, *args, **kwargs):
        return self._pools[0].apply(*args, **kwargs)
    def apply_async(self, *args, **kwargs):
        return self._pools[0].apply_async(*args, **kwargs)
    ## dummy wrappers for unsupported functions
    def imap(self, *args, **kwargs):
        raise NotImplementedError('imap is not supported due to not having an async version')
    def imap_unordered(self, *args, **kwargs):
        raise NotImplementedError('imap_unordered is not supported due to not having an async version')
