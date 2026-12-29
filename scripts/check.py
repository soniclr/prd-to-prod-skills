"""在本地核对项目技能、离线阅读链接和发布包。仅依赖 Python 标准库。"""
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

if __package__:
    from .package import DOCS, ROOT, package, require
else:
    from package import DOCS, ROOT, package, require


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("href", "src", "srcset") and value and not value.startswith("data:"):
                self.refs.append(value)


def check_pages():
    front = [ROOT / f"{name}{lang}.html" for name in ("README", "INSTALL", "CHANGELOG") for lang in ("", ".en")]
    pages = {f: Links(f) for f in [*front, ROOT / "ATTRIBUTION.html", *DOCS.rglob("*.html")]}
    for page, contents in pages.items():
        for ref in contents.refs:
            url = urlsplit(ref)
            if url.scheme in ("http", "https", "mailto", "tel"):
                continue
            dest = (page.parent / unquote(url.path)).resolve() if url.path else page
            event = f"{page.relative_to(ROOT)} → {ref}"
            require(not url.scheme and not url.netloc and dest.is_relative_to(ROOT) and dest.exists(), event)
            if url.fragment and dest in pages:
                require(unquote(url.fragment) in pages[dest].ids, event)
    return len(pages)


if __name__ == "__main__":
    skills, count = package()
    pages = check_pages()
    print(f"核对通过　{skills} 项技能，{count} 个压缩包，{pages} 个阅读页面")
