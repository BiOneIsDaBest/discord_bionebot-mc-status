from discord.ext import commands


class CommandsCog(commands.Cog):
    """Cog chứa các lệnh user thông thường"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="mcstatus")
    async def manual_status(self, ctx: commands.Context):
        """Force refresh status ngay lập tức"""
        status_cog = self.bot.get_cog("StatusCog")
        if not status_cog:
            await ctx.send("❌ Status cog chưa được load!")
            return

        await ctx.send("🔄 Đang kiểm tra status...")
        await status_cog.update_status()
        await ctx.send("✅ Status đã được cập nhật!")


async def setup(bot: commands.Bot):
    await bot.add_cog(CommandsCog(bot))
