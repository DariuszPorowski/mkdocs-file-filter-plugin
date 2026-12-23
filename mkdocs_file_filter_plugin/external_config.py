"""Load external overrides using the same validators as inline options."""

from pathlib import Path

import yaml
from mkdocs.exceptions import PluginError
from mkdocs.utils.yaml import get_yaml_loader

from .plugin_config import FilterConfig


class ExternalConfig(FilterConfig):
    """A safe, environment-aware YAML configuration without nested includes."""

    def load(self, config_path: Path) -> dict[str, object]:
        """Validate the file and return only options explicitly supplied by the user."""
        try:
            with config_path.open(encoding="utf-8") as stream:
                data = yaml.load(stream, Loader=get_yaml_loader(yaml.SafeLoader))  # noqa: S506 - SafeLoader plus !ENV
        except (OSError, UnicodeError, yaml.YAMLError) as error:
            raise PluginError(f"Cannot load {config_path}: {error}") from error
        if data is None:
            return {}
        if not isinstance(data, dict):
            raise PluginError(f"{config_path}: expected a mapping of file-filter options.")
        for key, value in data.items():
            if key not in self:
                raise PluginError(f"Wrong key {key!r} in {config_path}")
            if value is None:
                raise PluginError(f"{config_path}: option {key!r} cannot be null.")

        self.load_dict(data)
        errors, warnings = self.validate()
        if errors or warnings:
            key, message = (errors or warnings)[0]
            raise PluginError(f"{config_path}: option {key!r}: {message}")
        return {key: self[key] for key in data}
