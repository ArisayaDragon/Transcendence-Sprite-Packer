This repo contains a library, execution script, and build tools for creating the transcendence sprite packer program.

# For Users

## Windows Installation

You can download prebuilt binaries for Windows (on AMD64 aka x64 aka x86_64) at this location: [Link TBD]
* Precompiled binaries on ARM64 are not currently supported.
* Precompiled binaries for x86 (32bit) will not be supported.
Alternatively, if you are running python 3.10 or later, you can clone this repo and run the "sprite_packer.py" script directly.

Please be aware that depending on the features you want to use, you may need to install Imagemagick and/or Ffmpeg (See External Dependencies below)

## Linux & OSX Installation

You can clone this repo and run the "sprite_packer.py" script directly.
This library requires python 3.10 or later.

Please be aware that depending on the features you want to use, you may need to install Imagemagick and/or Ffmpeg (See External Dependencies below)

## External Dependencies

If you are running this tool from source, you will require:
* Python 3.10+ 64bit
* The dependencies listed in requirements.txt (These can be installed with `pip install -r requirements.txt`)
* As is standard practice, it is recommended to run this or any python tool from source in its own virtual environment (venv) to prevent issues, such as those arising from conflicting dependencies.

Some features require external dependencies:
* Resize source sprite: Imagemagick 7.x+
* Generate "Hero" image from resized sprite: Imagemagick 7.x+
* Generate .gif of a sprite in rotation: Imagemagick 7.x+
* Generate .mp4 of a sprite in rotation: Ffmpeg

## Hardware Requirements & Recommendations

