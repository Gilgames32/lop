import re
import html

from util.reddithelper import reddit_helper
from posts.post import Post, PostType

class RedditPost(Post):
    _prefix = "u/"

    async def fetch(self):
        if self._fetched:
            return
        
        if self._url.startswith("https://www.reddit.com"):
            self._id = re.search(r"comments/([^/]+)/", self._url).group(1)
        elif self._url.startswith("https://redd.it"):
            self._id = re.search(r"redd\.it/(\w+)", self._url).group(1)
        else:
            raise ValueError(f"invalid reddit url: {self._url}")
        
        data = reddit_helper.get_post_json(self._id)

        # check parent
        if "crosspost_parent" in data:
            self._parent = data["crosspost_parent_list"][0]

        # author
        self._author = data["author"]
        if self._author != "[deleted]":
            author_data = reddit_helper.get_user_json(self._author)
            self._author_icon = author_data["icon_img"].split("?")[0] if "icon_img" in author_data else None
        
        # platform
        self._platform = (
            "Reddit"
            if data["subreddit_type"] == "user"
            else data["subreddit_name_prefixed"]
        )

        # title
        self._title = html.unescape(data["title"])

        # spoiler
        self._spoiler = data["spoiler"]

        # sensitive
        self._sensitive = data["over_18"]

        # epoch date
        self._date = data["created"]

        # type
        self._type = RedditPost.post_type(data)

        self._text = html.unescape(data["selftext"]) if data["selftext"] else None

        if self._type is PostType.IMAGE:
            self._media.append(data["url"])
            self._thumbnail = data["thumbnail"]
        
        elif self._type is PostType.GALLERY:
            gallery_data = data["gallery_data"]["items"]
            meta_data = data["media_metadata"]
            for i in gallery_data:
                media_id = i["media_id"]
                ext = meta_data[media_id]["m"].split("/")[-1]
                self._media.append(f"https://i.redd.it/{media_id}.{ext}")
            self._thumbnail = data["thumbnail"]

        elif self._type is PostType.VIDEO:
            video = data["media"]["reddit_video"]
            video_url = video["fallback_url"]

            # for audio we need to find the url that includes it
            if video["has_audio"]:
                sub = data["subreddit_name_prefixed"][2:]
                video_url = f"https://fxddit.com/v/{sub}/{self._id}"

            self._media.append(video_url)
            self._thumbnail = data["thumbnail"]

        elif self._type is PostType.POLL:
            self._text = html.unescape(data["selftext"].split("\n\n[View Poll]")[0])
            self._poll_options = [o.text for o in data["poll_data"]["options"]]

        elif self._type is PostType.TEXT:
            pass

        elif self._type is PostType.UNKNOWN:
            # likely a link post
            if "url" in data:
                self._text = data["url"] + "\n\n" + self._text

        if self._thumbnail == "nsfw" or self._thumbnail == "spoiler":
            self._thumbnail = "https://raw.githubusercontent.com/Gilgames32/lop/main/misc/nsfw.png"        

        self._fetched = True

    @staticmethod
    def post_type(data) -> PostType:
        if data.get("post_hint", "") == "image":
            return PostType.IMAGE
        elif data.get("is_gallery", False):
            return PostType.GALLERY
        elif data.get("is_video", False):
            return PostType.VIDEO
        elif data.get("poll_data", None) is not None:
            return PostType.POLL
        elif data.get("is_self", False):
            return PostType.TEXT
        else:
            return PostType.UNKNOWN
