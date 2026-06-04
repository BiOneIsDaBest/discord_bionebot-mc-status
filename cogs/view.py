import discord
from discord.ext import commands


class ViewSelect(discord.ui.Select):
    """Dropdown chọn xem Avatar/Banner (Public hoặc Server)"""

    def __init__(self, target: discord.Member):
        self.target = target

        options = [
            discord.SelectOption(
                label="Avatar Public",
                description=f"Avatar mặc định (toàn cầu) của {target.display_name}",
                emoji="🌐",
                value="avatar_global"
            ),
            discord.SelectOption(
                label="Avatar Server",
                description=f"Avatar riêng trong server này của {target.display_name}",
                emoji="🏠",
                value="avatar_server"
            ),
            discord.SelectOption(
                label="Banner Public",
                description=f"Ảnh bìa mặc định (toàn cầu) của {target.display_name}",
                emoji="🎨",
                value="banner_global"
            ),
            discord.SelectOption(
                label="Banner Server",
                description=f"Ảnh bìa riêng trong server này của {target.display_name}",
                emoji="🏠",
                value="banner_server"
            ),
        ]

        super().__init__(
            placeholder="🔎 Chọn loại ảnh muốn xem...",
            options=options,
            min_values=1,
            max_values=1
        )

    def _make_embed(self, title: str, image_url: str, color: discord.Color) -> tuple[discord.Embed, discord.ui.View]:
        """Tạo embed + nút mở ảnh gốc"""
        embed = discord.Embed(title=title, color=color)
        embed.set_image(url=image_url)
        embed.set_footer(text=f"ID: {self.target.id}")

        view = discord.ui.View()
        view.add_item(discord.ui.Button(
            label="Mở ảnh gốc",
            style=discord.ButtonStyle.link,
            emoji="🔗",
            url=str(image_url)
        ))
        return embed, view

    def _get_color(self) -> discord.Color:
        if self.target.color != discord.Color.default():
            return self.target.color
        return discord.Color.blurple()

    async def callback(self, interaction: discord.Interaction):
        choice = self.values[0]
        name = self.target.display_name
        color = self._get_color()

        # ===== AVATAR PUBLIC (Global) =====
        if choice == "avatar_global":
            # User.avatar = avatar toàn cầu, default_avatar = avatar mặc định Discord
            user = await interaction.client.fetch_user(self.target.id)
            if user.avatar:
                url = user.avatar.replace(size=1024)
                embed, view = self._make_embed(
                    f"🌐 Avatar Public của {name}", str(url), color
                )
            else:
                url = user.default_avatar
                embed = discord.Embed(
                    title=f"🌐 Avatar Public của {name}",
                    description="Người dùng đang sử dụng avatar mặc định của Discord.",
                    color=color
                )
                embed.set_image(url=url)
                view = None

            await interaction.response.edit_message(embed=embed, view=view)

        # ===== AVATAR SERVER (Guild-specific) =====
        elif choice == "avatar_server":
            # Member.guild_avatar = avatar riêng cho server
            if self.target.guild_avatar:
                url = self.target.guild_avatar.replace(size=1024)
                embed, view = self._make_embed(
                    f"🏠 Avatar Server của {name}", str(url), color
                )
            else:
                embed = discord.Embed(
                    title=f"🏠 Avatar Server của {name}",
                    description="❌ Người dùng chưa đặt avatar riêng cho server này.\n"
                                "*(Đang sử dụng avatar public)*",
                    color=discord.Color.red()
                )
                embed.set_thumbnail(url=self.target.display_avatar.url)
                view = None

            await interaction.response.edit_message(embed=embed, view=view)

        # ===== BANNER PUBLIC (Global) =====
        elif choice == "banner_global":
            user = await interaction.client.fetch_user(self.target.id)
            if user.banner:
                url = user.banner.replace(size=2048)
                embed, view = self._make_embed(
                    f"🎨 Banner Public của {name}", str(url), color
                )
            else:
                embed = discord.Embed(
                    title=f"🎨 Banner Public của {name}",
                    description="❌ Người dùng chưa đặt ảnh bìa (banner).\n"
                                "*(Cần Nitro để sử dụng tính năng này)*",
                    color=discord.Color.red()
                )
                view = None

            await interaction.response.edit_message(embed=embed, view=view)

        # ===== BANNER SERVER (Guild-specific) =====
        elif choice == "banner_server":
            # Member.guild_banner (từ discord.py 2.4+) — chỉ có nếu server boost
            if hasattr(self.target, 'guild_banner') and self.target.guild_banner:
                url = self.target.guild_banner.replace(size=2048)
                embed, view = self._make_embed(
                    f"🏠 Banner Server của {name}", str(url), color
                )
            else:
                embed = discord.Embed(
                    title=f"🏠 Banner Server của {name}",
                    description="❌ Người dùng chưa đặt banner riêng cho server này.\n"
                                "*(Cần Nitro + Server có bật tính năng này)*",
                    color=discord.Color.red()
                )
                view = None

            await interaction.response.edit_message(embed=embed, view=view)


class ViewSelectView(discord.ui.View):
    """View chứa dropdown select"""

    def __init__(self, target: discord.Member):
        super().__init__(timeout=60)
        self.add_item(ViewSelect(target))

    async def on_timeout(self):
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
