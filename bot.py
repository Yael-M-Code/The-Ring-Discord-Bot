import discord
import os
from dotenv import load_dotenv
from datetime import timedelta
from discord.ext import commands
from discord.ext import pages
import sqlite3
import asyncio
from datetime import datetime
import requests
from openrouter import OpenRouter
import random



# TO LAUNCH THE BOT INSIDE NEXT CONTAINER: cd the_ring... git pull  ls tmux (if nothing tmux new -s bot if something tmux attach -t bot) source venv/bin/activate && python3 bot.py finish by Ctrl+B and D
# git push GitHub (in order to have all the commit etc.. on github) git push origin main (in order to do git pull to update the nest container)
# To launch the bot in this terminal, first: source .venv/bin/activate after that everything is as normal

load_dotenv("token.env")
bot = discord.Bot(intents=discord.Intents.all())
token = os.getenv("TOKEN")
aiToken = os.getenv("AI-TOKEN")
conn = sqlite3.connect("database.db")
cursor = conn.cursor()
banlog = ""



# Command Part

@bot.slash_command(name ="presentation", description="Present who I am and what's my purpose")
async def presentation(ctx):
    embed = discord.Embed(title="This is my own presentation 🎤!", color=discord.Color.dark_gold())
    embed.add_field(name="Who am I", value="I'm a simple ring, and a new discord bot made with ❤️") 
    embed.add_field(name="My purpose", value="To be fair with you, the goal of this bot is only improving my python. I found it very fun to make and really increase my skill, thank u HackClub! 🤖")
    embed.add_field(name="Who made it", value="My creator is a 15 (almost 16) y/o teenager in France, after switching language every 2 weeks: he found peace in python by learning complex notion with easy syntax!")
    embed.add_field(name="By the way", value="If you want more infos on the bot, I recommend you to `/info bot`")
    embed.set_footer(text="If you are reading that, I hope you will pass a great day")
    await ctx.respond(embed=embed)

@bot.slash_command(name="ban_log", description="shows the log of banned people", default_member_permissions=discord.Permissions(ban_members=True))
@commands.has_permissions(ban_members=True)
async def ban_log(ctx: discord.ApplicationContext, per_page: int = 5):
    await ctx.defer()
    cursor.execute("SELECT * FROM banLog")
    rows = cursor.fetchall()
    headers = [col[0] for col in cursor.description]
    if not rows:
        await ctx.respond("No ban log found!")
        return
    formatted_rows = []
    for row in rows:
        entry = "\n".join(f"{col}: {val}" for col, val in zip(headers, row))
        formatted_rows.append(entry)
    page_texts = []
    for i in range(0, len(formatted_rows), per_page):
        chunk = "\n---\n".join(formatted_rows[i : i + per_page])
        page_texts.append(f"```\n{chunk}\n```")
    buttons = [
        pages.PaginatorButton("prev", label="Previous", style=discord.ButtonStyle.secondary),
        pages.PaginatorButton("page_indicator", style=discord.ButtonStyle.gray, disabled=True),
        pages.PaginatorButton("next", label="Next", style=discord.ButtonStyle.primary),
    ]

    paginator = pages.Paginator(
        pages=page_texts,
        use_default_buttons=False,
        custom_buttons=buttons,
        show_indicator=True,
    )
    await paginator.respond(ctx.interaction)


cursor.execute(
    "SELECT COALESCE(SUM(rust), 0), COALESCE(SUM(cpp), 0) FROM controverse"
)
rust_total, cpp_total = cursor.fetchone()

@bot.slash_command(name="controverse", description="A small, funny, question that need to be solved")
async def controverse(ctx):
    global rust_total
    global cpp_total
    await ctx.respond("_JUST GIVE THE NAME OF THE LANGUAGE PLS_. Should I rewrite the bot in **Rust** or **C++** ?")
    def check(m):
        return m.channel == ctx.channel and m.author == ctx.author

    try:
        reply = await bot.wait_for("message", check=check, timeout=30)
    except asyncio.TimeoutError:
        await ctx.followup.send("Too slow!")
        return

    choice = reply.content.strip().lower()
    if choice == "rust":
        rust_total += 1
        added = (1, 0)
    elif choice in ("c++", "cpp"):
        cpp_total += 1
        added = (0, 1)
    else:
        await ctx.followup.send("Say Rust or C++!. And re-launch the command")
        return

    cursor.execute(
        "INSERT INTO controverse (rust, cpp) VALUES (?, ?)", (added[0], added[1])
    )
    conn.commit()
    await ctx.followup.send(f"Saved! **Rust: {rust_total}**, **C++: {cpp_total}**")

