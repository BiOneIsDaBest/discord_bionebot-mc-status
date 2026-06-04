import discord
from discord.ext import commands


class ViewSelect(discord.ui.Select):
    """Dropdown chọn xem Avatar hoặc Banner"""

    def __init__(self, target: discord.Member):
        self.target = target
        options = [
            discord.SelectOption(
                label="Avatar",
                description=f"Xem avatar của {target.display_name}",
                emoji="🖼️",
                value="avatar"
            ),
            discord.SelectOption(
                label="Ảnh bìa (Banner)",
                description=f"Xem banner của {target.display_name}",
                emoji="🎨",
                value="banner"
            ),
        ]
        super().__init__(
            placeholder="🔎 Chọn loại ảnh muốn xem...",
            options=options,
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):
        choice = self.values[0]

        if choice == "avatar":
            avatar_url = self.target.display_avatar.replace(size=1024)
            embed = discord.Embed(
                title=f"🖼️ Avatar của {self.target.display_name}",
                color=self.target.color if self.target.color != discord.Color.default() else discord.Color.blurple()
            )
            embed.set_image(url=avatar_url)
            embed.set_footer(text=f"ID: {self.target.id}")

            # Nút tải ảnh
            view = discord.ui.View()
            view.add_item(discord.ui.Button(
                label="Mở ảnh gốc",
                style=discord.ButtonStyle.link,
                emoji="🔗",
                url=str(avatar_url)
            ))

            await interaction.response.edit_message(embed=embed, view=view)

        elif choice == "banner":
            # Cần fetch user để lấy banner (member object không có sẵn)
            user = await interaction.client.fetch_user(self.target.id)

            if user.banner:
                banner_url = user.banner.replace(size=2048)
                embed = discord.Embed(
                    title=f"🎨 Banner của {self.target.display_name}",
                    color=self.target.color if self.target.color != discord.Color.default() else discord.Color.blurple()
                )
                embed.set_image(url=banner_url)
                embed.set_footer(text=f"ID: {self.target.id}")

                view = discord.ui.View()
                view.add_item(discord.ui.Button(
                    label="Mở ảnh gốc",
                    style=discord.ButtonStyle.link,
                    emoji="🔗",
                    url=str(banner_url)
                ))

                await interaction.response.edit_message(embed=embed, view=view)
            else:
                embed = discord.Embed(
                    title=f"🎨 Banner của {self.target.display_name}",
                    description="❌ Người dùng này chưa đặt ảnh bìa (banner).",
                    color=discord.Color.red()
                )
                await interaction.response.edit_message(embed=embed, view=None)


class ViewSelectView(discord.ui.View):
    """View chứa dropdown select"""

    def __init__(self, target: discord.Member):
        super().__init__(timeout=60)
        self.add_item(ViewSelect(target))

    async def on_timeout(self):
        # Disable tất cả items khi timeout
        for item in self.children:
            item.disabled = True


class ViewCog(commands.Cog):
    """Cog xem avatar và banner của người dùng"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="view")
    async def view_profile(self, ctx: commands.Context, member: discord.Member = None):
        """Xem avatar hoặc banner của người được mention"""
        if member is None:
            member = ctx.author

        embed = discord.Embed(
            title=f"👤 Xem thông tin của {member.display_name}",
            description="Chọn loại ảnh bạn muốn xem từ menu bên dưới:",
            color=member.color if member.color != discord.Color.default() else discord.Color.blurple()
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        view = ViewSelectView(member)
        await ctx.send(embed=embed, view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(ViewCog(bot))
