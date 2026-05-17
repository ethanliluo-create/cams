import math
import random
import re
import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, Button
from dotenv import load_dotenv
import os

load_dotenv()
TOKEN = os.getenv("TOKEN")

# ===== CONFIG =====
GUILD_ID = 1463054860550148271
INFRACTION_CHANNEL_ID = 1463054861431214163
PROMOTION_CHANNEL_ID = 1463054861431214163

# HR ROLE
HR_ROLE_ID = 1497420696043782334

# CUSTOM LOGO EMOJI
LOGO_EMOJI = "<:Logo:1497710871449964727>"

# EMBED COLORS
DEFAULT_COLOR = 0x25b6ff
INFRACTION_COLOR = 0xa63423
PROMOTION_COLOR = 0x63ab29
# ==================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="-", intents=intents)

# Giveaway storage
giveaways = {}

# Giveaway counter
giveaway_counter = 1


# =====================================================
# ROLE CHECK
# =====================================================

def has_hr_role(member: discord.Member):
    return any(role.id == HR_ROLE_ID for role in member.roles)


# =====================================================
# TIME FORMAT CHECK
# =====================================================

def valid_duration(duration):
    return re.match(r"^\d+(s|m|h|d|w)$", duration)


# =====================================================
# READY EVENT
# =====================================================

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync(guild=discord.Object(id=GUILD_ID))
        print(f"Synced {len(synced)} commands.")
    except Exception as e:
        print(e)

    print(f"Logged in as {bot.user}")


# =====================================================
# GIVEAWAY BUTTON
# =====================================================

class GiveawayView(View):
    def __init__(self, giveaway_id):
        super().__init__(timeout=None)
        self.giveaway_id = giveaway_id

    @discord.ui.button(
        label="Enter 🎉",
        style=discord.ButtonStyle.green,
        custom_id="giveaway_enter"
    )
    async def enter_button(
        self,
        interaction: discord.Interaction,
        button: Button
    ):

        giveaway = giveaways.get(self.giveaway_id)

        if not giveaway:
            return await interaction.response.send_message(
                "❌ This giveaway has already ended.",
                ephemeral=True
            )

        if interaction.user.id in giveaway["entries"]:
            return await interaction.response.send_message(
                "❌ You already entered this giveaway.",
                ephemeral=True
            )

        giveaway["entries"].append(interaction.user.id)

        await interaction.response.send_message(
            "✅ You entered the giveaway!",
            ephemeral=True
        )


# =====================================================
# INFRACTION COMMAND
# =====================================================

@bot.tree.command(
    name="infraction",
    description="Issue a staff infraction.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    user="The staff member being infracted",
    reason="Reason for the infraction",
    punishment="Punishment being issued",
    notes="Additional notes"
)
async def infraction(
    interaction: discord.Interaction,
    user: discord.Member,
    reason: str,
    punishment: str,
    notes: str
):

    embed = discord.Embed(
        description=(
            "# Infraction\n"
            "The following staff member has been infracted, if you feel this is unfair, please open a ticket.\n\n"
            f"**User** `-` {user.mention}\n"
            f"**Reason** `-` {reason}\n"
            f"**Punishment** `-` {punishment}\n"
            f"**Notes** `-` {notes}"
        ),
        color=INFRACTION_COLOR
    )

    embed.set_footer(
        text=f"Executed by: {interaction.user}",
        icon_url=interaction.user.display_avatar.url
    )

    channel = bot.get_channel(INFRACTION_CHANNEL_ID)

    await channel.send(
        content=user.mention,
        embed=embed
    )

    await interaction.response.send_message(
        "✅ Infraction successfully logged.",
        ephemeral=True
    )


# =====================================================
# TAX COMMAND
# =====================================================

@bot.tree.command(
    name="tax",
    description="Calculate Roblox tax.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    amount="Amount of Robux"
)
async def tax(
    interaction: discord.Interaction,
    amount: int
):

    needed = math.ceil(amount / 0.7)
    received = math.floor(amount * 0.7)

    embed = discord.Embed(
        description=(
            f"To receive `{amount:,}` Robux you will need to be paid `{needed:,}` Robux.\n\n"
            f"When being paid `{amount:,}` Robux you will receive `{received:,}` Robux."
        ),
        color=DEFAULT_COLOR
    )

    await interaction.response.send_message(embed=embed)


# =====================================================
# PROMOTION COMMAND
# =====================================================

@bot.tree.command(
    name="promotion",
    description="Log a staff promotion.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    user="The staff member being promoted",
    old_rank="Their previous rank",
    new_rank="Their new rank",
    reason="Reason for the promotion",
    notes="Additional notes"
)
async def promotion(
    interaction: discord.Interaction,
    user: discord.Member,
    old_rank: str,
    new_rank: str,
    reason: str,
    notes: str
):

    if not has_hr_role(interaction.user):
        return await interaction.response.send_message(
            "❌ You do not have the required permissions to execute this command.",
            ephemeral=True
        )

    embed = discord.Embed(
        description=(
            "# Promotion\n"
            "The following staff member has been promoted.\n\n"
            f"**User** `-` {user.mention}\n"
            f"**Old Rank** `-` {old_rank}\n"
            f"**New Rank** `-` {new_rank}\n"
            f"**Reason** `-` {reason}\n"
            f"**Notes** `-` {notes}"
        ),
        color=PROMOTION_COLOR
    )

    embed.set_footer(
        text=f"Executed by: {interaction.user}",
        icon_url=interaction.user.display_avatar.url
    )

    channel = bot.get_channel(PROMOTION_CHANNEL_ID)

    await channel.send(
        content=user.mention,
        embed=embed
    )

    await interaction.response.send_message(
        "✅ Promotion successfully logged.",
        ephemeral=True
    )