cursor.execute(
    "SELECT * FROM banLog"
)


moderation = bot.create_group("moderation", "All commands to moderate your server")
@moderation.command(name="ban", description="Ban a member, THIS ACTION IS IMPORTANT", default_member_permissions=discord.Permissions(ban_members=True))
@commands.has_permissions(ban_members=True)
@discord.option("member", discord.Member, description="The person who will be banned", required=True)
@discord.option("reason", str, description="Explain why you want to ban this user", default="No reason given")
@discord.default_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, reason: str):
    await ctx.defer()
    await ctx.respond(f"🔍 I'm trying to ban *{member}* with this id: `{member.id}`...")
    await member.ban(reason=reason)
    cursor.execute(
        "INSERT INTO banLog (id, name, reason, moderator_name, moderator_id) VALUES (?, ?, ?, ?, ?)", (int(member.id), str(member), str(reason), str(ctx.author.name), int(ctx.author.id))
    )
    conn.commit()
    await ctx.respond(f"✅ All good, **{member}** is banned by *{ctx.author.name}*, because: {reason}")
    

@moderation.command(name="unban", description="Unban a member", default_member_permissions=discord.Permissions(ban_members=True))
@commands.has_permissions(ban_members=True)
@discord.option("member_id", str, description="The id of the account that need to be UNBAN", required=True,)
@discord.option("reason", str, description="Why you want to UNBAN?", default="No reason given")
@discord.default_permissions(ban_members=True) 
async def unban(ctx, member_id: str, reason: str):
    await ctx.defer()
    try: 
        user = discord.Object(id=int(member_id))
        await ctx.respond("🔍 Searching the user to unban...")
        await ctx.guild.unban(user, reason=reason)
        cursor.execute("DELETE FROM banLog WHERE id = ?", (int(member_id),))
        await ctx.respond(f"✅ All good, <@{member_id}> is unban by *{ctx.author.name}*, because: {reason}")
    except ValueError:
        await ctx.respond("❌ This is not a valid ID, it must only contain numbers. You can find the id with /ban_log")
    except discord.NotFound:
        await ctx.respond("❌ This user is not banned.")

@moderation.command(name="kick", description="kick the member out of the server", default_member_permissions=discord.Permissions(kick_members=True))
@commands.has_permissions(kick_members=True)
@discord.option("member", discord.Member, description="id of the member you want to kick", required=True)
@discord.option("reason", str, description="why you want to kick him?", default="No reason given")
@discord.default_permissions(kick_members=True)  
async def kick(ctx, member: discord.Member, reason: str):
    await ctx.respond(f"🔍 I'm trying to kick <@{member.id}>...")
    await member.kick(reason=reason)
    await ctx.respond(f"✅ All good, **{member}** has been kicked out by *{ctx.author.name}* because: *{reason}*")

@moderation.command(name="mute", description="mute someone in the chat", default_member_permissions=discord.Permissions(mute_members=True))
@commands.has_permissions(mute_members=True)
@discord.option("member", discord.Member, description="choose the member you want to mute", required=True)
@discord.option("time", int, description="what will be the duration of the mute (IN MINUTES)", required=True)
@discord.option("reason", str, description="why do you want to mute this member", default="No reason given")
@discord.default_permissions(moderate_members=True)
async def mute(ctx, member: discord.Member, time: int, reason: str):
    await ctx.respond(f"🔍 I'm trying to mute <@{member.id}>...")
    await member.timeout_for(timedelta(minutes=time), reason=reason)
    await ctx.respond(f"✅ All good, <@{member.id}> has been muted by *{ctx.author.name}* for **{time} minutes**, because: *{reason}*")

