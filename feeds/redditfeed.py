from feeds.feed import Feed
from posts.redditpost import RedditPost
from util.loghelper import log
from util.reddithelper import reddit_helper

import json
import requests
import calendar
import re
import os

class RedditFeed(Feed):
    def __init__(self, url: str):
        self.subreddit = re.search(r"reddit\.com/r/([^/]+)/", url).group(1)
        url = f"https://oauth.reddit.com/r/{self.subreddit}/.json"
        super().__init__(url)

    def fetch_feed(self):
        self.feed = reddit_helper.get_subreddit_new_posts(self.subreddit)
        
    def fetch_new_entries(self, after: float, before: float):
        if not self.feed:
            self.fetch_feed()
        if not self.feed:
            return

        self.entries = filter(lambda entry: after < entry["created"] <= before, self.feed.entries)
        self.entries = sorted(self.entries, key=lambda entry: entry["created"])

        for entry in self.entries:
            log.info(f"New post at {entry['created']} - {entry['id']}")

    def get_posts(self) -> list[RedditPost]:
        return list(map(lambda entry: RedditPost("https://redd.it/" + entry["id"]), self.entries))

    def get_last_post_time(self) -> float:
        if not self.entries:
            return 0.0
        return self.entries[-1]["created"]