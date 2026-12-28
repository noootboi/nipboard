# nipboard wiring

> **Not tested yet.** The firmware in this repo uses these pins and compiles for both halves, but it hasn't run on a real board. Older firmware files use a different pin map, so don't flash those.

Both halves use the same pins. The drawings show the nice!nano **from below, the side you solder**, with USB-C at the top. Seen from above, the two pin rows swap sides.

## What the three middle pads change

The nice!nano has three extra pads between its pin rows: `101`, `102` and `107`. They take the whole encoder, which frees enough side pins to improve the rest.

| | Older pin map | This wiring |
| --- | --- | --- |
| TrackPoint reset | RC circuit (100 kΩ + 2.2 µF) | A wire to D8. The driver does the reset. |
| TrackPoint CLK and DATA | D16 and D15, rated for slow signals only | D7 and D6, rated for fast signals. The [driver's docs](https://github.com/badjeff/kb_zmk_ps2_mouse_trackpoint_driver#342-which-pins-to-use) recommend these because slow pins can disturb Bluetooth. |
| Encoder push switch | In the key matrix, with a diode | Its own pad, no diode |
| Thumb keys | In the key matrix, with diodes | Their own pins, no diodes |
| Diodes per half | 26 | 23 |
| Free pins | None | None |

## Everything on one diagram

![Complete wiring of one half](images/wiring/complete_wiring.svg)

This is one half, and the other is wired the same. Each key shows the left half's letter with the right half's below it. GND and VCC are drawn as tags to keep the picture readable: join every GND tag together, and every VCC tag together. The sections below show each part up close.

## Pin map

![Pin map from below](images/wiring/pin_map_below.svg)

[The same map seen from above](images/wiring/pin_map_above.svg)

| nice!nano pin | Printed on the board | Goes to |
| --- | --- | --- |
| D0, D4, D5, D9, D14, D18 | 008, 022, 024, 106, 111, 115 | Columns 0 to 5 (0 is the outer pinky column) |
| D19, D20, D21 | 002, 029, 031 | Rows 0 to 2 (top, home, bottom) |
| D15 | 113 | 5-way switch COM |
| D16, D10 | 010, 009 | Outer thumb, inner thumb |
| D1, D2, D3 | 006, 017, 020 | nice!view CS, SDA, SCL |
| D6, D7, D8 | 100, 011, 104 | TrackPoint DATA, CLK, RESET |
| Middle pads | 107, 102, 101 | Encoder A, B, push |

All GND pins are joined on the board, so use whichever is closest. There is only one VCC pin. It feeds the nice!view and the TrackPoint.

## TrackPoint

![TrackPoint wiring](images/wiring/trackpoint.svg)

- The pad order comes from a photo of a T430 module. Check GND and VCC with a multimeter before you connect power.
- **Pull-ups:** with nothing powered, measure the resistance from VCC to DATA and from VCC to CLK. Around 10 kΩ or less means the module has pull-ups. If it reads much higher, or open, add the two 4.7 kΩ resistors.
- **Power it from VCC, never RAW.** RAW carries the battery's voltage, and on some clones perhaps USB's 5 V. Either on CLK or DATA can damage the nice!nano.
- **Test each module on a breadboard first.** VCC is 3.3 V, but the chip on the T430 module is specified for 5 V. The driver's author uses a T430 module with it, so it should work, but the datasheet doesn't promise it.
- With the firmware running, RESET goes to 3.3 V for 0.6 s about a second after start-up, then stays at 0 V. If it stays high, the TrackPoint can't start.

## Encoder

![Encoder wiring](images/wiring/encoder.svg)

- A and B are the outer legs on the three-leg side. C, in the middle, is ground.
- If the knob works backwards, swap A and B.

**Reaching the middle pads.** The plate has a slot for them, 6.25 × 1.7 mm, where the owner put it. The PCB version's plate has a longer one instead, 11.3 × 1.7 mm, over the board's holes. That one serves both halves: the plate is mirrored and the nice!nano is not, so the left half's pads (101, 102, 107) sit in one end of it and the right half's in the other, with 107 in the middle on both. Solder three thin wires to the pads and lead them down through the slot. A plug doesn't fit through the slot, or in the 2 mm under the nice!nano. Instead, leave a loop of 10 to 15 mm folded flat there, with wire no more than 1 mm thick, so the nice!nano can still be lifted out. A clone's pads may sit elsewhere, so hold the board against the plate and look before you print.

## Thumb keys

![Thumb key wiring](images/wiring/thumb_keys.svg)

The outer thumb key is the one next to the letter keys.

## nice!view

![nice!view wiring](images/wiring/nice_view.svg)

The header order is for a genuine nice!view seen from below. Go by the labels on yours if they differ.

## 5-way switch

![5-way switch wiring](images/wiring/five_way_switch.svg)

- The drawing lists the pads by name, not by position. To find them, set a multimeter to continuity and push the stick each way. COM is the pad that connects in every direction.
- You don't need to run the five column wires back to the nice!nano. Join each one to the nearest point on that column.

## Letter keys

Each key has one diode between the switch and the row wire. Either switch leg can be the column side.

![One key](images/wiring/one_key.svg)

![Left half from below](images/wiring/key_matrix_left.svg)

![Right half from below](images/wiring/key_matrix_right.svg)

Lay the row and column wires where they're shortest. Only the connections matter, not the paths. Keep them insulated where they cross.

## Power and reset

![Power and reset wiring](images/wiring/power_and_reset.svg)

- **Check the battery plug's polarity with a multimeter first.** Clone packs are often reversed.
- **Use a cell with its own protection board.** The charger on a clone [doesn't replace it](https://done.land/components/microcontroller/families/nordic/nrf52840/developmentboards/promicroclone/powersupply/).
- **Unplug USB once the battery is full, and don't run the battery flat.** The keyboard draws power while it charges, which can keep the charger from noticing that the battery is full.
- The maker of the genuine nice!nano [recommends 2000 mAh at most](https://nicekeyboards.com/docs/nice-nano/). This build uses a clone with 3000 mAh, for which no limit was found. Watch the first charge: nothing should get hot, and the battery must not go above 4.2 V.
- The battery only charges while the power switch is on.
- **On the PCB version, leave the controller at its 100 mA charge setting.** The charging current goes through the power switch S1, which is rated for 0.3 A at 6 V, so don't bridge the controller's charge jumper: it takes the charge to 500 mA on a genuine nice!nano, and to about 300 mA on a clone.
- A genuine nice!nano v2 charges at 100 mA, so 3000 mAh takes more than 30 hours. Its BOOST jumper raises that to 500 mA. Clones are said to charge at 100 mA too, and about 300 mA with their jumper, but nobody has confirmed that here. Measure yours before you bridge anything.

## Parts per half

| Part | Quantity |
| --- | --- |
| 1N4148 diode | 23 (18 letter keys, 5 for the 5-way switch) |
| 4.7 kΩ resistor | 0, or 2 if the TrackPoint has no pull-ups |

## Order of work

1. Solder the diodes, rows and columns. Check each key with a multimeter.
2. Wire the 5-way switch, thumb keys and encoder.
3. Wire the nice!view and the TrackPoint.
4. Check that VCC and GND aren't shorted, and neither are B+ and B−.
5. Plug in USB and test everything. Connect the battery last.
6. Before you close the case, follow [Fitting the battery](PRINTING.md#fitting-the-battery): the battery needs tape, and the wires need slack, or the plate can't come out again. Keep wires away from the two holes in the floor and from the post under the inner thumb key.

## Redrawing

[make_wiring.py](images/wiring/make_wiring.py) draws every diagram. Its pin map is at the top, but the close-up drawings also name their own pins.

After changing a pin anywhere, run `python scripts/check_wiring.py`. It lists every place in the firmware, pin tables and diagrams that disagrees. GitHub also runs it when a push changes any of those files. It doesn't read ordinary sentences, so check those yourself.