@moderation.command(name="unmute", description="unmute someone in the chat", default_member_permissions=discord.Permissions(mute_members=True))
@commands.has_permissions(mute_members=True)
@discord.option("member", discord.Member, description="choose the number you want to unmute", required=True)
@discord.option("reason", str, description="why do you want to unmute this member", default="No reason given")
@discord.default_permissions(moderate_members=True)
async def unmute(ctx, member: discord.Member, reason: str):
    await ctx.respond(f"🔍 I'm trying to unmute <@{member.id}>...")
    await member.remove_timeout()
    await ctx.respond(f"✅ All good, <@{member.id}> has been unmuted by *{ctx.author.name}*, because: *{reason}*")

@moderation.command(name="delete", description="delete x number of messages the actual channel", default_member_permissions=discord.Permissions(manage_messages=True))
@commands.has_permissions(manage_messages=True)
@discord.option("number", int, description="how many messages you want to delete")
@discord.default_permissions(manage_messages=True)
async def delete(ctx, number: int):
    await ctx.respond(f"🔍 I'm trying to clear this channel of {number} messages...")
    await ctx.channel.purge(limit=number+1)
    await ctx.respond(f"✅ All good, {number} messages has been deleted here <@{ctx.author.id}>", ephemeral=True)

info = bot.create_group("info", "All commands about finding info on everything")
@info.command(name="avatar", description="See the avatar of someone")
@discord.option("member", discord.Member, description="choose who you want to see the avatar, by default: YOU", required=False)
async def avatar(ctx, member: discord.Member):
    member = member or ctx.author
    embed = discord.Embed(color=member.color)
    embed.set_image(url=member.display_avatar.url)
    await ctx.respond(embed=embed)

@info.command(name="pong", description="Check the ping of the bot")
async def pong(ctx):
    ping = round(bot.latency * 1000)
    await ctx.respond(f"🧰 The ping is **{ping} ms**")

@info.command(name="server", description="Display some infos about the server you're in")
@discord.guild_only()
async def server(ctx):
    guild = ctx.guild
    bots = 0
    for i in guild.members:
        if i.bot == True:
            bots += 1
    humans = guild.member_count - bots
    embed = discord.Embed(title=f"Information about **{guild.name}** ", description=guild.description, color=discord.Color.dark_gold())
    owner: str
    if guild.owner:
        owner = guild.owner
    else:
        owner="Unknown"
    embed.add_field(name="Owner", value=owner, inline=True)
    embed.add_field(name="Created on", value=f"<t:{int(guild.created_at.timestamp())}:D>", inline=True) #I just learn that <t...:D> shows the date and time in the user own language format
    embed.add_field(name="ID", value=f"`{guild.id}`", inline=True)
    embed.add_field(name="Members", value=f"👨🏻‍🌾 Humans: {humans}, 🤖 Bots: {bots}")
    embed.add_field(name="Channels", value=f"💬 {len(guild.text_channels)} texts channel\n🔊 {len(guild.voice_channels)} voices channel", inline=True)

    if guild.icon :
        embed.set_thumbnail(url=guild.icon.url)
    await ctx.respond(embed=embed)

@info.command(name="user", description="Display some infos about a member")
@discord.option("member", discord.Member, description="Choose the source of the infos, by default YOU", required=False)
@discord.guild_only()
async def user(ctx, member: discord.Member):
    member = member or ctx.author
    roles = [role.mention for role in member.roles if role != ctx.guild.default_role]
    bot: str
    if member.bot:
        bot = "🤖 yes !"
    
    else:
        bot = "❌ No !"

    embed = discord.Embed(title=f"Infos about {member.display_name}", color=member.color)
    embed.add_field(name="ID", value=f"The value is {member.id}", inline=True)
    embed.add_field(name="Bot?", value=bot, inline=True)
    embed.add_field(name="Created", value=f"<t:{int(member.created_at.timestamp())}:D>", inline=False)
    embed.add_field(name="Join", value=f"<t:{int(member.joined_at.timestamp())}:D>", inline=True)
    embed.add_field(name="Highest role", value=member.top_role.mention, inline=True)
    embed.add_field(name=f"Roles ({len(roles)})", value=" ".join(roles)[:1024] if roles else "No roles", inline=False) #1024 is the maximum characters in an embed (thanks the doc haha)


    if member.timed_out:
        embed.add_field(name="Muted until...", value=f"<t:{int(member.communication_disabled_until.timestamp())}:R>", inline=False)
    embed.set_thumbnail(url=member.display_avatar.url)
    await ctx.respond(embed=embed)



