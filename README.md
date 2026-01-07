# ZMK Config for Custom Split Corne Keyboard

Custom ZMK firmware configuration for a modified Corne (crkbd) split keyboard with integrated trackball/mouse emulation.

<p align="center">
  <img src="assets/sb-corne-kbd.jpeg" alt="Custom Split Keyboard" width="500">
</p>

## Features

- **42-key split layout** with custom center column for mouse controls
- **Integrated mouse emulation** - Move cursor and click without leaving the keyboard
- **4-layer keymap** - QWERTY, Numbers, Symbols, Function keys
- **Rotary encoder** - Scroll, adjust RGB brightness
- **RGB underglow** - 21 WS2812 LEDs
- **nice!view display** support
- **Bluetooth connectivity** - Pairs with up to 5 devices
- **Power efficient** - 1-hour idle sleep timeout

## Hardware

- **MCU**: nRF52840 (Nordic Semiconductor)
- **PCB**: Custom sb_corne based on [zmk-new_corne](https://github.com/a741725193/zmk-new_corne)
- **Display**: nice!view (optional)
- **LEDs**: 21x WS2812 RGB underglow
- **Encoder**: EC11 rotary encoder (left side)

## Keymap

### Layer 0: QWERTY (Default)

Main typing layer with integrated mouse movement controls in the center column.

![Layer 0: QWERTY](assets/layer0-qwerty.svg)

### Layer 1: NUMBER

Numbers, navigation, Bluetooth pairing, and RGB controls.

![Layer 1: NUMBER](assets/layer1-number.svg)

### Layer 2: SYMBOL

Symbols and additional mouse controls.

![Layer 2: SYMBOL](assets/layer2-symbol.svg)

### Layer 3: Function

Function keys, system controls, and bootloader access.

![Layer 3: Function](assets/layer3-function.svg)

## Automated Keymap Diagrams

The keymap diagrams shown above are automatically generated from the ZMK configuration files. Whenever you modify `config/sb_corne.keymap`, the SVG diagrams are regenerated to stay in sync.

### How It Works

1. **Pre-commit Hook**: Detects changes to the keymap file
2. **Python Generator**: Parses the keymap and generates SVG diagrams
3. **Auto-staging**: Updated SVGs are automatically added to your commit

### Setup

Install the pre-commit hook (one-time setup):

```bash
bash scripts/install_hooks.sh
```

The hook will now automatically run whenever you commit keymap changes.

### Manual Generation

To regenerate diagrams without committing:

```bash
python3 scripts/generate_keymaps.py
```

Add `--verbose` flag to see detailed output:

```bash
python3 scripts/generate_keymaps.py --verbose
```

### Customization

Edit `scripts/keymap_config.json` to customize:

- Colors and styling
- Key sizes and spacing
- Layer names
- Output directory

### Requirements

- **Python 3.7+** (no external packages required - uses stdlib only)
- **Git** (for pre-commit hook)

### Troubleshooting

**SVGs not updating:**

- Ensure pre-commit hook is installed: `ls -l .git/hooks/pre-commit`
- Run manually: `python3 scripts/generate_keymaps.py`
- Check that the keymap file is staged: `git diff --cached --name-only`

**Parse errors:**

- Verify keymap syntax is valid ZMK
- Check that all bindings use supported behaviors
- Run with verbose output: `python3 scripts/generate_keymaps.py -v`

## Building Firmware

This project uses GitHub Actions to automatically build firmware on every push.

### Firmware Variants

The build produces 4 firmware files:

1. **sb_corne_left** - Left half standard build
2. **sb_corne_studio_left** - Left half with ZMK Studio support
3. **sb_corne_right** - Right half standard build
4. **sb_corne_right (settings_reset)** - Right half with settings reset

### Flash Instructions

1. **Download firmware** from GitHub Actions artifacts
2. **Put keyboard in bootloader mode**:
   - Hold the function layer key + press Bootloader key
   - Or double-press the reset button on the PCB
3. **Copy `.uf2` file** to the USB drive that appears
4. **Repeat for the other half**

## Configuration

### Power Settings

- **Sleep timeout**: 1 hour (`CONFIG_ZMK_IDLE_SLEEP_TIMEOUT=3600000`)
- **RGB auto-off**: Enabled when idle
- **Initial RGB**: Off by default

### Mouse Settings

Configured in `config/mouse.dtsi`:

- **Move acceleration**: Exponent 1, max speed in 500ms
- **Scroll acceleration**: Exponent 1, max speed in 40ms
- **Encoder scrolling**: 140 units per rotation

### Bluetooth

- **Max connections**: 5 devices
- **Pairing**: Layer 1 (NUMBER) → BT0-BT4 keys
- **Clear all pairings**: Layer 1 → BT Clear key

## Customization

### Modifying the Keymap

Edit `config/sb_corne.keymap`:

- Layer definitions start at line 39
- Each layer has a `bindings` section defining key positions
- Use ZMK keycodes: `&kp KEY`, `&mo LAYER`, `&lt LAYER KEY`

**After editing:**

1. Commit your changes - SVG diagrams update automatically via pre-commit hook
2. Or run `python3 scripts/generate_keymaps.py` to preview changes without committing

The keymap diagrams in this README will automatically reflect your changes.

### Changing RGB Effects

Edit `config/sb_corne.conf`:

- `CONFIG_ZMK_RGB_UNDERGLOW_HUE_START` - Initial color (0-360)
- `CONFIG_ZMK_RGB_UNDERGLOW_EFF_START` - Initial effect (0-5)

### Adjusting Mouse Speed

Edit `config/mouse.h`:

- `U_MOUSE_MOVE_MAX` - Maximum mouse speed
- `U_MOUSE_MOVE_TIME` - Time to reach max speed
- `U_MOUSE_SCROLL_MAX` - Scroll speed

## Credits

Based on [zmk-new_corne](https://github.com/a741725193/zmk-new_corne) by a741725193.
