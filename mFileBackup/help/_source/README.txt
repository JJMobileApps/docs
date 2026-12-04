mFileBackup help sources

Canonical pages live in ../<language>/. Each locale has ten complete HTML pages
and its own img/ directory of localized SVG workflow illustrations.
There is no root index or language-selection landing page. Open a language's
index.html directly (for example, ko/index.html or en/index.html). Legacy
English and -ko page addresses redirect to the corresponding localized page. Original PNG assets remain for
compatibility and are not referenced by the new guides.

assets/app-icon.png is copied unchanged from the app's ic_launcher-playstore.png.
Every localized page uses that app icon in the header and as its favicon.

Edit structure.json and content.en.json/content.ko.json together. Other
content.<language>.json files are bundled translations, initially machine
translated and then edited for context. They should receive native-language
review before claiming professional language certification.

Rebuild with Python 3 (no packages required):
  python <this-directory>/build.py
Validate with:
  python <this-directory>/validate.py

Only when the public English source changes, translate.py can refresh other
languages. It uses an online translation service, sends public guide prose,
and caches results locally. It is not part of the site runtime. Review its
output and run editorial.py to reapply the reviewed terminology and safety
corrections before build.py. Normal builds do not use the network.

Workflow figures are diagrams, not screenshots or a promise of exact UI layout.
Their step labels and order come from the same content keys as the prose.
Use app resources and source behavior to verify terminology and restrictions.
Do not put real credentials, access links or private data in examples.

Preview from help/ using a static HTTP server, or open localized HTML directly.
The guide has no CDN, third-party font, tracking, framework or runtime API
dependency. Language links still work if JavaScript is disabled.
