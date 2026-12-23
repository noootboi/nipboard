# nipboard firmware and wiring

ZMK firmware for both halves. It follows the yk_do52pro setup in
[noootboi/zmk-config](https://github.com/noootboi/zmk-config): same layers,
home-row mods, thumb layer-taps, 5-way bindings, TrackPoint driver and
TrackPoint behaviour.

| Feature | Left half | Right half |
| --- | --- | --- |
| Role | central (connects to the computer) | peripheral |
| Keys | 18 + 2 thumbs | 18 + 2 thumbs |
| nice!view | yes | yes |
| Rotary encoder (with push switch) | yes | yes |
| 5-way switch | yes | yes |
| TrackPoint (PS/2) | yes, read directly | yes, forwarded to the left half |
| ZMK Studio | yes (USB) | - |

## Versions

Everything is pinned so the build can't change under you:

- ZMK **`main` at commit `603bc3c`** (6 December 2026, Zephyr 4.1), in
  `config/west.yml` and `.github/workflows/build.yml`. ZMK has made no release
  since v0.3. The `new-wiring` branch still builds with v0.3.
- badjeff's PS/2 TrackPoint driver at commit `5ff0b24` (the same module the
  do52 uses).
- urob's zmk-helpers at commit `7bcba18`.

Board: `nice_nano//zmk` (called `nice_nano_v2` in ZMK v0.3), which is also
correct for nice!nano v2 clones.

## Getting the firmware

Every push that touches the firmware files builds it with GitHub Actions
(**Actions** tab → latest run → **firmware** artifact). The zip contains:

| File | Flash to |
| --- | --- |
| `nipboard_left-nice_view-nice_nano_v2-zmk.uf2` | left half |
| `nipboard_right-nice_view-nice_nano_v2-zmk.uf2` | right half |
| `settings_reset-nice_nano_v2-zmk.uf2` | either half, to wipe its pairing and settings |

To flash a half, plug it in over USB and double-tap its reset button. A drive
called `NICENANO` appears. Copy the matching `.uf2` onto it.

The first time, or if the halves won't pair: flash `settings_reset` to both
halves, then flash the left and right files, then reset both halves at the
same time.

## Pin map

Both halves use exactly the same pins. Every pin is in use, including the three
pads between the pin rows (101, 102 and 107). [WIRING.md](WIRING.md) has a
diagram for each component.

| Function | nice!nano pin | nRF52840 pin |
| --- | --- | --- |
| Row 0 (top letter row) | D19 | P0.02 |
| Row 1 (home row) | D20 | P0.29 |
| Row 2 (bottom letter row) | D21 | P0.31 |
| Row 3 (5-way switch) | D15 | P1.13 |
| Col 0 (outer pinky column) | D0 | P0.08 |
| Col 1 | D4 | P0.22 |
| Col 2 | D5 | P0.24 |
| Col 3 | D9 | P1.06 |
| Col 4 | D14 | P1.11 |
| Col 5 (inner index column) | D18 | P1.15 |
| Outer thumb key | D16 | P0.10 |
| Inner thumb key | D10 | P0.09 |
| nice!view CS | D1 | P0.06 |
| nice!view SDA (MOSI) | D2 | P0.17 |
| nice!view SCL (SCK) | D3 | P0.20 |
| Encoder A | pad 107 | P1.07 |
| Encoder B | pad 102 | P1.02 |
| Encoder push | pad 101 | P1.01 |
| TrackPoint CLK | D7 | P0.11 |
| TrackPoint DATA | D6 | P1.00 |
| TrackPoint RESET | D8 | P1.04 |

D10 and D16 are also the chip's NFC antenna pins. The firmware switches them to
normal pins (`nfct-pins-as-gpios` in `nipboard.dtsi`). The chip stores that the
first time it starts, and restarts itself once.

The nice!view pins are the standard nice!view adapter pins for a nice!nano.
The TrackPoint pins differ from the do52 (D16 clock, D15 data): D6 and D7 are
high-frequency pins, which the driver's docs recommend because low-frequency
pins can disturb Bluetooth.

The nice!nano sits components-up with USB-C toward the back wall. Seen from
above, its pins match the usual nice!nano pinout picture. Seen from below,
where you solder the wires, the two pin rows are swapped left to right.

## Key matrix

Diode direction is **col2row**: each switch connects its column to its row
through a diode whose **band (cathode) points towards the row**. Use 1N4148 or
similar.

Columns count from the outside in on **both** halves: col 0 is the outer
pinky column (far left on the left half, far right on the right half) and
col 5 is the inner index column.

