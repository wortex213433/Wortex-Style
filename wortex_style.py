#!/usr/bin/env python3
import argparse
import colorsys
import json
import os
import random
import re
import shutil
import signal
import sys
import tempfile
import termios
import tty
from pathlib import Path

APP_NAME = "WORTEX-STYLE"
AUTHOR = "Ömer Ökten Şen"
WATERMARK = "made by wortex213433"
GITHUB = "github.com/wortex213433"
INSTAGRAM = "instagram.com/wortex.js"
VERSION = "1.0.0"
HOME = Path.home()
CONFIG_DIR = HOME / ".config" / "wortex-style"
CONFIG_FILE = CONFIG_DIR / "config.json"
TERMUX_DIR = HOME / ".termux"
TERMUX_COLORS = TERMUX_DIR / "colors.properties"
TERMUX_FONT = TERMUX_DIR / "font.ttf"
RESET = "\033[0m"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
CLEAR = "\033[2J\033[H"
ANSI = {
    "muted": "\033[38;5;245m",
    "accent": "\033[38;5;110m",
    "good": "\033[38;5;114m",
    "warn": "\033[38;5;215m",
    "bad": "\033[38;5;203m",
    "bright": "\033[1m",
}
DEFAULT_THEME = {
    "name": "Wortex Default",
    "background": "#171A21",
    "foreground": "#D8DEE9",
    "cursor": "#88C0D0",
    "color0": "#2E3440",
    "color1": "#BF616A",
    "color2": "#A3BE8C",
    "color3": "#EBCB8B",
    "color4": "#81A1C1",
    "color5": "#B48EAD",
    "color6": "#88C0D0",
    "color7": "#E5E9F0",
    "color8": "#4C566A",
    "color9": "#D06F79",
    "color10": "#B1C99A",
    "color11": "#F0D399",
    "color12": "#8FADD0",
    "color13": "#BE9DB8",
    "color14": "#93CCDA",
    "color15": "#ECEFF4",
}
COLOR_KEYS = ("background", "foreground", "cursor") + tuple(f"color{i}" for i in range(16))
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FONT_EXTENSIONS = {".ttf", ".otf"}
FONT_DIRS = (
    HOME / ".termux",
    HOME / ".local" / "share" / "fonts",
    HOME / ".fonts",
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path("/data/data/com.termux/files/usr/share/fonts"),
)
FONT_CATALOG = [
    "Cascadia Code", "Cascadia Mono", "Fira Code", "Fira Mono", "JetBrains Mono",
    "Iosevka", "Iosevka Term", "Iosevka Fixed", "Hack", "Source Code Pro",
    "Ubuntu Mono", "Ubuntu", "DejaVu Sans Mono", "Liberation Mono", "Inconsolata",
    "IBM Plex Mono", "Roboto Mono", "Space Mono", "Commit Mono", "Monaspace Neon",
    "Monaspace Argon", "Monaspace Xenon", "Monaspace Radon", "Monaspace Krypton",
    "Victor Mono", "Fantasque Sans Mono", "Anonymous Pro", "MesloLGS NF",
    "FiraCode Nerd Font", "JetBrainsMono Nerd Font", "Hack Nerd Font",
    "Iosevka Nerd Font", "CaskaydiaCove Nerd Font", "DroidSansM Nerd Font",
    "UbuntuMono Nerd Font", "SourceCodePro Nerd Font", "RobotoMono Nerd Font",
    "Inconsolata Nerd Font", "SpaceMono Nerd Font", "3270 Nerd Font",
    "Agave Nerd Font", "Anonymice Nerd Font", "Arimo Nerd Font",
    "AurulentSansMono Nerd Font", "BigBlueTerminal Nerd Font", "BitstreamVeraSansMono Nerd Font",
    "Cousine Nerd Font", "DaddyTimeMono Nerd Font", "DejaVuSansMono Nerd Font",
    "EnvyCodeR Nerd Font", " envycoder", "Go-Mono Nerd Font", "Gohu Nerd Font",
    "Hermit Nerd Font", "Lekton Nerd Font", "Monofur Nerd Font", "Noto Nerd Font",
    "ProFont Nerd Font", "ProggyClean Nerd Font", "Recursive Nerd Font",
    "RobotoMono Nerd Font", "ShareTechMono Nerd Font", "Terminus Nerd Font",
    "Tinos Nerd Font", "ZedMono Nerd Font", "Atkinson Hyperlegible Mono",
    "Berkeley Mono", "CamingoCode", "Courier Prime", "DM Mono", "Geist Mono",
    "Google Sans Code", "Input Mono", "Martian Mono", "Nanum Gothic Coding",
    "PT Mono", "Red Hat Mono", "Recursive Mono", "Sudo", "Syne Mono",
    "Monaco", "Menlo", "Consolas", "Consolas NF", "Andale Mono", "Anonymous Pro",
    "Noto Sans Mono", "Noto Sans Mono CJK", "Noto Sans Mono CJK JP",
    "Noto Sans Mono CJK KR", "Noto Sans Mono CJK SC", "Noto Sans Mono CJK TC",
    "Terminus", "Terminus (TTF)", "Fixedsys Excelsior", "Perfect DOS VGA 437",
    "PxPlus IBM VGA8", "GohuFont", "Tamsyn", "Spleen", "ProggyVector",
    "Departure Mono", "0xProto", "B612 Mono", "Cozette", "Monocraft",
    "Monoid", "M+ 1m", "M+ 2m", "D2Coding", "Sarasa Mono",
    "Maple Mono", "Maple Mono NF", "LXGW WenKai Mono", "FiraGO",
    "JuliaMono", "Charter Mono", "CommitMono", "GeistMono", "Monaspace",
]

