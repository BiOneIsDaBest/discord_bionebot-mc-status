import asyncio
import subprocess

import discord
from discord.ext import commands

from .helpers import (
    send_log, is_admin, ADMIN_ROLE_ID,
    SERVER_DIR, SERVER_START_SCRIPT, SERVER_STOP_COMMAND
)


class AdminCog(commands.Cog):
    """Cog chứa các lệnh admin: restart, panel, log"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ===== RESTART BUTTON (sử dụng trong status panel) =====
    # Restart button đã nằm trong status.py (ServerButtons)
    # Cog này chỉ chứa text commands

    @commands.command(name="mcpanel")
    async def recreate_panel(self, ctx: commands.Context):
        """Tạo lại status panel (chỉ admin)"""
        if not is_admin(ctx.author):
            await ctx.send("❌ Bạn không có quyền tạo lại panel!")
            return

        # Lấy StatusCog để truy cập status_message
        status_cog = self.bot.get_cog("StatusCog")
        if not status_cog:
            await ctx.send("❌ Status cog chưa được load!")
            return

        # Xóa message cũ nếu còn tồn tại
        if status_cog.status_message:
            try:
                await status_cog.status_message.delete()
            except Exception:
                pass

        # Reset và tạo mới
        status_cog.status_message = None
        await status_cog.update_status()
        await ctx.send("✅ Panel đã được tạo lại!", delete_after=5)

    @commands.command(name="mclog")
    async def check_log(self, ctx: commands.Context):
        """Kiểm tra log server (chỉ admin)"""
        if not is_admin(ctx.author):
            await ctx.send("❌ Bạn không có quyền xem log!")
            return

        try:
            log_file = f"{SERVER_DIR}/logs/latest.log"
            result = subprocess.run(
                f"tail -n 15 {log_file}",
                shell=True,
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0 and result.stdout:
                log_content = result.stdout[-1900:]
                await ctx.send(f"📜 **Server Log (15 dòng cuối):**\n```\n{log_content}\n```")
            else:
                await ctx.send("❌ Không thể đọc log file")
        except Exception as e:
            await ctx.send(f"❌ Lỗi: {str(e)}")

    @commands.command(name="mcrestart")
    async def restart_server(self, ctx: commands.Context):
        """Restart server qua command (chỉ admin)"""
        if not is_admin(ctx.author):
            await ctx.send("❌ Bạn không có quyền restart server!")
            return

        await ctx.send("🔄 Đang restart server... Vui lòng đợi ~30-60 giây")

        try:
            await send_log(
                self.bot,
                f"🔄 **Server Restart Initiated**\nRestarted by {ctx.author.mention}",
                discord.Color.orange()
            )

            # Stop server
            try:
                subprocess.run(
                    SERVER_STOP_COMMAND,
                    shell=True,
                    timeout=10,
                    stderr=subprocess.PIPE
                )
            except Exception:
                pass

            await asyncio.sleep(8)

            # Start server
            start_command = f"cd {SERVER_DIR} && screen -dmS minecraft bash {SERVER_START_SCRIPT}"
            subprocess.Popen(
                start_command,
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            await asyncio.sleep(3)

            await send_log(
                self.bot,
                "✅ **Server Restarted Successfully**\nServer is booting up...",
                discord.Color.green()
            )

            await ctx.send("✅ Server đã được restart! Đợi ~20-30 giây để server khởi động hoàn tất.")

        except Exception as e:
            await send_log(
                self.bot,
                f"❌ **Restart Failed**\n```{str(e)}```",
                discord.Color.red()
            )
            await ctx.send(f"❌ Lỗi khi restart server: {str(e)}")


async def setup(bot: commands.Bot):
    await bot.add_cog(AdminCog(bot))