|  | col 0 (D0) | col 1 (D4) | col 2 (D5) | col 3 (D9) | col 4 (D14) | col 5 (D18) |
| --- | --- | --- | --- | --- | --- | --- |
| row 0 (D19) | top row | top row | top row | top row | top row | top row |
| row 1 (D20) | home row | home row | home row | home row | home row | home row |
| row 2 (D21) | bottom row | bottom row | bottom row | bottom row | bottom row | bottom row |
| row 3 (D15) | 5-way left | 5-way down | 5-way press | 5-way up | 5-way right | - |

The two thumb keys and the encoder push aren't in the matrix. Each connects its
own pin to GND, with no diode. The firmware adds them to the matrix as row 4
(`zmk,kscan-composite`).

The outer thumb key is the one next to the letter keys; the inner thumb key
is the one towards the middle of the keyboard.

### 5-way switch

The 5-way switch has one common (COM) pin and one pin per direction.

- COM → row 3 (D15).
- Each direction pin → a diode → its column (left → col 0, down → col 1,
  press → col 2, up → col 3, right → col 4). The diode's **band points
  towards the 5-way pin**: current flows from the column, through the diode
  and the switch, to COM and the row.

"Left / down / up / right" are the directions the keymap expects. If a
direction comes out wrong after mounting, swap the bindings in the keymap
(positions `LJ_*` / `RJ_*` in `include/nipboard_keys.h`) instead of re-wiring.

### Rotary encoder (EC11)

- A → pad 107, B → pad 102, C (the middle pin of the three) → GND.
- Push switch: one pin → pad 101, the other pin → GND.

If turning the knob goes the wrong way, swap A and B (or swap the two
values in `sensor-bindings` in the keymap).

## nice!view

The nice!view uses the OLED-style header plus one extra pin:

| nice!view pin | nice!nano |
| --- | --- |
| GND | GND |
| VCC | VCC |
| SCL | D3 |
| SDA | D2 |
| CS | D1 |

## TrackPoint

| TrackPoint pad | nice!nano |
| --- | --- |
| VCC | VCC |
| GND | GND |
| CLK | D7 |
| DATA | D6 |
| RESET | D8 |

