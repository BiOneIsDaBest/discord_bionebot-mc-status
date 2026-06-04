import discord
from discord.ext import tasks, commands
from mcstatus import JavaServer

from .helpers import (
    send_log, MC_ADDRESS, SERVER_IP_TEXT, MODS_URL, CHANNEL_ID
)


class ServerButtons(discord.ui.View):
    """Buttons hiển thị trên status panel"""

    def __init__(self):
        super().__init__(timeout=None)

        # ===== LINK BUTTON: DOWNLOAD MODS =====
        self.add_item(
            discord.ui.Button(
                label="Download Mods",
                style=discord.ButtonStyle.link,
                emoji="📦",
                url=MODS_URL
            )
        )

    @discord.ui.button(
        label="Copy Server IP",
        style=discord.ButtonStyle.success,
        emoji="📋"
    )
    async def copy_ip(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            f"🎮 **Minecraft Server IP**\n"
            f"```{SERVER_IP_TEXT}```\n"
            f"➡️ Click icon **Copy** để copy IP",
            ephemeral=True
        )


class StatusCog(commands.Cog):
    """Cog quản lý status panel & tracking players"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.server = JavaServer.lookup(MC_ADDRESS)
        self.status_message = None
        self.previous_players: set[str] = set()

    async def cog_load(self):
        """Bắt đầu loop khi cog được load"""
        self.update_status.start()

    async def cog_unload(self):
        """Dừng loop khi cog bị unload"""
        self.update_status.cancel()

    @tasks.loop(minutes=3)
    async def update_status(self):
        channel = self.bot.get_channel(CHANNEL_ID)
        if not channel:
            return

        try:
            status = self.server.status()

            # Track player changes
            current_players = set()
            if status.players.sample:
                current_players = {player.name for player in status.players.sample}

            # Detect joins
            joined = current_players - self.previous_players
            for player in joined:
                await send_log(
                    self.bot,
                    f"➕ **{player}** joined the server",
                    discord.Color.green()
                )

            # Detect leaves
            left = self.previous_players - current_players
            for player in left:
                await send_log(
                    self.bot,
                    f"➖ **{player}** left the server",
                    discord.Color.orange()
                )

            self.previous_players = current_players

            # Update embed
            embed = discord.Embed(
                title="🟢 Minecraft Server Online",
                color=discord.Color.green()
            )
            embed.add_field(
                name="👥 Players",
                value=f"{status.players.online} / {status.players.max}",
                inline=True
            )
            embed.add_field(
                name="🧱 Version",
                value=status.version.name,
                inline=True
            )
            embed.add_field(
                name="⏱ Ping",
                value=f"{round(status.latency)} ms",
                inline=True
            )
            embed.add_field(
                name="🌍 Server Address",
                value=f"`{SERVER_IP_TEXT}`",
                inline=False
            )

            # Hiển thị danh sách players nếu có
            if status.players.sample:
                player_list = "\n".join([f"• {p.name}" for p in status.players.sample[:10]])
                if status.players.online > 10:
                    player_list += f"\n*... and {status.players.online - 10} more*"
                embed.add_field(
                    name="🎮 Online Players",
                    value=player_list,
                    inline=False
                )

            embed.set_footer(text="Fabric 1.21.7 • Auto-updates every 5 minutes")

        except Exception as e:
            # Log error
            error_msg = str(e)
            if not hasattr(self, '_last_error') or self._last_error != error_msg:
                await send_log(
                    self.bot,
                    f"❌ **Server Connection Error**\n```{error_msg}```",
                    discord.Color.red()
                )
                self._last_error = error_msg

            embed = discord.Embed(
                title="🔴 Minecraft Server Offline",
                description="Server is currently offline or unreachable",
                color=discord.Color.red()
            )

            self.previous_players = set()

        # ===== AUTO-RECOVERY: TẠO LẠI NẾU BỊ XÓA =====
        try:
            if self.status_message is None:
                self.status_message = await channel.send(embed=embed, view=ServerButtons())
            else:
                await self.status_message.edit(embed=embed, view=ServerButtons())
        except (discord.NotFound, discord.HTTPException):
            self.status_message = await channel.send(embed=embed, view=ServerButtons())
            await send_log(
                self.bot,
                "⚠️ **Status panel was deleted and has been recreated**",
                discord.Color.orange()
            )

    @update_status.before_loop
    async def before_update_status(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    await bot.add_cog(StatusCog(bot))
