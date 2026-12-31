import re
import logging
import asyncio
import discord
from typing import Dict, List, Tuple, Iterable
from dataclasses import dataclass, field
from urllib.parse import parse_qsl, urlencode
from redbot.core import commands, app_commands, Config
from redbot.core.bot import Red
from redbot.core.utils.views import SimpleMenu

from .patterns import *

log = logging.getLogger("red.crab-cogs.linkfixer")

Span = Tuple[int, int]


@dataclass(frozen=True)
class Link:
    name: str
    pattern: re.Pattern
    sub: str
    translatable: bool = False
    keep_params: List[str] = field(default_factory=list)

    def fix(self, url: str) -> str:
        base, _, query = url.partition("?")
        fixed = self.pattern.sub(self.sub, base.rstrip("/"))
        params = [(k, v) for k, v in parse_qsl(query, keep_blank_values=True) if k in self.keep_params]
        return f"{fixed}?{urlencode(params)}" if params else fixed


# fmt: off
ALL_LINKS = [
    Link("fxtwitter",   TWITTER_RE,   r"https://fxtwitter.com/\g<tail>", translatable=True),
    Link("vxtwitter",   TWITTER_RE,   r"https://vxtwitter.com/\g<tail>", translatable=True),
    Link("fixupx",      TWITTER_RE,   r"https://fixupx.com/\g<tail>", translatable=True),
    Link("fixvx",       TWITTER_RE,   r"https://fixvx.com/\g<tail>", translatable=True),
    Link("oginstagram", INSTAGRAM_RE, r"https://oginstagram.com/\g<tail>", keep_params=INSTAGRAM_PARAMS),
    Link("vxinstagram", INSTAGRAM_RE, r"https://vxinstagram.com/\g<tail>", keep_params=INSTAGRAM_PARAMS),
    Link("kkinstagram", INSTAGRAM_RE, r"https://kkinstagram.com/\g<tail>", keep_params=INSTAGRAM_PARAMS),
    Link("facebed",     FACEBOOK_RE,  r"https://facebed.com/\g<tail>", keep_params=FACEBOOK_PARAMS),
    Link("facecot",     FACEBOOK_RE,  r"https://facecot.com/\g<tail>", keep_params=FACEBOOK_PARAMS),
    Link("vxreddit",    REDDIT_RE,    r"https://vxreddit.com/\g<tail>"),
    Link("redditez",    REDDIT_RE,    r"https://redditez.com/\g<tail>"),
    Link("phixiv",      PIXIV_RE,     r"https://phixiv.net/\g<tail>", keep_params=PIXIV_PARAMS),
    Link("ppxiv",       PIXIV_RE,     r"https://ppxiv.net/\g<tail>", keep_params=PIXIV_PARAMS),
    Link("viewthreads", THREADS_RE,   r"https://viewthreads.com/\g<tail>"),
    Link("tnktok",      TIKTOK_RE,    r"https://\g<pre>tnktok.com/\g<tail>"),
    Link("tiktokez",    TIKTOK_RE,    r"https://\g<pre>tiktokez.com/\g<tail>"),
    Link("vxbilibili",  BILIBILI_RE,  r"https://\g<pre>vxbilibili.com/\g<tail>", keep_params=BILIBILI_PARAMS),
    Link("vxb23",       B23_RE,       r"https://\g<pre>vxb23.tv/\g<tail>", keep_params=BILIBILI_PARAMS),
    Link("fixembed",    FIXEMBED_RE,  r"https://fixembed.app/embed?url=\g<0>"),
]
# fmt: on
DEFAULT_DISABLED_LINKS = [
    "vxtwitter",
    "fixvx",
    "fixupx",
    "kkinstagram",
    "vxinstagram",
    "facecot",
    "redditez",
    "tiktokez",
    "ppxiv",
]


def is_in_span(spans: List[Span], pos: int) -> bool:
    return any(start <= pos < end for start, end in spans)


