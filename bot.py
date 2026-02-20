"""
DropBot — entry point.

Initialises the Discord bot, loads all game data, registers slash commands
and connects to the gateway.

Environment variables (defined in .env):
    DISCORD_BOT_TOKEN  – bot token from the Discord Developer Portal.
    APPLICATION_ID     – application / client ID (required for sync).
"""

import os

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# Local modules
import commands.crafting as crafting_cmds
import commands.drops    as drops_cmds
import commands.help     as help_cmds
import commands.items    as items_cmds
import commands.recipes  as recipes_cmds
from calculators.drop_calculator import DropCalculator
from calculators.loader import load_alquimia, load_items, load_recetas, load_runas

load_dotenv()

TOKEN          = os.getenv("DISCORD_BOT_TOKEN")
APPLICATION_ID = os.getenv("APPLICATION_ID")

if not TOKEN:
    print("❌ DISCORD_BOT_TOKEN no encontrado. Configura el archivo .env.")
    raise SystemExit(1)


# ---------------------------------------------------------------------------
# Bot definition
# ---------------------------------------------------------------------------

class DropBot(commands.Bot):
    """
    Main bot class.

    Loads all CSV data on startup, constructs the shared :class:`DropCalculator`
    and registers every command module onto the slash-command tree.
    """

    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(
            command_prefix="!",
            intents=intents,
            application_id=APPLICATION_ID,
        )
        self.calculator = DropCalculator(
            items            = load_items(),
            runas            = load_runas(),
            recetas          = load_recetas(),
            recetas_alquimia = load_alquimia(),
        )

    async def setup_hook(self) -> None:
        """Register commands and sync the tree with Discord."""
        # Register all command modules
        drops_cmds.register(self.tree, self.calculator)
        items_cmds.register(self.tree, self.calculator)
        crafting_cmds.register(self.tree, self.calculator)
        recipes_cmds.register(self.tree, self.calculator)
        help_cmds.register(self.tree)

        try:
            synced = await self.tree.sync()
            print(f"✅ {len(synced)} comandos slash sincronizados.")
        except Exception as exc:
            print(f"❌ Error al sincronizar comandos: {exc}")

    async def on_ready(self) -> None:
        """Log a summary when the bot connects."""
        print(f"✅ Conectado como {self.user.name} (ID: {self.user.id})")
        print(f"📡 Servidores activos: {len(self.guilds)}")
        print("──────────────────────────────")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    bot = DropBot()
    try:
        bot.run(TOKEN)
    except discord.LoginFailure:
        print("❌ Token inválido. Verifica DISCORD_BOT_TOKEN en tu archivo .env.")
    except Exception as exc:
        print(f"❌ Error inesperado al iniciar el bot: {exc}")
