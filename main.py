import settings
import discord
from discord.ext import commands
import wavelink

logger = settings.logging.getLogger("bot")

class MusicBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)
        self._is_ready_logged = False

    async def setup_hook(self) -> None:
        for cog_file in settings.COGS_DIR.glob("*.py"):
            if cog_file.stem.startswith("_"):
                continue
            await self.load_extension(f"cogs.{cog_file.stem}")

        node = wavelink.Node(uri=settings.LAVALINK_URI, password=settings.LAVALINK_PASSWORD)
        await wavelink.Pool.connect(nodes=[node], client=self)
        logger.info("Connected to Lavalink node at %s", settings.LAVALINK_URI)


def run() -> None:
    bot = MusicBot()

    @bot.event
    async def on_ready() -> None:
        if bot._is_ready_logged:
            return
        bot._is_ready_logged = True
        logger.info("User: %s (ID: %s)", bot.user, bot.user.id if bot.user else "unknown")

    @bot.command()
    @commands.is_owner()
    async def load(ctx: commands.Context, cog: str) -> None:
        await bot.load_extension(f"cogs.{cog.lower()}")
        await ctx.send(f"Loaded {cog.lower()}")

    @bot.command()
    @commands.is_owner()
    async def unload(ctx: commands.Context, cog: str) -> None:
        await bot.unload_extension(f"cogs.{cog.lower()}")
        await ctx.send(f"Unloaded {cog.lower()}")

    @bot.command()
    @commands.is_owner()
    async def reload(ctx: commands.Context, cog: str) -> None:
        await bot.reload_extension(f"cogs.{cog.lower()}")
        await ctx.send(f"Reloaded {cog.lower()}")

    bot.run(settings.DISCORD_API_SECRET, root_logger=True)


if __name__ == '__main__':
    run()