@info.command(name="bot", description="Display almost all the information you want on the bot")
async def bots(ctx):
    global restart
    global rust_total
    global cpp_total
    global nbServer
    global ping
    global botAvatar
    r = requests.get(f"https://hackatime.hackclub.com/api/v1/users/Pouffffffff/project/Discord%20Bot").json()
    seconds = r.get("total_seconds") or r.get("data", {}).get("total_seconds")
    hour = round((seconds / 60) /60)
    language = r.get("languages") or r.get("data", {}).get("languages")
    languages= ", ".join(language) if isinstance(language, list) else ", ".join(language.keys())
    embed = discord.Embed(title="🤖 Bot Information & Stats", description="Here is almost all infos you can have on the bot", color=discord.Color.dark_gold())
    embed.add_field(
        name="⚔️ Rewrite Poll: Rust vs. C++",
        value=("Use `/controverse` to vote on which __language__ the bot should be *rewritten* in.\n" f"• **Rust:** `{rust_total}` votes\n" f"• **C++:** `{cpp_total}` votes\n" "*Not happy with the **__current score__**? Cast your vote with `/controverse`!*"),inline=False)
    embed.add_field(name="🤓 Nerd Stats", value=(f"• **Restarts** since launch: `{restart}`\n" f"• **Active** servers: `{nbServer}` \n" f"• My **ping**: `{ping} ms`"),inline=True,)
    embed.add_field(name="📊 Coming Soon", value="• *Next stat will appear here*", inline=True)
    url = "https://github.com/Yael-M-Code/My-discord-bot"
    embed.add_field(
    name="⚙️ Me",
    value=(
        "*More infos on me and how I was made:*\n"
        "• My **name** is: *The Ring Discord Bot*\n"
        f"• If you *wanna* see **the code**, just __check__ my own [github repo]({url})\n"
        f"• The __**total coding**__ time is `{hour} hours`. And the __**languages/tools**__ used are: `{languages}`"
    ),
    inline=False,
)
    embed.set_thumbnail(url=botAvatar)
    now_hour = datetime.now().strftime("%H:%M")
    embed.set_footer(text=f"Live stats • Updated on request from {now_hour}")
    await ctx.respond(embed=embed)

@info.command(name="ai", description="infos on the ai used for all the commands with")
async def ai(ctx):
    await ctx.defer()
    embed = discord.Embed(title="🤖 All infos about AI", description="On the actual AI used for the bot, from ai.hackclub.com", color = discord.Color.dark_gold())
    model = "GPT-4o"
    company = "OpenAI"
    name = "ChatGPT"
    embed.add_field(name="🪪 Identity Card", value=f"My name is {name} and I'm precisely {model} \n I was made by {company}. Btw thanks to `ai.hackclub.com` for giving free api key for almost all models for free (Hackclub verified account needed)")
    embed.add_field(name="📌 Where I am", value=f"I'm used in different command such as", inline=False)
    embed.add_field(name="`/joke` : ", value="I try my best to be funny, perhaps not everytime... lol.", inline=True)
    embed.add_field(name="`/ideas` : ", value="Help you to find ideas for anything you need.", inline=True)
    embed.add_field(name="`/sumarize` : ", value="Paste a paragraph or even more and let's the ai sumarize it for u", inline=True)
    await ctx.respond(embed=embed)
    
@bot.slash_command(name="summarize", description="Let's the ai sumarizes your text")
@discord.option("text", str, description="the text for the AI", required=True)
async def summarize(ctx, text: str):
    await ctx.defer()
    client = OpenRouter(api_key=aiToken, server_url="https://ai.hackclub.com/proxy/v1",)
    texts = text
    response = client.chat.send(
        model="openai/gpt-4o",
        messages=[
            {"role": "user", "content":f"summarize me this text: {texts}.this is the end of the text. if this doesn't respest any ToS or just the common sense, pls tell it to the user.try to be the more precise but still clearful possible"}
        ],
    )
    await ctx.respond(response.choices[0].message.content)


