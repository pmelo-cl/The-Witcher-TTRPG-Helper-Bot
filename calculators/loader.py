"""
CSV data loaders for DropBot.
Each function loads one data source and returns a typed list.
"""

import csv
from typing import List

from models.items import Item, Receta, Runa
from utils.text import normalizar_texto, to_float, to_int


def _open_csv(path: str):
    """Open a semicolon-delimited CSV, skip the header, and yield rows."""
    with open(path, "r", encoding="utf-8") as fh:
        reader = csv.reader(fh, delimiter=";")
        next(reader)  # skip header
        yield from reader


def load_items(path: str = "data/drops.csv") -> List[Item]:
    """
    Load loot items from a CSV file.

    Expected columns (semicolon-separated):
        nombre ; localización ; cantidad ; peso ; precio ; sustancia

    Args:
        path: Path to the CSV file.

    Returns:
        List of :class:`Item` instances.  Empty list on file-not-found.
    """
    items: List[Item] = []
    try:
        for row in _open_csv(path):
            if len(row) < 5:
                continue
            items.append(Item(
                nombre      = row[0].strip() or "Sin nombre",
                localizacion= row[1].strip() or "Sin localización",
                cantidad    = row[2].strip() or "0",
                peso        = row[3].strip() or "0",
                precio      = row[4].strip() or "0",
                sustancia   = row[5].strip() if len(row) > 5 else "",
            ))
        print(f"✅ {len(items)} items cargados desde '{path}'.")
    except FileNotFoundError:
        print(f"❌ Archivo no encontrado: '{path}'.")
    except Exception as exc:
        print(f"❌ Error al cargar items: {exc}")
    return items


def load_runas(path: str = "data/runas.csv") -> List[Runa]:
    """
    Load rune definitions from a CSV file.

    Expected columns (semicolon-separated):
        nombre ; peso ; precio

    Args:
        path: Path to the CSV file.

    Returns:
        List of :class:`Runa` instances.  Empty list on file-not-found.
    """
    runas: List[Runa] = []
    try:
        for row in _open_csv(path):
            if len(row) < 3:
                continue
            runas.append(Runa(
                nombre= row[0].strip(),
                peso  = row[1].strip(),
                precio= row[2].strip(),
            ))
        print(f"✅ {len(runas)} runas cargadas desde '{path}'.")
    except FileNotFoundError:
        print(f"❌ Archivo no encontrado: '{path}'.")
    except Exception as exc:
        print(f"❌ Error al cargar runas: {exc}")
    return runas


def _parse_componentes(raw: str) -> dict:
    """
    Parse a ``'component:qty/component:qty'`` string into a normalized dict.

    Args:
        raw: Raw string from the CSV components column.

    Returns:
        Mapping of normalized names to ``{'nombre_original': str, 'cantidad': int}``.
    """
    componentes: dict = {}
    for part in raw.split("/"):
        if ":" not in part:
            continue
        nombre, cantidad = part.split(":", 1)
        key = normalizar_texto(nombre.strip())
        componentes[key] = {
            "nombre_original": nombre.strip(),
            "cantidad": to_int(cantidad.strip()),
        }
    return componentes


def load_recetas(path: str = "data/Artesania.csv") -> List[Receta]:
    """
    Load crafting recipes from a CSV file.

    Expected columns (semicolon-separated):
        nombre ; tiempo ; componentes ; inversion ; precio

    The *componentes* column uses the format ``'name:qty/name:qty'``.

    Args:
        path: Path to the CSV file.

    Returns:
        List of crafting :class:`Receta` instances.
    """
    recetas: List[Receta] = []
    try:
        for row in _open_csv(path):
            if len(row) < 5:
                continue
            recetas.append(Receta(
                nombre     = row[0].strip(),
                tiempo     = to_float(row[1]),
                componentes= _parse_componentes(row[2].strip()),
                inversion  = to_int(row[3]),
                precio     = to_int(row[4]),
                tipo       = "crafting",
            ))
        print(f"✅ {len(recetas)} recetas de artesanía cargadas desde '{path}'.")
    except FileNotFoundError:
        print(f"❌ Archivo no encontrado: '{path}'.")
    except Exception as exc:
        print(f"❌ Error al cargar recetas: {exc}")
    return recetas


def load_alquimia(path: str = "data/Alquimia.csv") -> List[Receta]:
    """
    Load alchemy recipes from a CSV file.

    Expected columns (semicolon-separated):
        nombre ; tiempo ; sustancias ; precio

    The *sustancias* column uses the format ``'substance:qty/substance:qty'``.

    Args:
        path: Path to the CSV file.

    Returns:
        List of alchemy :class:`Receta` instances.
    """
    recetas: List[Receta] = []
    try:
        for row in _open_csv(path):
            if len(row) < 4:
                continue
            recetas.append(Receta(
                nombre     = row[0].strip(),
                tiempo     = to_float(row[1]),
                componentes= _parse_componentes(row[2].strip()),
                inversion  = 0,
                precio     = to_int(row[3]),
                tipo       = "alquimia",
            ))
        print(f"✅ {len(recetas)} recetas de alquimia cargadas desde '{path}'.")
    except FileNotFoundError:
        print(f"❌ Archivo no encontrado: '{path}'.")
    except Exception as exc:
        print(f"❌ Error al cargar alquimia: {exc}")
    return recetas
