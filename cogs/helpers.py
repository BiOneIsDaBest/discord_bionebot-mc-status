import os
import discord
from datetime import datetime


LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0"))
ADMIN_ROLE_ID = int(os.getenv("ADMIN_ROLE_ID", "0"))

MC_ADDRESS = os.getenv("MC_ADDRESS")
SERVER_IP_TEXT = os.getenv("SERVER_IP_TEXT")
MODS_URL = os.getenv("MODS_URL")

CHANNEL_ID = int(os.getenv("STATUS_CHANNEL_ID", "0"))
SERVER_DIR = os.getenv("SERVER_DIR")
SERVER_START_SCRIPT = os.getenv("SERVER_START_SCRIPT")
SERVER_STOP_COMMAND = os.getenv("SERVER_STOP_COMMAND")


async def send_log(bot, message: str, color: discord.Color = discord.Color.blue()):
    """Gửi log vào channel log"""
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if log_channel:
        embed = discord.Embed(
            description=message,
            color=color,
            timestamp=datetime.now()
        )
        await log_channel.send(embed=embed)


def is_admin(member: discord.Member) -> bool:
    """Kiểm tra user có role admin không"""
    role = discord.utils.get(member.guild.roles, id=ADMIN_ROLE_ID)
    return role in member.roles
