# 🦀 crab-cogs

This is an addon for [Red Discord Bot](https://github.com/Cog-Creators/Red-DiscordBot), with features that I developed for my own servers.

These require Red 3.5, which uses the newer Discord interaction features.

### Installation

To add one of these cogs to your instance of Red, send the following commands one by one (`[p]` is your prefix):
```
[p]load downloader
[p]repo add crab-cogs https://github.com/hollowstrawberry/crab-cogs
[p]cog install crab-cogs [cog name]
[p]load [cog name]
```

You may be prompted to respond with "I agree" after the second command.

# Utility cogs

These may prove the most useful to most people.

### 🎵 AudioSlash

Converts most commands from the builtin Audio cog into slash commands. The fun part is it will autocomplete YouTube search results as well as available playlists. It will also offer convenient options such as making `bumpplay` a setting of `/play` and offering shuffle with `/playlist play`.

![demonstration](https://i.imgur.com/EDJybmH.png)

### 🎶 AudioPlayer

Live audio player for the Audio cog with buttons for queue/pause/play/skip/rewind/previous/stop. Stays at the bottom of the chat for as long as there are people listening, and updates every 10 seconds. If you play music on Discord with your friends a lot you'll probably find this quite practical.

⚠️ Discord guidelines don't like when things update periodically without human input, even when it follows ratelimits, so use this at your own risk. It *should* be fine conceptually as it requires humans to be listening in voice chat, but I'm not sure.

![demonstration](https://i.imgur.com/xL2Q929.png)


### 😶 EmojiSteal

Lets users grab the image file of emotes and stickers sent by other people, and also lets moderators add them to the current server instantly. You can do this with a command or a context menu. Especially useful if you're on mobile as the Discord app doesn't let you copy emoji links or upload stickers. There's an additional command to upload your own stickers manually; animated stickers are annoying but there's a workaround explained in the cog.

![demonstration](https://i.imgur.com/Mj4jbGo.png)

### 🎌 EasyTranslate

A free, simple and unobtrusive translation cog with support for context menus and autocomplete. Choose your primary language with `/setmylanguage` then right click any message to find the Translate button. Alternatively use `/translate` to send a message in a different language.

![demonstration](https://i.imgur.com/zlc5BVJ.gif)

### 🔗 LinkFixer

Sends modified links to embed content from popular social media sites: Twitter, Reddit, TikTok, Instagram, Pixiv, Facebook. These "fixed" links ([fxtwitter](https://github.com/FxEmbed/FxEmbed), [vxreddit](https://github.com/dylanpdx/vxReddit), [facebed](https://github.com/facebed/facebed), etc.) have advantages such as allowing video or showing the full content instead of a snippet. Many people already use these regularly, but the cog is useful due to people that don't know them or can't be bothered to edit their links. Sometimes these embed providers stop working, so I do my best to keep the cog updated.

### 💵 EconomyTweaks

Converts several Economy cog commands into slash commands. Also adds a configurable bonus for the `[p]payday` command, which activates at a greater time interval.

# Game cogs

Interactive games for your users, with economy support. Only one game of each type may be active per channel, but it works in threads, and inactive games may be ended by any user. Chess and Checkers games persist after a bot restart.

### 🕹️ Minigames

Features **Connect 4** and **Tic-Tac-Toe**, which you can play against your friends or the bot itself. Configure payouts and let users bet against each other. The AI is simple and can be beaten with practice.

![demonstration](https://i.imgur.com/llfbOG6.png)

### 🎰 SimpleCasino

Features the following games:

* Texas Hold'em Poker for up to 8 players (fully functional, uses emojis to display cards)
* Blackjack (single player, multiple per channel)
* An improved Slot Machine with a quick animation and higher player returns (also adds a configurable free spin mechanic)

![demonstration](https://i.imgur.com/JatNXVy.gif)

### ♟️ SimpleChess

Play Chess against your friends or the bot itself. Configure payouts and let users bet against each other. You can also make your bots play together. Requires ImageMagick to be installed in the host machine. Uses [Sunfish](https://github.com/thomasahle/sunfish) as the chess engine/AI; the hardest setting has an ELO of around 1900, and the default setting is much lower, but still challenging for most players. The difficulty can be selected with the slash command.

![demonstration](https://i.imgur.com/6IleFWa.png)

### 🔴 SimpleCheckers

Play Checkers/Draughts against your friends or the bot itself. Configure payouts and let users bet against each other. You can also make your bots play together. The only variant available right now is English Draughts (also known as American Checkers). Note that capturing pieces is mandatory in the rules of this game. The checkers AI used here is a simple minimax algorithm, but it may still pose a challenge to many people.

![demonstration](https://i.imgur.com/bhhBB5d.png)

# AI cogs

### 🖼 GPTimage

Connects to OpenAI to generate images, with an `/imagine` slash command and a `Remix` app command. Requires an api key and ongoing monetary cost. Please check [the docs](https://developers.openai.com/api/docs/guides/image-generation#calculating-costs) for prices and use this cog with care. (As of writing, GPT Image 2 costs ~0.5 cents in low quality, and 16+ cents in high quality, slightly higher for image editing.) To manage this, the cog features a configurable hourly quota per user, with an option to add a VIP role and specific VIP users that can generate as much as they want. If you need more granular control, let me know and I may add it.

### 🚪 GPTwelcome

Uses AI to give a unique welcome message for each new user, according to their username and avatar. This may sound useless at first, but generic welcome messages are often ignored, and even something simple as saying something unique about someone may catch their attention. The prompt is customizable, you should read the default one first. Make sure your server has welcome messages enabled, as the bot replies to those. Uses either OpenAI or OpenRouter endpoints.

### 📎 ImageScanner

Lets you view AI image generation metadata (A1111/Forge, ComfyUI, SwarmUI). It can be accessed from a message's context menu. Additionally it can scan all images sent in specified channels and put a magnifying glass reaction button on AI images; the bot will DM the results to the users who use the magnifying glass.

# Other cogs

### 📜 Logs

Creates an interactive view which lets the bot owner open or save the bot's latest logs at that point in time. The view will dissapear after a while. Useful if you're not currently in a position to access the host machine.

### 🎤 VoiceLog

Logs users joining and leaving voicechat, inside the text chat embedded in the voicechat channel itself. Finally gives a use to those things.

![demonstration](https://i.imgur.com/CAzmA9R.png)

### 🛜 AudioReconnect

Restores the current audio track progress when the bot restarts (either manual or crash). It also reconnects to voice channels when the bot restarts even if there weren't any tracks currently playing, for user convenience.

This reuses Audio's persistqueue setting, which normally only preserves the queue and not the current track, and does not update in real time. The cost to keep the queues updated is insignificant (saves only the necessary changes every 5 seconds).

### 🗣 TTS

Plays text to speech in voice chat, intended as an accessibility feature. Detects the language automatically. The voice cannot be changed for now, but let me know if you need that feature. Briefly interrupts music and resumes where it paused at.

### ⛩️ Booru

Grab anime art from Gelbooru that match specific tags. Added buttons to inspect tags, grab another result, or edit your query. The slash command version features smart tag suggestions/autocompletion. This cog is kinda spammy.

**⚠️ Usage Warning:** This cog is allowed to display NSFW material in channels marked as NSFW.

![demonstration](https://i.imgur.com/GENZjuK.png)

### 🟫 Minecraft

A guild owner may associate a specific Minecraft server to their Discord server. Based on a cog from Dav-Cogs. This has 3 main features:

* Users can check server status and online players without needing to open the game.
* Admins can execute commands remotely.
* Users can whitelist themselves. Then, if they leave the Discord server, they will automatically be removed from the Minecraft server's whitelist.

### 🎲 Randomness

A couple fun hybrid commands involving random seeds, including:

* `donut` will give you a random dessert and keep track of your score. `donutset` will set a list of emojis to choose from, so you could technically alias this command as anything. [Some donut emojis here](https://imgur.com/a/9hW2RRf)  
* `rate` will give a unique rating from 1 to 10 to anything you ask. The bot won't change its mind!  
* `pp` will evaluate your pp size. You can't change it, just like real life.  

### 🖌️ Draw

A couple fun hybrid commands with image filters for you and your friends' avatars. Also includes an avatar command and an avatar context menu.

### ⏺ Autoreact

You can give a chance for the bot to copy someone else's reaction, making it seem more interactive in everyday conversations.

Another feature is for the bot owner to set regex patterns that will cause the bot to react with a specific emoji. You may be able to think of useful or funny uses for this.

**⚠️ Usage Warning:** Some regex patterns have the possibility of running infinitely, freezing the entire bot. Please research catastrophic backtracking. Only the bot owner can set regex patterns.

### 📢 GameAlert

Sends a configured message when a guild member starts playing a specific game or has been playing for some time. The purpose is to alert friends or just to be silly.


### 🔧 TypingFix

Lets all cogs work normally even if `bot is typing...` breaks on Discord's end. This has happened at least 3 times in 2026, which led to this cog's creation. This cog exists because, from a design perspective, a malfunctioning visual indicator should not stop command execution, particularly in core commands like `[p]cog update`. Ironically, if you're currently experiencing an outage that would need this cog, you'll need to use an eval, as `[p]cog install` depends on the typing indicator.

### 🎐 ImageLog

Logs and stores deleted images in a designated moderation channel. Useful for moderating servers with image boards or similar.

❌ Has been partially broken for a while because Discord changed how its cdn works.

**⚠️ Usage Warning:** Content saved by this method is NOT usable for reporting users to Discord. You also may be liable for keeping content that breaks Discord TOS.
