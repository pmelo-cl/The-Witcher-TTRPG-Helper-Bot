"""
Discord slash command for the help menu.
"""

import discord
from discord import app_commands

from utils.embeds import build_ayuda_embed


def register(tree: app_commands.CommandTree) -> None:
    """
    Register the help command onto *tree*.

    Args:
        tree: The bot's command tree.
    """

    @tree.command(name="ayuda", description="Muestra el manual completo del bot.")
    async def ayuda_slash(interaction: discord.Interaction) -> None:
        """Send the full help embed (no deferred response needed)."""
        await interaction.response.send_message(embed=build_ayuda_embed())
