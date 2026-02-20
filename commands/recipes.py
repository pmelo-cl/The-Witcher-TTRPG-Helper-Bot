"""
Discord slash commands for recipe browsing and lookup.
"""

import discord
from discord import app_commands

from calculators.drop_calculator import DropCalculator
from utils.embeds import build_receta_detalle_embed, build_recetas_embed


def register(tree: app_commands.CommandTree, calculator: DropCalculator) -> None:
    """
    Register recipe-related commands onto *tree*.

    Args:
        tree:       The bot's command tree.
        calculator: Shared :class:`DropCalculator` instance.
    """

    @tree.command(name="recetas", description="Busca recetas por nombre parcial (artesanía + alquimia).")
    @app_commands.describe(nombre="Texto a buscar dentro de los nombres de receta.")
    async def recetas_slash(interaction: discord.Interaction, nombre: str) -> None:
        """Search recipes by partial name match across both crafting and alchemy."""
        await interaction.response.defer()
        resultados = calculator.buscar_recetas_por_nombre(nombre)
        total = len(resultados["crafting"]) + len(resultados["alquimia"])
        if total == 0:
            await interaction.followup.send(f"❌ No se encontraron recetas que contengan **{nombre}**.")
            return
        await interaction.followup.send(embed=build_recetas_embed(nombre, resultados))

    @tree.command(name="receta", description="Muestra los detalles completos de una receta concreta.")
    @app_commands.describe(nombre="Nombre exacto de la receta.")
    async def receta_slash(interaction: discord.Interaction, nombre: str) -> None:
        """Display all details for a single recipe."""
        await interaction.response.defer()
        receta = calculator.buscar_receta_exacta(nombre)
        if receta is None:
            await interaction.followup.send(
                f"❌ No se encontró la receta **{nombre}**.\n"
                "> Usa `/recetas` para buscar por nombre parcial."
            )
            return
        await interaction.followup.send(embed=build_receta_detalle_embed(receta))
