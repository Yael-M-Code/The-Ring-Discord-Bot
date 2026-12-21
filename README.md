![Banner of the discord bot The Ring, we can see a semi dark gray at background, a pretty big text that take all the middle if the picture ("The Ring") and at the center a Ring](Picture/LogoBanneer.png)
# The Ring Discord bot

This is a small Discord bot using Python and Pycord library. The purpose of this project was to improve my python, it provides essentials moderation / informations commands

Here is the link to [use it](https://discord.com/oauth2/authorize?client_id=1573044252684849242&permissions=8&integration_type=0&scope=bot+applications.commands)

## Features

- Slash Commands: Every commands use `/` prefix, so you can enjoy the discord UI
- Moderation: (un)Mute, (un)Ban, kick nad even more...
- Server / User infos: Display avatar, roles, bot's ping, server statistics...
- Also there is cool event such as when someone join or the bot get online

## Commands

### `/moderation`
-`/moderation ban`: Ban someone and record this action in ban_log (check warning) <br>
-`/moderation unban`: Unban someone, you need his ID, for that check /ban_log <br>
-`/moderation mute`: Mute someone for x minutes <br>
-`/moderation unmute`: Unmute someone <br>
-`/moderation kick`: Remove a user from your server <br>
-`/moderation delete`: Delete the number of messages you choose (message for more than 2 weeks wouldn't delete) <br>

### `/info`
-`/info avatar`: Display the avatar of the person you choose (by default you) <br>
-`/info user`: Display some infos (likeID, creation date..) of the person you choose (by default you) <br>
-`/info pong`: Display bot's latency in ms <br>
-`/info server`: Display some infos about the server you're in (owner, creation date, ID....) <br>
-`/info bot` : Display cool informations about the bot (hackatime stats, github repo, number of server..) <br>


### Other
-`/presentation`: An embed about some cool infos of the bot <br>
-`/ban_log`: Shows the log of all users banned. <br>
-`/embed_ticket`: An admin command to start the ticket system <br>
-`/controverse`: A small, unuseful command for a question: Should I rewrite the bot in C++ or Rust (the data is store on a SQLite database) <br>

> [!WARNING]
> The command using banlog is been reset each time the bot crash.

> [!NOTE]
> The bot isn't host because I wait my HackClub verification in order to acces HackClub Nest. Or spend my point on a raspberry pi hihihi

If you want to try it yourself: install library from `requirements.txt`, also download and extract the code from the last release (V.1.0.0),  after that run bot.py with python3 bot.py (the bot should work like that locally) 

For more info I recommend you the doc I'm writing...

## Extra
Thank you to use my bot at least one time hehe, it was really fun to build (and faster than I thought). My Python level is really different since the beginning of this project. Also it helps me learn basic for every project (remind me git, readme, .env file...)
