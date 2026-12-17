from __future__ import annotations

import re
from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
MKDOCS_YML = ROOT / "mkdocs.yml"

FORBIDDEN_PHRASES = [
    "无公开材料",
    "维护者规划估计",
    "官方页已列出",
    "generated-by:",
    "provider-backed workload",
    "No public material",
    "maintainer planning estimate",
]

LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


class _IgnorePythonNameLoader(yaml.SafeLoader):
    pass


_IgnorePythonNameLoader.add_multi_constructor(
    "tag:yaml.org,2002:python/name:",
    lambda loader, suffix, node: suffix,
)


def _flatten_nav(items) -> list[str]:
    paths: list[str] = []
    if isinstance(items, list):
        for item in items:
            paths.extend(_flatten_nav(item))
    elif isinstance(items, dict):
        for value in items.values():
            paths.extend(_flatten_nav(value))
    elif isinstance(items, str):
        paths.append(items)
    return paths


def test_bilingual_navigation_symmetry_and_existence():
    cfg = yaml.load(MKDOCS_YML.read_text(encoding="utf-8"), Loader=_IgnorePythonNameLoader)
    nav = cfg["nav"]
    zh_tree = next(entry["中文"] for entry in nav if "中文" in entry)
    en_tree = next(entry["English"] for entry in nav if "English" in entry)

    zh_paths = _flatten_nav(zh_tree)
    en_paths = _flatten_nav(en_tree)

    assert len(zh_paths) == len(en_paths) >= 46
    assert [f"en/{p}" for p in zh_paths] == en_paths

    for rel in zh_paths + en_paths:
        target = DOCS / rel
        assert target.is_file(), f"Missing nav file: {rel}"
        assert target.stat().st_size > 800, f"Page is unexpectedly thin: {rel}"


def test_no_legacy_boilerplate_and_valid_internal_links():
    md_files = sorted(DOCS.rglob("*.md"))
    assert len(md_files) >= 92

    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_PHRASES:
            assert forbidden not in text, f"Forbidden boilerplate {forbidden!r} in {md_path}"

        rel_str = md_path.relative_to(DOCS).as_posix()
        if "/courses/" in f"/{rel_str}":
            assert "🌟" in text, f"Course page missing csdiy star difficulty block: {rel_str}"
            assert "https://" in text, f"Course page missing external course links: {rel_str}"

        # Strip fenced code blocks before checking markdown links
        stripped = re.sub(r"```[\s\S]*?```", "", text)
        for raw_target in LINK_RE.findall(stripped):
            target_url = raw_target.strip().split()[0]
            if target_url.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_only = target_url.split("#", 1)[0]
            if not path_only:
                continue
            resolved = (md_path.parent / path_only).resolve()
            assert resolved.is_file(), f"Broken relative link {raw_target!r} in {rel_str}"
