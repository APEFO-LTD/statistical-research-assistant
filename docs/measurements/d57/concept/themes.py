"""Five looks for the drawings, light and dark, as values and nothing else, and
the contrast of every pair that has to be read (WCAG 2.2, 1.4.3 and 1.4.11).
``python themes.py`` prints the table of docs/QUESTIONNAIRE_EXPERIENCE_D57.md."""

SYSTEM = '"Segoe UI", system-ui, -apple-system, Roboto, sans-serif'
SERIF = 'Georgia, "Times New Roman", serif'
NAMES = ("page", "card", "ink", "text", "muted", "line", "edge", "accent", "on", "chosen", "focus")
BUILT_IN = {
    "default": {
        "light": "#ffffff #ffffff #14181f #2a333f #556173 #ccd4df #6b7785 #163a5f #ffffff #e6edf6 #1b4b8a",
        "dark": "#10161d #17202a #f4f7fb #dbe2ea #a7b4c3 #2c3947 #8494a6 #9cc2ee #0d1a29 #22344a #d3e6fc",
        "shape": {"head": SERIF, "body": SYSTEM, "size": "17px", "gap": "1.3rem", "near": ".5rem", "round": "8px", "width": "42rem"}},
    "academic": {
        "light": "#ffffff #ffffff #101211 #23282a #51595a #cfd5d2 #69736f #1f4a3d #ffffff #e4eee9 #1f4a3d",
        "dark": "#121614 #1a201d #f3f6f4 #dde3df #a9b4ae #2d3732 #88958e #a5d6be #0f1f18 #22392f #d2efe1",
        "shape": {"head": SERIF, "body": SERIF, "size": "17px", "gap": "1rem", "near": ".35rem", "round": "2px", "width": "38rem"}},
    "minimal": {
        "light": "#ffffff #ffffff #161616 #2e2e2e #5c5c5c #dedede #757575 #161616 #ffffff #efefef #161616",
        "dark": "#121212 #121212 #f5f5f5 #dcdcdc #ababab #333333 #8f8f8f #f5f5f5 #121212 #2c2c2c #ffffff",
        "shape": {"head": SYSTEM, "body": SYSTEM, "size": "18px", "gap": "1.9rem", "near": ".4rem", "round": "4px", "width": "36rem"}},
    "modern": {
        "light": "#f2f6f7 #ffffff #0e2329 #243b42 #4d646b #cddadd #5f757c #0b5f73 #ffffff #d9eef2 #0b5f73",
        "dark": "#0d191d #15262c #eef7f9 #d3e2e6 #9db3b9 #263b42 #7c949b #85d5e5 #06242b #1c3a43 #c7f1f9",
        "shape": {"head": SYSTEM, "body": SYSTEM, "size": "18px", "gap": "1.5rem", "near": ".6rem", "round": "16px", "width": "40rem"}},
    "contrast": {
        "light": "#ffffff #ffffff #000000 #000000 #262626 #000000 #000000 #0a2a9c #ffffff #fff3a6 #b00020",
        "dark": "#000000 #000000 #ffffff #ffffff #e8e8e8 #ffffff #ffffff #ffe45c #000000 #12357a #5ce1ff",
        "shape": {"head": SYSTEM, "body": SYSTEM, "size": "19px", "gap": "1.5rem", "near": ".6rem", "round": "4px", "width": "42rem"}},
}
# (what stands on what, the least ratio)
READ = (("text", "page", 4.5), ("text", "card", 4.5), ("ink", "chosen", 4.5), ("muted", "page", 4.5), ("accent", "page", 4.5),
        ("on", "accent", 4.5), ("edge", "page", 3), ("accent", "chosen", 3), ("focus", "page", 3), ("focus", "card", 3))


def colours(theme: str, dark: bool) -> dict[str, str]:
    return dict(zip(NAMES, BUILT_IN[theme]["dark" if dark else "light"].split(), strict=True))


def css(theme: str, dark: bool = False) -> str:
    values = {**colours(theme, dark), **BUILT_IN[theme]["shape"]}
    return f":root {{color-scheme: {'dark' if dark else 'light'}; " + " ".join(f"--{name}: {value};" for name, value in values.items()) + "}"


def light_of(colour: str) -> float:
    """Relative luminance, as WCAG defines it."""
    parts = [int(colour[n:n + 2], 16) / 255 for n in (1, 3, 5)]
    red, green, blue = (p / 12.92 if p <= .04045 else ((p + .055) / 1.055) ** 2.4 for p in parts)
    return .2126 * red + .7152 * green + .0722 * blue


def contrast(one: str, other: str) -> float:
    a, b = sorted((light_of(one), light_of(other)), reverse=True)
    return (a + .05) / (b + .05)


if __name__ == "__main__":
    print("| Theme | " + " | ".join(f"{a} on {b} ({least}:1)" for a, b, least in READ) + " |")
    print("|---" * (len(READ) + 1) + "|")
    for name in BUILT_IN:
        for dark in (False, True):
            c = colours(name, dark)
            row = [(contrast(c[a], c[b]), least) for a, b, least in READ]
            print(f"| {name}, {'dark' if dark else 'light'} | " + " | ".join(f"{r:.1f}{'' if r >= least else ' **too low**'}" for r, least in row) + " |")