def rgb(hex_color):
    value = hex_color.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))

def colorize(text, color):
    r, g, b = rgb(color)
    return f"\033[38;2;{r};{g};{b}m{text}{RESET}"

def make_palette(name, hue, saturation=0.58, lightness=0.56, background="#171A21"):
    colors = []
    for index in range(16):
        h = (hue + (index % 8) * 0.105 + (0.025 if index >= 8 else 0)) % 1
        s = min(0.9, saturation + (0.08 if index >= 8 else 0))
        l = min(0.88, max(0.28, lightness + (0.14 if index >= 8 else -0.12)))
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        colors.append("#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255)))
    return {
        "name": name,
        "background": background,
        "foreground": "#E6E6E6",
        "cursor": colors[6],
        **{f"color{i}": colors[i] for i in range(16)},
    }

def build_themes():
    themes = [DEFAULT_THEME.copy()]
    seeds = [
        ("Dracula", 0.78, "#282A36"), ("Nord", 0.58, "#2E3440"),
        ("Gruvbox Dark", 0.12, "#282828"), ("Gruvbox Light", 0.12, "#FBF1C7"),
        ("Solarized Dark", 0.52, "#002B36"), ("Solarized Light", 0.52, "#FDF6E3"),
        ("Tokyo Night", 0.66, "#1A1B26"), ("Tokyo Night Storm", 0.66, "#24283B"),
        ("Catppuccin Mocha", 0.86, "#1E1E2E"), ("Catppuccin Macchiato", 0.86, "#24273A"),
        ("Catppuccin Frappe", 0.86, "#303446"), ("Catppuccin Latte", 0.86, "#EFF1F5"),
        ("One Dark", 0.60, "#282C34"), ("Ayu Dark", 0.11, "#0B0E14"),
        ("Ayu Mirage", 0.11, "#1F2430"), ("Everforest", 0.29, "#2D353B"),
        ("Rose Pine", 0.90, "#191724"), ("Rose Pine Moon", 0.90, "#232136"),
        ("Kanagawa", 0.60, "#1F1F28"), ("Night Owl", 0.61, "#011627"),
        ("Material Ocean", 0.58, "#0F111A"), ("Monokai", 0.16, "#272822"),
        ("Palenight", 0.72, "#292D3E"), ("Oceanic Next", 0.55, "#1B2B34"),
        ("Tomorrow Night", 0.02, "#1D1F21"), ("Tomorrow Night Blue", 0.61, "#002451"),
        ("Horizon", 0.98, "#1C1E26"), (" synthwave", 0.82, "#262335"),
        ("Cyberpunk", 0.83, "#0D0221"), ("Matrix", 0.34, "#050D08"),
        ("Cobalt", 0.60, "#002240"), ("Nightfox", 0.75, "#192330"),
        ("Carbonfox", 0.02, "#161616"), ("Duskfox", 0.88, "#232136"),
        (" terafox", 0.32, "#152528"), ("terafox", 0.32, "#152528"),
        ("zenburn", 0.20, "#3F3F3F"), ("PaperColor", 0.12, "#EEEEEE"),
        ("Ocean", 0.56, "#0B1C2C"), ("Forest", 0.30, "#102018"),
        ("Sunset", 0.04, "#241511"), ("Lavender", 0.73, "#211B2C"),
        ("Mint", 0.40, "#10231F"), ("Amber", 0.10, "#211A0E"),
        ("Ruby", 0.98, "#240F18"), ("Iceberg", 0.57, "#161821"),
        ("Andromeda", 0.84, "#23262E"), ("Aura", 0.78, "#15141B"),
        ("Github Dark", 0.60, "#0D1117"), ("Github Light", 0.60, "#FFFFFF"),
        ("VS Code Dark", 0.60, "#1E1E1E"), ("Windows Terminal", 0.60, "#0C0C0C"),
    ]
    for name, hue, bg in seeds:
        themes.append(make_palette(name.strip(), hue, background=bg))
    for i in range(1, 81):
        hue = (i * 0.618033988749895) % 1
        themes.append(make_palette(f"Wortex Spectrum {i:02d}", hue, 0.52 + (i % 4) * 0.08,
                                   0.52 + (i % 3) * 0.035,
                                   ["#111318", "#171A21", "#20212A", "#101820"][i % 4]))
    unique = {}
    for theme in themes:
        unique[theme["name"]] = theme
    return list(unique.values())

THEMES = build_themes()

def valid_theme(theme):
    if not isinstance(theme, dict):
        raise ValueError("Theme data must be a JSON object.")
    result = {"name": str(theme.get("name", "Imported Theme"))[:64] or "Imported Theme"}
    for key in COLOR_KEYS:
        value = theme.get(key, DEFAULT_THEME[key])
        if not isinstance(value, str) or not HEX_RE.fullmatch(value):
            raise ValueError(f"Invalid color for {key}: expected #RRGGBB.")
        result[key] = value.upper()
    return result

def load_config():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        return {"theme": DEFAULT_THEME.copy(), "font": None}
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return {"theme": valid_theme(data.get("theme", DEFAULT_THEME)),
                "font": data.get("font") if isinstance(data.get("font"), str) else None}
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return {"theme": DEFAULT_THEME.copy(), "font": None}

def save_config(config):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix="config-", suffix=".json", dir=CONFIG_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(config, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary, CONFIG_FILE)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def termux_available():
    return "com.termux" in os.environ.get("PREFIX", "") or Path("/data/data/com.termux/files/usr").exists()

def apply_theme(theme):
    theme = valid_theme(theme)
    TERMUX_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"{key}={theme[key]}" for key in COLOR_KEYS]
    TERMUX_COLORS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return TERMUX_COLORS

