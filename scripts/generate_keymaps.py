#!/usr/bin/env python3
"""
ZMK Keymap SVG Generator

Parses ZMK keymap configuration and generates SVG diagrams for each layer.
Designed for the sb_corne keyboard with 39 keys (17 per side + 5 center joystick).

Usage:
    python3 scripts/generate_keymaps.py [--config PATH] [--verbose]
"""

import re
import json
import sys
import argparse
from pathlib import Path
from typing import List, Tuple, Dict, Optional


class KeymapParser:
    """Parses ZMK keymap files to extract layer definitions and bindings."""

    def __init__(self, keymap_path: Path):
        self.keymap_path = keymap_path
        self.layers = []

    def parse(self) -> List[Dict]:
        """Parse the keymap file and return list of layers with bindings."""
        with open(self.keymap_path, 'r') as f:
            content = f.read()

        # Find all layer blocks directly in the file (don't extract keymap block first)
        # This avoids the nested braces problem
        layer_blocks = re.findall(r'(default_layer|lower_layer|raise_layer|layer_\d+)\s*\{(.*?)\n\s*\};', content, re.DOTALL)

        for layer_name, layer_content in layer_blocks:
            # Extract display name
            display_match = re.search(r'display-name\s*=\s*"([^"]+)"', layer_content)
            if not display_match:
                continue
            display_name = display_match.group(1)

            # Extract bindings
            bindings_match = re.search(r'bindings\s*=\s*<(.*?)>;', layer_content, re.DOTALL)
            if not bindings_match:
                continue
            bindings_str = bindings_match.group(1)

            bindings = self._parse_bindings(bindings_str)

            self.layers.append({
                'name': layer_name,
                'display_name': display_name,
                'bindings': bindings
            })

        return self.layers

    def _parse_bindings(self, bindings_str: str) -> List[Tuple[str, List[str]]]:
        """Parse a bindings string into list of (behavior, params) tuples."""
        # Remove comments and normalize whitespace
        bindings_str = re.sub(r'//.*?$', '', bindings_str, flags=re.MULTILINE)
        bindings_str = re.sub(r'/\*.*?\*/', '', bindings_str, flags=re.DOTALL)
        bindings_str = bindings_str.replace('\n', ' ').replace('\t', ' ')

        bindings = []
        # Match patterns: &behavior PARAM1 PARAM2 or just &behavior
        # Pattern handles: &kp ESC, &mo 1, &lt 3 SPACE, &trans, &none, &mmv MOVE_Y(-2800), etc.
        pattern = r'&([\w]+)(?:\s+([A-Z_0-9(),-]+(?:\s+[A-Z_0-9(),-]+)*))?'

        for match in re.finditer(pattern, bindings_str):
            behavior = match.group(1)
            params_str = match.group(2) if match.group(2) else ''
            params = params_str.split() if params_str else []

            bindings.append((behavior, params))

        return bindings


