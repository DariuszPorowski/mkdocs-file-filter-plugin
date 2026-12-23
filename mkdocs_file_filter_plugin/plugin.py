"""MkDocs file-filter plugin."""

from __future__ import annotations

from pathlib import Path, PurePath
from typing import Literal, Union
from urllib.parse import urlsplit

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.exceptions import PluginError
from mkdocs.plugins import BasePlugin, get_plugin_logger
from mkdocs.structure.files import Files, InclusionLevel, set_exclusions

from .external_config import ExternalConfig
from .plugin_config import PluginConfig
from .rules import FileRules

log = get_plugin_logger("file-filter")
NavItem = Union[str, list["NavItem"], dict[str, "NavItem"]]


def _filter_nav(item: NavItem, hidden: set[str]) -> NavItem | None:
    """Remove targets we filtered and their empty sections before MkDocs validates nav."""
    if isinstance(item, str):
        url = urlsplit(item)
        if not url.scheme and not url.netloc and PurePath(url.path).as_posix() in hidden:
            return None
        return item
    if isinstance(item, list):
        return [kept for child in item if (kept := _filter_nav(child, hidden)) is not None] or None
    return {title: kept for title, child in item.items() if (kept := _filter_nav(child, hidden)) is not None} or None


class FileFilter(BasePlugin[PluginConfig]):
    """Filter files before MkDocs constructs pages and navigation."""

    supports_multiple_instances = True
    is_serve = False

    def on_startup(self, *, command: Literal["build", "gh-deploy", "serve"], dirty: bool) -> None:  # noqa: ARG002
        """Remember the command across live rebuilds."""
        self.is_serve = command == "serve"

    @property
    def _enabled(self) -> bool:
        return self.config.enabled and (not self.is_serve or self.config.enabled_on_serve)

    def on_config(self, config: MkDocsConfig) -> MkDocsConfig | None:
        """Apply external overrides and watch each configuration file once."""
        if self.config.config:
            path = self.config.config
            overrides = ExternalConfig(config_file_path=config.config_file_path).load(Path(path))
            self.config.update(overrides)
            if path not in config.watch:
                config.watch.append(path)

        if not self._enabled:
            return None

        if self.config.mkdocsignore:
            path = self.config.mkdocsignore_file
            if not Path(path).is_file():
                raise PluginError(f"The path '{path}' isn't an existing file.")
            if path not in config.watch:
                config.watch.append(path)

        return config

    def on_files(self, files: Files, config: MkDocsConfig) -> Files | None:
        """Remove excluded files and let MkDocs generate the remaining navigation links."""
        if not self._enabled:
            return None

        rules = FileRules(self.config, config)
        kept = []
        hidden = set()
        for file in files:
            decision = rules.evaluate(file)
            log.debug("%s: %s", file.src_uri, decision.name)
            if decision is not InclusionLevel.INCLUDED:
                hidden.add(file.src_uri)
            if decision is InclusionLevel.EXCLUDED:
                continue
            if decision is InclusionLevel.NOT_IN_NAV:
                # Generated files may still be drafts or excluded by MkDocs itself.
                set_exclusions([file], config)
                if file.inclusion.is_in_nav():
                    file.inclusion = InclusionLevel.NOT_IN_NAV
            kept.append(file)

        if self.config.filter_nav and hidden and config.nav is not None:
            config.nav = _filter_nav(config.nav, hidden) or []
        return Files(kept)
