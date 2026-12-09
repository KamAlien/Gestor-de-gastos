"""Category colors.
Categories are created by the user, so a fixed list is not possible: the 4 default ones
have their own color and any new category gets one from the EXTRA list, always the same one."""
import zlib

# (strong color, soft background, text on the soft background)
BASE = {
    "necesidad": ("#2F4BDB", "#E5E9FC", "#2036A8"),
    "deseo":     ("#E8833A", "#FCEBDD", "#94430C"),
    "ahorro":    ("#0E9F6E", "#DDF4EA", "#0A6B49"),
    "pendiente": ("#D64545", "#FCE6E4", "#A12720"),
}
EXTRA = [
    ("#7A58D6", "#EDE7FA", "#4B2E9A"),
    ("#0F5C75", "#E1F0F5", "#0F5C75"),
    ("#C2410C", "#FDE8DC", "#8A2F08"),
    ("#6B7F12", "#EEF3D2", "#4A5A0B"),
    ("#B83280", "#FBE4F1", "#82205A"),
    ("#2B7A9B", "#DDF0F8", "#1B5570"),
]


def style(category):
    """(strong color, soft background, text color) of a category."""
    if category in BASE:
        return BASE[category]
    return EXTRA[zlib.crc32(str(category).encode("utf-8")) % len(EXTRA)]


def color(category):
    """Strong color of a category."""
    return style(category)[0]


def chip(category):
    """HTML label with the category name in its colors."""
    _, background, text = style(category)
    return (f'<span style="background:{background};color:{text};padding:3px 10px;border-radius:999px;'
            f'font-size:12px;font-weight:600">{category}</span>')
