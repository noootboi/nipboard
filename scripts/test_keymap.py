"""Types on the real keymap in ZMK's simulator and checks what comes out.

ZMK can be built as an ordinary Linux program with a pretend keyboard. This
script holds the test cases, and GitHub runs them ("Test keymap"):

    python scripts/test_keymap.py write DIR     make the ZMK config to build
    python scripts/test_keymap.py check LOG     compare the program's output

Each case is what you do, then what the computer should receive.
  Do:     "F+ 60 H+ 40 H- 40 F-"  = press F, wait 60 ms, press H, ...
          Keys are names from nipboard_keys.h or the short names below.
  Expect: "+LSHFT +H -H -LSHFT"   = key down / key up, in order.
          LS(X) is X with a Shift that ZMK adds. LCLK is a mouse button.
          Caps word marks its Shift on the key down only. ZMK drops an added
          Shift at any key up, so the computer still sees a plain capital.

Not covered: turning the encoders, the TrackPoints, Bluetooth, the link between
the halves, and anything electrical.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIELD = os.path.join(ROOT, "boards", "shields", "nipboard")

# Keys by what they type on the Base layer.
SHORT = {
    "[": "LT5", "Q": "LT4", "T": "LT0", "U": "RT1", "P": "RT4", "=": "RT5",
    "]": "LM5", "A": "LM4", "S": "LM3", "D": "LM2", "F": "LM1", "G": "LM0",
    "H": "RM0", "J": "RM1", "'": "RM5",
    "Shift": "LB5", "M": "RB1", "\\": "RB5",
    "Tab": "LH1", "Space": "LH0", "Bspc": "RH0", "Enter": "RH1",
    "Esc": "LEC", "Del": "REC",
}

CASES = [
    # --- home-row mods
    ("a letter", "Q+ 30 Q-", "+Q -Q"),
    ("home-row key tapped", "F+ 50 F-", "+F -F"),
    ("home-row key held", "F+ 400 F-", "+LSHFT -LSHFT"),
    ("Shift with the other hand, quickly", "F+ 60 H+ 40 H- 40 F-", "+LSHFT +H -H -LSHFT"),
    ("Shift with a right outer key", "F+ 60 '+ 40 '- 40 F-", "+LSHFT +SQT -SQT -LSHFT"),
    ("Shift with = in the outer column", "F+ 60 =+ 40 =- 40 F-", "+LSHFT +EQUAL -EQUAL -LSHFT"),
    ("Shift with \\ in the outer column", "F+ 60 \\+ 40 \\- 40 F-", "+LSHFT +BSLH -BSLH -LSHFT"),
    ("Shift with a left outer key", "J+ 60 [+ 40 [- 40 J-", "+LSHFT +LBKT -LBKT -LSHFT"),
    ("same hand, quickly, types letters", "F+ 60 G+ 40 G- 40 F-", "+F +G -G -F"),
    ("rolling between hands types letters", "F+ 60 H+ 40 F- 40 H-", "+F +H -F -H"),
    ("no modifier in the middle of fast typing",
     "Q+ 30 Q- 50 F+ 60 H+ 40 H- 40 F-", "+Q -Q +F +H -H -F"),
    ("Ctrl and Shift together", "D+ 320 F+ 320 H+ 40 H- 40 F- 40 D-",
     "+LCTRL +LSHFT +H -H -LSHFT -LCTRL"),
    # --- thumb layers
    ("Space tapped", "Space+ 50 Space-", "+SPACE -SPACE"),
    ("Backspace repeats after a tap", "Bspc+ 40 Bspc- 60 Bspc+ 500 Bspc-", "+BSPC -BSPC +BSPC -BSPC"),
    ("Number layer", "Space+ 320 U+ 40 U- 40 Space-", "+N7 -N7"),
    ("Number layer, quickly", "Space+ 60 M+ 40 M- 40 Space-", "+N1 -N1"),
    ("Nav layer from Tab", "Tab+ 320 S+ 40 S- 40 Tab-", "+UP -UP"),
    ("Function layer", "Esc+ 320 M+ 40 M- 40 Esc-", "+F1 -F1"),
    ("Shift with an F-key", "Esc+ 320 Shift+ 40 M+ 40 M- 40 Shift- 40 Esc-", "+LSHFT +F1 -F1 -LSHFT"),
    ("Media layer", "Del+ 320 A+ 40 A- 40 Del-", "+BRI_DN -BRI_DN"),
    # --- Symbol: two thumbs
    ("Symbol, Space first", "Space+ 320 Bspc+ 320 M+ 40 M- 40 Bspc- 40 Space-", "+LS(N1) -LS(N1)"),
    ("Symbol, Backspace first", "Bspc+ 320 Space+ 320 M+ 40 M- 40 Space- 40 Bspc-", "+LS(N1) -LS(N1)"),
    ("Symbol, Space then Tab", "Space+ 320 Tab+ 320 M+ 40 M- 40 Tab- 40 Space-", "+LS(N1) -LS(N1)"),
    (") from Space then Tab", "Space+ 320 Tab+ 320 Bspc+ 40 Bspc- 40 Tab- 40 Space-", "+LS(N0) -LS(N0)"),
    ("0 tapped on Number", "Space+ 320 Bspc+ 40 Bspc- 40 Space-", "+N0 -N0"),
    ("] tapped on Nav", "Bspc+ 320 Space+ 40 Space- 40 Bspc-", "+RBKT -RBKT"),
    ("0 then 1, overlapping", "Space+ 320 Bspc+ 60 M+ 40 Bspc- 40 M- 40 Space-", "+N0 +N1 -N0 -N1"),
    # --- other layers
    ("Mouse layer click", "P+ 320 Bspc+ 40 Bspc- 40 P-", "+LCLK -LCLK"),
    ("Precise layer: G types nothing, clicks still work",
     "P+ 320 G+ 60 Bspc+ 40 Bspc- 40 G- 40 P-", "+LCLK -LCLK"),
    ("Game layer: in, no mods, back to Base",
     "Del+ 320 Shift+ 40 Shift- 40 Del- 200 F+ 400 F- 200 "
     "Tab+ 320 [+ 40 [- 40 Tab- 200 F+ 400 F-",
     "+F -F +LSHFT -LSHFT"),
    ("Game Mouse layer: in, click, back to Base",
     "Del+ 320 ]+ 40 ]- 40 Del- 200 Bspc+ 60 Bspc- 200 "
     "Tab+ 320 [+ 40 [- 40 Tab- 200 F+ 400 F-",
     "+LCLK -LCLK +LSHFT -LSHFT"),
    ("caps word ends at Space",
     "Tab+ 320 G+ 40 G- 40 Tab- 200 Q+ 40 Q- 200 Space+ 40 Space- 200 Q+ 40 Q-",
     "+LS(Q) -Q +SPACE -SPACE +Q -Q"),
    # --- 5-way switches
    ("left 5-way", "LJ_LEFT+ 40 LJ_LEFT- 40 LJ_UP+ 40 LJ_UP-", "+LEFT -LEFT +UP -UP"),
    ("right 5-way", "RJ_DOWN+ 40 RJ_DOWN- 40 RJ_RIGHT+ 40 RJ_RIGHT-", "+PG_DN -PG_DN +END -END"),
    ("left 5-way snaps windows on Nav", "Bspc+ 320 LJ_LEFT+ 40 LJ_LEFT- 40 LJ_PRESS+ 40 LJ_PRESS- 40 Bspc-",
     "+LG(LEFT) -LG(LEFT) +LG(TAB) -LG(TAB)"),
    ("right 5-way snaps windows on Nav", "Tab+ 320 RJ_UP+ 40 RJ_UP- 40 Tab-", "+LG(UP) -LG(UP)"),
]

GAP = 2000  # ms after each case, so nothing carries over to the next one

KEYS = {0x04 + i: chr(65 + i) for i in range(26)}
KEYS.update({0x1E + i: f"N{(i + 1) % 10}" for i in range(10)})
KEYS.update({0x3A + i: f"F{i + 1}" for i in range(12)})
KEYS.update({
    0x28: "RET", 0x29: "ESC", 0x2A: "BSPC", 0x2B: "TAB", 0x2C: "SPACE", 0x2D: "MINUS",
    0x2E: "EQUAL", 0x2F: "LBKT", 0x30: "RBKT", 0x31: "BSLH", 0x33: "SEMI", 0x34: "SQT",
    0x35: "GRAVE", 0x36: "COMMA", 0x37: "DOT", 0x38: "FSLH",
    0x4A: "HOME", 0x4B: "PG_UP", 0x4D: "END", 0x4E: "PG_DN",
    0x4F: "RIGHT", 0x50: "LEFT", 0x51: "DOWN", 0x52: "UP",
    0xE0: "LCTRL", 0xE1: "LSHFT", 0xE2: "LALT", 0xE3: "LMETA",
    0xE4: "RCTRL", 0xE5: "RSHFT", 0xE6: "RALT", 0xE7: "RMETA",
})
MEDIA = {0x6F: "BRI_UP", 0x70: "BRI_DN", 0xE9: "VOL_UP", 0xEA: "VOL_DN"}
BUTTONS = {1: "LCLK", 2: "RCLK", 4: "MCLK"}


def positions():
    text = open(os.path.join(SHIELD, "include", "nipboard_keys.h"), encoding="utf-8").read()
    return {n: int(p) for n, p in re.findall(r"^#define\s+(\w+)\s+(\d+)", text, re.M)}


def events():
    """All cases as one list of (position, pressed, wait afterwards)."""
    pos, out = positions(), []
    for name, do, _ in CASES:
        words, down = do.split(), set()
        for i in range(0, len(words), 2):
            key, press = SHORT.get(words[i][:-1], words[i][:-1]), words[i][-1] == "+"
            assert key in pos, f"{name}: unknown key {words[i]}"
            assert press != (key in down), f"{name}: {words[i]} pressed or released twice"
            (down.add if press else down.remove)(key)
            out.append((pos[key], press, int(words[i + 1]) if i + 1 < len(words) else GAP))
        assert not down, f"{name}: still held at the end: {down}"
    return out


def write(folder):
    os.makedirs(folder, exist_ok=True)
    keymap = os.path.join(SHIELD, "nipboard.keymap").replace("\\", "/")
    lines = "\n".join(f"        ZMK_MOCK_{'PRESS' if p else 'RELEASE'}(0,{k},{ms})" for k, p, ms in events())
    with open(os.path.join(folder, "native_sim.keymap"), "w", newline="\n") as f:
        f.write(f"""// Made by scripts/test_keymap.py. Don't edit.
