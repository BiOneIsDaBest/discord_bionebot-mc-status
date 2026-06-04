import os
import asyncio

from dotenv import load_dotenv
from discord.ext import commands
import discord

# Load environment variables
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

# ===== SETUP =====
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"[MC BOT] Logged in as {bot.user}")

    log_channel_id = os.getenv("LOG_CHANNEL_ID")
    if log_channel_id:
        log_channel = bot.get_channel(int(log_channel_id))
        if log_channel:
            embed = discord.Embed(
                description="🤖 **Bot Started**\nMinecraft status bot is now online",
                color=discord.Color.green(),
            )
            await log_channel.send(embed=embed)


async def main():
    # Load all cogs from the cogs directory
    for cog in os.listdir("cogs"):
        if cog.endswith(".py") and not cog.startswith("_"):
            try:
                await bot.load_extension(f"cogs.{cog[:-3]}")
                print(f"[COG] Loaded {cog}")
            except Exception as e:
                print(f"[COG] Failed to load {cog}: {e}")

    if not TOKEN:
        print("❌ Lỗi: DISCORD_TOKEN không được tìm thấy trong file .env")
        exit(1)

    await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())