@bot.slash_command(name="ideas", description="Ask the ai to give you somes ideas about anything")
@discord.option("theme", str, description="what ideas do you need ?", required=True)
@discord.option("number", int, description="How many ideas do you want", required=True)
async def ideas(ctx, theme: str, number: int):
    await ctx.defer()
    client = OpenRouter(api_key=aiToken, server_url="https://ai.hackclub.com/proxy/v1",)
    themes = theme
    numbers = number
    small = numbers / 3
    big = (numbers / 3) * 2
    response = client.chat.send(
        model="openai/gpt-4o",
        messages=[
            {"role": "user", "content":f"give me {numbers} ideas about {themes}, if this doesn't respest any ToS or just the common sense, pls tell it to the user. Give {big} realistic ideas and {small} more extravagant"}
        ],
    )
    await ctx.respond(response.choices[0].message.content)


@bot.slash_command(name="hackatime-stats", description="display infos on the hackatime of someone")
@discord.option("user", discord.Member, description="shows ")
async def hackatimeStats(ctx, user: discord.Member):
    cursor.execute("SELECT discordID, discordName, hackatimeName FROM hackatime")
    discordID, discordNAME, hackatimeName = cursor.fetchone()
    r = requests.get(f"https://hackatime.hackclub.com/api/v1/users/{hackatimeName}/stats").json()
    time = r.get("data", {}).get("human_readable_total")
    start = r.get("data", {}).get("start")
    languages = r.get("data", {}).get("languages")
    lines = [f"{item['name']}: {item['text']} ({item['percent']}%)" for item in languages]
    language_text = "\n".join(lines)
    await ctx.respond(
        f"Here are the stats for <@{discordID}> or **{discordNAME}** under __Hackatime__ account `{hackatimeName}`:\n"
        f"Total: **{time}** (since *{start}*)\n\n"
        f"`{language_text}`")

@bot.slash_command(name="roll-dice", description="roll a dice with x number (defualt:8)")
@discord.option("number", int, description="how many number you want, default 8", required=False)
async def roll(ctx, number: int):
    numbers = number or 8
    dicedNumber = random.randint(1,numbers)
    await ctx.respond(f"🎲 The dice chooses: **{dicedNumber}**")

@bot.slash_command(name="hackatime", description="link your account with Hacktime")
@discord.option("name", str, description="put your hackatime username here", required=True)
async def hackatime(ctx, name:str):
    cursor.execute("SELECT * FROM hackatime")
    await ctx.respond(f"You are {ctx.author.name} or {ctx.author.id} registered under {name}")
    discordID = ctx.author.id
    discordNAME = ctx.author.name
    cursor.execute(
        "INSERT INTO hackatime (discordID, discordName, hackatimeName) VALUES (?, ?, ?)", (discordID, discordNAME, name)
    )
    conn.commit()

@bot.slash_command(name="joke", description="ask AI a joke")
@discord.option("theme", str, description="Add a theme for the joke", required=False)
async def joke(ctx, theme: str):
    await ctx.defer()
    client = OpenRouter(api_key=aiToken, server_url="https://ai.hackclub.com/proxy/v1",)
    themes = theme
    response = client.chat.send(
        model="openai/gpt-4o",
        messages=[
            {"role": "user", "content":f"tell me a joke, if this subject don't respect the ToS of discord of yours block it. If the next words isn't empty this is the theme: {themes}. And just say the joke, nothing else, so not the sentence before"}
        ],
    )
    await ctx.respond(response.choices[0].message.content)
    




#ticket part
nbTicket = 0
class CloseTicket0(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=None)
            @discord.ui.button(label="Close the ticket", style=discord.ButtonStyle.red)
            async def ticket(self, button, interaction):
                await interaction.response.send_message("Are you sure you want to close the ticket ?", view=CloseTicket1(), ephemeral=True)

class CloseTicket1(discord.ui.View):
                    def __init__(self):
                        super().__init__(timeout=None)
                    @discord.ui.button(label="Last Step", style=discord.ButtonStyle.red)
                    async def ticket(self, button, interaction):
                        await interaction.channel.delete()
        