def parse_properties(path):
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "!")) or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if key in COLOR_KEYS:
            values[key] = value if value.startswith("#") else "#" + value
    return valid_theme(values)

def export_theme(theme, destination):
    destination = Path(destination).expanduser()
    suffix = destination.suffix.lower()
    if suffix == ".properties":
        content = "\n".join(f"{key}={theme[key]}" for key in COLOR_KEYS) + "\n"
    else:
        content = json.dumps(theme, ensure_ascii=False, indent=2) + "\n"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")

def import_theme(source):
    path = Path(source).expanduser()
    if path.suffix.lower() == ".properties":
        return parse_properties(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "theme" in data and isinstance(data["theme"], dict):
        data = data["theme"]
    return valid_theme(data)

def discover_fonts():
    found = {}
    for root in FONT_DIRS:
        try:
            if not root.exists():
                continue
            paths = root.rglob("*") if root == Path("/usr/share/fonts") else root.glob("*")
            for path in paths:
                try:
                    if path.is_file() and path.suffix.lower() in FONT_EXTENSIONS:
                        found.setdefault(path.name, path)
                except OSError:
                    continue
        except (OSError, PermissionError):
            continue
    return sorted(found.items(), key=lambda item: item[0].casefold())

def install_font(source):
    path = Path(source).expanduser()
    if not path.is_file() or path.suffix.lower() not in FONT_EXTENSIONS:
        raise ValueError("Choose an existing .ttf or .otf font file.")
    TERMUX_DIR.mkdir(parents=True, exist_ok=True)
    temporary = TERMUX_DIR / "font.ttf.tmp"
    shutil.copy2(path, temporary)
    os.replace(temporary, TERMUX_FONT)
    return TERMUX_FONT

def read_key():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        first = os.read(fd, 1)
        if first == b"\x1b":
            second = os.read(fd, 1)
            if second == b"[":
                third = os.read(fd, 1)
                return {b"A": "UP", b"B": "DOWN", b"C": "RIGHT", b"D": "LEFT"}.get(third, "ESC")
            return "ESC"
        if first in (b"\r", b"\n"):
            return "ENTER"
        if first in (b"\x7f", b"\x08"):
            return "BACKSPACE"
        if first == b"\x03":
            raise KeyboardInterrupt
        return first.decode("utf-8", "ignore").lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

def terminal_size():
    size = shutil.get_terminal_size((80, 24))
    return max(50, size.columns), max(18, size.lines)

def box(lines, width, title=None):
    inner = max(10, width - 4)
    top = "┌" + "─" * (width - 2) + "┐"
    bottom = "└" + "─" * (width - 2) + "┘"
    output = [top]
    if title:
        label = f" {title} "
        output.append("│" + label.center(width - 2, "─") + "│")
    for line in lines:
        output.append("│ " + line[:inner].ljust(inner) + " │")
    output.append(bottom)
    return output

def header(width):
    art = [
        "██╗    ██╗ ██████╗ ██████╗ ████████╗███████╗██╗  ██╗",
        "██║    ██║██╔═══██╗██╔══██╗╚══██╔══╝██╔════╝╚██╗██╔╝",
        "██║ █╗ ██║██║   ██║██████╔╝   ██║   █████╗   ╚███╔╝ ",
        "██║███╗██║██║   ██║██╔══██╗   ██║   ██╔══╝   ██╔██╗ ",
        "╚███╔███╔╝╚██████╔╝██║  ██║   ██║   ███████╗██╔╝ ██╗",
        " ╚══╝╚══╝  ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝",
    ]
    title = "WORTEX-STYLE"
    art_lines = [line.center(min(width - 4, 68)) for line in art]
    output = [colorize(line[:width - 4], "#B48EAD") for line in art_lines]
    output.append(colorize(title.center(width - 4), "#A3BE8C"))
    output.append(colorize(WATERMARK.center(width - 4), "#EBCB8B"))
    return output

def render(title, body, status="↑↓ Navigate   Enter Select   Q Back/Quit"):
    width, height = terminal_size()
    content = [*header(width), "", colorize(f"  {title}", "#88C0D0"), ""]
    content.extend(body)
    content.extend(["", colorize("  " + status, "#A3BE8C")])
    content = content[:height]
    sys.stdout.write(CLEAR + "\n".join(content) + SHOW)
    sys.stdout.flush()

def choose(title, options, detail=None):
    selected = 0
    offset = 0
    while True:
        width, height = terminal_size()
        visible = max(5, height - 14)
        offset = min(max(0, selected - visible + 1), selected)
        body = []
        for index in range(offset, min(len(options), offset + visible)):
            label = options[index]
            prefix = "  ❯ " if index == selected else "    "
            body.append(colorize(prefix + label, "#A3BE8C" if index == selected else "#D8DEE9"))
        if detail:
            body.extend(["", colorize("  " + detail, "#A9B1D6")])
        render(title, body, "↑↓ Navigate   Enter Select   Q Back")
        key = read_key()
        if key == "UP":
            selected = (selected - 1) % len(options)
        elif key == "DOWN":
            selected = (selected + 1) % len(options)
        elif key == "ENTER":
            return selected
        elif key in ("q", "ESC"):
            return None

def prompt(message, default=""):
    width, _ = terminal_size()
    sys.stdout.write(CLEAR + "\n".join(header(width)) + "\n\n  " + message + "\n  > ")
    sys.stdout.flush()
    return input().strip() or default

def notice(message, error=False):
    render("NOTICE", [colorize("  " + message, "#E06C75" if error else "#A3BE8C")],
           "Press any key to continue")
    read_key()

def color_preview(theme):
    blocks = []
    for i in range(16):
        blocks.append(colorize(f" {i:02d} ", theme[f"color{i}"]))
    return " ".join(blocks)

def theme_manager(config):
    selected = 0
    while True:
        themes = THEMES
        current = config["theme"]["name"]
        options = [f"{theme['name']}" + ("  [ACTIVE]" if theme["name"] == current else "") for theme in themes]
        index = choose("COLOR SCHEMES", options, f"{len(themes)} built-in themes · Current: {current}")
        if index is None:
            return
        theme = themes[index].copy()
        if choose("THEME PREVIEW", ["Apply this theme", "Back"], color_preview(theme)) == 0:
            config["theme"] = theme
            save_config(config)
            try:
                path = apply_theme(theme)
                notice(f"Applied {theme['name']}. Saved to {path}.")
                reload_termux()
            except OSError as exc:
                notice(f"Could not apply theme: {exc}", True)

def custom_color(config):
    keys = list(COLOR_KEYS)
    while True:
        labels = [f"{key:<10} {config['theme'][key]}" for key in keys] + ["Save and apply", "Back"]
        index = choose("CUSTOMIZE COLORS", labels, "Enter a six-digit hexadecimal color such as #AABBCC.")
        if index is None or index == len(keys) + 1:
            return
        if index == len(keys):
            try:
                config["theme"] = valid_theme(config["theme"])
                save_config(config)
                apply_theme(config["theme"])
                reload_termux()
                notice("Custom theme saved and applied.")
            except (OSError, ValueError) as exc:
                notice(str(exc), True)
            return
        value = prompt(f"New value for {keys[index]} ({config['theme'][keys[index]]}):")
        if HEX_RE.fullmatch(value):
            config["theme"][keys[index]] = value.upper()
        else:
            notice("Invalid color. Use #RRGGBB.", True)

def random_theme(config):
    theme = random.choice(THEMES[1:]).copy()
    theme["name"] = "Random · " + theme["name"]
    config["theme"] = theme
    save_config(config)
    try:
        apply_theme(theme)
        reload_termux()
        notice(f"Generated and applied: {theme['name']}")
    except OSError as exc:
        notice(f"Theme saved, but applying failed: {exc}", True)

def reload_termux():
    command = shutil.which("termux-reload-settings")
    if command:
        try:
            os.spawnvp(os.P_NOWAIT, command, [command])
        except OSError:
            pass

def font_manager(config):
    while True:
        installed = discover_fonts()
        options = ["Import and install a font file", "Show popular font families", "Refresh font list"]
        options.extend([f"{name}  ·  {path}" for name, path in installed])
        options.append("Back")
        index = choose("FONT MANAGER", options, f"{len(installed)} font files discovered · Termux uses one active font.ttf")
        if index is None or index == len(options) - 1:
            return
        if index == 0:
            source = prompt("Path to .ttf or .otf file (supports ~):")
            try:
                destination = install_font(source)
                config["font"] = str(destination)
                save_config(config)
                notice(f"Font installed at {destination}. Restart Termux to load it.")
            except (OSError, ValueError) as exc:
                notice(str(exc), True)
        elif index == 1:
            page = 0
            per_page = 12
            while True:
                start = page * per_page
                subset = FONT_CATALOG[start:start + per_page]
                choice = choose("POPULAR FONT FAMILIES",
                                subset + (["Next page"] if start + per_page < len(FONT_CATALOG) else []) + (["Previous page"] if page else []) + ["Back"],
                                "Family names are suggestions; import the actual font file to install it.")
                if choice is None or choice == len(subset) + (1 if start + per_page < len(FONT_CATALOG) else 0) + (1 if page else 0):
                    break
                if choice < len(subset):
                    notice(f"{subset[choice]} · Find its .ttf/.otf file, then use Import and install.")
                elif start + per_page < len(FONT_CATALOG) and choice == len(subset):
                    page += 1
                else:
                    page = max(0, page - 1)
        else:
            notice(f"Font scan complete: {len(discover_fonts())} font files found.")

def import_export(config):
    choice = choose("IMPORT / EXPORT", ["Import theme from JSON or Termux .properties",
                                       "Export theme as JSON", "Export Termux colors.properties", "Back"])
    if choice is None or choice == 3:
        return
    if choice == 0:
        source = prompt("Theme file path:")
        try:
            theme = import_theme(source)
            config["theme"] = theme
            save_config(config)
            apply_theme(theme)
            reload_termux()
            notice(f"Imported and applied: {theme['name']}")
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
            notice(f"Import failed: {exc}", True)
    else:
        extension = ".json" if choice == 1 else ".properties"
        destination = prompt(f"Export path [{Path.cwd() / ('wortex-theme' + extension)}]:",
                             str(Path.cwd() / ("wortex-theme" + extension)))
        try:
            export_theme(config["theme"], destination)
            notice(f"Exported theme to {Path(destination).expanduser()}")
        except OSError as exc:
            notice(f"Export failed: {exc}", True)

def about():
    body = [
        "Wortex-Style is a lightweight terminal appearance manager built",
        "for Termux and Linux. It lets you explore large color collections,",
        "create random palettes, customize ANSI colors, and import or export",
        "themes in JSON and Termux properties formats. It also helps manage",
        "font files, applying a selected font to Termux when supported.",
        "",
        f"Author    : {AUTHOR}",
        f"Github    : {GITHUB}",
        f"Instagram : {INSTAGRAM}",
        f"Version   : {VERSION}",
    ]
    render("ABOUT WORTEX-STYLE", box(body, min(76, terminal_size()[0] - 4), "ABOUT"))
    read_key()

def main_menu(config):
    while True:
        theme = config["theme"]
        options = [
            "Colors and themes",
            "Customize individual colors",
            "Fonts",
            "Random theme",
            "Import / Export",
            "Apply current theme",
            "About",
            "Quit",
        ]
        index = choose("MAIN MENU", options,
                       f"Active: {theme['name']}   ·   {len(THEMES)} palettes   ·   {len(FONT_CATALOG)} font families")
        if index is None or index == 7:
            return
        if index == 0:
            theme_manager(config)
        elif index == 1:
            custom_color(config)
        elif index == 2:
            font_manager(config)
        elif index == 3:
            random_theme(config)
        elif index == 4:
            import_export(config)
        elif index == 5:
            try:
                path = apply_theme(config["theme"])
                reload_termux()
                notice(f"Applied {config['theme']['name']} to {path}")
            except OSError as exc:
                notice(str(exc), True)
        elif index == 6:
            about()

def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Wortex-Style requires an interactive terminal.")
        return 1
    if os.name != "posix":
        print("Wortex-Style currently supports Termux and Linux terminals.")
        return 1
    parser = argparse.ArgumentParser(description="Terminal theme and font manager")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    args = parser.parse_args()
    config = load_config()
    old_handler = signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    sys.stdout.write(HIDE)
    try:
        main_menu(config)
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        sys.stdout.write(RESET + SHOW + CLEAR)
        sys.stdout.flush()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
