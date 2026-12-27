import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANONICAL = "https://lukiyh12.github.io/offgridaid-legal/"
STORE_URLS = [
    "https://apps.apple.com/app/id6839970208",
    "https://play.google.com/store/apps/details?id=com.offgridaid.app",
]
LANGUAGES = {
    "en": ("en", "English", (
        "Core tools work in airplane mode",
        "15 languages", "178 public sources",
        "47 crisis flows", "21 survival guides", "201 offline search entries",
        "362,903 public shelters across 9 countries",
        "No ads, no tracking, and no account required",
        "Independent / Non-Government / Not a Medical Device",
        "not affiliated with or endorsed by any government, the Red Cross, "
        "the World Health Organization (WHO), or any institution it cites",
        "for reference only", "does not diagnose, treat, cure, or prevent disease",
        "call the local emergency number first (911 in the US)",
    )),
    "ko": ("ko", "한국어", (
        "비행기 모드에서도 쓸 수 있는 핵심 기능",
        "15개 언어", "공개 출처 178개", "위기 대응 절차 47개",
        "생존 가이드 21개", "오프라인 검색 항목 201개", "9개국 공공 대피소 362,903곳",
        "광고나 사용자 추적이 없고 계정도 필요하지 않습니다",
        "독립 개발 / 비정부 앱 / 의료기기 아님",
        "어느 정부에도 소속되지 않은 독립 앱",
        "적십자, 세계보건기구(WHO), 인용한 기관과도 제휴 관계가 없으며",
        "이들 기관이나 정부의 공식 승인이나 보증을 받지 않았습니다",
        "참고용", "질병을 진단하거나 치료·완치하거나 예방하지 않습니다",
        "먼저 현지 긴급전화번호(한국에서 화재·구조·구급은 119)",
    )),
    "ja": ("ja", "日本語", (
        "機内モードでも使える主な機能",
        "15言語", "178件の資料を出典として引用", "47の危機対応フロー",
        "21のサバイバルガイド", "201件のオフライン検索項目", "9か国の公共避難所362,903か所",
        "広告や利用者の追跡はなく、アカウント登録も不要",
        "独立した非政府アプリ・医療機器ではありません",
        "いかなる政府にも属さず、赤十字、世界保健機関（WHO）、引用元の機関とも提携していません",
        "いずれの組織からも公認・推奨されていません",
        "参考情報", "病気の診断、治療、治癒、予防を行うものではありません",
        "まず現地の緊急通報番号（日本では警察110、消防・救急119）",
    )),
    "zh-tw": ("zh-Hant", "繁體中文", (
        "核心工具在飛航模式下也能使用",
        "15 種語言", "178 筆公開資料來源", "47 套危機應變流程",
        "21 份求生指南", "201 筆離線搜尋項目", "9 個國家的 362,903 處公共避難所",
        "沒有廣告、不追蹤使用者，也不需要帳號",
        "獨立開發、非政府應用程式、非醫療器材",
        "不隸屬於任何政府、紅十字會、世界衛生組織（WHO）或所引用的機構，也未獲其背書",
        "僅供參考", "不用於診斷、治療、治癒或預防疾病",
        "先撥打當地的緊急電話（在臺灣，報警請打 110，消防及救護請打 119）",
    )),
    "de": ("de", "Deutsch", (
        "Die wichtigsten Funktionen sind im Flugmodus verfügbar",
        "15 Sprachen", "178 öffentlich zugängliche Quellen", "47 Schritt-für-Schritt-Abläufe",
        "21 Überlebensratgeber", "201 offline durchsuchbare Einträge",
        "362.903 öffentliche Schutzunterkünfte in 9 Ländern",
        "ohne Werbung, ohne Tracking und ohne Benutzerkonto",
        "Unabhängig, nichtstaatlich und kein Medizinprodukt",
        "weder mit einer Regierung noch mit dem Roten Kreuz, der Weltgesundheitsorganisation "
        "(WHO) oder einer der zitierten Einrichtungen verbunden",
        "wird von keiner dieser Stellen empfohlen",
        "nur als Nachschlagewerk", "nicht der Diagnose, Behandlung, Heilung oder Vorbeugung",
        "zuerst die örtliche Notrufnummer (in Deutschland die 112)",
    )),
}


