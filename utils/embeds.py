"""
Discord embed builders for DropBot.
Centralises all visual formatting so commands stay clean and consistent.
"""

from typing import Dict, List, Optional

import discord

from models.items import Receta


# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
COLOR_SUCCESS   = 0x2ECC71   # green
COLOR_ERROR     = 0xE74C3C   # red
COLOR_INFO      = 0x3498DB   # blue
COLOR_CRAFTING  = 0xF39C12   # amber
COLOR_ALCHEMY   = 0x9B59B6   # purple
COLOR_DROPS     = 0x1ABC9C   # teal
COLOR_NEUTRAL   = 0x95A5A6   # grey


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------

def _add_warnings(embed: discord.Embed, errores: List[str]) -> None:
    """Append a warning field to *embed* if *errores* is non-empty."""
    if errores:
        embed.add_field(
            name="⚠️ Advertencias",
            value="\n".join(errores[:10]),   # cap to avoid Discord limits
            inline=False,
        )


def _truncate(text: str, limit: int = 1024) -> str:
    """Truncate *text* to Discord's field value limit."""
    return text if len(text) <= limit else text[: limit - 3] + "…"


def _componentes_as_text(componentes_dict: Dict[str, int]) -> str:
    """Format a normalized component dict as a readable bullet list."""
    return "\n".join(f"• `{k}`: **{v}**" for k, v in componentes_dict.items())


# ---------------------------------------------------------------------------
# Drops command embeds
# ---------------------------------------------------------------------------

def build_drops_embed(
    enemigos_resultados: List[dict],
) -> discord.Embed:
    """
    Build the embed returned by the ``/drops`` command.

    Args:
        enemigos_resultados: List of dicts produced by
            :meth:`DropCalculator.buscar_drops`, each containing the
            keys ``enemigo``, ``multiplicador``, ``encontrados``,
            ``resultados``, ``peso_total``, and ``precio_total``.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    embed = discord.Embed(
        title="🗡️ Calculadora de Drops — The Witcher TRPG",
        color=COLOR_DROPS,
    )

    for res in enemigos_resultados:
        enemigo      = res["enemigo"]
        mult         = res["multiplicador"]
        es_comprado  = enemigo.lower() == "comprado"

        if res["encontrados"] == 0:
            embed.add_field(
                name=f"❌  {enemigo}",
                value="> No se encontraron drops para este enemigo/lugar.",
                inline=False,
            )
            continue

        # Contenido completo con detalles (peso y precio unitarios)
        contenido_completo = "\n".join(res["resultados"])
        max_content_len = 1024 - 6  # 1018 caracteres para el texto (dejamos sitio para los backticks)

        if len(contenido_completo) <= max_content_len:
            contenido = contenido_completo
        else:
            # Generar versión simplificada: solo nombre y cantidad
            lineas_simplificadas = []
            for linea in res["resultados"]:
                # Formato esperado: "- Nombre: cantidad (Peso: ...)"
                if "(" in linea:
                    parte_simple = linea.split("(", 1)[0].strip()
                    lineas_simplificadas.append(parte_simple)
                else:
                    lineas_simplificadas.append(linea)  # por si acaso
            contenido_simple = "\n".join(lineas_simplificadas)
            # Si aún es muy largo, truncamos igualmente
            if len(contenido_simple) > max_content_len:
                contenido_simple = contenido_simple[:max_content_len - 3] + "..."
            contenido = contenido_simple

        titulo = f"🛒  {enemigo}" if es_comprado else f"🎯  {enemigo}  ×{mult}"
        embed.add_field(name=titulo, value=f"```{contenido}```", inline=False)

        if not es_comprado:
            embed.add_field(
                name="📊  Resumen",
                value=(
                    f"**Items encontrados:** {res['encontrados']}\n"
                    f"**Peso total:** {res['peso_total']:.1f}\n"
                    f"**Valor total:** {res['precio_total']} 💰"
                ),
                inline=False,
            )

    embed.set_footer(text="Usa /ayuda para ver todos los comandos disponibles.")
    return embed


# ---------------------------------------------------------------------------
# Enemies list embed
# ---------------------------------------------------------------------------

def build_enemigos_embed(enemigos: List[str]) -> discord.Embed:
    """
    Build the embed for the ``/enemigos`` command.

    Args:
        enemigos: Sorted list of unique enemy/location names.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    embed = discord.Embed(
        title="🗺️ Enemigos y Ubicaciones Disponibles",
        color=COLOR_INFO,
    )

    chunk_size = 20
    for i in range(0, len(enemigos), chunk_size):
        chunk = enemigos[i : i + chunk_size]
        label = f"Página {i // chunk_size + 1}" if len(enemigos) > chunk_size else "Todos"
        embed.add_field(
            name=label,
            value="\n".join(f"• {e}" for e in chunk),
            inline=True,
        )

    embed.set_footer(text=f"Total: {len(enemigos)} entradas registradas.")
    return embed


