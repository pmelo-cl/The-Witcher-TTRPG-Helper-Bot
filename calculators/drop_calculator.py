"""
Core calculation engine for DropBot.
Handles drop resolution, recipe matching, and substance derivation.
"""

import random
from collections import Counter
from typing import Dict, List

from models.items import Item, Receta, Runa
from utils.text import calcular_cantidad, normalizar_texto, to_float, to_int


class DropCalculator:
    """
    Stateful calculator that holds all game data and exposes query methods.

    Attributes:
        items:           All loot items loaded from ``drops.csv``.
        runas:           All rune definitions loaded from ``runas.csv``.
        recetas:         Crafting recipes from ``Artesania.csv``.
        recetas_alquimia: Alchemy recipes from ``Alquimia.csv``.
    """

    def __init__(
        self,
        items: List[Item],
        runas: List[Runa],
        recetas: List[Receta],
        recetas_alquimia: List[Receta],
    ) -> None:
        self.items            = items
        self.runas            = runas
        self.recetas          = recetas
        self.recetas_alquimia = recetas_alquimia

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _peso(self, value: str) -> float:
        """Convert a raw weight string to float."""
        return to_float(value)

    def _precio(self, value: str) -> int:
        """Convert a raw price string to int."""
        return to_int(value)

    def _runa_aleatoria(self, cantidad: int) -> List[Runa]:
        """
        Draw *cantidad* random runes (with replacement).

        Args:
            cantidad: Number of runes to draw.

        Returns:
            List of :class:`Runa` objects, empty if no runes are loaded.
        """
        if not self.runas:
            return []
        return [random.choice(self.runas) for _ in range(cantidad)]

    def _formato_item(
        self,
        nombre: str,
        cantidad: int,
        peso_total: float,
        precio_total: int,
        sustancia: str = "",
    ) -> str:
        """
        Format a single loot-result line.

        Args:
            nombre:       Item display name.
            cantidad:     Quantity rolled.
            peso_total:   Total weight for this stack.
            precio_total: Total value for this stack.
            sustancia:    Optional substance label.

        Returns:
            Formatted string ready to embed in a code block.
        """
        base = f"- {nombre}: {cantidad} (Peso: {peso_total:.1f}, Precio: {precio_total})"
        return f"{base} ({sustancia})" if sustancia else base

    def _resolver_item(
        self,
        item: Item,
        multiplicador: int,
    ) -> List[dict]:
        """
        Resolve a single :class:`Item` into one or more result dicts.

        Handles the special *Runa al azar* case by drawing random runes and
        aggregating them by name.

        Args:
            item:          The item to resolve.
            multiplicador: Multiplier to apply to dice expressions.

        Returns:
            List of result dicts with keys: nombre, peso_total, precio_total,
            sustancia, cantidad, linea.  Empty list if quantity rolls to 0.
        """
        cantidad = calcular_cantidad(item.cantidad, multiplicador)
        if cantidad == 0:
            return []

        if item.nombre.lower() == "runa al azar":
            return self._resolver_runas(cantidad, item.sustancia)

        peso_u   = self._peso(item.peso)
        precio_u = self._precio(item.precio)
        pt       = peso_u * cantidad
        pr       = precio_u * cantidad

        return [{
            "nombre":       item.nombre,
            "cantidad":     cantidad,
            "peso_total":   pt,
            "precio_total": pr,
            "sustancia":    item.sustancia,
            "linea":        self._formato_item(item.nombre, cantidad, pt, pr, item.sustancia),
        }]

    def _resolver_runas(self, cantidad: int, sustancia: str) -> List[dict]:
        """
        Draw *cantidad* random runes and group them by name.

        Args:
            cantidad:  Total number of runes to draw.
            sustancia: Sustancia tag inherited from the parent item row.

        Returns:
            List of result dicts, one per unique rune drawn.
        """
        runas = self._runa_aleatoria(cantidad)
        if not runas:
            return []

        resultados = []
        for nombre_runa, qty in Counter(r.nombre for r in runas).items():
            runa_obj = next((r for r in self.runas if r.nombre == nombre_runa), None)
            if not runa_obj:
                continue
            peso_u   = self._peso(runa_obj.peso)
            precio_u = self._precio(runa_obj.precio)
            pt       = peso_u * qty
            pr       = precio_u * qty
            resultados.append({
                "nombre":       nombre_runa,
                "cantidad":     qty,
                "peso_total":   pt,
                "precio_total": pr,
                "sustancia":    sustancia,
                "linea":        self._formato_item(nombre_runa, qty, pt, pr, sustancia),
            })
        return resultados

    # ------------------------------------------------------------------
    # Public query methods
    # ------------------------------------------------------------------

    def buscar_drops(self, enemigo: str, multiplicador: int) -> dict:
        """
        Roll loot drops for a given enemy or location.

        For the special location ``'Comprado'`` no dice are rolled; instead
        the unit weight and price are shown directly.

        Args:
            enemigo:       Enemy or location name (case-insensitive match).
            multiplicador: Multiplier to apply to all quantity expressions.

        Returns:
            Dict with keys:
            - ``encontrados`` (int): number of item stacks resolved.
            - ``resultados``  (list[str]): formatted lines for the embed.
            - ``peso_total``  (float): cumulative weight.
            - ``precio_total``(int):   cumulative value.
        """
        resultados    = []
        peso_total    = 0.0
        precio_total  = 0
        encontrados   = 0
        es_comprado   = enemigo.lower() == "comprado"

        for item in self.items:
            if item.localizacion.lower() != enemigo.lower():
                continue

            if es_comprado:
                peso_u   = self._peso(item.peso)
                precio_u = self._precio(item.precio)
                linea    = (
                    f"- {item.nombre} (Peso unit.: {peso_u:.1f}, Precio unit.: {precio_u})"
                    + (f" ({item.sustancia})" if item.sustancia else "")
                )
                resultados.append(linea)
                encontrados += 1
                continue

            for res in self._resolver_item(item, multiplicador):
                resultados.append(res["linea"])
                peso_total   += res["peso_total"]
                precio_total += res["precio_total"]
                encontrados  += 1

        return {
            "enemigo":      enemigo,
            "multiplicador": multiplicador,
            "encontrados":  encontrados,
            "resultados":   resultados,
            "peso_total":   peso_total,
            "precio_total": precio_total,
        }

    def listar_enemigos(self) -> List[str]:
        """
        Return a sorted list of unique enemy / location names.

        Returns:
            Sorted list of location strings that have at least one item entry.
        """
        return sorted({
            item.localizacion
            for item in self.items
            if item.localizacion and item.localizacion != "Sin localización"
        })

    def buscar_por_sustancia(self, sustancia: str) -> List[str]:
        """
        Find all items that yield a given substance.

        Args:
            sustancia: Substance name (case-insensitive).

        Returns:
            Formatted strings listing matching items and their locations.
        """
        return [
            f"- {item.nombre} (de {item.localizacion})"
            for item in self.items
            if item.sustancia and item.sustancia.lower() == sustancia.lower()
        ]

    def buscar_componente(self, componente: str, multiplicador: int) -> dict:
        """
        Roll quantities for every item whose name contains *componente*.

        Args:
            componente:    Substring to match against item names.
            multiplicador: Multiplier for dice expressions.

        Returns:
            Dict with keys ``encontrados`` (int) and ``resultados``
            (list of detail dicts with keys: nombre, localizacion, info,
            cantidad_final, peso_total, precio_total).
        """
        resultados = []
        encontrados = 0

        for item in self.items:
            if componente.lower() not in item.nombre.lower():
                continue

            if item.localizacion.lower() == "comprado":
                peso_u   = self._peso(item.peso)
                precio_u = self._precio(item.precio)
                info     = (
                    f"**Localización:** {item.localizacion}\n"
                    f"**Peso unit.:** {peso_u}\n"
                    f"**Precio unit.:** {precio_u}"
                    + (f"\n**Sustancia:** {item.sustancia}" if item.sustancia else "")
                )
                resultados.append({
                    "nombre": item.nombre,
                    "localizacion": item.localizacion,
                    "info": info,
                    "cantidad_final": 0,
                    "peso_total": 0.0,
                    "precio_total": 0,
                })
                encontrados += 1
                continue

            for res in self._resolver_item(item, multiplicador):
                info = (
                    f"**Localización:** {item.localizacion}\n"
                    f"**Cantidad:** {res['cantidad']}\n"
                    f"**Peso:** {res['peso_total']:.1f}\n"
                    f"**Precio:** {res['precio_total']}"
                    + (f"\n**Sustancia:** {res['sustancia']}" if res['sustancia'] else "")
                )
                resultados.append({
                    "nombre":        res["nombre"],
                    "localizacion":  item.localizacion,
                    "info":          info,
                    "cantidad_final":res["cantidad"],
                    "peso_total":    res["peso_total"],
                    "precio_total":  res["precio_total"],
                })
                encontrados += 1

        return {"encontrados": encontrados, "resultados": resultados}

    # ------------------------------------------------------------------
    # Recipe matching
    # ------------------------------------------------------------------

    def _puede_craftear(
        self,
        receta: Receta,
        disponibles: Dict[str, int],
    ) -> bool:
        """
        Check whether all required components / substances are available.

        Args:
            receta:      Recipe to evaluate.
            disponibles: Mapping of normalized name → quantity owned.

        Returns:
            ``True`` if every requirement is met.
        """
        return all(
            disponibles.get(norm, 0) >= info["cantidad"]
            for norm, info in receta.componentes.items()
        )

    def verificar_recetas_crafting(
        self,
        componentes: Dict[str, int],
    ) -> List[Receta]:
        """
        Return all crafting recipes that can be made with *componentes*.

        Args:
            componentes: Normalized component name → quantity available.

        Returns:
            Subset of :attr:`recetas` that the player can craft right now.
        """
        return [r for r in self.recetas if self._puede_craftear(r, componentes)]

    def verificar_recetas_alquimia(
        self,
        sustancias: Dict[str, int],
    ) -> List[Receta]:
        """
        Return all alchemy recipes that can be made with *sustancias*.

        Args:
            sustancias: Normalized substance name → quantity available.

        Returns:
            Subset of :attr:`recetas_alquimia` feasible with current substances.
        """
        return [r for r in self.recetas_alquimia if self._puede_craftear(r, sustancias)]

    def obtener_sustancias_de_componentes(
        self,
        componentes: Dict[str, int],
    ) -> dict:
        """
        Map a player's inventory into the substances those items yield.

        Items without a registered substance are collected separately so the
        user knows they were ignored for alchemy purposes.

        Args:
            componentes: Normalized component name → quantity.

        Returns:
            Dict with:
            - ``sustancias``              – normalized substance name → qty.
            - ``componentes_sin_sustancia`` – list of dicts {nombre, cantidad}.
        """
        sustancias: Dict[str, int] = {}
        sin_sustancia = []

        for nombre_norm, cantidad in componentes.items():
            item = next(
                (i for i in self.items if normalizar_texto(i.nombre) == nombre_norm),
                None,
            )
            if item and item.sustancia:
                key = normalizar_texto(item.sustancia)
                sustancias[key] = sustancias.get(key, 0) + cantidad
            else:
                display = item.nombre if item else nombre_norm
                sin_sustancia.append({"nombre": display, "cantidad": cantidad})

        return {"sustancias": sustancias, "componentes_sin_sustancia": sin_sustancia}

    def buscar_recetas_por_nombre(self, nombre: str) -> dict:
        """
        Search all recipes (crafting + alchemy) by partial name match.

        Args:
            nombre: Substring to match (case-insensitive).

        Returns:
            Dict with keys ``crafting`` and ``alquimia``, each a list of
            matching :class:`Receta` objects.
        """
        query = nombre.lower()
        return {
            "crafting":  [r for r in self.recetas          if query in r.nombre.lower()],
            "alquimia":  [r for r in self.recetas_alquimia if query in r.nombre.lower()],
        }

    def buscar_receta_exacta(self, nombre: str):
        """
        Find a single recipe by exact name (case-insensitive).

        Checks crafting recipes first, then alchemy.

        Args:
            nombre: Exact recipe name.

        Returns:
            Matching :class:`Receta` or ``None``.
        """
        query = nombre.lower()
        for receta in (*self.recetas, *self.recetas_alquimia):
            if receta.nombre.lower() == query:
                return receta
        return None