class Reason(discord.ui.Modal):
    def __init__(self):
        super().__init__(title="Opening a ticket...")
        self.add_item(discord.ui.InputText(label="Why are you wanting to open a ticket ?"))
    async def callback(self, interaction):
        await interaction.response.defer(ephemeral=True)
        global nbTicket
        nbTicket += 1
        ticketChannel = await interaction.guild.create_text_channel(name=f"Ticket-{nbTicket}")
        await interaction.user.send(f"You opened a ticket because: *{self.children[0].value}*. If you want to close the ticket, go to the channel in the server (<#{ticketChannel.id}>)")
        await ticketChannel.send(f"<@{interaction.user.id}> created this ticket because: _**{self.children[0].value}**_, someone that can moderate ticket will help you soon, to close the ticket: `click the button`", view=CloseTicket0())
                

class TicketButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Open a ticket", style=discord.ButtonStyle.green, emoji="🧰")
    async def ticket(self, button, interaction):
        await interaction.response.send_modal(Reason())

@bot.slash_command(name="embed_ticket", description="ADMIN ONLY, ONLY for the ticket room", default_member_permissions=discord.Permissions(administrator=True))
@commands.has_permissions(administrator=True)
async def user(ctx):
    embed = discord.Embed(title="Create a ticket", color=discord.Color.dark_gold())
    await ctx.respond(view=TicketButton())







#EVENT PART

@bot.event
async def on_member_join(member):
    current_invites = await member.guild.invites()

    cursor.execute(
        "SELECT code, uses FROM invite WHERE guild_id = ?",
        (member.guild.id,),
    )
    previous_rows = cursor.fetchall()

    if previous_rows:
        old_uses_by_code = {code: uses for code, uses in previous_rows}
        used_invite = None

        for inv in current_invites:
            old_uses = old_uses_by_code.get(inv.code)
            if old_uses is not None and inv.uses > old_uses:
                used_invite = inv
                break

        if used_invite:
            print("Everything is good, the embed has been send (normally) in the channel")
        else:
            print(f"{member} has join, but there is something strange (Directly send a DM to the owner).")
    else:
        print(f"First time a member join: ({member}) : initialisation of the SQLite database.")

    rows_to_insert = [
        (
            member.guild.id,
            inv.code,
            inv.uses,
            inv.inviter.id if inv.inviter else None,
        )
        for inv in current_invites
    ]

    cursor.execute("DELETE FROM invite WHERE guild_id = ?", (member.guild.id,))
    cursor.executemany(
        "INSERT INTO invite (guild_id, code, uses, inviter_id) VALUES (?, ?, ?, ?)",
        rows_to_insert,
    )
    conn.commit()
    embed = discord.Embed(title="A plane just land 🛩️", description="You saw that, an embed !", color=member.color)
    embed.add_field(name="Welcommeee", value=f"Welcome here {member.mention}, thank you for coming to {member.guild}")
    embed.add_field(name="Infos on you invitation", value=f"You join with `https://discord.gg/{used_invite.code}`, it was **created** by __*{used_invite.inviter}*__, and was use **{used_invite.uses} times**")
    embed.set_thumbnail(url=member.display_avatar.url)
    await member.guild.system_channel.send(embed=embed)

restart = 0
nbServer = 0
ping = 0
botAvatar = ""
@bot.event
async def on_ready():
    global restart
    global ping
    global botAvatar
    global nbServer
    nbServer = len(bot.guilds)
    cursor.execute("SELECT restart FROM stats")
    row = cursor.fetchone()
    restart = row[0] if row and row[0] is not None else 0
    cursor.execute("SELECT server FROM stats")
    row = cursor.fetchone()
    cursor.execute("UPDATE stats SET server = ?", (nbServer,))
    ping = round(bot.latency * 1000)
    channel = bot.get_channel(1573272525234774126)
    print(f"Bot: 🟢 I'm ready and online with a latence of {ping} ms ")
    restart += 1
    cursor.execute("UPDATE stats SET restart = ?", (restart,))
    conn.commit()

# THe id of the server is ctx.guild.id, you have to add this id in the sql databse each time a member join AND when the bot launch: BUT ONLY IF IT ISN'T ACTUALLY IN THE DB

    botAvatar = bot.user.display_avatar.url
    await channel.send(f"This is my **{restart}** __restart__ and..")
    await channel.send(f"I'm __*ready*__ and __*online*__ with a latence of **{ping}** ms ")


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


bot.run(token)