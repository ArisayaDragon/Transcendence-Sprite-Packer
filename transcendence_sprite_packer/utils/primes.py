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

#all primes from 1 to 360 - this is since Transcendence does not currently support more than 360 facings.
PRIMES = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,103,107,109,113,127,131,137,139,149,151,157,163,167,173,179,181,191,193,197,199,211,223,227,229,233,239,241,251,257,263,269,271,277,281,283,293,307,311,313,317,331,337,347,349,353,359]

SET_PRIMES = set(PRIMES)

def get_factors(val: int) -> list[int]:
    val = int(val)
    if val == 1: return [val]
    if val in SET_PRIMES: return [val]
    primes = []
    max_prime = float(val)/2
    for p in PRIMES:
        if p > max_prime: break
        primes.append(p)
    p_factors = []
    for p in primes:
        if val % p == 0:
            p_factors = [p]
            for f in get_factors(val / p):
                print(">>", f)
                p_factors.append(f)
            print(p_factors)
            return p_factors
    return [val]
