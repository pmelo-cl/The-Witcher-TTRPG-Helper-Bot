"""
Discord slash commands for item and component queries.
"""

import discord
from discord import app_commands

from calculators.drop_calculator import DropCalculator
from utils.embeds import build_componente_embed, build_sustancia_embed


def register(tree: app_commands.CommandTree, calculator: DropCalculator) -> None:
    """
    Register item-related commands onto *tree*.

    Args:
        tree:       The bot's command tree.
        calculator: Shared :class:`DropCalculator` instance.
    """

    @tree.command(name="sustancia", description="Lista los items que producen una sustancia de alquimia concreta.")
    @app_commands.describe(sustancia="Nombre de la sustancia (p.ej. Azogue, Vermis…)")
    async def sustancia_slash(interaction: discord.Interaction, sustancia: str) -> None:
        """Show all items that yield a specific alchemy substance."""
        await interaction.response.defer()
        resultados = calculator.buscar_por_sustancia(sustancia)
        if not resultados:
            await interaction.followup.send(f"❌ No se encontraron items con la sustancia **{sustancia}**.")
            return
        await interaction.followup.send(embed=build_sustancia_embed(sustancia, resultados))

    @tree.command(name="componente", description="Realiza una tirada de dados para un componente específico.")
    @app_commands.describe(
        componente="Nombre (o parte del nombre) del componente.",
        multiplicador="Multiplicador para las cantidades (por defecto: 1).",
    )
    async def componente_slash(
        interaction: discord.Interaction,
        componente: str,
        multiplicador: int = 1,
    ) -> None:
        """Roll drop quantities for a specific component."""
        await interaction.response.defer()
        if multiplicador <= 0:
            await interaction.followup.send("❌ El multiplicador debe ser un número positivo.")
            return
        resultado = calculator.buscar_componente(componente, multiplicador)
        if resultado["encontrados"] == 0:
            await interaction.followup.send(f"❌ No se encontró ningún item con el nombre **{componente}**.")
            return
        await interaction.followup.send(embed=build_componente_embed(componente, multiplicador, resultado))