- **Pads:** on the Lenovo T430 module, with the pads at the bottom edge and the
  stick facing you, they are GND, DATA, CLK, RESET and VCC from the left. The
  last three pads aren't labelled. This comes from the
  [T430 pinout photo](https://deskthority.net/wiki/TrackPoint_Hardware), so
  check with a multimeter before you connect power.
- **Reset:** the driver resets the TrackPoint through D8 at start-up
  (`rst-gpios` in `nipboard-ps2.dtsi`). No reset circuit is needed. About 1 s
  after the board starts, D8 goes to 3.3 V for 0.6 s, then stays at 0 V.
- **If it isn't found:** the driver tries 10 times over about 45 seconds, then
  gives up until that half restarts. After fixing a wire, press the reset
  button.
- **Pull-ups:** the driver uses CLK and DATA without the nRF's internal
  pull-ups (same as the do52). If your module doesn't pull CLK and DATA up to
  VCC itself, add a 4.7 kΩ resistor from each to VCC.
- **Supply:** use VCC (3.3 V), never RAW, which carries the battery's
  voltage, and on some clones perhaps USB's 5 V. Both are too much for the
  nRF's pins, and a module powered from RAW could put them on CLK and DATA. The controller chip on the T430 module
  (PTPM754) is [specified for 5 V](https://github.com/alonswartz/trackpoint/blob/master/datasheets/tpm754.pdf),
  so 3.3 V is outside its datasheet. The driver's author uses a T430 module
  with this driver, but test yours on a breadboard before you build it in.
- **Direction:** both TrackPoints are mounted the same way round, so they
  should move the pointer the same way. If one moves the wrong way, change
  the `INPUT_TRANSFORM_*` flags in that TrackPoint's listener
  (`tp_left_listener` / `tp_right_listener` in
  `boards/shields/nipboard/nipboard_left.overlay`).

As on the do52, the TrackPoint only moves the pointer while the Mouse_Auto
layer is held (right pinky on P or /) and scrolls on the Scroll layer (right
ring or pinky on O, =, ' or \). On every other layer its movement is scaled to
zero, so you can't knock the cursor while typing.

### Point and scroll at once

While you hold P or / (the Mouse_Auto layer), the right TrackPoint moves the
pointer and the left one scrolls, so you can do both together. To make both
move the pointer instead, set `LEFT_TP_SCROLLS_ON_MOUSE` to 0 in
`boards/shields/nipboard/nipboard_left.overlay`. On the Scroll layer both still
scroll. This hasn't been tried on a real board.

### Slow pointer

While you hold P or / for Mouse_Auto, also hold G for the Precise layer: the
pointer then moves at a third of its speed, for small, exact moves. Clicks work
as on Mouse_Auto. A TrackPoint that is scrolling keeps scrolling at its usual
speed.

- **Speed:** change `PRECISE_DIVISOR` in
  `boards/shields/nipboard/nipboard_left.overlay` (2 is half speed, 4 a
  quarter).
- **To turn it off:** set `PRECISE_POINTER` to 0 near the top of
  `boards/shields/nipboard/nipboard.keymap`. G is then plain G on Mouse_Auto.

This hasn't been tried on a real board. The keymap tests check that holding G
types nothing and that clicks still work, but they can't move a TrackPoint.

### Sensitivity

While you hold the Scroll layer, the top two keys of the left outer pinky
column change the **left** TrackPoint's sensitivity: the top one ([) raises it
by 10, the one below (]) lowers it by 10. It starts at 128 and stops at 8 and
248.

- **Right TrackPoint:** these keys don't change it. Key bindings like this one
  run on the left half, which only controls its own TrackPoint.
- **After a restart:** the left one keeps its value. It is saved 60 seconds
  after you last press one of these keys, so leave the keyboard on until then.
  Flashing new firmware doesn't clear it.
- **To go back to 128:** press the other key the same number of times. Flashing
  `settings_reset` also clears it, but wipes the pairing too.

To change the right TrackPoint, add this to the end of
`boards/shields/nipboard/nipboard_right.overlay` and flash the right half. You
can use the keys to find a value you like on the left one first: 128, plus or
minus 10 for each press.

```dts
&mouse_ps2 {
    tp-sensitivity = <148>;
};
```

Don't set `tp-sensitivity` in `boards/shields/nipboard/include/mouse_tp.dtsi`
unless you want one fixed value for both halves. The driver then uses it at
every start and ignores the value saved with the keys.

## Power

- Battery (755060, 3000 mAh) → 2-pin JST → on/off switch → nice!nano B+ / B-.
  Each nice!nano reads its own battery level and shows it on its own
  nice!view. The left half also reports the right half's level, but only to
  the computer, over Bluetooth. Many computers show just one level (the left
  half's) unless you install a separate tool.
- **Sleep:** each half sleeps after 30 minutes without use, to save its battery.
  It never sleeps on USB power. Any key wakes it, and so does pressing the 5-way
  switch or the encoder. Moving the TrackPoint or turning the encoder doesn't.
  - Each half has its own timer, so press a key on each to wake both. The
    computer only hears the right half once the left half is awake.
  - Waking is a restart: Bluetooth takes a moment to reconnect, and the key you
    woke it with may not be typed.
  - If a half never sleeps, its TrackPoint may be drifting, because any movement
    restarts the timer.
  - To change the time, edit `CONFIG_ZMK_IDLE_SLEEP_TIMEOUT` in
    `config/nipboard.conf`.
- Reset button: between RST and GND.

## Keymap

`boards/shields/nipboard/nipboard.keymap`. Key positions are named in
`include/nipboard_keys.h`.

![nipboard keymap, all layers](images/nipboard_keymap.svg)

In the drawing, the small keys arranged in a plus are the 5-way switches, the
single key next to the thumbs is the encoder press, and a red key is the one
you hold to reach that layer.

Layers (same as the do52): Base, Game, Game Mouse, Nav, Number, Symbol,
Media, Function, Configuration, Mouse_Auto, Scroll, and Precise (new: see
[Slow pointer](#slow-pointer)).

Thumbs (base layer):

| Key | Tap | Hold |
| --- | --- | --- |
| Left outer thumb | Tab | Nav |
| Left inner thumb | Space | Number |
| Right inner thumb | Backspace | Nav |
| Right outer thumb | Enter | Configuration |
| Left encoder press | Esc | Function |
| Right encoder press | Delete | Media |

- Hold **Space + Backspace** together for the Symbol layer, in either order.
  Space + Tab works too.
  - `)` is on the Backspace key there, so hold Space + Tab to type it. Or hold
    Space and F (Shift), then tap Backspace: that is Shift + 0.
  - 0 (hold Space, tap Backspace) and ] (hold Backspace or Tab, tap Space) are
    typed when you let go of the key. Holding the key opens Symbol instead of
    repeating. To repeat one, tap it, then press it again within 0.25 s and hold.
- Left 5-way: arrows, press = Print Screen. Right 5-way: Home / Page Down /
  Insert / Page Up / End (same as the do52 DPADs).
- Window snapping: while you hold Backspace or Tab (Nav), both 5-way switches
  send Win + arrow: left and right snap the window to that side, up maximises,
  down restores or minimises, and a press is Win + Tab (task view). Hold
  Backspace with the right thumb to use the left switch, or Tab with the left
  thumb for the right one. These are Windows shortcuts. To turn it off, set
  `NAV_FIVEWAY_SNAPS` to 0 near the top of the keymap.
- Game layers: on the Media layer, the left outer pinky column switches them.
  The home-row key turns Game Mouse on or off, the bottom key does the same for
  Game, and the top key goes back to Base. From Base, hold Delete for Media.
  From either game layer, hold Tab.
- Encoders: left = volume, right = mouse wheel, one notch per click (clockwise
  scrolls down). On the Media layer: left = screen brightness, right =
  previous / next track.
  - To scroll more or less per click, change both `1000`s in `scroll_enc` in the
    keymap: 2000 is two notches, 500 is half.
  - If one click jumps about 16 notches, the computer doesn't support smooth
    scrolling. Set `CONFIG_ZMK_POINTING_SMOOTH_SCROLLING=n` in
    `nipboard_left.conf`, change both `1000`s to `63`, then flash the left half
    and pair it with the computer again.
- Encoders while you hold a layer: on Nav, left = next / previous browser tab,
  right = redo / undo (Ctrl+Y / Ctrl+Z). On Number, left = zoom in / out. To
  remove one, delete that layer's `sensor-bindings` line in the keymap. These
  are Windows and Linux shortcuts.
- Bluetooth profiles 0-4, USB/BLE output, `&studio_unlock`, reset and
  bootloader are on the Configuration layer (hold Enter).

The comment block at the top of the keymap lists every change from the do52.

### Keymap tests

Each time the keymap changes, GitHub runs it in ZMK's simulator (**Test keymap**
in the Actions tab). It presses keys the way you would and checks what the
computer receives. The cases are at the top of `scripts/test_keymap.py`. If you
change a key on purpose, update its case too. The encoders, the TrackPoints and
Bluetooth aren't covered.

## ZMK Studio

The left half is built with ZMK Studio over USB, so you can remap keys live at
[zmk.studio](https://zmk.studio). Unlock with `&studio_unlock` (Configuration
layer, top-left key).

## Building locally

GitHub builds the firmware for you (see above), so you only need this to build
without pushing. These steps follow ZMK's docs for Zephyr 4.1, but haven't
been run.

**Install the tools.** Follow steps 1 and 4 of ZMK's
[native setup](https://zmk.dev/docs/development/local-toolchain/setup/native):
Zephyr 4.1's dependencies, and the Zephyr SDK. Skip its steps 2 and 3, which
the commands below replace. Use Python 3.12. The ZMK Studio build needs an older
`protobuf`, and the tools that go with it have no ready-made Windows package for
newer Python versions.

**Set up a workspace.** Keep it outside this repo, in a path with **no spaces**:
Zephyr splits file paths at spaces, so the build would fail. The commands use
`C:/nipboard-ws`. If you use another folder, change it everywhere. They work in
PowerShell. On Linux or macOS, use `python3.12 -m venv .venv` and
`source .venv/bin/activate` for the two `.venv` lines.

```
mkdir C:/nipboard-ws
cd C:/nipboard-ws
git clone https://github.com/noootboi/nipboard.git
cp -r nipboard/config config

py -3.12 -m venv .venv
.venv/Scripts/Activate.ps1
pip install west
west init -l config
west update
west zephyr-export
west packages pip --install
pip install "setuptools<82" "protobuf~=4.25" grpcio-tools
```

The last line is for ZMK Studio, so only the left half needs it.

**Build each half.** Run these from `C:/nipboard-ws`, with `.venv` activated.
Type the full paths: PowerShell doesn't fill in `$PWD` inside these arguments.

```
west build -s zmk/app -d build/left -b nice_nano//zmk -S studio-rpc-usb-uart -- "-DSHIELD=nipboard_left nice_view" "-DZMK_CONFIG=C:/nipboard-ws/nipboard/config" "-DZMK_EXTRA_MODULES=C:/nipboard-ws/nipboard" -DCONFIG_ZMK_STUDIO=y

west build -s zmk/app -d build/right -b nice_nano//zmk -- "-DSHIELD=nipboard_right nice_view" "-DZMK_CONFIG=C:/nipboard-ws/nipboard/config" "-DZMK_EXTRA_MODULES=C:/nipboard-ws/nipboard"
```

The firmware ends up in `build/left/zephyr/zmk.uf2` and `build/right/zephyr/zmk.uf2`.

Later, after editing files in `C:/nipboard-ws/nipboard`, `west build -d build/left`
is enough. The copied `config` folder only tells `west` what to download: if
`nipboard/config/west.yml` changes, copy it again and run `west update`.
