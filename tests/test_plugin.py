"""Exercise the installed entry points through the MkDocs build and event APIs."""

from pathlib import Path
from textwrap import dedent

import pytest
from mkdocs.commands.build import build
from mkdocs.config import load_config
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.exceptions import PluginError
from mkdocs.structure.files import File, Files, get_files


def _site(root: Path, settings: str) -> MkDocsConfig:
    (root / "docs").mkdir()
    path = root / "mkdocs.yml"
    path.write_text("site_name: Example\nstrict: true\n" + dedent(settings), encoding="utf-8")
    return load_config(str(path))


def test_tag_filter_keeps_titles_and_nested_navigation(tmp_path: Path) -> None:
    """Strict builds retain explicit titles, sections, and assets but not links to excluded pages."""
    config = _site(
        tmp_path,
        """
        plugins:
          - file-filter:
              only_doc_pages: true
              exclude_glob: ['*']
              include_tag: [public]
              exclude_tag: [draft]
        nav:
          - Config Index: index.md
          - Reference:
              - Config Guide: guide.md
              - Drafts:
                  - draft.md
              - Project: https://example.org/
        """,
    )
    docs = tmp_path / "docs"
    (docs / "index.md").write_text("---\ntags: public\n---\n# Home", encoding="utf-8")
    (docs / "guide.md").write_text("---\ntags: [draft, public]\ntitle: Page\n---\n# Guide", encoding="utf-8")
    (docs / "draft.md").write_text("---\ntags: [draft]\n---\n# Unpublished", encoding="utf-8")
    (docs / "image.png").write_bytes(b"image")

    build(config)

    site = tmp_path / "site"
    html = (site / "index.html").read_text(encoding="utf-8")
    assert "Config Index" in html
    assert "Config Guide" in html
    assert "Reference" in html
    assert "https://example.org/" in html
    assert "Drafts" not in html
    assert (site / "guide" / "index.html").is_file()
    assert not (site / "draft" / "index.html").exists()
    assert (site / "image.png").is_file()


def test_instances_filter_in_order_without_changing_source_files(tmp_path: Path) -> None:
    """Both names work, with includes local to one instance and exact scalar tag matches."""
    config = _site(
        tmp_path,
        r"""
        plugins:
          - file-filter:
              exclude_glob: ['nested/*']
              include_regex: ['nested/.*\.md$']
          - file-filter:
              metadata_property: labels
              exclude_tag: [private]
          - file_filter:
              exclude_regex: ['.*\.tmp$']
        """,
    )
    config.plugins.on_config(config)
    kept = File.generated(config, "nested/keep.md", content="---\nlabels: not-private\n---\n# Kept")
    files = Files(
        [
            kept,
            File.generated(config, "nested/drop.md", content="---\nlabels: private\n---\n# Dropped"),
            File.generated(config, "nested/image.png", content=b"\xff"),
            File.generated(config, "file.tmp", content="temporary"),
        ],
    )

    assert list(config.plugins.on_files(files, config=config)) == [kept]
    assert kept.page is None
    assert kept.src_uri == "nested/keep.md"
    assert kept.abs_src_path is None


def test_external_ignore_rules_are_relative_to_the_site(tmp_path: Path) -> None:
    """External overrides, negation, and inline exceptions work outside the project directory."""
    (tmp_path / "rules").mkdir()
    (tmp_path / "rules" / "filter.yml").write_text(
        "mkdocsignore: true\nmkdocsignore_file: custom.ignore\n", encoding="utf-8"
    )
    (tmp_path / "custom.ignore").write_text("/docs/**/*.md\n!docs/keep.md\n", encoding="utf-8")
    config = _site(
        tmp_path,
        """
        plugins:
          - file-filter:
              config: rules/filter.yml
              include_glob: [exception.md]
        """,
    )
    (tmp_path / "docs" / "keep.md").touch()
    (tmp_path / "docs" / "drop.md").touch()
    (tmp_path / "docs" / "exception.md").touch()
    config.plugins.on_config(config)
    files = get_files(config)
    files.append(File.generated(config, "virtual/file.md", content="# Generated"))

    assert {f.src_uri for f in config.plugins.on_files(files, config=config)} == {"keep.md", "exception.md"}
    assert str(tmp_path / "rules" / "filter.yml") in config.watch
    assert str(tmp_path / "custom.ignore") in config.watch


def test_excluded_sources_are_not_read_or_confused_with_other_links(tmp_path: Path) -> None:
    """An unrelated tag rule must not force reading a path already excluded from the build."""
    config = _site(
        tmp_path,
        """
        nav:
          - Drafts:
              - ./draft.md#section
          - Other: missing.md
          - External: /draft.md
          - Anchor: '#section'
        plugins:
          - file-filter:
              exclude_glob: [draft.md]
              exclude_tag: [draft]
        """,
    )
    config.plugins.on_config(config)
    files = Files([File.generated(config, "draft.md", content=b"\xff")])
    assert not config.plugins.on_files(files, config=config)
    assert config.nav == [{"Other": "missing.md"}, {"External": "/draft.md"}, {"Anchor": "#section"}]


@pytest.mark.parametrize("navigation", ["", "nav: [index.md, hidden.md]"])
def test_navigation_tag_hides_but_builds_page(tmp_path: Path, navigation: str) -> None:
    """Navigation-only tags work with automatic and explicit navigation."""
    config = _site(
        tmp_path,
        f"""
        plugins:
          - file-filter:
              filter_nav_tag: [hidden]
        {navigation}
        """,
    )
    (tmp_path / "docs" / "index.md").write_text("# Home", encoding="utf-8")
    (tmp_path / "docs" / "hidden.md").write_text("---\ntags: [hidden]\n---\n# Hidden", encoding="utf-8")
    build(config)
    site = tmp_path / "site"
    assert "hidden/" not in (site / "index.html").read_text(encoding="utf-8")
    assert (site / "hidden" / "index.html").is_file()


def test_disabled_navigation_filter_leaves_explicit_links(tmp_path: Path) -> None:
    """Opting out of nav filtering does not disable the file filters."""
    config = _site(
        tmp_path,
        """
        nav: [drop.md, keep.md]
        plugins:
          - file-filter:
              filter_nav: false
              filter_nav_tag: [hidden]
              exclude_tag: [draft]
        """,
    )
    config.plugins.on_config(config)
    keep = File.generated(config, "keep.md", content="---\ntags: hidden\n---\n# Kept")
    files = Files([File.generated(config, "drop.md", content="---\ntags: draft\n---\n# Draft"), keep])
    assert list(config.plugins.on_files(files, config=config)) == [keep]
    assert keep.inclusion.is_in_nav()
    assert config.nav == ["drop.md", "keep.md"]


def test_serve_switch_controls_file_checks(tmp_path: Path) -> None:
    """A missing ignore file only fails a command where the plugin is active."""
    config = _site(
        tmp_path,
        """
        plugins:
          - file-filter:
              enabled_on_serve: false
              mkdocsignore: true
              exclude_glob: ['*']
        """,
    )
    config.plugins.on_startup(command="serve", dirty=False)
    config.plugins.on_config(config)
    files = Files([File.generated(config, "index.md", content="# Home")])
    assert config.plugins.on_files(files, config=config) is files
    config.plugins.on_startup(command="build", dirty=False)
    with pytest.raises(PluginError, match="mkdocsignore"):
        config.plugins.on_config(config)
