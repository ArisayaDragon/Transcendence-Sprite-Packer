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
import os
import shutil

def get_immediate_files_by_ext(path: str, ext: str):
    for r, _, fs in os.walk(path):
        return [f for f in fs if f.lower().endswith(ext.lower())]

def clean_dir(path: str):
    for r, ds, fs in os.walk(path):
        for d in ds:
            shutil.rmtree(os.path.join(r, d))
        for f in fs:
            os.remove(os.path.join(r, f))