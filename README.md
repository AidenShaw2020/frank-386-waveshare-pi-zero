# FRANK 386

> This repository is a performance- and compatibility-focused downstream
> fork of [rh1tech/frank-386](https://github.com/rh1tech/frank-386), developed
> and hardware-tested primarily on the Waveshare RP2350-PiZero (Z2). The
> upstream project, original authors and third-party components remain credited
> in [LICENSE](LICENSE).

Official page: **[frank.rh1.tech](https://frank.rh1.tech/)** — hub for all FRANK boards and firmware.

i386 PC Emulator for RP2350 (Raspberry Pi Pico 2) with VGA/HDMI output, SD card storage, PS/2 and USB keyboard/mouse, NES gamepad, and audio output.

Based on [Tiny386](https://github.com/hchunhui/tiny386) by Chunhui He.

## Related project

Looking for support Raspberry Pi3 rather
than RP2350? [X86Pi] https://github.com/AidenShaw2020/x86pi/tree/main

## Features

- Full i386 (and partially i486/i586) CPU emulation with optional x87 FPU
- Up to 8MB RAM (using 8MB PSRAM)
- VGA and HDMI graphics output (text modes and graphics up to 640x480)
- Sound: AdLib OPL2, Sound Blaster 16, PC Speaker, Tandy, Covox, Disney Sound Source
- SD card support for floppy, hard disk, and CD-ROM images
- Runtime disk manager (Win+F12) for hot-swapping disk images
- Settings menu (Win+F11) for changing emulator configuration
- PS/2 keyboard and mouse input
- USB keyboard and mouse input (via native USB Host)
- NES gamepad support with mouse emulation mode
- Boots DOS, Windows 3.x, **Windows 95**, Linux, and more

## Screenshots

### FRANK 386 in Action

![Screenshot 1](screenshots/screen1.png)
![Screenshot 2](screenshots/screen2.png)
![Screenshot 3](screenshots/screen3.png)
![Screenshot 4](screenshots/screen4.png)
![Screenshot 5](screenshots/screen5.png)

## Supported Boards

This firmware is designed for RP2350-based boards with integrated VGA/HDMI, SD card, and keyboard input:

- **[FRANK](https://rh1.tech/projects/frank?area=about)** - A versatile development board with VGA output
- **[Murmulator](https://murmulator.ru)** - A compact retro-computing platform based on RP Pico 2 (M1 and M2 variants)
- **[Olimex PICO-PC](https://www.olimex.com/)** - Olimex RP2350 PC board
- **[Waveshare RP2350-PiZero](https://www.waveshare.com/)** - Waveshare RP2350 board

## Hardware Requirements

- **Raspberry Pi Pico 2** (RP2350) or compatible board
- **8MB PSRAM** (required for extended memory)
- **VGA or HDMI connector**
- **SD card module** (SPI mode)
- **PS/2 keyboard** (directly connected) - OR - **USB keyboard** (via native USB port)
- **Audio output** (optional): I2S DAC or PWM

> **Note:** When USB HID is enabled, the native USB port is used for keyboard/mouse input. USB serial console (CDC) is disabled in this mode; use UART for debug output.

### First-time fix: PSRAM on a board with a non-Winbond flash chip

Some RP2350 boards, the **Waveshare RP2350-PiZero** among them, ship with a
flash chip from a manufacturer other than Winbond, typically Puya. On those
chips the **Quad Enable (QE) bit in Status Register 2 is not set from the
factory**. Together with PSRAM this makes the board lock up once the RP2350 is
overclocked, which is exactly what this emulator does. Boards *without* PSRAM
are unaffected.

This is a property of the flash chip, not of the firmware, so no build option
works around it. It is fixed once, permanently, with the
[flash_config](https://github.com/fhoedemakers/flash_config) tool:

1. Download the prebuilt
   [`FLASH_QE_SET_1.uf2`](https://github.com/fhoedemakers/flash_config/blob/main/uf2/FLASH_QE_SET_1.uf2),
   or build it from that repository's source.
2. Put the board into BOOTSEL mode and copy the UF2 onto the `RPI-RP2` drive.
3. It sets the QE bit and prints the flash status registers over USB serial.
4. Flash the emulator firmware as usual.

> **Caution:** Do not run `FLASH_QE_SET_1.uf2` a second time. A repeat run
> fails, and the board then has to be recovered by erasing the flash with
> `universal_flash_nuke.uf2` first.

Credit for both the diagnosis and the tool goes to the pico-infonesPlus
project; see [issue #191](https://github.com/fhoedemakers/pico-infonesPlus/issues/191).
That project additionally reports non-Winbond boards as limited to 252 MHz
after the fix. That limit does not hold here: the Z2 configuration in this
repository runs a fixed Waveshare RP2350-PiZero at 504 MHz with PSRAM at
166 MHz, so treat the ceiling as depending on the rest of the timing
configuration rather than on the flash vendor alone.

## Board Configurations

Four GPIO layouts are supported: **M1**, **M2**, **PC** (Olimex), and **Z2** (Waveshare).

### VGA / HDMI
| Signal | M1 GPIO | M2 GPIO |
|--------|---------|---------|
| Base   | 6       | 12      |
| Range  | 6-13    | 12-19   |

### SD Card (SPI mode)
| Signal  | M1 GPIO | M2 GPIO |
|---------|---------|---------|
| CLK     | 2       | 6       |
| CMD     | 3       | 7       |
| DAT0    | 4       | 4       |
| DAT3/CS | 5       | 5       |

### PS/2 Keyboard
| Signal | M1 GPIO | M2 GPIO |
|--------|---------|---------|
| CLK    | 0       | 2       |
| DATA   | 1       | 3       |

### PS/2 Mouse
| Signal | M1 GPIO | M2 GPIO |
|--------|---------|---------|
| CLK    | 14      | 0       |
| DATA   | 15      | 1       |

### NES/SNES Gamepad
| Signal | M1 GPIO | M2 GPIO |
|--------|---------|---------|
| CLK    | 14      | 20      |
| DATA   | 16      | 26      |
| LATCH  | 15      | 21      |

### I2S Audio
| Signal | M1 GPIO | M2 GPIO |
|--------|---------|---------|
| DATA   | 26      | 9       |
| BCLK   | 27      | 10      |
| LRCLK  | 28      | 11      |

## SD Card Setup

### Format the card exFAT — this is a performance requirement, not a preference

Format the card **exFAT**, or FAT32 with a **32–64 KB cluster**. A FAT32 card
with a small (4–8 KB) cluster costs about a quarter of the emulator's CPU
time, and it is audible: the music and the animation start waiting for each
other.

The emulator serves the guest one 512-byte sector per IDE transfer, because
DOS through the BIOS never issues SET MULTIPLE MODE, and every one of those
becomes a FatFS read of the disk image. The smaller the cluster, the more of
those reads land on the FAT itself rather than on the file, and each costs a
full SPI command round trip whatever its size.

Measured on the same board, the same firmware and the same twenty seconds of
the Draci historie intro — the only difference is how the card was formatted:

| | FAT32, small cluster | exFAT |
|---|---:|---:|
| SD reads | 12 630 | **1 040** |
| time inside `disk_read` | 5.15 s — 25.6% of core 0 | **0.49 s — 2.4%** |
| audio ring underruns | 16 | **0** |
| silence no buffer could hide | 4 925 ms | **0 ms** |
| guest MIPS | 1.658 | 1.737 |

If the emulator feels slow and the sound breaks up in a way it did not
before, check the card's cluster size first:

```powershell
Get-CimInstance Win32_Volume | Select-Object DriveLetter, FileSystem, BlockSize
```

`BlockSize` is the cluster size in bytes. Reformatting erases the card, so
back it up first:

```
format X: /FS:exFAT /Q
```

### Directory Structure

Create a `386/` directory on your SD card:

```
SD Card Root/
└── 386/
    ├── config.ini      # Configuration file
    ├── bios.bin        # SeaBIOS ROM (required)
    ├── vgabios.bin     # VGA BIOS ROM (required)
    ├── dos622.img      # Hard disk image
    ├── boot.img        # Floppy image
    └── ...             # Other disk images
```

### BIOS Files

Run python rom_inputs.py 386 --from-folder /path/to/your/386 with your own ROMs, or python rom_inputs.py 386 --download to fetch the two verified files from the pinned FRANK upstream if authorized. See rom_inputs.py for hashes. Keep these local inputs private. The complete historical build sources for these modified ROMs have not been verified.

### Configuration File (config.ini)

Create `386/config.ini`:

```ini
[pc]
mem=8M
bios=bios.bin
vga_bios=vgabios.bin

[frank-386]
cpu_freq=504
psram_freq=166
```

### Preparing Disk Images

**Floppy Images (.img):**
- Standard 1.44MB floppy images (1474560 bytes)
- Create with: `dd if=/dev/zero of=floppy.img bs=512 count=2880`
- Format with DOS or use pre-made DOS boot disks

**Hard Disk Images (.img):**
- Raw disk images up to 2GB
- Create with: `dd if=/dev/zero of=hdd.img bs=1M count=512`
- Use FDISK and FORMAT from DOS to partition and format

**CD-ROM Images (.iso):**
- Standard ISO 9660 images
- Use CD burning software to create ISOs from CDs

### Loading Disk Images

**At Boot:**
Configure disk images in `config.ini` as shown above.

**At Runtime (Disk Manager):**
1. Press **Win+F12** to open the Disk Manager
2. Use arrow keys to select a drive (A:, B:, C:, D:, E:)
3. Press **Enter** to browse disk images in the `386/` directory
4. Select an image file to insert, or eject the current disk
5. Press **Escape** to close the Disk Manager

Changes made via Disk Manager are saved to `config.ini` automatically.

## Controls

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Win+F12  | Open Disk Manager |
| Win+F11  | Open Settings Menu |
| Ctrl+Alt+Delete | System reset (sent to guest OS) |

### Settings Menu (Win+F11)

Configure emulator settings at runtime:
- Memory size (1-8 MB)
- CPU generation (386/486/586)
- FPU emulation on/off
- Sound devices (AdLib, SB16, PC Speaker, Tandy, Covox, MPU-401, DSS)
- PS/2 or USB Mouse on/off
- NES Mouse on/off (emulate mouse with NES gamepad D-pad, B=left click, A=right click)
- RP2350 CPU frequency and voltage
- PSRAM / Flash frequency

Settings are saved to `config.ini` and take effect after restart.

### Disk Manager (Win+F12)

Manage disk images without restarting:
- Insert/eject floppy images (A:, B:)
- Insert/eject hard disk images (C:, D:)
- Insert/eject CD-ROM images (E:)

## Building

### Prerequisites

1. Install the [Raspberry Pi Pico SDK](https://github.com/raspberrypi/pico-sdk) (version 2.0+)
2. Set environment variable: `export PICO_SDK_PATH=/path/to/pico-sdk`
3. Install ARM GCC toolchain

### Build Steps

```bash
# Clone this fork and its Waveshare branch
git clone --branch waveshare-rp2350-pizero https://github.com/AidenShaw2020/frank-386-waveshare-pi-zero.git
cd frank-386-waveshare-pi-zero

# Build for Waveshare RP2350-PiZero (Z2), HDMI and USB keyboard
./build.sh -b Z2 -c 504 -p 166 --hdmi --usb-hid
```

The instructions above build this fork, not the original upstream repository.
Select `-b Z2` explicitly: running `./build.sh` without a board option defaults
to M2. CMake selects the RP2350B board definition for Z2 automatically; do not
override it with `-DPICO_BOARD=pico2`.

Examples for other boards:

```bash
# Build for M1 board
./build.sh -M1

# Build with USB keyboard support
./build.sh --usb-hid

# Custom build
./build.sh -b M1 -c 504 -p 166 --debug
```

### Build Options (build.sh)

| Option | Description |
|--------|-------------|
| `-b, --board <M1\|M2\|PC\|Z2>` | Board variant (default: M2) |
| `-c, --cpu <MHz>` | CPU speed: 378 (default), 504 |
| `-p, --psram <MHz>` | PSRAM speed: 133 (default), 166 |
| `--usb-hid` | Enable USB keyboard (disables USB serial) |
| `--hdmi` | Force HDMI output |
| `--debug` | Enable debug output |
| `-clean` | Clean build directory first |

### Build Options (CMake)

| Option | Description |
|--------|-------------|
| `PICO_BOARD` | Selected automatically from `BOARD`; do not force `pico2` for Z2 |
| `-DBOARD=M1` | Use M1 GPIO layout |
| `-DBOARD=M2` | Use M2 GPIO layout (default) |
| `-DBOARD=PC` | Use Olimex PICO-PC layout |
| `-DBOARD=Z2` | Use Waveshare RP2350-PiZero layout |
| `-DCPU_SPEED=378` | CPU clock in MHz (378, 504) |
| `-DPSRAM_SPEED=133` | PSRAM clock in MHz (133, 166) |
| `-DUSB_HID_ENABLED=ON` | Enable USB keyboard (disables USB serial) |
| `-DDEBUG_ENABLED=ON` | Enable verbose debug logging |
| `-DFORCE_HDMI=ON` | Force HDMI output |

### Release Builds

To build all firmware variants:

```bash
# Interactive (prompts for version)
./release.sh

# With version number
./release.sh 1.02
```

This creates firmware files in the `release/` directory:
- `frank-386_m1_<version>.uf2` - M1 board (Murmulator)
- `frank-386_m2_<version>.uf2` - M2 board (Murmulator)
- `frank-386_pc_<version>.uf2` - Olimex PICO-PC
- `frank-386_z2_<version>.uf2` - Waveshare RP2350-PiZero

### Flashing

```bash
# With device in BOOTSEL mode:
picotool load build/frank-386.uf2

# Or use the flash script:
./flash.sh
```

## Troubleshooting

### "0 bytes of memory" during Windows 95 setup
Use `setup /im` to bypass memory check.

### "Protection error" during Windows 95 startup
Use [patcher9x](https://github.com/JHRobotics/patcher9x).

### Enable mapdrive.com support (redirector) to map SD-card to network-attached-drive H
Set `redirector = 1` in config.ini.

### No keyboard input
- For PS/2: Check keyboard connection and GPIO pins
- For USB: Ensure firmware was built with `--usb-hid` option

### SD card not detected
- Ensure SD card is formatted as FAT32
- Check SD card module connections
- Verify `386/` directory exists on SD card

## License

The project's own code is under the MIT License. See [LICENSE](LICENSE) for
the full text and for the third-party notices.

The Waveshare CMake target uses emu8950 for AdLib. The PS/2 driver (GPL-2.0-or-later), f_util.c (Apache-2.0) and separate SeaBIOS ROMs need individual review. Check the final link map before distributing a UF2. See [license texts](LICENSES/).

## Authors & Contributors

**Mikhail Matveev & DnCraptor**
- frank-386 port and development (2026)
- Repository: [https://github.com/rh1tech/frank-386](https://github.com/rh1tech/frank-386)

## Acknowledgments

This project is based on the following open-source projects:

### Tiny386
- **Project:** [Tiny386 - x86 PC Emulator](https://github.com/hchunhui/tiny386)
- **Author:** Chunhui He
- **License:** BSD 3-Clause
- **Description:** The core i386 CPU emulator and PC peripheral emulation (8259 PIC, 8254 PIT, 8042 keyboard controller, VGA, sound devices).

### Pico-286
- **Project:** [Pico-286](https://github.com/xrip/pico-286)
- **Author:** xrip
- **License:** MIT
- **Description:** RP2350 platform integration, disk management, VGA driver concepts.

### QuakeGeneric
- **Project:** [QuakeGeneric](https://github.com/DnCraptor/quakegeneric)
- **Author:** DnCraptor
- **License:** GPL v2
- **Description:** RP2350 hardware integration patterns, Murmulator platform support, and PS/2 mouse driver implementation.

### QEMU
- **Project:** [QEMU](https://www.qemu.org/)
- **Authors:** Fabrice Bellard (2003-2017), Vassili Karpov "malc" (2003-2005), Joachim Henke (2006)
- **License:** MIT
- **Description:** PC peripheral emulation code including 8259 PIC, 8254 PIT, 8257 DMA, 8042 keyboard controller, PCI bus, PC speaker, VGA, and AdLib OPL2 proxy.

### emu8950

[emu8950](https://github.com/digital-sound-antiques/emu8950) — MIT. See src/emu8950/emu8950.c and LICENSES/emu8950.txt.

### inih
- **Project:** [inih](https://github.com/benhoyt/inih)
- **Author:** Ben Hoyt (2009-2020)
- **License:** BSD 3-Clause
- **Description:** Simple INI file parser for configuration file handling.

### SeaBIOS
- **Project:** [SeaBIOS](https://www.seabios.org/)
- **Authors:** Kevin O'Connor and contributors
- **License:** GNU LGPL v3
- **Description:** x86 BIOS and VGA BIOS firmware.

### FatFs
- **Project:** [FatFs](http://elm-chan.org/fsw/ff/)
- **Author:** ChaN (2014, 2021)
- **License:** FatFs License (BSD-style)
- **Description:** Generic FAT filesystem module for SD card access.

### FatFs Utilities
- **Author:** Carl John Kugler III (2021)
- **License:** Apache 2.0
- **Description:** FatFs utility functions for error handling and result string conversion.

### Raspberry Pi Pico SDK
- **Project:** [Pico SDK](https://github.com/raspberrypi/pico-sdk)
- **Author:** Raspberry Pi (Trading) Ltd. (2020)
- **License:** BSD 3-Clause
- **Description:** PIO SPI driver for SD card communication.

## Distribution materials

Include LICENSES with the output. inih headers credit Ben Hoyt (2009–2020). Before distributing ROMs, match both binaries to complete buildable sources including local modifications and configuration. The license texts alone do not establish this match.

The optional fdd0.img is user-supplied. Keep fda=fdd0.img for existing setups. Comment it out in 386/config.ini if you do not use a floppy.