# ---------------------------------------------------------------------------
# Sustancia embed
# ---------------------------------------------------------------------------

def build_sustancia_embed(sustancia: str, resultados: List[str]) -> discord.Embed:
    """
    Build the embed for the ``/sustancia`` command.

    Args:
        sustancia: Substance name searched by the user.
        resultados: List of formatted strings (one per matching item).

    Returns:
        Formatted :class:`discord.Embed`.
    """
    embed = discord.Embed(
        title=f"🔬 Items con sustancia: **{sustancia}**",
        description=_truncate("\n".join(resultados), 2048),
        color=COLOR_INFO,
    )
    embed.set_footer(text=f"Total: {len(resultados)} items encontrados.")
    return embed


# ---------------------------------------------------------------------------
# Componente embed
# ---------------------------------------------------------------------------

def build_componente_embed(componente: str, multiplicador: int, resultado: dict) -> discord.Embed:
    """
    Build the embed for the ``/componente`` command.

    Args:
        componente:   Component name as entered by the user.
        multiplicador: Multiplier applied to dice rolls.
        resultado:    Dict with keys ``encontrados`` and ``resultados``
                      (list of item-detail dicts).

    Returns:
        Formatted :class:`discord.Embed`.
    """
    embed = discord.Embed(
        title=f"⚗️ Tirada de Componente: **{componente}**",
        description=f"Multiplicador aplicado: ×{multiplicador} | Resultados: {resultado['encontrados']}",
        color=COLOR_ALCHEMY,
    )
    for item in resultado["resultados"]:
        embed.add_field(
            name=f"📦  {item['nombre']}",
            value=item["info"],
            inline=False,
        )
    embed.set_footer(text="Usa /drops para ver todos los drops de un enemigo.")
    return embed


# ---------------------------------------------------------------------------
# Crafting embeds
# ---------------------------------------------------------------------------

