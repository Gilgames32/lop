from html.parser import HTMLParser

class MetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self._in_script = None

    def handle_script(self, tag, attrs):
        attrs = dict(attrs)
        key = attrs.get("id")
        if key and key.startswith("discord:"):
            self._in_script = key
    
    def handle_meta(self, tag, attrs):
        attrs = dict(attrs)
        key = attrs.get("property") or attrs.get("name")
        content = attrs.get("content")

        if key and content is not None:
            self.meta[key] = content

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.handle_script(tag, attrs)
            return
        
        if tag == "meta":
            self.handle_meta(tag, attrs)
            return

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = None

    def handle_data(self, data):
        if self._in_script is not None:
            self.meta[self._in_script] = data