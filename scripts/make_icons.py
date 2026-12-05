"""Draw the display's own icon set as small SVG files.

Every icon is hand-drawn here as plain SVG shapes on a 64x64 grid, in one
style: a dark ink body with a gold outline, so it reads on the dark table
theme (gold line) and on the light parchment theme (dark silhouette) alike.

Pure standard library. Run from the repo root:
    python scripts/make_icons.py
It (over)writes the .svg files in skills/dnd/display/icons/.
The d20 logo, app icons and favicon come from scripts/make_brand_icons.py.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "skills/dnd/display/icons"

INK = "#2a1d12"     # body fill
GOLD = "#d9b45b"    # outline
GLOW = "#f3dc9a"    # highlights and small details
EMBER = "#c0503e"   # the one warm accent (potion, heart, eyes)


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def star(cx, cy, n, r_out, r_in, rot=0.0):
    """Points of an n-pointed star; the first point faces straight up."""
    out = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        out.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return out


def gear(cx, cy, teeth, r_out, r_in):
    """A gear outline: flat-topped teeth on a round body."""
    out = []
    step = 360.0 / teeth
    for i in range(teeth):
        a0 = i * step
        for a, r in ((a0 - step * 0.30, r_in), (a0 - step * 0.18, r_out),
                     (a0 + step * 0.18, r_out), (a0 + step * 0.30, r_in)):
            t = math.radians(a)
            out.append((cx + r * math.sin(t), cy - r * math.cos(t)))
    return out


def sword(length=1.0):
    """An upright sword around (0, 0); tip up. Scale with `length`."""
    return (f'<g transform="scale({length})">'
            '<path d="M0,-28 L4.5,-21 L4.5,10 L-4.5,10 L-4.5,-21 Z"/>'
            '<path d="M0,-19 V6" fill="none" stroke-width="1.6"/>'
            '<rect x="-12" y="9" width="24" height="5" rx="2.5"/>'
            '<rect x="-2.8" y="14" width="5.6" height="9" rx="1.5"/>'
            f'<circle cy="26" r="3.4" fill="{GLOW}"/></g>')


HEATER = "M32,5 L55,11 V29 C55,44 45,54 32,59 C19,54 9,44 9,29 V11 Z"

ICONS = {
    # XP row in the sidebar: a compass star
    "ability": (
        f'<polygon points="{pts(star(32, 32, 4, 29, 7, 45))}" fill="{INK}"/>'
        f'<polygon points="{pts(star(32, 32, 4, 29, 7))}"/>'
        f'<circle cx="32" cy="32" r="5" fill="{GLOW}"/>'),
    "attack": (
        f'<g transform="translate(32,32) rotate(45)">{sword(1.05)}</g>'
        f'<g transform="translate(32,32) rotate(-45)">{sword(1.05)}</g>'),
    "chat": (
        '<path d="M13,12 H51 Q57,12 57,18 V38 Q57,44 51,44 H29 L17,55 V44 H13 '
        'Q7,44 7,38 V18 Q7,12 13,12 Z"/>'
        f'<g fill="{GLOW}" stroke="none"><circle cx="21" cy="28" r="3.5"/>'
        '<circle cx="32" cy="28" r="3.5"/><circle cx="43" cy="28" r="3.5"/></g>'),
    # ── classes ──
    "class_artificer": (
        f'<polygon points="{pts(gear(32, 32, 9, 28, 21))}"/>'
        '<circle cx="32" cy="32" r="12" fill="none"/>'
        f'<polygon points="{pts(star(32, 32, 3, 7, 7, 30))}" fill="{GLOW}" stroke="none"/>'
        f'<circle cx="32" cy="32" r="3" fill="{INK}" stroke="none"/>'),
    "class_barbarian": (
        '<path d="M30,17 Q19,7 7,11 Q12,28 7,45 Q19,49 30,39 Z"/>'
        '<path d="M34,17 Q45,7 57,11 Q52,28 57,45 Q45,49 34,39 Z"/>'
        '<path d="M12,16 Q15,28 12,40 M52,16 Q49,28 52,40" fill="none" stroke-width="1.6"/>'
        '<rect x="29" y="9" width="6" height="51" rx="2"/>'
        f'<polygon points="32,2 36,9 28,9" fill="{GLOW}"/>'),
    "class_bard": (
        '<path d="M15,9 Q9,10 11,19 Q14,32 22,40 V52 H42 V40 Q50,32 53,19 '
        'Q55,10 49,9 Q44,9 44,16 Q42,29 37,35 H27 Q22,29 20,16 Q20,9 15,9 Z"/>'
        '<path d="M17,16 H47" fill="none"/>'
        '<path d="M27,17 V35 M32,17 V35 M37,17 V35" fill="none" '
        f'stroke="{GLOW}" stroke-width="1.6"/>'
        f'<circle cx="32" cy="45" r="2.5" fill="{GLOW}" stroke="none"/>'),
    "class_cleric": (
        f'<polygon points="{pts(star(32, 32, 12, 29, 18))}"/>'
        '<circle cx="32" cy="32" r="13"/>'
        f'<path d="M32,24 V40 M24,32 H40" fill="none" stroke="{GLOW}" stroke-width="4"/>'),
    "class_druid": (
        '<g transform="rotate(25 32 32)">'
        '<path d="M32,4 C49,13 55,34 32,59 C9,34 15,13 32,4 Z"/>'
        '<path d="M32,12 V57 M32,24 L24,17 M32,24 L40,17 M32,34 L21,26 '
        'M32,34 L43,26 M32,44 L24,37 M32,44 L40,37" fill="none" '
        f'stroke="{GLOW}" stroke-width="1.8"/></g>'),
    "class_fighter": (
        '<circle cx="32" cy="35" r="21"/>'
        '<circle cx="32" cy="35" r="15" fill="none" stroke-width="1.6"/>'
        f'<g transform="translate(32,31)">{sword(1.0)}</g>'),
    "class_monk": (
        '<rect x="20" y="45" width="24" height="14" rx="3"/>'
        '<rect x="15" y="22" width="34" height="26" rx="8"/>'
        '<rect x="15" y="11" width="9" height="17" rx="4.5"/>'
        '<rect x="23.5" y="9" width="9" height="19" rx="4.5"/>'
        '<rect x="32" y="9" width="9" height="19" rx="4.5"/>'
        '<rect x="40.5" y="11" width="9" height="17" rx="4.5"/>'
        '<path d="M13,30 H35 Q40,30 40,35 Q40,40 35,40 H18 Q13,40 13,35 Z"/>'
        f'<path d="M24,50 H40" fill="none" stroke="{GLOW}" stroke-width="2"/>'),
    "class_paladin": (
        f'<path d="{HEATER}"/>'
        f'<path d="M32,15 V49 M20,27 H44" fill="none" stroke="{GLOW}" stroke-width="5"/>'),
    "class_ranger": (
        '<g transform="rotate(-40 32 32)">'
        f'<path d="M22,5 Q50,32 22,59 M9,32 H53" fill="none" stroke="{INK}" stroke-width="8"/>'
        f'<path d="M22,5 V59" fill="none" stroke="{INK}" stroke-width="3"/>'
        '<path d="M22,5 Q50,32 22,59" fill="none" stroke-width="4"/>'
        f'<path d="M22,5 V59" fill="none" stroke="{GLOW}" stroke-width="1.2"/>'
        '<path d="M9,32 H53" fill="none"/>'
        f'<polygon points="60,32 51,26.5 51,37.5" fill="{GLOW}"/>'
        '<path d="M9,32 L4,27 M9,32 L4,37 M14,32 L9,27 M14,32 L9,37" '
        'fill="none" stroke-width="2"/></g>'),
    "class_rogue": (
        '<path d="M6,25 Q2,35 5,44 M58,25 Q62,35 59,44" fill="none" stroke-width="2.4"/>'
        '<path fill-rule="evenodd" d="M6,25 C14,17 26,19 32,25 C38,19 50,17 58,25 '
        'C59,36 50,42 42,40 C36,38 34,34 32,34 C30,34 28,38 22,40 C14,42 5,36 6,25 Z '
        'M14,29 a7,4 0 1,0 14,0 a7,4 0 1,0 -14,0 Z '
        'M36,29 a7,4 0 1,0 14,0 a7,4 0 1,0 -14,0 Z"/>'),
    "class_sorcerer": (
        '<path d="M32,59 C18,57 11,47 13,36 C15,28 21,24 22,15 C28,19 30,25 30,30 '
        'C35,24 35,14 30,5 C43,11 51,24 51,38 C51,51 43,59 32,59 Z"/>'
        '<path d="M32,54 C26,53 23,48 24,43 C25,38 29,36 30,31 C35,36 40,40 40,46 '
        f'C40,51 37,54 32,54 Z" fill="{GLOW}" stroke="none"/>'
        f'<polygon points="{pts(star(52, 12, 4, 7, 2))}" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'),
    "class_warlock": (
        f'<polygon points="{pts(star(32, 8, 4, 7, 2))}" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
        f'<polygon points="{pts(star(32, 56, 4, 7, 2))}" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
        '<path d="M4,32 Q32,9 60,32 Q32,55 4,32 Z"/>'
        f'<circle cx="32" cy="32" r="10.5" fill="{EMBER}" stroke="{GLOW}" stroke-width="2"/>'
        f'<ellipse cx="32" cy="32" rx="2.6" ry="8" fill="{INK}" stroke="none"/>'),
    "class_wizard": (
        '<ellipse cx="32" cy="51" rx="27" ry="7"/>'
        '<path d="M14,50 Q22,40 25,25 Q28,9 46,5 Q38,14 38,25 Q40,39 50,50 Z"/>'
        f'<path d="M19,44 Q32,49 46,44" fill="none" stroke="{GLOW}" stroke-width="3"/>'
        f'<g fill="{GLOW}" stroke="none">'
        f'<polygon points="{pts(star(31, 33, 4, 5, 1.4))}"/>'
        f'<polygon points="{pts(star(35, 20, 4, 3.5, 1))}"/></g>'),
    # ── badges, dice and sheet ──
    "crystal_ball": (
        '<path d="M17,58 H47 L42,46 H22 Z"/>'
        '<circle cx="32" cy="28" r="19"/>'
        f'<path d="M21,23 Q23,16 30,13" fill="none" stroke="{GLOW}" stroke-width="2.5"/>'
        f'<g fill="{GLOW}" stroke="none">'
        f'<polygon points="{pts(star(37, 31, 4, 6, 1.5))}"/>'
        '<circle cx="27" cy="36" r="1.8"/><circle cx="42" cy="22" r="1.4"/></g>'),
    "dagger": (
        '<g transform="translate(32,30) rotate(40)">'
        '<path d="M0,-27 L6,-15 L4.5,9 H-4.5 L-6,-15 Z"/>'
        '<path d="M0,-21 V5" fill="none" stroke-width="1.6"/>'
        '<path d="M-13,7 Q0,13 13,7 L13,11 Q0,17 -13,11 Z"/>'
        '<rect x="-2.8" y="14" width="5.6" height="10" rx="1.5"/>'
        f'<polygon points="0,24 4,28 0,32 -4,28" fill="{GLOW}"/></g>'),
    "dragon": (
        '<path d="M25,22 L13,4 L31,18 Z"/>'
        '<path d="M33,20 L30,3 L40,18 Z"/>'
        '<path d="M14,52 C8,46 8,34 14,27 C19,21 25,19 32,19 L42,18 L53,24 L59,30 '
        'L51,32 L57,37 L46,39 C41,45 35,50 28,54 L24,60 L21,50 Z"/>'
        '<path d="M14,27 L5,24 L10,33 L3,35 L10,41" fill="none" stroke-width="2.4"/>'
        '<path d="M46,39 L37,36 M24,30 Q30,40 28,50" fill="none" stroke-width="1.8"/>'
        f'<path d="M33,27 Q37,23 42,26 Q37,30 33,27 Z" fill="{EMBER}" stroke="{GLOW}" stroke-width="1.4"/>'
        f'<circle cx="53" cy="27" r="1.6" fill="{GLOW}" stroke="none"/>'),
    "enemy": (
        '<path d="M32,5 C18,5 9,15 9,28 C9,36 13,41 18,43 V51 H46 V43 '
        'C51,41 55,36 55,28 C55,15 46,5 32,5 Z"/>'
        '<rect x="20" y="49" width="24" height="10" rx="3"/>'
        f'<g fill="{EMBER}" stroke="{GLOW}" stroke-width="1.6">'
        '<ellipse cx="22.5" cy="28" rx="6" ry="7"/><ellipse cx="41.5" cy="28" rx="6" ry="7"/></g>'
        f'<polygon points="32,35 28.5,42 35.5,42" fill="{GLOW}" stroke="none"/>'
        '<path d="M26,50 V58 M32,50 V58 M38,50 V58" fill="none" stroke-width="1.8"/>'),
    "faction": (
        '<path d="M8,8 H56" fill="none" stroke-width="3.5"/>'
        f'<circle cx="7" cy="8" r="3" fill="{GLOW}"/><circle cx="57" cy="8" r="3" fill="{GLOW}"/>'
        '<path d="M15,9 H49 V57 L32,47 L15,57 Z"/>'
        '<path d="M20,14 H44" fill="none" stroke-width="1.6"/>'
        f'<polygon points="{pts(star(32, 29, 5, 10, 4))}" fill="{GLOW}" stroke="none"/>'),
    "focus": (
        '<circle cx="32" cy="32" r="22"/>'
        '<circle cx="32" cy="32" r="14" fill="none"/>'
        f'<circle cx="32" cy="32" r="5.5" fill="{EMBER}" stroke="{GLOW}" stroke-width="2"/>'
        '<path d="M32,2 V16 M32,48 V62 M2,32 H16 M48,32 H62" fill="none"/>'),
    "heal": (
        '<path d="M32,57 C12,43 5,31 7,21 C9,12 17,7 24,9 C28,10 31,13 32,18 '
        'C33,13 36,10 40,9 C47,7 55,12 57,21 C59,31 52,43 32,57 Z" '
        f'fill="{EMBER}"/>'
        f'<path d="M32,23 V43 M22,33 H42" fill="none" stroke="{GLOW}" stroke-width="5"/>'),
    "helmet": (
        '<path d="M13,56 V28 C13,15 22,7 32,7 C42,7 51,15 51,28 V56 Z"/>'
        '<path d="M32,7 V23" fill="none" stroke-width="2"/>'
        f'<rect x="17" y="27" width="30" height="6" rx="2" fill="{GLOW}" stroke="none"/>'
        f'<path d="M32,33 V47" fill="none" stroke="{GLOW}" stroke-width="4"/>'
        f'<g fill="{GLOW}" stroke="none"><circle cx="22" cy="43" r="1.6"/>'
        '<circle cx="22" cy="49" r="1.6"/><circle cx="42" cy="43" r="1.6"/>'
        '<circle cx="42" cy="49" r="1.6"/></g>'),
    "items": (
        '<path d="M21,22 C10,30 7,46 13,52 C19,59 45,59 51,52 C57,46 54,30 43,22 Z"/>'
        '<path d="M22,22 L17,10 Q25,15 32,10 Q39,15 47,10 L42,22 Z"/>'
        f'<path d="M20,22 Q32,27 44,22" fill="none" stroke="{GLOW}" stroke-width="3"/>'
        f'<circle cx="32" cy="41" r="7" fill="none" stroke="{GLOW}" stroke-width="2"/>'
        f'<path d="M32,37 V45" fill="none" stroke="{GLOW}" stroke-width="2"/>'),
    "location": (
        '<ellipse cx="32" cy="58" rx="14" ry="3.5" fill="none" stroke-width="2"/>'
        '<path d="M32,58 C24,46 11,37 11,23 C11,11 20,3 32,3 C44,3 53,11 53,23 '
        'C53,37 40,46 32,58 Z"/>'
        f'<circle cx="32" cy="23" r="8.5" fill="{GLOW}" stroke="none"/>'
        f'<circle cx="32" cy="23" r="3.5" fill="{INK}" stroke="none"/>'),
    "pack": (
        '<path d="M24,17 Q24,6 32,6 Q40,6 40,17" fill="none"/>'
        '<rect x="13" y="16" width="38" height="43" rx="9"/>'
        '<path d="M13,30 Q32,38 51,30 V25 Q51,16 42,16 H22 Q13,16 13,25 Z"/>'
        '<rect x="20" y="42" width="24" height="12" rx="3" fill="none" stroke-width="2"/>'
        f'<rect x="28.5" y="30" width="7" height="7" rx="1.5" fill="{GLOW}" stroke="none"/>'),
    "potion": (
        '<rect x="26" y="9" width="12" height="15"/>'
        f'<rect x="23" y="4" width="18" height="7" rx="2.5" fill="{GLOW}"/>'
        '<circle cx="32" cy="41" r="19"/>'
        '<path d="M14.5,43 Q23,38 32,42 Q41,46 49.5,42 A17.5,17.5 0 0,1 14.5,43 Z" '
        f'fill="{EMBER}" stroke="none"/>'
        f'<path d="M21,34 Q22,28 27,26" fill="none" stroke="{GLOW}" stroke-width="2.5"/>'
        f'<g fill="{GLOW}" stroke="none"><circle cx="28" cy="49" r="1.8"/>'
        '<circle cx="37" cy="52" r="1.4"/></g>'),
    "scroll": (
        '<rect x="14" y="11" width="36" height="42"/>'
        '<rect x="9" y="7" width="46" height="9" rx="4.5"/>'
        '<rect x="9" y="48" width="46" height="9" rx="4.5"/>'
        '<path d="M20,23 H44 M20,29 H40 M20,35 H44 M20,41 H35" fill="none" '
        f'stroke="{GLOW}" stroke-width="2"/>'),
    "shield": (
        f'<path d="{HEATER}"/>'
        '<path d="M32,12 L49,16.5 V30 C49,41 41,49 32,53 C23,49 15,41 15,30 V16.5 Z" '
        'fill="none" stroke-width="1.6"/>'
        f'<circle cx="32" cy="30" r="6" fill="{GLOW}" stroke="none"/>'),
    "spellbook": (
        '<path d="M16,56 V60 H52 V56" fill="none" stroke-width="2"/>'
        '<rect x="12" y="6" width="40" height="50" rx="3"/>'
        '<path d="M19,6 V56" fill="none"/>'
        f'<polygon points="{pts(star(35.5, 31, 5, 11, 4.3))}" fill="none" '
        f'stroke="{GLOW}" stroke-width="2"/>'
        f'<g fill="{GLOW}" stroke="none"><polygon points="52,6 44,6 52,14"/>'
        '<polygon points="52,56 44,56 52,48"/></g>'),
    "timer": (
        '<path d="M18,12 H46 C46,24 36,28 34,32 C36,36 46,40 46,52 H18 '
        'C18,40 28,36 30,32 C28,28 18,24 18,12 Z"/>'
        f'<g fill="{GLOW}" stroke="none">'
        '<path d="M24,20 H40 C39,24 35,27 32,29 C29,27 25,24 24,20 Z"/>'
        '<path d="M22,50 Q32,40 42,50 Z"/></g>'
        f'<path d="M32,30 V45" fill="none" stroke="{GLOW}" stroke-width="1.4"/>'
        '<rect x="12" y="5" width="40" height="7" rx="2"/>'
        '<rect x="12" y="52" width="40" height="7" rx="2"/>'),
    "treasure": (
        f'<g fill="{GLOW}"><circle cx="24" cy="12" r="4"/><circle cx="33" cy="9" r="4"/>'
        '<circle cx="42" cy="12" r="4"/></g>'
        '<rect x="7" y="31" width="50" height="26" rx="3"/>'
        '<path d="M7,31 V23 Q7,14 17,14 H47 Q57,14 57,23 V31 Z"/>'
        '<path d="M19,14 V57 M45,14 V57" fill="none" stroke-width="2"/>'
        f'<rect x="27.5" y="26" width="9" height="11" rx="2" fill="{GLOW}"/>'),
}


def svg(name):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
        'width="64" height="64">\n'
        f'<!-- {name}: drawn for nice-dungeon-master by scripts/make_icons.py -->\n'
        f'<g fill="{INK}" stroke="{GOLD}" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round">'
        f'{ICONS[name]}</g>\n</svg>\n')


def main():
    for name in ICONS:
        (OUT / f"{name}.svg").write_text(svg(name), encoding="utf-8", newline="\n")
    print(f"wrote {len(ICONS)} icons to {OUT}")


if __name__ == "__main__":
    main()