def build_artesania_embed(
    componentes_dict: Dict[str, int],
    recetas_posibles: List[Receta],
    errores: Optional[List[str]] = None,
) -> discord.Embed:
    """
    Build the embed for the ``/artesania`` command.

    Args:
        componentes_dict: Normalized component name → quantity mapping.
        recetas_posibles: List of :class:`Receta` objects that can be crafted.
        errores:          Optional list of parsing warnings.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    tiene_recetas = bool(recetas_posibles)
    embed = discord.Embed(
        title="🛠️ Artesanía — Recetas Disponibles" if tiene_recetas else "🛠️ Artesanía — Sin Recetas Posibles",
        color=COLOR_CRAFTING if tiene_recetas else COLOR_ERROR,
    )

    embed.add_field(
        name="🎒 Tu inventario",
        value=_componentes_as_text(componentes_dict) or "—",
        inline=False,
    )

    if tiene_recetas:
        for receta in recetas_posibles:
            comp_str = "\n".join(
                f"  • {info['nombre_original']}: {info['cantidad']}"
                for info in receta.componentes.values()
            )
            embed.add_field(
                name=f"🔨  {receta.nombre}",
                value=(
                    f"⏱ **Tiempo:** {receta.tiempo} h\n"
                    f"💸 **Inversión:** {receta.inversion} 💰\n"
                    f"🏷 **Precio:** {receta.precio} 💰\n"
                    f"📦 **Componentes:**\n{comp_str}"
                ),
                inline=False,
            )
        embed.set_footer(text=f"Total: {len(recetas_posibles)} recetas disponibles.")
    else:
        embed.description = "Con los componentes actuales no es posible craftear ningún objeto."
        embed.set_footer(text="Prueba a añadir más componentes.")

    _add_warnings(embed, errores or [])
    return embed


# ---------------------------------------------------------------------------
# Alchemy embeds
# ---------------------------------------------------------------------------

def build_alquimia_embed(
    componentes_dict: Dict[str, int],
    sustancias_dict: Dict[str, int],
    componentes_sin_sustancia: List[dict],
    recetas_posibles: List[Receta],
    errores: Optional[List[str]] = None,
) -> discord.Embed:
    """
    Build the embed for the ``/alquimia`` command.

    Args:
        componentes_dict:          Normalized component name → quantity.
        sustancias_dict:           Derived substance name → quantity.
        componentes_sin_sustancia: Items that have no associated substance.
        recetas_posibles:          List of feasible :class:`Receta` objects.
        errores:                   Optional list of parsing warnings.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    tiene_recetas = bool(recetas_posibles)
    embed = discord.Embed(
        title="🧪 Alquimia — Recetas Disponibles" if tiene_recetas else "🧪 Alquimia — Sin Recetas Posibles",
        color=COLOR_ALCHEMY if tiene_recetas else COLOR_ERROR,
    )

    # Inventory section
    embed.add_field(
        name="🎒 Tu inventario",
        value=_componentes_as_text(componentes_dict) or "—",
        inline=False,
    )

    # Derived substances
    if sustancias_dict:
        embed.add_field(
            name="🔬 Sustancias obtenidas",
            value="\n".join(f"• `{s}`: **{c}**" for s, c in sustancias_dict.items()),
            inline=False,
        )

    if componentes_sin_sustancia:
        embed.add_field(
            name="⚠️ Sin sustancia asociada (ignorados)",
            value="\n".join(f"• {c['nombre']}: {c['cantidad']}" for c in componentes_sin_sustancia),
            inline=False,
        )

    if tiene_recetas:
        for receta in recetas_posibles:
            sust_str = "\n".join(
                f"  • {info['nombre_original']}: {info['cantidad']}"
                for info in receta.componentes.values()
            )
            embed.add_field(
                name=f"⚗️  {receta.nombre}",
                value=(
                    f"⏱ **Tiempo:** {receta.tiempo} h\n"
                    f"🏷 **Precio:** {receta.precio} 💰\n"
                    f"🧬 **Sustancias:**\n{sust_str}"
                ),
                inline=False,
            )
        embed.set_footer(text=f"Total: {len(recetas_posibles)} recetas disponibles.")
    else:
        embed.description = "Con las sustancias actuales no es posible elaborar ninguna poción."
        embed.set_footer(text="Prueba a añadir más ingredientes.")

    _add_warnings(embed, errores or [])
    return embed


# ---------------------------------------------------------------------------
# Recipe search embeds
# ---------------------------------------------------------------------------

def build_recetas_embed(nombre: str, resultados: dict) -> discord.Embed:
    """
    Build the embed for the ``/recetas`` (search) command.

    Args:
        nombre:     The search term entered by the user.
        resultados: Dict with keys ``crafting`` and ``alquimia``,
                    each a list of :class:`Receta`.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    total = len(resultados["crafting"]) + len(resultados["alquimia"])
    embed = discord.Embed(
        title=f"📜 Búsqueda de recetas: «{nombre}»",
        color=COLOR_CRAFTING if total else COLOR_ERROR,
    )

    if resultados["crafting"]:
        embed.add_field(
            name=f"🛠️ Artesanía ({len(resultados['crafting'])})",
            value="\n".join(f"• 🔨 {r.nombre}" for r in resultados["crafting"]),
            inline=False,
        )

    if resultados["alquimia"]:
        embed.add_field(
            name=f"🧪 Alquimia ({len(resultados['alquimia'])})",
            value="\n".join(f"• ⚗️ {r.nombre}" for r in resultados["alquimia"]),
            inline=False,
        )

    if not total:
        embed.description = f"No se encontraron recetas que contengan **«{nombre}»**."

    embed.set_footer(text=f"Usa /receta <nombre exacto> para ver todos los detalles.")
    return embed


def build_receta_detalle_embed(receta: Receta) -> discord.Embed:
    """
    Build a detailed embed for a single recipe (``/receta`` command).

    Args:
        receta: The :class:`Receta` to display.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    es_crafting = receta.tipo == "crafting"
    color  = COLOR_CRAFTING if es_crafting else COLOR_ALCHEMY
    emoji  = "🔨" if es_crafting else "⚗️"
    tipo   = "Artesanía" if es_crafting else "Alquimia"

    embed = discord.Embed(
        title=f"{emoji}  {receta.nombre}",
        description=f"Tipo: **{tipo}**",
        color=color,
    )
    embed.add_field(name="⏱ Tiempo", value=f"{receta.tiempo} hora(s)", inline=True)
    embed.add_field(name="🏷 Precio", value=f"{receta.precio} 💰", inline=True)

    if es_crafting:
        embed.add_field(name="💸 Inversión", value=f"{receta.inversion} 💰", inline=True)
        label = "📦 Componentes necesarios"
    else:
        label = "🧬 Sustancias necesarias"

    ingredientes = "\n".join(
        f"• {info['nombre_original']}: **{info['cantidad']}**"
        for info in receta.componentes.values()
    )
    embed.add_field(name=label, value=ingredientes or "—", inline=False)
    embed.set_footer(text="Usa /artesania o /alquimia para ver si puedes fabricarla.")
    return embed