class BindingMapper:
    """Maps ZMK bindings to human-readable labels and CSS classes."""

    # Key code to label mapping
    KEYCODE_MAP = {
        # Letters
        **{chr(i): chr(i) for i in range(ord('A'), ord('Z') + 1)},

        # Numbers
        'N1': '1', 'N2': '2', 'N3': '3', 'N4': '4', 'N5': '5',
        'N6': '6', 'N7': '7', 'N8': '8', 'N9': '9', 'N0': '0',
        'NUMBER_1': '1',  # Alternative form

        # Basic keys
        'ESC': 'ESC', 'TAB': 'TAB', 'SPACE': 'SPC', 'ENTER': 'ENT',
        'RET': 'RET', 'BSPC': 'BSPC', 'DEL': 'DEL',

        # Modifiers
        'LCTRL': 'CTL', 'RCTRL': 'CTL', 'LGUI': 'GUI', 'RGUI': 'GUI',
        'LALT': 'ALT', 'RALT': 'ALT', 'LEFT_SHIFT': 'SHFT', 'RSHIFT': 'SHFT',
        'CAPS': 'CAPS',

        # Symbols
        'EXCL': '!', 'AT': '@', 'HASH': '#', 'DLLR': '$', 'PRCNT': '%',
        'CARET': '^', 'AMPS': '&amp;', 'ASTRK': '*', 'LPAR': '(', 'RPAR': ')',
        'MINUS': '-', 'UNDER': '_', 'EQUAL': '=', 'PLUS': '+',
        'LBKT': '[', 'RBKT': ']', 'LBRC': '{', 'RBRC': '}',
        'BSLH': '\\', 'PIPE': '|', 'SEMI': ';', 'COLON': ':',
        'SQT': "'", 'DQT': '"', 'GRAVE': '`', 'TILDE': '~',
        'COMMA': ',', 'LT': '&lt;', 'DOT': '.', 'GT': '&gt;',
        'FSLH': '/', 'QMARK': '?',

        # Function keys
        **{f'F{i}': f'F{i}' for i in range(1, 13)},

        # Navigation
        'UP_ARROW': '↑', 'DOWN_ARROW': '↓', 'LEFT_ARROW': '←', 'RIGHT_ARROW': '→',
        'UP': '↑', 'DOWN': '↓', 'LEFT': '←', 'RIGHT': '→',
        'HOME': 'HOME', 'END': 'END', 'PG_UP': 'PG↑', 'PG_DN': 'PG↓',
        'PRINTSCREEN': 'PSCR', 'SCROLLLOCK': 'SCRL', 'PAUSE_BREAK': 'PAUSE',

        # Media
        'C_MUTE': 'MUTE', 'C_VOL_UP': 'VOL+', 'C_VOL_DN': 'VOL-',
    }

    # Layer names
    LAYER_NAMES = {
        '1': 'NUM', '2': 'SYM', '3': 'Fn'
    }

    def map_binding(self, behavior: str, params: List[str]) -> Dict[str, str]:
        """Map a binding to label, sublabel, and CSS class."""
        result = {
            'label': '',
            'sublabel': '',
            'css_class': 'key'
        }

        if behavior == 'kp':
            # Standard keypress
            result['label'] = self.KEYCODE_MAP.get(params[0], params[0][:4])
            result['css_class'] = self._get_keycode_class(params[0])

        elif behavior == 'mo':
            # Momentary layer
            layer_num = params[0]
            result['label'] = f'L{layer_num}'
            result['sublabel'] = self.LAYER_NAMES.get(layer_num, '')
            result['css_class'] = 'special-key'

        elif behavior == 'lt':
            # Layer-tap
            layer_num = params[0]
            key = params[1] if len(params) > 1 else ''
            result['label'] = self.KEYCODE_MAP.get(key, key[:3])
            result['sublabel'] = f'Hold: L{layer_num}'
            result['css_class'] = 'special-key'

        elif behavior == 'mkp':
            # Mouse button
            btn = params[0]
            btn_map = {
                'LCLK': ('LCK', 'Click'),
                'RCLK': ('RCK', 'Right'),
                'MCLK': ('MCK', 'Middle'),
                'MB4': ('MB4', 'Back'),
                'MB5': ('MB5', 'Fwd'),
            }
            result['label'], result['sublabel'] = btn_map.get(btn, (btn, ''))
            result['css_class'] = 'mouse-key'

        elif behavior == 'mmv':
            # Mouse movement
            move = params[0]
            move_map = {
                'MOVE_UP': ('M↑', 'Up'),
                'MOVE_DOWN': ('M↓', 'Down'),
                'MOVE_LEFT': ('M←', 'Left'),
                'MOVE_RIGHT': ('M→', 'Right'),
            }
            # Handle parameterized moves like MOVE_Y(-2800)
            if '(' in move:
                move_type = move.split('(')[0]
                if 'Y' in move_type and '-' in move:
                    result['label'], result['sublabel'] = ('M↑', 'Fast')
                elif 'Y' in move_type:
                    result['label'], result['sublabel'] = ('M↓', 'Fast')
                elif 'X' in move_type and '-' in move:
                    result['label'], result['sublabel'] = ('M←', 'Fast')
                else:
                    result['label'], result['sublabel'] = ('M→', 'Fast')
            else:
                result['label'], result['sublabel'] = move_map.get(move, (move[:3], ''))
            result['css_class'] = 'mouse-key'

        elif behavior == 'msc':
            # Mouse scroll
            result['label'] = 'SCR'
            result['css_class'] = 'mouse-key'

        elif behavior == 'bt':
            # Bluetooth
            cmd = params[0]
            if cmd == 'BT_CLR_ALL':
                result['label'] = 'BT'
                result['sublabel'] = 'Clear'
            elif cmd == 'BT_SEL':
                num = params[1] if len(params) > 1 else '0'
                result['label'] = f'BT{num}'
                result['sublabel'] = f'Pair{int(num)+1}'
            result['css_class'] = 'bt-key'

        elif behavior == 'rgb_ug':
            # RGB underglow
            cmd = params[0]
            cmd_map = {
                'RGB_ON': ('RGB', 'ON'),
                'RGB_OFF': ('RGB', 'OFF'),
                'RGB_EFF': ('EFF', 'Next'),
                'RGB_BRI': ('BRI+', ''),
                'RGB_BRD': ('BRI-', ''),
                'RGB_SPI': ('SPD+', ''),
            }
            result['label'], result['sublabel'] = cmd_map.get(cmd, (cmd[:4], ''))
            result['css_class'] = 'rgb-key'

        elif behavior == 'out':
            # Output selection
            cmd = params[0]
            result['label'] = cmd.replace('OUT_', '')
            result['css_class'] = 'output-key'

        elif behavior == 'sys_reset':
            result['label'] = 'RESET'
            result['css_class'] = 'system-key'

        elif behavior == 'bootloader':
            result['label'] = 'BOOT'
            result['sublabel'] = 'Loader'
            result['css_class'] = 'system-key'

        elif behavior == 'studio_unlock':
            result['label'] = 'Studio'
            result['sublabel'] = 'Unlock'
            result['css_class'] = 'system-key'

        elif behavior == 'td0':
            # Tap dance (custom)
            result['label'] = 'SHFT'
            result['sublabel'] = '2x=CAPS'
            result['css_class'] = 'special-key'

        elif behavior == 'trans' or behavior == 'none':
            result['label'] = '---'
            result['css_class'] = 'key'

        else:
            # Unknown behavior
            result['label'] = behavior[:4].upper()
            result['css_class'] = 'key'

        return result

    def _get_keycode_class(self, keycode: str) -> str:
        """Determine CSS class for a keycode."""
        if keycode.startswith('N') or keycode.startswith('NUMBER_'):
            return 'number-key'
        elif keycode in ['EXCL', 'AT', 'HASH', 'DLLR', 'PRCNT', 'CARET', 'AMPS', 'ASTRK',
                         'LPAR', 'RPAR', 'MINUS', 'UNDER', 'EQUAL', 'PLUS', 'LBKT', 'RBKT',
                         'LBRC', 'RBRC', 'BSLH', 'PIPE', 'GRAVE', 'TILDE']:
            return 'symbol-key'
        elif keycode.startswith('F') and keycode[1:].isdigit():
            return 'fn-key'
        elif keycode in ['UP_ARROW', 'DOWN_ARROW', 'LEFT_ARROW', 'RIGHT_ARROW',
                         'UP', 'DOWN', 'LEFT', 'RIGHT', 'HOME', 'END', 'PG_UP', 'PG_DN']:
            return 'nav-key'
        else:
            return 'key'


