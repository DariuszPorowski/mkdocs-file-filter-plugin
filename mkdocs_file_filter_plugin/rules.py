"""Evaluate inclusion rules against MkDocs source URIs and metadata."""

from __future__ import annotations

import re
from fnmatch import fnmatchcase
from pathlib import Path

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.exceptions import PluginError
from mkdocs.structure.files import File, InclusionLevel
from mkdocs.utils import meta
from pathspec import GitIgnoreSpec

from .plugin_config import FilterConfig


def _matches(path: str, globs: list[str], regexes: list[str]) -> bool:
    return any(fnmatchcase(path, glob) for glob in globs) or any(re.match(pattern, path) for pattern in regexes)


def _tags(file: File, key: str) -> set[str]:
    # Constructing a Page here would bind it to the file before MkDocs assigns its nav title.
    try:
        _, metadata = meta.get_data(file.content_string)
    except (OSError, UnicodeError) as error:
        raise PluginError(f"Cannot read metadata from {file.src_uri}: {error}") from error
    value = metadata.get(key)
    if isinstance(value, str):
        return {value}
    if isinstance(value, list):
        return {tag for tag in value if isinstance(tag, str)}
    return set()


class FileRules:
    """Match a single filter instance's rules for one build."""

    def __init__(self, options: FilterConfig, config: MkDocsConfig) -> None:
        """Load ignore patterns once, relative to the MkDocs project root."""
        self.options = options
        self.root = Path(config.config_file_path).parent.absolute()
        self.docs_dir = config.docs_dir
        self.ignore = None
        if options.mkdocsignore:
            path = Path(options.mkdocsignore_file)
            try:
                with path.open(encoding="utf-8-sig") as stream:
                    self.ignore = GitIgnoreSpec.from_lines(stream)
            except (OSError, ValueError) as error:
                raise PluginError(f"Cannot load {path}: {error}") from error

    def _ignored(self, file: File) -> bool:
        if self.ignore is None:
            return False
        source = Path(file.src_dir or self.docs_dir, file.src_uri).absolute()
        return source.is_relative_to(self.root) and self.ignore.match_file(source.relative_to(self.root).as_posix())

    def evaluate(self, file: File) -> InclusionLevel:
        """Resolve opposing file rules before applying navigation-only tags."""
        options = self.options
        is_page = file.is_documentation_page()
        if options.only_doc_pages and not is_page:
            return InclusionLevel.INCLUDED

        behavior = options.conflict_behavior
        nav_tags = options.filter_nav_tag if options.filter_nav else []
        included = _matches(file.src_uri, options.include_glob, options.include_regex)
        if included and behavior == "include" and not nav_tags:
            return InclusionLevel.INCLUDED

        excluded = _matches(file.src_uri, options.exclude_glob, options.exclude_regex) or self._ignored(file)
        if excluded and (behavior == "exclude" or not (included or options.include_tag)):
            return InclusionLevel.EXCLUDED

        tags: set[str] = set()
        if is_page and (options.include_tag or options.exclude_tag or nav_tags):
            tags = _tags(file, options.metadata_property)
            included = included or not tags.isdisjoint(options.include_tag)
            excluded = excluded or not tags.isdisjoint(options.exclude_tag)

        if included and excluded:
            if behavior == "error":
                raise PluginError(f"file-filter: {file.src_uri!r} matches both include and exclude rules.")
            excluded = behavior == "exclude"
        if excluded:
            return InclusionLevel.EXCLUDED
        if not tags.isdisjoint(nav_tags):
            return InclusionLevel.NOT_IN_NAV
        return InclusionLevel.INCLUDED
