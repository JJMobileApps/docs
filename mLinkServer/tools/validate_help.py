"""Check help parity and local references with Python's standard library.

Run: python mLinkServer/tools/validate_help.py
This checks structure and technical examples. Translation wording still needs
editorial review when content is changed.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1] / "help"
LANGUAGES = ("en", "ko", "ja", "zh-Hans", "zh-Hant", "es", "pt-BR", "fr", "de", "ru", "id", "hi")
TOPICS = ("index.html", "main-screen.html", "add-link-screen.html", "web-admin-screen.html", "app-remote-management.html", "external-app-connection.html")
CONTENT_TAGS = {"section", "article", "h1", "h2", "h3", "p", "ul", "ol", "li", "figure", "figcaption"}


class HelpPage(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.language = None
        self.main = False
        self.skipped = 0
        self.events = []
        self.code = []
        self.code_buffer = None
        self.numbers = {"flow-num": [], "step-num": []}
        self.number_class = None
        self.images = []
        self.links = []
        self.references = []
        self.ids = []
        self.content_ids = []
        self.summary_links = []
        self.summary_labels = []
        self.summary_buffer = None
        self.heading_labels = []
        self.heading_buffer = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.language = attrs.get("lang")
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                self.references.append(attrs[key])
        if tag == "main":
            self.main = True
        if not self.main:
            return
        if tag in ("header", "nav"):
            self.skipped += 1
        if self.skipped:
            return
        if tag in CONTENT_TAGS:
            self.events.append(("start", tag))
        if "data-help-id" in attrs:
            self.content_ids.append(attrs["data-help-id"])
        if tag == "code":
            self.code_buffer = []
        if tag == "h3":
            self.heading_buffer = []
        classes = attrs.get("class", "").split()
        for key in self.numbers:
            if key in classes:
                self.number_class = key
        if tag == "img":
            if not attrs.get("alt", "").strip():
                raise ValueError(f"{self.path}: image has no alternative text")
            self.images.append(Path(attrs["src"]).name)
        if tag == "a":
            link = attrs.get("href", "")
            localized_image = f"../img/{self.path.parent.name}/"
            self.links.append(link.replace(localized_image, "../img/{language}/", 1))
            if "flow-item" in classes:
                self.summary_links.append(attrs.get("href"))
                self.summary_buffer = []

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("header", "nav") and self.skipped:
            self.skipped -= 1
            return
        if not self.main or self.skipped:
            return
        if tag in CONTENT_TAGS:
            self.events.append(("end", tag))
        if tag == "code" and self.code_buffer is not None:
            self.code.append("".join(self.code_buffer).strip())
            self.code_buffer = None
        if tag == "h3" and self.heading_buffer is not None:
            self.heading_labels.append(" ".join("".join(self.heading_buffer).split()))
            self.heading_buffer = None
        if tag == "a" and self.summary_buffer is not None:
            self.summary_labels.append(" ".join("".join(self.summary_buffer).split()))
            self.summary_buffer = None
        if tag in ("span", "div"):
            self.number_class = None
        if tag == "main":
            self.main = False

    def handle_data(self, data):
        if self.code_buffer is not None:
            self.code_buffer.append(data)
        if self.number_class and data.strip():
            self.numbers[self.number_class].append(data.strip())
        if self.summary_buffer is not None and self.number_class != "flow-num":
            self.summary_buffer.append(data)
        if self.heading_buffer is not None:
            self.heading_buffer.append(data)


def main():
    errors = []
    pages = {}
    for locale in LANGUAGES:
        folder = ROOT / locale
        if {p.name for p in folder.glob("*.html")} != set(TOPICS):
            errors.append(f"{locale}: topic list differs")
        for topic in TOPICS:
            path = folder / topic
            if not path.exists():
                errors.append(f"Missing page: {path}")
                continue
            pages[path] = HelpPage(path)
    for path, page in pages.items():
        label = str(path.relative_to(ROOT))
        if page.language != path.parent.name:
            errors.append(f"{label}: incorrect document language")
        if len(page.ids) != len(set(page.ids)):
            errors.append(f"{label}: duplicate anchor IDs")
        if len(page.content_ids) != len(set(page.content_ids)):
            errors.append(f"{label}: duplicate content IDs")
        source = pages[ROOT / "en" / path.name]
        for name in ("events", "code", "numbers", "images", "links", "content_ids"):
            if getattr(page, name) != getattr(source, name):
                errors.append(f"{label}: {name} differs from the shared topic")
        if path.name == "external-app-connection.html":
            expected = [str(n) for n in range(1, 6)]
            if page.numbers["flow-num"] != expected or page.numbers["step-num"] != expected:
                errors.append(f"{label}: expected five summary and detail steps")
            if page.summary_links != ["#external-setup", "#external-approve", "#external-status", "#external-target", "#external-save"]:
                errors.append(f"{label}: summary order does not match the detail steps")
            if page.summary_labels != page.heading_labels:
                errors.append(f"{label}: summary labels do not match the detail headings")
        for reference in page.references:
            url = urlsplit(reference)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.exists():
                errors.append(f"{label}: missing local reference {reference}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{label}: missing anchor {reference}")
    if list(ROOT.glob("*.html")):
        errors.append("Root HTML entry points should not exist")
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print(f"PASS: {len(pages)} pages in {len(LANGUAGES)} languages; matching structures, examples, images, links, and five-step external-app guides")


if __name__ == "__main__":
    main()
