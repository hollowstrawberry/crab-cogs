import regex

GENERIC_LINK = regex.compile(r"(?<!<)(https?://[^\s|)>\]]+)")
BLOCK_OR_DELIMITER = regex.compile(r"```.*?```|`[^`]*?`|\\.|\|\|", regex.DOTALL)
TAIL = r"[^\s|)>\]]*[^\s|)>\].,;:!?]"
PART = r"[^\s/]+/"
NOT = r"(?<![<=])"
FLAGS = regex.IGNORECASE

TWITTER_RE = regex.compile(
    rf"{NOT}https?://(?:www\.|m\.|mobile\.)?(?:x|twitter)\.com/(?P<tail>(?:{PART})+status/{TAIL})",
    FLAGS,
)

INSTAGRAM_RE = regex.compile(
    rf"{NOT}https?://(?:www\.)?instagram\.com/(?P<tail>[^\s/]+/{TAIL})",
    FLAGS,
)

INSTAGRAM_PARAMS = ["img_index"]

FACEBOOK_RE = regex.compile(
    rf"{NOT}https?://(?:www\.|m\.)?facebook\.com/(?P<tail>{TAIL})",
    FLAGS,
)

FACEBOOK_PARAMS = ["fbid", "v", "story_fbid", "id", "comment_id", "reply_comment_id"]

REDDIT_RE = regex.compile(
    rf"{NOT}https?://(?:www\.|old\.|np\.)?reddit\.com/(?P<tail>r/{PART}{TAIL})",
    FLAGS,
)

PIXIV_RE = regex.compile(
    rf"{NOT}https?://(?:www\.)?pixiv\.net/(?P<tail>{TAIL})",
    FLAGS,
)

PIXIV_PARAMS = ["mode", "illust_id"]

THREADS_RE = regex.compile(
    rf"{NOT}https?://(?:www\.)?threads\.(?:net|com)/(?P<tail>@{PART}{TAIL})",
    FLAGS,
)

BILIBILI_RE = regex.compile(
    rf"{NOT}https?://(?P<pre>\w+\.)?bilibili\.com/(?P<tail>{TAIL})",
    FLAGS,
)

BILIBILI_PARAMS = ["p"]

B23_RE = regex.compile(
    rf"{NOT}https?://(?P<pre>\w+\.)?b23\.tv/(?P<tail>{TAIL})",
    FLAGS,
)

# mutually exclusive groups with the same name required switching from the re package to the regex package
TIKTOK_RE = regex.compile(
    "".join([
        NOT,
        r"https?://(?:",
        rf"(?P<pre>www\.)?tiktok\.com/(?P<tail>(?:[^\s/]+/[^\s/]+|t)/{TAIL})",
        rf"|(?P<pre>v[mt]\.)tiktok\.com/(?P<tail>{TAIL})",
        r")",
    ]),
    FLAGS,
)

FIXEMBED_RE = regex.compile(
    "".join([
        NOT,
        r"https?://(?:[\w-]+\.)?(?:",
        r"twitter\.com|x\.com|instagram\.com|reddit\.com|redd\.it",
        r"|threads\.(?:net|com)|pixiv\.net|bilibili\.com|b23\.tv|youtube\.com/post",
        r"|pinterest\.com/pin|pin\.it|tiktok\.com|sta\.sh",
        rf")/(?P<tail>{TAIL})",
    ]),
    FLAGS,
)
