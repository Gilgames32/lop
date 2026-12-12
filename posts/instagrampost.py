import re
import requests
import json

from posts.post import Post, PostType
from util.metasniffer import MetaParser

class InstaPost(Post):
    _platform = "Instagram"
    _prefix = ""

    async def fetch(self):
        if self._fetched:
            return
        
        # TODO other instagram url patterns
        match = re.search(r"https://www\.instagram\.com/p/([^/]+)/", self._url)
        if not match:
            raise Exception("Invalid Instagram link")
        
        self._id = match.group(1)
        og_url = self._url.replace("www.instagram.com", "oginstagram.com")

        response = requests.get(og_url)
        response.raise_for_status()

        parser = MetaParser()
        parser.feed(response.text)

        self._author = parser.meta.get("twitter:creator").lstrip("@")

        dc_embed = json.loads(parser.meta.get("discord:component-embed", "{}"))["component"]
        dc_author = dc_embed["components"][0]
        dc_content = dc_embed["components"][2]["items"]

        self._author_icon = dc_author["accessory"]["media"]["url"]
        
        og_text = parser.meta.get("og:description")
        # remove stats
        og_text = re.sub(r"^.*\n\n", "", og_text)
        # remove hashtags
        og_text = re.sub(r"\n#.*$", "", og_text)
        self._text = og_text.strip()

        for item in dc_content:
            self._media.append(item["media"]["url"])
        self._type = PostType.IMAGE if len(self._media) == 1 else PostType.GALLERY

        await super().fetch()
        