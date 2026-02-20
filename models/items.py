"""
Data models for DropBot.
Defines the core domain objects used throughout the application.
"""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Item:
    """Represents a lootable item tied to a specific enemy or location."""
    nombre: str
    localizacion: str
    cantidad: str
    peso: str
    precio: str
    sustancia: str = ""


@dataclass
class Runa:
    """Represents a rune that can drop randomly."""
    nombre: str
    peso: str
    precio: str


@dataclass
class Receta:
    """
    Represents a crafting or alchemy recipe.

    Attributes:
        nombre:      Display name of the item produced.
        tiempo:      Crafting time in hours.
        componentes: Mapping of normalized component names to
                     {'nombre_original': str, 'cantidad': int}.
        inversion:   Gold cost to craft (crafting only).
        precio:      Sale value of the result.
        tipo:        Either 'crafting' or 'alquimia'.
    """
    nombre: str
    tiempo: float
    componentes: Dict[str, dict] = field(default_factory=dict)
    inversion: int = 0
    precio: int = 0
    tipo: str = "crafting"
