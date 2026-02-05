import discord
from discord.ext import tasks, commands
from mcstatus import JavaServer

TOKEN = ""
CHANNEL_ID = 1468218894333251617

MC_ADDRESS = ""   # local VPS
SERVER_IP_TEXT = ""
MODS_URL = ""

# ===== SETUP =====
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

server = JavaServer.lookup(MC_ADDRESS)
status_message = None


# ===== BUTTON VIEW =====
class ServerButtons(discord.ui.View):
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

# ===== BOT READY =====
@bot.event
async def on_ready():
    print(f"[MC BOT] Logged in as {bot.user}")
    update_status.start()


# ===== STATUS LOOP =====
@tasks.loop(minutes=5)
async def update_status():
    global status_message
    channel = bot.get_channel(CHANNEL_ID)

    try:
        status = server.status()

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
        embed.set_footer(text="Fabric 1.21.7")

    except Exception:
        embed = discord.Embed(
            title="🔴 Minecraft Server Offline",
            description="Server is currently offline",
            color=discord.Color.red()
        )

    if status_message is None:
        status_message = await channel.send(
            embed=embed,
            view=ServerButtons()
        )
    else:
        await status_message.edit(
            embed=embed,
            view=ServerButtons()
        )


# ===== RUN =====
bot.run(TOKEN)