"""
Discord slash commands for crafting (artesanía) and alchemy (alquimia).
Both commands accept either a TSV file attachment or a manual text input.
"""

from typing import Optional

import discord
from discord import app_commands

from calculators.drop_calculator import DropCalculator
from utils.embeds import build_alquimia_embed, build_artesania_embed
from utils.text import parsear_componentes_texto, procesar_tsv_inventario


async def _leer_componentes(
    interaction: discord.Interaction,
    archivo: Optional[discord.Attachment],
    componentes: Optional[str],
):
    """
    Resolve the component dictionary from either a TSV attachment or plain text.

    Returns a tuple of ``(componentes_dict, errores)`` or sends an error
    message to *interaction* and returns ``(None, None)`` on failure.

    Args:
        interaction: Active Discord interaction (used to send error replies).
        archivo:     Optional TSV attachment.
        componentes: Optional manual component string.

    Returns:
        Tuple of (dict | None, list | None).
    """
    if archivo is None and componentes is None:
        await interaction.followup.send(
            "❌ Debes proporcionar un **archivo TSV** o una **lista de componentes** en texto.\n"
            "> Ejemplo: `Piel de lobo: 3, Hierba: 5`"
        )
        return None, None

    errores = []

    if archivo:
        if not archivo.filename.endswith(".tsv"):
            await interaction.followup.send("❌ El archivo debe tener extensión `.tsv`.")
            return None, None
        try:
            comp_dict, errores = await procesar_tsv_inventario(archivo)
        except Exception as exc:
            await interaction.followup.send(f"❌ Error al procesar el archivo: {exc}")
            return None, None
    else:
        try:
            comp_dict = parsear_componentes_texto(componentes)
        except Exception as exc:
            await interaction.followup.send(
                f"❌ Error al parsear los componentes: {exc}\n"
                "> Formato correcto: `Piel de vaca: 2, Hierba curtir: 5`"
            )
            return None, None

    if not comp_dict:
        msg = "❌ No se encontraron componentes válidos en la entrada."
        if errores:
            msg += "\n" + "\n".join(errores)
        await interaction.followup.send(msg)
        return None, None

    return comp_dict, errores


def register(tree: app_commands.CommandTree, calculator: DropCalculator) -> None:
    """
    Register crafting and alchemy commands onto *tree*.

    Args:
        tree:       The bot's command tree.
        calculator: Shared :class:`DropCalculator` instance.
    """

    @tree.command(
        name="artesania",
        description="Muestra las recetas de artesanía que puedes fabricar con tu inventario.",
    )
    @app_commands.describe(
        archivo="Archivo TSV exportado de la hoja EQUIPO (opcional).",
        componentes="Componentes en formato 'Nombre: cantidad, Nombre2: cantidad' (opcional).",
    )
    async def artesania_slash(
        interaction: discord.Interaction,
        archivo: Optional[discord.Attachment] = None,
        componentes: Optional[str] = None,
    ) -> None:
        """List craftable items given the player's current inventory."""
        await interaction.response.defer()
        comp_dict, errores = await _leer_componentes(interaction, archivo, componentes)
        if comp_dict is None:
            return

        recetas_posibles = calculator.verificar_recetas_crafting(comp_dict)
        await interaction.followup.send(
            embed=build_artesania_embed(comp_dict, recetas_posibles, errores)
        )

    @tree.command(
        name="alquimia",
        description="Muestra las recetas de alquimia que puedes elaborar con tu inventario.",
    )
    @app_commands.describe(
        archivo="Archivo TSV exportado de la hoja EQUIPO (opcional).",
        componentes="Componentes en formato 'Nombre: cantidad, Nombre2: cantidad' (opcional).",
    )
    async def alquimia_slash(
        interaction: discord.Interaction,
        archivo: Optional[discord.Attachment] = None,
        componentes: Optional[str] = None,
    ) -> None:
        """List feasible alchemy recipes given the player's current inventory."""
        await interaction.response.defer()
        comp_dict, errores = await _leer_componentes(interaction, archivo, componentes)
        if comp_dict is None:
            return

        resultado_sust = calculator.obtener_sustancias_de_componentes(comp_dict)
        sustancias_dict         = resultado_sust["sustancias"]
        componentes_sin_sust    = resultado_sust["componentes_sin_sustancia"]
        recetas_posibles        = calculator.verificar_recetas_alquimia(sustancias_dict)

        await interaction.followup.send(
            embed=build_alquimia_embed(
                comp_dict,
                sustancias_dict,
                componentes_sin_sust,
                recetas_posibles,
                errores,
            )
        )
