from __future__ import annotations

import json
import re
from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parents[1]
DOCS_ZH = ROOT / "docs"
DOCS_EN = ROOT / "docs" / "en"
SITE_ZH = ROOT / "site"
SITE_EN = ROOT / "site" / "en"

BANNED_ZH_SUPERLATIVES = [
    "最具统治力",
    "分水岭神课",
    "神课",
    "第一圣经",
    "唯一必读圣经",
    "唯一指定权威圣经",
    "无可争议的第一",
    "全课高潮",
    "史诗级",
    "颠覆性革命",
]

BANNED_EN_SUPERLATIVES = [
    "undisputed bible",
    "only mandatory bible",
    "crown jewel of all",
    "holy grail of",
    "most dominant cornerstone",
    "watershed god-tier",
]


def _load_mkdocs_yaml(path: Path) -> dict:
    class IgnoreTagsLoader(yaml.SafeLoader):
        pass

    IgnoreTagsLoader.add_multi_constructor(
        "tag:yaml.org,2002:python/",
        lambda loader, suffix, node: None,
    )
    return yaml.load(path.read_text(encoding="utf-8"), Loader=IgnoreTagsLoader)


def _flatten_nav(nav_items: list) -> list[str]:
    paths: list[str] = []
    for item in nav_items:
        if isinstance(item, str):
            paths.append(item)
        elif isinstance(item, dict):
            for val in item.values():
                if isinstance(val, str):
                    paths.append(val)
                elif isinstance(val, list):
                    paths.extend(_flatten_nav(val))
    return paths


def test_bilingual_navigation_and_file_parity() -> None:
    cfg_zh = _load_mkdocs_yaml(ROOT / "mkdocs.yml")
    cfg_en = _load_mkdocs_yaml(ROOT / "mkdocs.en.yml")

    nav_zh = _flatten_nav(cfg_zh["nav"])
    nav_en = _flatten_nav(cfg_en["nav"])

    assert len(nav_zh) == 131, f"Expected 131 pages in mkdocs.yml, got {len(nav_zh)}"
    assert nav_zh == nav_en, "Chinese and English nav relative paths must match 1-to-1"
    assert len(set(nav_zh)) == len(nav_zh), "Duplicate paths in navigation"

    actual_zh = sorted(
        p.relative_to(DOCS_ZH).as_posix()
        for p in DOCS_ZH.rglob("*.md")
        if not p.is_relative_to(DOCS_EN)
    )
    actual_en = sorted(
        p.relative_to(DOCS_EN).as_posix()
        for p in DOCS_EN.rglob("*.md")
    )

    assert actual_zh == sorted(nav_zh), (
        f"Mismatch between docs/ files and mkdocs.yml nav: "
        f"extra={set(actual_zh) - set(nav_zh)}, missing={set(nav_zh) - set(actual_zh)}"
    )
    assert actual_en == sorted(nav_en), (
        f"Mismatch between docs/en/ files and mkdocs.en.yml nav: "
        f"extra={set(actual_en) - set(nav_en)}, missing={set(nav_en) - set(actual_en)}"
    )


def test_content_depth_links_and_zero_marketing_cliches() -> None:
    cfg_zh = _load_mkdocs_yaml(ROOT / "mkdocs.yml")
    nav_paths = _flatten_nav(cfg_zh["nav"])

    for rel in nav_paths:
        zh_file = DOCS_ZH / rel
        en_file = DOCS_EN / rel
        zh_text = zh_file.read_text(encoding="utf-8")
        en_text = en_file.read_text(encoding="utf-8")

        assert re.search(r"^# \S", zh_text, re.M), f"Missing H1 heading in docs/{rel}"
        assert re.search(r"^# \S", en_text, re.M), f"Missing H1 heading in docs/en/{rel}"

        min_zh_len = 900 if rel.endswith("index.md") or rel == "postscript.md" else 1600
        min_en_len = 1600 if rel.endswith("index.md") or rel == "postscript.md" else 2600
        assert len(zh_text) >= min_zh_len, f"docs/{rel} too short ({len(zh_text)} chars)"
        assert len(en_text) >= min_en_len, f"docs/en/{rel} too short ({len(en_text)} chars)"

        for phrase in BANNED_ZH_SUPERLATIVES:
            assert phrase not in zh_text, f"Banned marketing phrase '{phrase}' in docs/{rel}"
        en_lower = en_text.lower()
        for phrase in BANNED_EN_SUPERLATIVES:
            assert phrase not in en_lower, f"Banned marketing phrase '{phrase}' in docs/en/{rel}"

        if rel.startswith("courses/") and not rel.endswith("/index.md"):
            assert "http://" in zh_text or "https://" in zh_text, f"No external resource URLs in docs/{rel}"
            assert "http://" in en_text or "https://" in en_text, f"No external resource URLs in docs/en/{rel}"
        if rel.startswith("courses/") and rel.endswith("/index.md"):
            assert "|" in zh_text, f"Chapter index docs/{rel} must contain a comparison table"
            assert "|" in en_text, f"Chapter index docs/en/{rel} must contain a comparison table"

        # Ensure English pages have no leaked large blocks of Chinese body prose
        cjk_chars = re.findall(r"[\u4e00-\u9fff]", en_text)
        # Allow a few CJK characters for proper names like "一生一芯" or language toggle references
        assert len(cjk_chars) <= 45, (
            f"docs/en/{rel} contains {len(cjk_chars)} CJK chars (possible untranslated Chinese block)"
        )


def test_isolated_dual_site_search_indexes_when_built() -> None:
    zh_index_path = SITE_ZH / "search" / "search_index.json"
    en_index_path = SITE_EN / "search" / "search_index.json"
    if not (zh_index_path.exists() and en_index_path.exists()):
        return

    zh_docs = json.loads(zh_index_path.read_text(encoding="utf-8"))["docs"]
    en_docs = json.loads(en_index_path.read_text(encoding="utf-8"))["docs"]

    assert not any(
        d["location"].startswith("en/") or d["location"] == "en"
        for d in zh_docs
    ), "Chinese search_index.json must not index /en/ pages"
    assert len(zh_docs) >= 130
    assert len(en_docs) >= 130