class SVGGenerator:
    """Generates SVG diagrams for keyboard layers."""

    # SVG styling
    STYLES = """
      .key { fill: #2d3748; stroke: #4a5568; stroke-width: 2; rx: 4; }
      .key-label { fill: #e2e8f0; font-family: 'Monaco', 'Courier New', monospace; font-size: 13px; text-anchor: middle; }
      .key-sub { fill: #a0aec0; font-family: 'Monaco', 'Courier New', monospace; font-size: 9px; text-anchor: middle; }
      .mouse-key { fill: #4299e1; stroke: #2b6cb0; stroke-width: 2; rx: 4; }
      .number-key { fill: #48bb78; stroke: #2f855a; stroke-width: 2; rx: 4; }
      .symbol-key { fill: #f687b3; stroke: #d53f8c; stroke-width: 2; rx: 4; }
      .special-key { fill: #805ad5; stroke: #553c9a; stroke-width: 2; rx: 4; }
      .bt-key { fill: #ed8936; stroke: #c05621; stroke-width: 2; rx: 4; }
      .rgb-key { fill: #9f7aea; stroke: #6b46c1; stroke-width: 2; rx: 4; }
      .nav-key { fill: #4299e1; stroke: #2b6cb0; stroke-width: 2; rx: 4; }
      .fn-key { fill: #f6ad55; stroke: #dd6b20; stroke-width: 2; rx: 4; }
      .output-key { fill: #ed8936; stroke: #c05621; stroke-width: 2; rx: 4; }
      .system-key { fill: #fc8181; stroke: #c53030; stroke-width: 2; rx: 4; }
      .layer-title { fill: #e2e8f0; font-family: 'Monaco', 'Courier New', monospace; font-size: 18px; font-weight: bold; }
"""

    # Physical layout positions (x, y) for all keys
    # This matches the exact order of bindings in the keymap file
    KEY_POSITIONS = [
        # Row 0: ESC Q W E R T | MOVE_UP | Y U I O P BSPC
        (10, 50), (70, 50), (130, 50), (190, 50), (250, 50), (310, 50),  # Left 0-5
        (520, 50),  # Center up (6)
        (680, 50), (740, 50), (800, 50), (860, 50), (920, 50), (980, 50),  # Right 7-12

        # Row 1: TAB A S D F G | MOVE_LEFT LCLK MOVE_RIGHT | H J K L ; '
        (10, 110), (70, 110), (130, 110), (190, 110), (250, 110), (310, 110),  # Left 13-18
        (470, 110), (520, 110), (570, 110),  # Center (19-21)
        (680, 110), (740, 110), (800, 110), (860, 110), (920, 110), (980, 110),  # Right 22-27

        # Row 2: SHIFT Z X C V B SPACE | MOVE_DOWN | N M , . / ALT
        (10, 170), (70, 170), (130, 170), (190, 170), (250, 170), (310, 170), (370, 170),  # Left 28-34
        (520, 170),  # Center down (35)
        (680, 170), (740, 170), (800, 170), (860, 170), (920, 170), (980, 170),  # Right 36-41

        # Row 3: GUI L1 SPACE/L3 | ENTER/L3 L2 CTRL
        (130, 230), (190, 230), (250, 230),  # Left thumbs 42-44
        (680, 230), (760, 230), (820, 230),  # Right thumbs 45-47
    ]

    # Special key sizes (index: (width, height))
    KEY_SIZES = {
        12: (70, 50),  # BSPC (right row 0)
        44: (70, 50),  # Left thumb layer-tap (SPACE/L3)
        45: (70, 50),  # Right thumb layer-tap (ENTER/L3)
    }

    def __init__(self, mapper: BindingMapper):
        self.mapper = mapper

    def generate_layer(self, layer: Dict, layer_index: int) -> str:
        """Generate SVG for a single layer."""
        display_name = layer['display_name']
        bindings = layer['bindings']

        expected_bindings = len(self.KEY_POSITIONS)
        if len(bindings) != expected_bindings:
            print(f"Warning: Layer '{display_name}' has {len(bindings)} bindings, expected {expected_bindings}", file=sys.stderr)
            print(f"  Will render first {min(len(bindings), expected_bindings)} keys", file=sys.stderr)

        # Determine SVG height based on layer
        height = 320

        # Start SVG
        svg_lines = [
            f'<svg width="1200" height="{height}" xmlns="http://www.w3.org/2000/svg">',
            '  <defs>',
            '    <style>',
            self.STYLES,
            '    </style>',
            '  </defs>',
            '',
            f'  <text x="600" y="25" class="layer-title" text-anchor="middle">{display_name}</text>',
            '',
        ]

        # Generate keys
        for i, (behavior, params) in enumerate(bindings):
            if i >= len(self.KEY_POSITIONS):
                break

            x, y = self.KEY_POSITIONS[i]
            w, h = self.KEY_SIZES.get(i, (50, 50))

            mapped = self.mapper.map_binding(behavior, params)
            label = mapped['label']
            sublabel = mapped['sublabel']
            css_class = mapped['css_class']

            # Draw key rectangle
            svg_lines.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" class="{css_class}"/>')

            # Draw label
            label_x = x + w // 2
            if sublabel:
                label_y = y + 22
                sublabel_y = y + 35
                svg_lines.append(f'  <text x="{label_x}" y="{label_y}" class="key-label">{label}</text>')
                svg_lines.append(f'  <text x="{label_x}" y="{sublabel_y}" class="key-sub">{sublabel}</text>')
            else:
                label_y = y + 30
                svg_lines.append(f'  <text x="{label_x}" y="{label_y}" class="key-label">{label}</text>')

            svg_lines.append('')

        # Add legend (collect unique CSS classes used)
        used_classes = set()
        for behavior, params in bindings:
            mapped = self.mapper.map_binding(behavior, params)
            if mapped['css_class'] != 'key':
                used_classes.add(mapped['css_class'])

        if used_classes:
            svg_lines.extend(self._generate_legend(used_classes, height))

        svg_lines.append('</svg>')

        return '\n'.join(svg_lines)

    def _generate_legend(self, used_classes: set, svg_height: int) -> List[str]:
        """Generate legend for the SVG."""
        legend_y = svg_height - 15
        rect_y = svg_height - 28

        # Label: (text, rectangle_width)
        legend_items = {
            'key': ('Standard', 70),
            'mouse-key': ('Mouse', 50),
            'number-key': ('Numbers', 62),
            'symbol-key': ('Symbols', 62),
            'special-key': ('Layer/Special', 100),
            'bt-key': ('Bluetooth', 75),
            'rgb-key': ('RGB', 38),
            'nav-key': ('Navigation', 80),
            'fn-key': ('Function', 68),
            'system-key': ('System', 56),
            'output-key': ('Output', 56),
        }

        lines = ['  <!-- Legend -->', '  <text x="30" y="{}" class="key-sub" text-anchor="start">Legend:</text>'.format(legend_y)]

        x_pos = 100
        for cls in sorted(used_classes):
            if cls in legend_items:
                label, width = legend_items[cls]
                # Draw rectangle
                lines.append(f'  <rect x="{x_pos}" y="{rect_y}" width="{width}" height="18" class="{cls}"/>')
                # Center text in rectangle
                text_x = x_pos + width // 2
                lines.append(f'  <text x="{text_x}" y="{legend_y}" class="key-sub" text-anchor="middle">{label}</text>')
                # Move to next position with 10px gap
                x_pos += width + 10

        return lines


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Generate SVG keymap diagrams from ZMK configuration')
    parser.add_argument('--config', type=Path, help='Path to config JSON (optional)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    args = parser.parse_args()

    # Determine paths
    repo_root = Path(__file__).parent.parent
    keymap_path = repo_root / 'config' / 'sb_corne.keymap'
    output_dir = repo_root / 'assets'

    if not keymap_path.exists():
        print(f"Error: Keymap file not found: {keymap_path}", file=sys.stderr)
        return 1

    if not output_dir.exists():
        output_dir.mkdir(parents=True)

    if args.verbose:
        print(f"Parsing keymap: {keymap_path}")

    # Parse keymap
    try:
        keymap_parser = KeymapParser(keymap_path)
        layers = keymap_parser.parse()
    except Exception as e:
        print(f"Error parsing keymap: {e}", file=sys.stderr)
        return 1

    if len(layers) != 4:
        print(f"Warning: Expected 4 layers, found {len(layers)}", file=sys.stderr)

    if args.verbose:
        print(f"Found {len(layers)} layers")
        for i, layer in enumerate(layers):
            print(f"  Layer {i}: {layer['display_name']} ({len(layer['bindings'])} bindings)")

    # Generate SVGs
    mapper = BindingMapper()
    generator = SVGGenerator(mapper)

    output_names = [
        'layer0-qwerty.svg',
        'layer1-number.svg',
        'layer2-symbol.svg',
        'layer3-function.svg',
    ]

    for i, layer in enumerate(layers):
        if i >= len(output_names):
            break

        output_path = output_dir / output_names[i]

        if args.verbose:
            print(f"Generating {output_path}")

        svg_content = generator.generate_layer(layer, i)

        with open(output_path, 'w') as f:
            f.write(svg_content)
            f.write('\n')

    print(f"✓ Generated {len(layers)} SVG diagrams in {output_dir}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