# ---------------------------------------------------------------------------
# Help embed
# ---------------------------------------------------------------------------

def build_ayuda_embed() -> discord.Embed:
    """
    Build the full help embed shown by ``/ayuda``.

    Returns:
        Formatted :class:`discord.Embed`.
    """
    embed = discord.Embed(
        title="📖 DropBot — Manual de Usuario",
        description=(
            "Bot para la gestión de drops, artesanía y alquimia del **The Witcher TRPG**.\n"
            "Todos los comandos son slash commands ( `/` )."
        ),
        color=COLOR_NEUTRAL,
    )

    embed.add_field(
        name="🎯 Drops y Búsqueda",
        value=(
            "**`/drops`** `enemigos:\"Nekker:2, Dragón:1\"`\n"
            "> Calcula los drops para uno o varios enemigos con multiplicador.\n\n"
            "**`/componente`** `componente:\"Piel\" [multiplicador:3]`\n"
            "> Tirada de dados para un componente concreto.\n\n"
            "**`/sustancia`** `sustancia:\"Azogue\"`\n"
            "> Lista los items que producen una sustancia determinada.\n\n"
            "**`/enemigos`**\n"
            "> Muestra todos los enemigos y ubicaciones disponibles."
        ),
        inline=False,
    )

    embed.add_field(
        name="🛠️ Artesanía",
        value=(
            "**`/artesania`** `[archivo:.tsv] [componentes:\"Piel:2, Hierba:5\"]`\n"
            "> Calcula qué objetos puedes fabricar con tu inventario.\n"
            "> Acepta un archivo TSV exportado desde la hoja **EQUIPO** o una lista manual."
        ),
        inline=False,
    )

    embed.add_field(
        name="🧪 Alquimia",
        value=(
            "**`/alquimia`** `[archivo:.tsv] [componentes:\"Caparazón:3, Sangre:1\"]`\n"
            "> Calcula qué pociones y preparados puedes elaborar.\n"
            "> Convierte automáticamente los ingredientes en sus sustancias."
        ),
        inline=False,
    )

    embed.add_field(
        name="📜 Recetas",
        value=(
            "**`/recetas`** `nombre:\"espada\"`\n"
            "> Búsqueda parcial de recetas (artesanía + alquimia).\n\n"
            "**`/receta`** `nombre:\"Espada de acero superior\"`\n"
            "> Muestra todos los detalles de una receta concreta."
        ),
        inline=False,
    )

    embed.add_field(
        name="ℹ️ Formato de entrada",
        value=(
            "• **Múltiples enemigos:** `Nekker:2, Dragón:1, Comprado`\n"
            "• **Componentes manuales:** `Piel de lobo: 3, Hierbas: 5`\n"
            "• **Archivo TSV:** exportar desde Google Sheets → *Archivo > Descargar > TSV*"
        ),
        inline=False,
    )

    embed.set_footer(text="DropBot • The Witcher TRPG • /ayuda para ver esta ayuda en cualquier momento.")
    return embed
