import discord
from discord.ext import commands
from discord import app_commands

AUTHORIZED_USERS = [1146990393167200276, 1308108806361976872, 1041226459689267211]


class DevCog(commands.Cog):
    """Cog dành cho dev: sync slash commands, quản lý role"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(name="sync", description="Đồng bộ slash command (chỉ dev)")
    async def sync(self, ctx: commands.Context):
        """Đồng bộ slash commands với Discord"""
        if ctx.author.id not in AUTHORIZED_USERS:
            if ctx.interaction:
                await ctx.interaction.response.send_message(
                    "❌ Không có quyền sử dụng lệnh này!", ephemeral=True
                )
            else:
                await ctx.send("❌ Không có quyền sử dụng lệnh này!")
            return

        try:
            print("[SYNC] Bắt đầu đồng bộ...")

            if ctx.interaction:
                await ctx.interaction.response.defer(thinking=True, ephemeral=True)
                synced = await ctx.bot.tree.sync()
                await ctx.interaction.followup.send(
                    f"✅ Slash command synced ({len(synced)} lệnh)."
                )
            else:
                synced = await ctx.bot.tree.sync()
                await ctx.send(f"✅ Slash command synced ({len(synced)} lệnh).")

            print(f"[SYNC] Thành công: {len(synced)} lệnh")

        except Exception as e:
            print(f"[SYNC] Lỗi khi đồng bộ: {e}")
            try:
                if ctx.interaction:
                    await ctx.interaction.followup.send(f"❌ Lỗi khi sync: {e}")
                else:
                    await ctx.send(f"❌ Lỗi khi sync: {e}")
            except Exception as inner:
                print(f"[SYNC] Gửi lỗi cũng fail: {inner}")

    @app_commands.command(name="set_role", description="Gán hoặc gỡ role cho người dùng (chỉ dev)")
    @app_commands.describe(
        user="Người nhận hoặc bị gỡ role",
        role="Role cần cấp hoặc thu hồi",
        action="Chọn hành động: cấp hoặc thu hồi"
    )
    @app_commands.choices(action=[
        app_commands.Choice(name="Cấp role", value="add"),
        app_commands.Choice(name="Thu hồi role", value="remove")
    ])
    async def set_role(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        role: discord.Role,
        action: app_commands.Choice[str]
    ):
        """Gán hoặc thu hồi role cho người dùng"""
        if interaction.user.id not in AUTHORIZED_USERS:
            await interaction.response.send_message(
                "❌ Bạn không có quyền dùng lệnh này.", ephemeral=True
            )
            return

        try:
            if action.value == "add":
                await user.add_roles(role)
                await interaction.response.send_message(
                    f"✅ Đã **cấp** role {role.mention} cho {user.mention}",
                    ephemeral=True
                )
            else:
                await user.remove_roles(role)
                await interaction.response.send_message(
                    f"✅ Đã **thu hồi** role {role.mention} từ {user.mention}",
                    ephemeral=True
                )

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Bot không đủ quyền để thao tác với role này.", ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Lỗi: {e}", ephemeral=True
            )


async def setup(bot: commands.Bot):
    await bot.add_cog(DevCog(bot))
