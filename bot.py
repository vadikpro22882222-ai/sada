import discord
from discord.ext import commands
from discord import app_commands

TOKEN = "MTUxODYzNjM1MDU4NzQwODU0NQ.G60B9H.HcB1IjeGvIQOyGYv3MqnHpAH91-EGdJ6bDD1-Y"
VERIFIED_ROLE_ID = 1518632621335117956
GUILD_ID = 1518619214519468172

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Верификация",
        emoji="❤️",
        style=discord.ButtonStyle.danger,
        custom_id="verify_button"
    )
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        member = interaction.user

        role = guild.get_role(VERIFIED_ROLE_ID)
        if role is None:
            await interaction.response.send_message("❌ Роль не найдена. Сообщи администратору.", ephemeral=True)
            return

        if role in member.roles:
            await interaction.response.send_message("✔️ Ты уже верифицирован!", ephemeral=True)
            return

        try:
            await member.add_roles(role, reason="Верификация через кнопку")
            await interaction.response.send_message("✔️ Верификация пройдена! Добро пожаловать на сервер.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("❌ У бота нет прав добавить роль.", ephemeral=True)


@bot.event
async def on_ready():
    print(f"✅ Бот запущен: {bot.user}")
    bot.add_view(VerifyView())

    try:
        guild = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        synced = await bot.tree.sync(guild=guild)
        print(f"✅ Синхронизировано {len(synced)} команд")
    except Exception as e:
        print(f"❌ Ошибка синхронизации: {e}")


@bot.tree.command(name="verify_send", description="Отправить сообщение с кнопкой верификации")
@app_commands.checks.has_permissions(administrator=True)
async def verify_send(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔐 Верификация",
        description="Нажми на кнопку ❤️ ниже, чтобы получить доступ к серверу.",
        color=discord.Color.red()
    )
    embed.set_footer(text="Нажав кнопку, ты принимаешь правила сервера.")
    await interaction.channel.send(embed=embed, view=VerifyView())
    await interaction.response.send_message("✅ Сообщение отправлено!", ephemeral=True)


bot.run(TOKEN)
