"""Colores de las categorías.
Las categorías las crea el usuario, así que no se puede fijar una lista: las 4 de siempre
tienen su color y cualquier categoría nueva recibe uno de la lista EXTRA, siempre el mismo."""
import zlib

# (color fuerte, fondo suave, texto sobre el fondo suave)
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


def estilo(categoria):
    if categoria in BASE:
        return BASE[categoria]
    return EXTRA[zlib.crc32(str(categoria).encode("utf-8")) % len(EXTRA)]


def color(categoria):
    return estilo(categoria)[0]


def chip(categoria):
    _, fondo, texto = estilo(categoria)
    return (f'<span style="background:{fondo};color:{texto};padding:3px 10px;border-radius:999px;'
            f'font-size:12px;font-weight:600">{categoria}</span>')
