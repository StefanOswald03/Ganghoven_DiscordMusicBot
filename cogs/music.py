from __future__ import annotations

from typing import Optional

import discord
from discord.ext import commands
import wavelink

import settings


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.logger = settings.logging.getLogger("bot")
        self.text_channels: dict[int, int] = {}

    @commands.Cog.listener()
    async def on_wavelink_node_ready(self, payload: object) -> None:
        self.logger.info("Lavalink node is ready: %s", payload)

    @commands.Cog.listener()
    async def on_wavelink_track_start(self, payload: object) -> None:
        player = getattr(payload, "player", None)
        track = getattr(payload, "track", None)

        if not isinstance(player, wavelink.Player) or track is None:
            return

        channel_id = self.text_channels.get(player.guild.id)
        if channel_id is None:
            return

        channel = player.guild.get_channel(channel_id)
        if isinstance(channel, discord.TextChannel):
            await channel.send(f"Now playing: **{track.title}** by **{track.author}**")

    @commands.Cog.listener()
    async def on_wavelink_track_end(self, payload: object) -> None:
        player = getattr(payload, "player", None)
        if not isinstance(player, wavelink.Player):
            return

        if player.queue.is_empty:
            self.text_channels.pop(player.guild.id, None)
            await player.disconnect()
            return

        next_track = player.queue.get()
        await player.play(next_track)

    async def _ensure_player(self, ctx: commands.Context) -> Optional[wavelink.Player]:
        if not ctx.author.voice or not ctx.author.voice.channel:
            await ctx.send("You must be in a voice channel.")
            return None

        player = ctx.voice_client
        if player is None:
            player = await ctx.author.voice.channel.connect(cls=wavelink.Player)
        elif not isinstance(player, wavelink.Player):
            await ctx.send("Current voice connection is not a Lavalink player.")
            return None
        elif player.channel != ctx.author.voice.channel:
            await ctx.send("Join my voice channel first.")
            return None

        if not isinstance(ctx.channel, discord.TextChannel):
            await ctx.send("Music commands can only be used in text channels.")
            return None

        self.text_channels[player.guild.id] = ctx.channel.id
        return player

    @commands.command(aliases=["p"])
    async def play(self, ctx: commands.Context, *, query: str) -> None:
        player = await self._ensure_player(ctx)
        if player is None:
            return

        result = await wavelink.Playable.search(query)
        if not result:
            await ctx.send("No track found.")
            return

        if isinstance(result, wavelink.Playlist):
            for track in result.tracks:
                await player.queue.put_wait(track)

            if not player.playing:
                first_track = player.queue.get()
                await player.play(first_track)

            await ctx.send(
                f"Added playlist **{result.name}** with **{len(result.tracks)}** tracks to queue."
            )
            return

        track = result[0]
        if player.playing or player.paused:
            await player.queue.put_wait(track)
            await ctx.send(f"Queued: **{track.title}** by **{track.author}**")
            return

        await player.play(track)
        await ctx.send(f"Playing: **{track.title}** by **{track.author}**")

    @commands.command(aliases=["s"])
    async def skip(self, ctx: commands.Context) -> None:
        player = ctx.voice_client
        if not isinstance(player, wavelink.Player):
            await ctx.send("No active player.")
            return

        await player.skip()
        await ctx.send("Skipped current track.")

    @commands.command()
    async def pause(self, ctx: commands.Context) -> None:
        player = ctx.voice_client
        if not isinstance(player, wavelink.Player):
            await ctx.send("No active player.")
            return

        await player.pause(True)
        await ctx.send("Paused playback.")

    @commands.command()
    async def resume(self, ctx: commands.Context) -> None:
        player = ctx.voice_client
        if not isinstance(player, wavelink.Player):
            await ctx.send("No active player.")
            return

        await player.pause(False)
        await ctx.send("Resumed playback.")

    @commands.command()
    async def stop(self, ctx: commands.Context) -> None:
        player = ctx.voice_client
        if not isinstance(player, wavelink.Player):
            await ctx.send("No active player.")
            return

        player.queue.clear()
        await player.stop()
        await ctx.send("Stopped playback and cleared queue.")

    @commands.command(aliases=["dc"])
    async def disconnect(self, ctx: commands.Context) -> None:
        player = ctx.voice_client
        if not isinstance(player, wavelink.Player):
            await ctx.send("No active player.")
            return

        self.text_channels.pop(player.guild.id, None)
        player.queue.clear()
        await player.disconnect()
        await ctx.send("Disconnected from voice channel.")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Music(bot))