def get_code_and_spoiler_spans(content: str) -> Tuple[List[Span], List[Span]]:
    """Returns lists of ```code blocks```/`code blocks` and ||spoiler blocks||"""
    code_spans = []
    spoiler_spans = []
    spoiler_start = None
    for m in BLOCK_OR_DELIMITER.finditer(content):
        token = m.group(0)
        if token == "||":
            if spoiler_start is None:
                spoiler_start = m.end()
            else:
                spoiler_spans.append((spoiler_start, m.start()))
                spoiler_start = None
        elif token.startswith("`"):
            code_spans.append((m.start(), m.end()))
    return code_spans, spoiler_spans


def fix_links(content: str, link_types: list[Link], language: str) -> str | None:
    code_spans, spoiler_spans = get_code_and_spoiler_spans(content)
    # stupid edge case
    # as of july 2026 in discord for android, an unclosed "||" can get closed by a codeblocked "||" even though a codeblocked "||" normally does not constitute a spoiler delimiter
    # but this whole thing is kinda pointless, as any spoilered url makes all embeds get spoilered
    spoiler_edge_case = any("||" in content[start:end] for start, end in code_spans)

    urls: Dict[str, bool] = {}
    for m in GENERIC_LINK.finditer(content):
        if is_in_span(code_spans, m.start()):
            continue
        spoiler = is_in_span(spoiler_spans, m.start()) or spoiler_edge_case
        urls[m.group(0)] = urls.get(m.group(0), False) or spoiler
    if not urls:
        return None

    out = []
    any_fixed = False
    for url, spoiler in urls.items():
        for fixer in link_types:
            if fixer.pattern.match(url):
                url = fixer.fix(url)
                if language and fixer.translatable:
                    url = f"{url}/{language}"
                any_fixed = True
                break
        spoiled_url = f"|| {url} ||"
        if spoiled_url in out and not spoiler:
            continue
        if url in out and spoiler:
            out.remove(url)
        if url not in out and spoiled_url not in out:
            out.append(spoiled_url if spoiler else url)

    return "\n".join(out) if any_fixed else None


