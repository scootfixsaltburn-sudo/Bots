import discord
from discord import app_commands
import json
from datetime import datetime
import requests

# -------------------------- CONFIGURATION --------------------------
BOT_TOKEN = "CpSLP8j_btuQl-bnGrlFVnZk0nfALRNT"
intents = discord.Intents.default()
intents.message_content = True
bot = discord.Bot(intents=intents)  # Uses Discord's native slash commands (/)

# -------------------------- DATA STORAGE --------------------------
SETTINGS_FILE = "ro_school_settings.json"
def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "admin_id": "",
            "webhooks": {"timetable": "", "announcements": ""},
            "points_system": {"max_positive": 100, "max_negative": -50}
        }

def save_settings(data):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f, indent=2)

SETTINGS = load_settings()

# -------------------------- ADMIN ONLY CHECK --------------------------
def is_admin(user: discord.User):
    return str(user.id) == SETTINGS["1068962714451447938"]

# -------------------------- SLASH COMMANDS --------------------------
@bot.tree.command(name="ro-school")
async def ro_school(interaction: discord.Interaction):
    """Main Ro-School hub command"""
    await interaction.response.send_message("=== Ro-School Hub ===", ephemeral=True)

@bot.tree.command(name="admin_dashboard")
@app_commands.check(is_admin)
async def admin_dashboard(interaction: discord.Interaction):
    """Private admin dashboard (only you can access this)"""
    # Fetch current settings
    embed = discord.Embed(title="🔧 Ro-School Admin Dashboard", color=discord.Color.blurple())
    embed.add_field(name="📅 Last Updated", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=False)
    embed.add_field(name="🔔 Webhooks", value=f"Timetable: {SETTINGS['webhooks']['timetable'][:20]}...", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="update_webhook")
@app_commands.check(is_admin)
async def update_webhook(interaction: discord.Interaction, hook_type: str, url: str):
    """Update a webhook URL (admin-only)"""
    if hook_type not in SETTINGS["webhooks"]:
        await interaction.response.send_message("Invalid hook type!", ephemeral=True)
        return
    SETTINGS["webhooks"][hook_type] = url
    save_settings(SETTINGS)
    await interaction.response.send_message(f"✅ {hook_type} webhook updated!", ephemeral=True)

# -------------------------- RUN THE BOT --------------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.tree.sync()  # Sync slash commands with Discord
    print("Slash commands synced!")

bot.run(BOT_TOKEN)