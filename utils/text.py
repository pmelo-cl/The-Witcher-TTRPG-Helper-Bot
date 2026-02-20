"""
Text utility helpers for DropBot.
Handles string normalization, type coercion, and TSV parsing.
"""

import csv
import re
import unicodedata
from typing import Dict, List, Tuple

import discord


# ---------------------------------------------------------------------------
# String helpers
# ---------------------------------------------------------------------------

def normalizar_texto(texto: str) -> str:
    """
    Normalize text for accent- and case-insensitive comparisons.

    Converts the string to lowercase and strips combining diacritical marks
    (accents, tildes, etc.) so that 'Ánimo' == 'animo', for example.

    Args:
        texto: Raw string to normalize.

    Returns:
        Normalized string, or empty string if *texto* is falsy.
    """
    if not texto:
        return ""
    texto = texto.lower().strip()
    texto = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    return texto


# ---------------------------------------------------------------------------
# Numeric coercion
# ---------------------------------------------------------------------------

def to_float(value: str) -> float:
    """
    Safely parse a string into a float, accepting commas as decimal separators.

    Args:
        value: Raw string value (e.g. '1,5' or '1.5').

    Returns:
        Parsed float, or 0.0 on failure.
    """
    if not value or value == "0":
        return 0.0
    try:
        return float(value.strip().replace(",", "."))
    except ValueError:
        return 0.0


def to_int(value: str) -> int:
    """
    Safely parse a string into an integer.

    Args:
        value: Raw string value.

    Returns:
        Parsed integer, or 0 on failure.
    """
    if not value or value == "0":
        return 0
    try:
        return int(value.strip())
    except ValueError:
        return 0


# ---------------------------------------------------------------------------
# Dice expression parser
# ---------------------------------------------------------------------------

def calcular_cantidad(cantidad_str: str, multiplicador: int) -> int:
    """
    Evaluate a quantity expression (fixed number or dice notation) and
    apply the given multiplier.

    Supported formats:
    - ``NdM``   – roll *N × multiplicador* dice of *M* sides.
    - ``NdM/D`` – as above but divide the total by *D* (minimum 1).
    - ``N``     – plain integer, multiplied directly.

    Args:
        cantidad_str:  Raw quantity string from the CSV.
        multiplicador: Player-supplied multiplier (number of enemies, etc.).

    Returns:
        Final integer quantity, or 0 if the expression is empty / invalid.
    """
    import random

    if not cantidad_str or cantidad_str == "0":
        return 0

    cantidad_str = cantidad_str.strip()

    if "d" in cantidad_str:
        if "/" in cantidad_str:
            match = re.match(r"(\d+)d(\d+)/(\d+)", cantidad_str)
            if match:
                num_dados, caras, divisor = map(int, match.groups())
                total = sum(random.randint(1, caras) for _ in range(num_dados * multiplicador))
                return max(1, total // divisor)
        else:
            match = re.match(r"(\d+)d(\d+)", cantidad_str)
            if match:
                num_dados, caras = map(int, match.groups())
                return sum(random.randint(1, caras) for _ in range(num_dados * multiplicador))

    return to_int(cantidad_str) * multiplicador


# ---------------------------------------------------------------------------
# TSV inventory parser
# ---------------------------------------------------------------------------

async def procesar_tsv_inventario(
    archivo: discord.Attachment,
) -> Tuple[Dict[str, int], List[str]]:
    """
    Parse a TSV file exported from the EQUIPO spreadsheet tab.

    Reads rows from line 45 onward.  Columns S–X (indices 18–23) are joined
    to form the item name; column Y (index 24) holds the quantity.

    Args:
        archivo: Discord attachment object pointing to the .tsv file.

    Returns:
        A tuple of:
          - ``componentes``: mapping of normalized item names to quantities.
          - ``errores``:     list of human-readable parsing warnings.
    """
    contenido = await archivo.read()
    texto = contenido.decode("utf-8-sig")  # Handle BOM
    filas = list(csv.reader(texto.splitlines(), delimiter="\t"))

    componentes: Dict[str, int] = {}
    errores: List[str] = []

    for i, fila in enumerate(filas[44:], start=45):
        if len(fila) < 25:
            continue

        nombre_completo = " ".join(p.strip() for p in fila[18:24] if p.strip())
        cantidad_str = fila[24].strip()

        if not nombre_completo or not cantidad_str:
            continue

        try:
            cantidad = int(cantidad_str)
        except ValueError:
            errores.append(f"Fila {i}: cantidad '{cantidad_str}' no es un número entero.")
            continue

        if cantidad > 0:
            key = normalizar_texto(nombre_completo)
            componentes[key] = componentes.get(key, 0) + cantidad

    print("📦 Componentes parseados desde el TSV:")
    for nombre, cant in componentes.items():
        print(f"   - {nombre}: {cant}")

    return componentes, errores


# ---------------------------------------------------------------------------
# Input parsers for slash commands
# ---------------------------------------------------------------------------

def parsear_componentes_texto(texto: str) -> Dict[str, int]:
    """
    Parse a comma-separated ``'Name: qty'`` string into a normalized dict.

    Example input: ``'Piel de vaca: 2, Hierba curtir: 5'``

    Args:
        texto: Raw user input string.

    Returns:
        Mapping of normalized component names to integer quantities.

    Raises:
        ValueError: If the string cannot be parsed.
    """
    resultado: Dict[str, int] = {}
    for item in texto.split(","):
        if ":" in item:
            nombre, cantidad = item.split(":", 1)
            resultado[normalizar_texto(nombre.strip())] = int(cantidad.strip())
    return resultado


def parsear_enemigos_texto(texto: str) -> Dict[str, int]:
    """
    Parse a comma-separated ``'Enemy:multiplier'`` string into a dict.

    If no multiplier is specified for an entry, defaults to 1.

    Example input: ``'Nekker:3, Dragón:1, Comprado'``

    Args:
        texto: Raw user input string.

    Returns:
        Mapping of enemy names (original casing) to integer multipliers.

    Raises:
        ValueError: If a multiplier is not a positive integer.
    """
    resultado: Dict[str, int] = {}
    for item in texto.split(","):
        item = item.strip()
        if ":" in item:
            enemigo, mult = item.split(":", 1)
            mult_int = int(mult.strip())
            if mult_int <= 0:
                raise ValueError(f"El multiplicador para '{enemigo.strip()}' debe ser positivo.")
            resultado[enemigo.strip()] = mult_int
        else:
            resultado[item] = 1
    return resultado