class LinkFixer(commands.Cog):
    """Sends modified links to embed content from popular social media sites."""

    def __init__(self, bot: Red, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bot = bot
        self.config = Config.get_conf(self, identifier=44141349)
        self.config.register_guild(
            enabled=False,
            disabled_links=list(DEFAULT_DISABLED_LINKS),
            language=None,
            twitter_domain=None,
        )
        self.enabled_guilds: List[int] = []
        self.disabled_links: Dict[int, List[str]] = {}
        self.fix_tasks: Dict[int, asyncio.Task[discord.Message | None]] = {}

    async def cog_load(self):
        all_guilds = await self.config.all_guilds()
        for gid, config in all_guilds.items():
            if config.get("enabled", False):
                self.enabled_guilds.append(gid)
                self.disabled_links[gid] = config.get("disabled_links", DEFAULT_DISABLED_LINKS)

    async def red_delete_data_for_user(self, *args, **kwargs):
        """Nothing to delete"""

    @commands.Cog.listener()
    async def on_message_without_command(self, message: discord.Message):
        await self.get_fixed_message(message)

    async def custom_links(self, guild: discord.Guild) -> list[Link]:
        twitter = await self.config.guild(guild).twitter_domain()
        return [Link(twitter + " (custom)", TWITTER_RE, rf"https://{twitter}/\g<tail>", translatable=True)] if twitter else []

    async def get_fixed_message(self, message: discord.Message) -> discord.Message | None:
        """Share one fix between the listener and other cogs, regardless of call order."""
        if message.id not in self.fix_tasks:
            task = asyncio.create_task(self.fix_message(message))
            self.fix_tasks[message.id] = task
            task.add_done_callback(lambda _: self.bot.loop.call_later(60, self.fix_tasks.pop, message.id, None))
        return await asyncio.shield(self.fix_tasks[message.id])

    async def fix_message(self, message: discord.Message) -> discord.Message | None:
        if not message.guild or message.guild.id not in self.enabled_guilds or message.author == message.guild.me:
            return None
        assert isinstance(message.channel, discord.abc.GuildChannel)
        perms = message.channel.permissions_for(message.guild.me)
        if not perms.send_messages or not perms.embed_links:
            return None
        if not await self.is_valid_red_message(message):
            return None

        link_types = [link for link in ALL_LINKS if link.name not in self.disabled_links.get(message.guild.id, [])]
        link_types = await self.custom_links(message.guild) + link_types
        language = await self.config.guild(message.guild).language()
        fixed = fix_links(message.content, link_types, language)
        if not fixed:
            return None

        fixed = f"-# {message.author.mention} I fixed the links so the content embeds better.\n" + fixed
        fixed_message = await message.channel.send(fixed, allowed_mentions=discord.AllowedMentions.none())
        if perms.manage_messages:
            try:
                await message.edit(suppress=True)
            except discord.NotFound:
                pass
        return fixed_message

    @app_commands.command(name="fixlink", description="Send a fixed social media link with better embeds.")
    @app_commands.allowed_installs(guilds=True, users=True)
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.choices(
        language=[
            app_commands.Choice(name="Unchanged", value=""),
            app_commands.Choice(name="English", value="en"),
        ]
    )
    @app_commands.describe(
        link="One or more links to send as fixed embeds.",
        language="If the provider supports it, translate the contents of the embed.",
    )
    async def fix_links_command(self, inter: discord.Interaction, link: str, language: str = ""):
        disallowed_links = self.disabled_links.get(inter.guild.id, []) if inter.guild else DEFAULT_DISABLED_LINKS
        link_types = [link for link in ALL_LINKS if link.name not in disallowed_links]
        fixed = fix_links(link, link_types, language)
        if fixed:
            await inter.response.send_message(fixed, allowed_mentions=discord.AllowedMentions.none())
        elif GENERIC_LINK.search(link):
            await inter.response.send_message("The link(s) you provided are not supported, sorry!", ephemeral=True)
        else:
            await inter.response.send_message("You didn't provide a valid link!", ephemeral=True)

    async def is_valid_red_message(self, message: discord.Message) -> bool:
        return (
            isinstance(message.author, discord.Member)
            and await self.bot.allowed_by_whitelist_blacklist(message.author)
            and await self.bot.ignored_channel_or_guild(message)
            and not await self.bot.cog_disabled_in_guild(self, message.guild)
        )

    @commands.group(name="linkfixer", aliases=["embedfixer", "linkfix", "embedfix"], invoke_without_command=True)
    @commands.guild_only()
    @commands.admin_or_permissions(manage_guild=True)
    async def command_linkfixer(self, ctx: commands.Context):
        """Configure the LinkFixer cog."""
        await ctx.send_help()

    @command_linkfixer.command(name="list")
    async def command_linkfixer_list(self, ctx: commands.Context):
        """List all available links for the fixer."""
        assert ctx.guild
        disabled_links = await self.config.guild(ctx.guild).disabled_links()
        groups: Dict[re.Pattern, List[str]] = {}
        link_types = await self.custom_links(ctx.guild) + ALL_LINKS
        for link in link_types:
            status = "⛔" if link.name in disabled_links else "✅"
            groups.setdefault(link.pattern, []).append(f"`{status} {link.name}`")
        lines = [" " + " | ".join(group) for group in groups.values()]
        content = "-# (Links will be fixed with priority from first to last)\n>>> " + "\n".join(lines)
        await SimpleMenu([content]).start(ctx)

    @command_linkfixer.command(name="enable")
    async def command_linkfixer_enable(self, ctx: commands.Context, *link_names: str):
        """Enable LinkFixer in this server, or enable specific link fixes if any are given."""
        assert ctx.guild
        if link_names:
            return await self.toggle_links(ctx, link_names, enable=True)
        await self.config.guild(ctx.guild).enabled.set(True)
        if ctx.guild.id not in self.enabled_guilds:
            self.enabled_guilds.append(ctx.guild.id)
            self.disabled_links[ctx.guild.id] = await self.config.guild(ctx.guild).disabled_links()
        await ctx.reply(f"✅ LinkFixer enabled in {ctx.guild.name}")

    @command_linkfixer.command(name="disable")
    async def command_linkfixer_disable(self, ctx: commands.Context, *link_names: str):
        """Disable LinkFixer in this server, or disable specific link fixes if any are given."""
        assert ctx.guild
        if link_names:
            return await self.toggle_links(ctx, link_names, enable=False)
        await self.config.guild(ctx.guild).enabled.set(False)
        if ctx.guild.id in self.enabled_guilds:
            self.enabled_guilds.remove(ctx.guild.id)
        await ctx.reply(f"⛔ LinkFixer disabled in {ctx.guild.name}")

    async def toggle_links(self, ctx: commands.Context, link_names: Tuple[str, ...], enable: bool):
        assert ctx.guild
        if ctx.guild.id not in self.enabled_guilds:
            return await ctx.reply(f"⚠️ LinkFixer is not enabled in {ctx.guild.name}")
        names = {name.casefold() for name in link_names}
        all_links = {link.name for link in ALL_LINKS}
        if names == {"all"}:
            names = all_links
        disabled = set(await self.config.guild(ctx.guild).disabled_links())
        disabled = disabled - names if enable else disabled | names
        await self.save_links(ctx.guild, disabled)
        if invalid_links := names - all_links:
            await ctx.send("⚠️ Invalid options: " + ", ".join([f"`{link}`" for link in invalid_links]))
        else:
            await ctx.tick(message="Done")
        await self.command_linkfixer_list(ctx)

    async def save_links(self, guild: discord.Guild, disabled_links: Iterable[str]):
        new_value = [link.name for link in ALL_LINKS if link.name in disabled_links]
        await self.config.guild(guild).disabled_links.set(new_value)
        self.disabled_links[guild.id] = new_value

    @command_linkfixer.command(name="pick", aliases=["choose", "switch", "swap"])
    async def command_linkfixer_pick(self, ctx: commands.Context, *link_names: str):
        """Enable a link fix and disable all others for the same site."""
        assert ctx.guild
        if ctx.guild.id not in self.enabled_guilds:
            return await ctx.reply(f"⚠️ LinkFixer is not enabled in {ctx.guild.name}")
        names = {name.casefold() for name in link_names}
        targets = [link for link in ALL_LINKS if link.name in names]
        if not targets:
            return await ctx.reply("⚠️ No valid links were provided")
        disabled = set(await self.config.guild(ctx.guild).disabled_links())
        for target in targets:
            disabled |= {link.name for link in ALL_LINKS if link.pattern is target.pattern}
            disabled.discard(target.name)
        await self.save_links(ctx.guild, disabled)
        if invalid_links := names - {link.name for link in ALL_LINKS}:
            await ctx.send("⚠️ Invalid options: " + ", ".join([f"`{link}`" for link in invalid_links]))
        else:
            await ctx.tick(message="Done")
        await self.command_linkfixer_list(ctx)

    @command_linkfixer.command(name="twitter", aliases=["x"])
    async def command_linkfixer_twitter(self, ctx: commands.Context, domain: str = ""):
        """Set a custom domain for Twitter links, or omit it to reset."""
        domain = domain.strip("<>").lower().removeprefix("https://").rstrip("/")
        if domain and not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", domain):
            return await ctx.reply("⚠️ That's not a valid domain (example: `skibidix.com`)")
        await self.config.guild(ctx.guild).twitter_domain.set(domain or None)
        if domain:
            await ctx.reply(f"The custom twitter domain has been set to `{domain}`. Please test it to make sure it works.")
        else:
            await ctx.reply("The custom twitter domain has been removed.")

    @command_linkfixer.group(name="translate", aliases=["language", "english"], invoke_without_command=True)
    async def command_linkfixer_translate(self, ctx: commands.Context):
        """Controls automatic embed translations."""
        await ctx.send_help()

    @command_linkfixer_translate.command(name="enable", aliases=["english", "on", "yes", "true"])
    async def command_linkfixer_translate_enable(self, ctx: commands.Context):
        """Enables compatible links to be translated to English."""
        assert ctx.guild
        await self.config.guild(ctx.guild).language.set("en")
        await ctx.reply("✅ Compatible links will be translated to English (such as fxtwitter).")

    @command_linkfixer_translate.command(name="disable", aliases=["off", "no", "false"])
    async def command_linkfixer_translate_disable(self, ctx: commands.Context):
        """Disables compatible links from being translated to English."""
        assert ctx.guild
        await self.config.guild(ctx.guild).language.set(None)
        await ctx.reply("⛔ Embeds will not be translated.")