# =====================================================
# GIVEAWAY COMMAND
# =====================================================

@bot.tree.command(
    name="giveaway",
    description="Start a giveaway.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    prize="Prize for the giveaway",
    duration="Duration of the giveaway (1d, 1w, 1m etc)",
    winners="Amount of winners",
    requirements="Requirements to enter"
)
async def giveaway(
    interaction: discord.Interaction,
    prize: str,
    duration: str,
    winners: int,
    requirements: str
):

    global giveaway_counter

    if not has_hr_role(interaction.user):
        return await interaction.response.send_message(
            "❌ You do not have the required permissions to execute this command.",
            ephemeral=True
        )

    if not valid_duration(duration):
        return await interaction.response.send_message(
            "❌ Invalid duration format. Use formats like `1d`, `1w`, `1m`, `12h`.",
            ephemeral=True
        )

    current_id = giveaway_counter

    embed = discord.Embed(
        description=(
            f"-# Giveaway ID - {current_id}\n\n"
            "# Giveaway\n\n"
            f"**Prize** `-` {prize}\n"
            f"**Duration** `-` {duration}\n"
            f"**Winners** `-` {winners}\n"
            f"**Requirements** `-` {requirements}"
        ),
        color=DEFAULT_COLOR
    )

    message = await interaction.channel.send(
        embed=embed,
        view=GiveawayView(current_id)
    )

    giveaways[current_id] = {
        "message_id": message.id,
        "winners": winners,
        "entries": []
    }

    giveaway_counter += 1

    await interaction.response.send_message(
        f"✅ Giveaway created. Giveaway ID: `{current_id}`",
        ephemeral=True
    )


# =====================================================
# CLAIM GIVEAWAY COMMAND
# =====================================================

@bot.tree.command(
    name="claim",
    description="End a giveaway and pick winners.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    giveaway_id="Giveaway ID"
)
async def claim(
    interaction: discord.Interaction,
    giveaway_id: int
):

    if not has_hr_role(interaction.user):
        return await interaction.response.send_message(
            "❌ You do not have the required permissions to execute this command.",
            ephemeral=True
        )

    giveaway = giveaways.get(giveaway_id)

    if not giveaway:
        return await interaction.response.send_message(
            "❌ Giveaway not found.",
            ephemeral=True
        )

    entries = giveaway["entries"]
    winner_count = giveaway["winners"]

    if len(entries) == 0:
        return await interaction.response.send_message(
            "❌ No one entered the giveaway.",
            ephemeral=True
        )

    winners = random.sample(
        entries,
        min(winner_count, len(entries))
    )

    mentions = ", ".join(f"<@{user_id}>" for user_id in winners)

    message = await interaction.channel.fetch_message(
        giveaway["message_id"]
    )

    await message.reply(
        f"**Winner** `-` {mentions}"
    )

    del giveaways[giveaway_id]

    await interaction.response.send_message(
        "✅ Giveaway ended and claimed.",
        ephemeral=True
    )


# =====================================================
# REROLL COMMAND
# =====================================================

@bot.tree.command(
    name="reroll",
    description="Re-roll a giveaway.",
    guild=discord.Object(id=GUILD_ID)
)
@app_commands.describe(
    giveaway_id="Giveaway ID",
    reroll_winners="Amount of winners to reroll"
)
async def reroll(
    interaction: discord.Interaction,
    giveaway_id: int,
    reroll_winners: int
):

    if not has_hr_role(interaction.user):
        return await interaction.response.send_message(
            "❌ You do not have the required permissions to execute this command.",
            ephemeral=True
        )

    giveaway = giveaways.get(giveaway_id)

    if not giveaway:
        return await interaction.response.send_message(
            "❌ Giveaway not found.",
            ephemeral=True
        )

    original_winners = giveaway["winners"]

    if reroll_winners > original_winners:
        return await interaction.response.send_message(
            "❌ That does not match the original winner amount. Please reroll the same amount or lower.",
            ephemeral=True
        )

    entries = giveaway["entries"]

    if len(entries) == 0:
        return await interaction.response.send_message(
            "❌ No giveaway entries found.",
            ephemeral=True
        )

    winners = random.sample(
        entries,
        min(reroll_winners, len(entries))
    )

    mentions = ", ".join(f"<@{user_id}>" for user_id in winners)

    message = await interaction.channel.fetch_message(
        giveaway["message_id"]
    )

    await message.reply(
        f"Re-rolled, **Winner** `-` {mentions}"
    )

    await interaction.response.send_message(
        "✅ Giveaway rerolled.",
        ephemeral=True
    )


# =====================================================
# AD COMMAND
# =====================================================

@bot.command(name="ad")
async def ad(ctx):

    ad_message = f"""
# {LOGO_EMOJI} // Cams Commissions

> Design isn’t just about looks - it’s about identity and quality.
> At Cams Commissions, every design is built with **purpose, creativity, and detail** to match your vision.

## What we want:
> Experienced Designers
> Experienced High Ranks
> Members
> **YOU**

Got a vision? We’ve got the skill to make it real.
Let's get it started by you joining our Cam's Commissions today!

https://discord.gg/xbn3PmhH
"""

    await ctx.send(ad_message)


bot.run(TOKEN)