class HTMLTags(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.tags = []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def matching(self, tag, **attrs):
        return [
            actual for name, actual in self.tags
            if name == tag and all(actual.get(key) == value for key, value in attrs.items())
        ]


class LandingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.front_matter, cls.body = (ROOT / "index.md").read_text(
            encoding="utf-8"
        ).split("---\n", 2)
        cls.layout = (ROOT / "_layouts/landing.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets/landing.css").read_text(encoding="utf-8")

    def region(self, tag, attribute, value, markup):
        matches = re.findall(
            rf'<{tag}\b[^>]*\b{attribute}="{value}"[^>]*>.*?</{tag}>',
            markup,
            re.DOTALL,
        )
        self.assertEqual(len(matches), 1, f"Expected exactly one {tag} with {attribute}={value}")
        return matches[0]

    def test_language_sections_and_nav(self):
        nav = self.region("nav", "class", "top-nav", self.body)
        for anchor, (lang, label, phrases) in LANGUAGES.items():
            with self.subTest(language=anchor):
                self.assertIn(f'<a href="#{anchor}" lang="{lang}">{label}</a>', nav)
                section = self.region("section", "id", anchor, self.body)
                self.assertTrue(HTMLTags(section).matching("section", id=anchor, lang=lang))
                content = re.sub(r"<[^>]+>", "", section)
                for phrase in phrases:
                    self.assertIn(phrase, content)
        self.assertNotRegex(self.body, r"(?i)100\s*%\s*offline")

    def test_download_and_public_source_badges(self):
        download = self.region("section", "id", "download", self.body)
        cards = re.findall(r'<li class="card store-card">.*?</li>', download, re.DOTALL)
        self.assertEqual(len(cards), len(STORE_URLS))
        for card, url in zip(cards, STORE_URLS):
            tags = HTMLTags(card)
            self.assertTrue(tags.matching("a", href=url))
            self.assertTrue(tags.matching("svg", **{"class": "qr"}))

        sources = self.region("section", "id", "sources", self.body)
        self.assertIn('href="#sources"', self.region("nav", "class", "top-nav", self.body))
        self.assertRegex(sources, r"(?s)<details>\s*<summary>Show all 50 source badges.*?</details>")
        self.assertIn("{% for badge in page.badges %}", sources)
        self.assertIn("<li>{{ badge | escape }}</li>", sources)
        badges = re.findall(r"^  - (.+)$", self.front_matter, re.MULTILINE)
        self.assertEqual(len(badges), 50)
        self.assertEqual(len(set(badges)), 50)

    def test_transparency_and_legal_links(self):
        nav = self.region("nav", "class", "top-nav", self.body)
        self.assertIn('href="#transparency"', nav)
        section = self.region("section", "id", "transparency", self.body)
        links = HTMLTags(section)
        for route in ("/sources/", "/privacy/", "/privacy/en/", "/support/"):
            with self.subTest(route=route):
                self.assertTrue(links.matching("a", href="{{ '" + route + "' | relative_url }}"))
        self.assertTrue(links.matching("a", href="mailto:admin@leg-ai.com"))
        for phrase in (
            "Transparency &amp; Organization / B2B Inquiry",
            "LegAI Assistant, Inc.",
            "178 public sources",
            "sends no telemetry",
            "do not operate an app server or receive or store personal data from the app",
        ):
            self.assertIn(phrase, section)

    def test_canonical_and_social_metadata(self):
        tags = HTMLTags(self.layout)
        self.assertIn('{% assign landing_url = "' + CANONICAL + '" %}', self.layout)
        self.assertEqual(
            tags.matching("link", rel="canonical"),
            [{"rel": "canonical", "href": "{{ landing_url }}"}],
        )
        expected = {
            "og:title": "{{ landing_title | escape }}",
            "og:description": "{{ site.description | escape }}",
            "og:url": "{{ landing_url }}",
            "og:type": "website",
            "twitter:card": "summary",
            "twitter:title": "{{ landing_title | escape }}",
            "twitter:description": "{{ site.description | escape }}",
        }
        for key, content in expected.items():
            with self.subTest(tag=key):
                attr = "property" if key.startswith("og:") else "name"
                self.assertEqual(tags.matching("meta", **{attr: key}), [{attr: key, "content": content}])

    def test_landing_has_no_scripts_or_external_subresources(self):
        tags = HTMLTags(self.layout + self.body)
        self.assertEqual(
            tags.matching("link"),
            [
                {"rel": "canonical", "href": "{{ landing_url }}"},
                {"rel": "stylesheet", "href": "{{ '/assets/landing.css' | relative_url }}"},
            ],
        )
        self.assertFalse(tags.matching("meta", **{"http-equiv": "refresh"}))
        for tag, attrs in tags.tags:
            self.assertNotIn(tag, {"script", "iframe", "frame", "object", "embed", "style"})
            self.assertFalse(any(key.startswith("on") for key in attrs), (tag, attrs))
            resource_attrs = {"src", "srcset", "poster", "ping", "style", "xlink:href"}
            self.assertFalse(resource_attrs.intersection(attrs), (tag, attrs))
            if "href" in attrs and tag != "link":
                self.assertEqual(tag, "a")
                href = attrs["href"]
                self.assertTrue(
                    href.startswith(("#", "{{ '/", "mailto:")) or href in STORE_URLS,
                    href,
                )
        self.assertNotRegex(self.css, r"(?i)@import\b|\burl\s*\(")
