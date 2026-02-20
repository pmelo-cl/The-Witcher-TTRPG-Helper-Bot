"""
Discord slash commands related to enemy drops and location loot.
"""

import discord
from discord import app_commands

from calculators.drop_calculator import DropCalculator
from utils.embeds import build_drops_embed, build_enemigos_embed
from utils.text import parsear_enemigos_texto


def register(tree: app_commands.CommandTree, calculator: DropCalculator) -> None:
    """
    Register drop-related commands onto *tree*.

    Args:
        tree:       The bot's command tree.
        calculator: Shared :class:`DropCalculator` instance.
    """

    @tree.command(name="drops", description="Calcula los drops de uno o varios enemigos/ubicaciones.")
    @app_commands.describe(enemigos="Formato: 'Enemigo:multiplicador, Enemigo2:multiplicador' — el multiplicador es opcional.")
    async def drops_slash(interaction: discord.Interaction, enemigos: str) -> None:
        """Roll loot for one or more enemies with optional multipliers."""
        await interaction.response.defer()
        try:
            enemigos_dict = parsear_enemigos_texto(enemigos)
        except ValueError as exc:
            await interaction.followup.send(f"❌ {exc}\n> Formato correcto: `Nekker:2, Dragón:1, Comprado`")
            return

        resultados = [
            calculator.buscar_drops(enemigo, mult)
            for enemigo, mult in enemigos_dict.items()
        ]
        await interaction.followup.send(embed=build_drops_embed(resultados))

    @tree.command(name="enemigos", description="Lista todos los enemigos y ubicaciones disponibles.")
    async def enemigos_slash(interaction: discord.Interaction) -> None:
        """Show all registered enemy/location names."""
        await interaction.response.defer()
        enemigos = calculator.listar_enemigos()
        if not enemigos:
            await interaction.followup.send("❌ No se encontraron enemigos registrados.")
            return
        await interaction.followup.send(embed=build_enemigos_embed(enemigos))