The exact requirements will depend on the size of the sprites you are working with.
* A 64-bit multi-core processor architecture & OS is required
  * AMD64 (aka x64/x86_64): supported prebuilt & from source
  * ARM64: Should work from source, theoretically
  * RV64I (aka RISC-V 64): Running from source currently requires building upstream dependencies from source: [https://discuss.python.org/t/packaging-support-for-riscv64/58475]
* The main hard-limit for very large ships is going to be RAM, it is recommended to have at least 8GB of RAM free for packing the sprites of the largest ships that Transcendence can use.
* This software by default will make heavy use of many-core CPUs. This can significantly increase the ram requirements on extremely large CPUs (such as Zen4+ AMD Epyc/Threadripper) - while these chips will normally have appropraite RAM paired with them, if you need to reduce the ram utilization of the software, you can reduce its worker pool with the `option tbd` arg, 1 worker uses 1 single-threaded subprocess.
* The sprite-packing algorithm used by rectangle-packer is single-threaded and benefits from high boost clocks. This code releases the python GIL however, and so it is possible to run multiple instances of it across different threads to handle the packing computations for separate sprite sheets simultaneously.
* Some unsupported configurations may be able to make use of this software when running from source, but it may not function.

### Hardware/Environment related warnings

* Be careful when specifying paths. This software will overwrite existing files for convenience (ex, if you want to rebuild a spritesheet and don't want to clean out the temp paths)
  * If you specify the source path as the temp working paths, it will overwrite your original source files!
* This software - especially when re-running to overwrite existing files - can generate a lot of deletes/writes depending on the options selected. This can wear down mostly full SSDs or SSDs with bad firmware quickly, leading to system instability, corruption and dataloss.
* Be aware that this software will heavily load your computer in multiple ways during the sprite sheet assembly process, depending on the options selected.
  * This can cause certain processors (at the time of writing, at least unpatched raptorlake (aka, Intel Core 13th gen) and raptorlake refresh (aka, Intel Core 14th gen)) to degrade rapidly. If a firmware/software fix from the manufacturer is available for affected processors, it is recommended to apply it before using this software.
  * This can cause significant power draw spikes on certain processors (at the time of writing, at least Intel Sapphire Rapids Xenon workstation parts), which can cause damage to other components, trip breakers, or trip the overcurrent protections on power supplies. If a firmware/software fix from the manufacturer is available for affected processors, it is recommended to apply it before using this software.
  * This can cause some laptop exteriors, keyboards and/or exhaust vents to become hot enough (particularly after sustained usage) that they can give you 1st or 2nd degree burns. This is an all-too-common design flaw of laptops. Make sure your laptop - including its interior - is clean and has ample room for its air intakes to breath.
* As always, exercise caution when downloading files from the internet. Supply chain attacks can come from practically anywhere at any time - validate the checksums and scan your executables.
* Make sure you have enough free RAM and a sufficiently large swap/pagefile before running the software - if the OS runs out of RAM and crashes, you may experience issues, including corruption/data loss.

## Usage

This software makes some specific assumptions about the workflow that it is being used with.
1. The source renders are either `.exr` or `.png` files named in an order that results in in-order output when passed through python's os.walk function.
   * Good: `0000.exr, 0001.exr, 0002.exr, ...`
   * Bad: `0.exr, 1.exr, 2.exr, ...` - this will cause issues when you reach `10.exr` or `100.exr` - some OSes will treat these as coming before `2.exr`
2. The source renders for each ship/station/other asset that you want to generate sprite sheets for are all in their own named directories (in the example, `my_ship_1, my_ship_2, my_station`), and all those directories are in the same common parent directory (in the example, `my_renders`). Ex:
```
..
|- my_renders
   |- assembly_data.tssd
   |- my_ship_1
   |  |-0000.png
   |  |-...
   |- my_ship_2
   |  |-0000.png
   |  |-...
   |- my_station
   |  |-0000.png
   |-...
```
3. The source renders are in `.png` or `.exr` format
4. You have a spritesheet configuration file named `assembly_data.tssd` located in the input directory which contains all of the render directories. In the above example, this would be `my_renders`. The TSSD file format is a text file format described below:
```
#this is a comment, it is not parsed
#the following describes a ship, whos rendered sprite facings are stored in a directory named "my_ship_1", and whos output should be sized as if those renders are scaled to 256x256 pixels
my_ship_1|256p
#the following describes a ship, whos rendered sprite facings are stored in a directory named "my_ship_2", and whos output should be sized as if the ship itself (based on the ship's dimensions at its widest/longest point) are 100m
my_ship_2|100m
#the following describes a ship, whos rendered sprite facings are stored in the inconsistently named directory "my ship 3" and whos output should be named "my_ship_3" instead. This is a ship whos dimensions are 50m at the widest/longest point
my ship 3|150m>my_ship_3
#the following describes a ship with a radial design, where the width is actually the circumference of a circle circumscribing the ship, rather than the actual distance between the two farthest points on the ship. This can be of importance for mostly-circular ships, triangular/Y-shaped ships, etc.
my_ship_4|200mr
```

# For Developers

## Contribution Guidelines

* This is a legacy codebase
  * Please update old out-of-compliance code when editing sections.
  * 
* Coding style should generally adhere to PEP 8.
  * Chars per line up to 120 is fine.
  * Defining class methods with `def my_class_method(self,` and then aligning the next arguments to 2 indent levels in is acceptable for this codebase, provided that ALL other methods in the class are defined this way. Otherwise just device `self` on the next line, 2 indent levels in.
    * Do not intend to the opening parenthesis. This can create non-standard sized indents which some editors have problems with.
  * Please use python 3.10+ type hints.
    * Do not use the older style (pre-3.9) type hints (ex `var: Union[str, None]` should instead be `var: str|None`)
    * If you declare an empty list/dict/set in a function it is encouraged to provide a type hint for it so that syntax highlighting works correctly
  * Don't leave commented-out/unused code.
  * Do not auto-lint the entire codebase.
* Please maintain a test coverage of 80% or highter.
  * To run the unit tests, please execute `run_test.sh` (Linux, OSX) or `run_tests.bat` (Windows)
  * Please ask for help in the discord with your unit tests if you are not sure how to do them rather than trying to get a PR merged without tests.
* If you create a new file, please add the appropriate Apache 2.0 license header to the files you have added.
  * Do not change the original year of the copyright, even if you are editing it in a different year.
  * Do not remove the names of contributors, just append your name to the end
  * Use these instructions from the Apache 2.0 appendix:
```
   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       https://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License. 
```

# Licenses

This software is licensed under the [Apache 2.0 license](https://www.apache.org/licenses/LICENSE-2.0). See the `LICENSE` file for the full text. It is provided without warranty.

Precompiled binaries contain dependencies with their own licenses. Please see `DEPENDENCIES` folder for the relevant licenses.
