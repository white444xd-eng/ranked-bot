import discord
from discord.ext import commands
import os

TOKEN = os.getenv("TOKEN")  # IMPORTANT for Render hosting

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

team1 = []
team2 = []
queue_message = None


@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")


@bot.command()
async def startqueue(ctx):
    global team1, team2, queue_message

    team1 = []
    team2 = []

    view = TeamSelectView()
    queue_message = await ctx.send(
        "**Queue Started!**\n\n"
        "Click a button to join a team.\n"
        "Team 1: 0/4\n"
        "Team 2: 0/4",
        view=view
    )


class TeamSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="TEAM 1 (0/4)", style=discord.ButtonStyle.primary)
    async def team1_button(self, interaction: discord.Interaction, button: discord.ui.Button):

        global team1, team2

        user = interaction.user

        if user in team1 or user in team2:
            await interaction.response.send_message("You already joined a team.", ephemeral=True)
            return

        if len(team1) >= 4:
            await interaction.response.send_message("TEAM 1 is full.", ephemeral=True)
            return

        team1.append(user)

        await interaction.response.send_message("You joined TEAM 1.", ephemeral=True)

        await update_message(interaction)
        await check_full(interaction.guild)


    @discord.ui.button(label="TEAM 2 (0/4)", style=discord.ButtonStyle.danger)
    async def team2_button(self, interaction: discord.Interaction, button: discord.ui.Button):

        global team1, team2

        user = interaction.user

        if user in team1 or user in team2:
            await interaction.response.send_message("You already joined a team.", ephemeral=True)
            return

        if len(team2) >= 4:
            await interaction.response.send_message("TEAM 2 is full.", ephemeral=True)
            return

        team2.append(user)

        await interaction.response.send_message("You joined TEAM 2.", ephemeral=True)

        await update_message(interaction)
        await check_full(interaction.guild)


async def update_message(interaction):
    content = (
        "**Queue Started!**\n\n"
        f"Click a button to join a team.\n"
        f"Team 1: {len(team1)}/4\n"
        f"Team 2: {len(team2)}/4"
    )

    await interaction.message.edit(content=content, view=TeamSelectView())


async def check_full(guild):
    if len(team1) == 4 and len(team2) == 4:

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False)
        }

        # Create TEAM 1 channel
        channel1 = await guild.create_text_channel("TEAM 1", overwrites=overwrites)
        for player in team1:
            await channel1.set_permissions(player, view_channel=True, send_messages=True)

        # Create TEAM 2 channel
        channel2 = await guild.create_text_channel("TEAM 2", overwrites=overwrites)
        for player in team2:
            await channel2.set_permissions(player, view_channel=True, send_messages=True)

        await channel1.send("Room created for TEAM 1! Good luck!")
        await channel2.send("Room created for TEAM 2! Good luck!")


bot.run(TOKEN)