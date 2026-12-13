import json
import browser_cookie3
from curl_cffi import requests

IMAGE_HEADERS = {
    "Accept": "image/png,image/jpeg,image/avif,image/webp,image/*,*/*;q=0.8"
}

class RedditHelper:
    def __init__(self):
        self.session = requests.Session(impersonate="firefox160")
        self.cookies = browser_cookie3.firefox(domain_name=".reddit.com")

    def get_json(self, url):
        response = self.session.get(url, cookies=self.cookies)
        response.raise_for_status()
        return response.json()
    
    def get_image(self, url):
        response = self.session.get(url, cookies=self.cookies, headers=IMAGE_HEADERS)
        if response.status_code != 200:
            raise Exception(f"[{response.status_code}] failed to get image from {url}")
        return response.content

    def get_subreddit_new_json(self, subreddit):
        url = f"https://oauth.reddit.com/r/{subreddit}/new/.json"
        return self.get_json(url)

    def get_subreddit_new_posts(self, subreddit):
        sub = self.get_subreddit_new_json(subreddit)
        feed = sub["data"]["children"]
        feed = list(map(lambda post: post["data"], feed))
        return feed

    def get_post_json(self, post_id):
        # limit comments to 1 (0 doesnt work) for performance
        url = f"https://oauth.reddit.com/comments/{post_id}/.json?limit=1"
        response = self.get_json(url)
        return response[0]["data"]["children"][0]["data"]

    def get_user_json(self, username):
        url = f"https://oauth.reddit.com/user/{username}/about.json"
        response = self.get_json(url)
        return response["data"]
    
reddit_helper = RedditHelper()