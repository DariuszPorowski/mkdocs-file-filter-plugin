"""Configuration shared by mkdocs.yml and external rule files."""

import re

from mkdocs.config import config_options as opt
from mkdocs.config.base import Config, ValidationError


class _Regex(opt.Type[str]):
    """Report malformed expressions as configuration errors, even for an empty site."""

    def run_validation(self, value: object) -> str:
        pattern = super().run_validation(value)
        try:
            re.compile(pattern)
        except re.error as error:
            raise ValidationError(f"Invalid regex {pattern!r}: {error}") from error
        return pattern


class FilterConfig(Config):
    """Options accepted in either configuration file."""

    enabled = opt.Type(bool, default=True)
    enabled_on_serve = opt.Type(bool, default=True)
    only_doc_pages = opt.Type(bool, default=False)
    conflict_behavior = opt.Choice(("include", "exclude", "error"), default="include")
    exclude_glob = opt.ListOfItems(opt.Type(str), default=[])
    exclude_regex = opt.ListOfItems(_Regex(str), default=[])
    exclude_tag = opt.ListOfItems(opt.Type(str), default=[])
    include_glob = opt.ListOfItems(opt.Type(str), default=[])
    include_regex = opt.ListOfItems(_Regex(str), default=[])
    include_tag = opt.ListOfItems(opt.Type(str), default=[])
    filter_nav = opt.Type(bool, default=True)
    filter_nav_tag = opt.ListOfItems(opt.Type(str), default=[])
    metadata_property = opt.Type(str, default="tags")
    mkdocsignore = opt.Type(bool, default=False)
    mkdocsignore_file = opt.File(default=".mkdocsignore")


class PluginConfig(FilterConfig):
    """Inline options may also point to an external rule file."""

    config = opt.Optional(opt.File(exists=True))