#include <dt-bindings/zmk/kscan_mock.h>
#include "{keymap}"

&kscan {{
    rows = <1>;
    columns = <{len(positions())}>;
    events = <
{lines}
    >;
}};
""")
    with open(os.path.join(folder, "native_sim.conf"), "w", newline="\n") as f:
        f.write("CONFIG_ZMK_BLE=n\nCONFIG_ZMK_POINTING=y\nCONFIG_LOG_BUFFER_SIZE=65536\n")


def read_log(path):
    """The output after each simulated key event: one list of words per event."""
    got, layers = [[]], set()
    left_on = []
    for line in open(path, encoding="utf-8", errors="replace"):
        assert "messages dropped" not in line, "the simulator dropped log lines"
        if re.search(r"ev \d+ row \d+ column \d+ state \d", line):
            got.append([])
            left_on.append(set(layers))
        m = re.search(r"hid_listener_keycode_(pressed|released): usage_page 0x(\w+) keycode 0x(\w+) "
                      r"implicit_mods 0x(\w+)", line)
        if m:
            page, code, mods = (int(x, 16) for x in m.groups()[1:])
            name = (KEYS if page == 7 else MEDIA).get(code, f"{page:X}:{code:02X}")
            if mods:
                name = {2: f"LS({name})", 8: f"LG({name})"}.get(mods, f"MODS{mods:02X}({name})")
            got[-1].append(("+" if m[1] == "pressed" else "-") + name)
        # Mouse buttons have a one-byte code; ordinary keys log a longer one.
        m = re.search(r"on_keymap_binding_(pressed|released): position \d+ keycode 0x(\w\w)\s*$", line)
        if m:
            got[-1].append(("+" if m[1] == "pressed" else "-") + BUTTONS.get(int(m[2], 16), m[2]))
        m = re.search(r"layer_changed: layer (\d+) state (\d)", line)
        if m:
            (layers.add if m[2] == "1" else layers.discard)(int(m[1]))
    left_on.append(set(layers))
    return got, left_on[1:]


def check(path):
    got, left_on = read_log(path)
    todo = events()
    assert len(got) - 1 == len(todo), f"{len(got) - 1} key events in the log, expected {len(todo)}"
    at, bad = 1, []
    for name, do, expect in CASES:
        n = len(do.split()) // 2 + 1
        result = " ".join(w for words in got[at:at + n] for w in words)
        stuck = left_on[at + n - 2] - {0}
        ok = result == expect and not stuck
        print("ok  " if ok else "FAIL", name)
        if not ok:
            why = f"did       {do}\nexpected  {expect}\ngot       {result}"
            if stuck:
                why += f"\nlayers still on: {sorted(stuck)}"
            print("       " + why.replace("\n", "\n       "))
            bad.append(f"{name}\n{why}")
        at += n
    print(f"{len(CASES) - len(bad)} of {len(CASES)} cases passed")
    if bad and os.environ.get("GITHUB_ACTIONS"):
        # Shown on the run's page, without opening the log.
        print("::error title=Keymap test::" + "\n\n".join(bad).replace("%", "%25").replace("\n", "%0A"))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("write", "check"):
        sys.exit(__doc__)
    sys.exit(write(sys.argv[2]) if sys.argv[1] == "write" else check(sys.argv[2]))
