import discord
import os
from dotenv import load_dotenv
from datetime import timedelta
from discord.ext import commands

load_dotenv("token.env")
bot = discord.Bot(intents=discord.Intents.all())
token = os.getenv("TOKEN")
banlog = {}



@bot.event

async def on_member_join(member):
    welcomeRoom = member.guild.system_channel
    embed = discord.Embed(title="A plane just land 🛩️", description="You saw that, an embed !", color=discord.Color.blurple())
    embed.add_field(name="Welcommeee", value=f"Welcome here {member.mention}, thank you for coming to {member.guild}")

    embed.set_thumbnail(url=member.display_avatar.url)
    await welcomeRoom.send(embed=embed)

@bot.event
async def on_ready():
    ping = round(bot.latency * 1000)
    channel = bot.get_channel(1573272525234774126)
    print(f"Bot: 🟢 I'm ready and online with a latence of {ping} ms ")
    await channel.send(f"I'm __*ready*__ and __*online*__ with a latence of **{ping} ms** ")


greetings = {"hi", "hii", "hai", "haii", "hello", "helloo", "hey", "heyy"}
how_are_you = {"how are you", "how are u", "how r u", "how u", "how r you"}
n_words = {"crap", "bloody", "arse", "ass", "shit", "bitch", "bastard", "piss", "bollocks", "fuck", "motherfucker", "cunt", "cock", "dick"}

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content.lower().strip(" !?.,")
    if content in greetings:
        await message.reply(f"Hi {message.author.mention} 👋")
    elif content in how_are_you:
        await message.reply("I'm doing great, thanks for asking! And you?")
    elif content in n_words:
        await message.delete()
        await message.author.send("it seems like you sad a word that you shouldn't said, it's ok for this time but if you continue a moderator will punish you...")
        await message.reply("This is really bad what you are doing, please stop")

# The best part, RUNNING THE BOT !!!
bot.run(token)