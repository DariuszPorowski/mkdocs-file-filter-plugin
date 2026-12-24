"""External file validation and safe YAML loading."""

from pathlib import Path

import pytest
import yaml
from mkdocs.exceptions import PluginError

from mkdocs_file_filter_plugin.external_config import ExternalConfig

FIXTURES = Path(__file__).parent / "fixtures"


def test_only_explicit_overrides() -> None:
    """Defaults must not replace values set inline."""
    assert ExternalConfig().load(FIXTURES / "test_external_config_valid.yml") == {"only_doc_pages": True}


def test_unknown_option() -> None:
    """Report the bad key and the file containing it."""
    with pytest.raises(PluginError, match=r"Wrong key 'foo' in .*test_external_config_invalid\.yml"):
        ExternalConfig().load(FIXTURES / "test_external_config_invalid.yml")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("config: nested.yml", "Wrong key 'config'"),
        ("false", "expected a mapping"),
        ("[]", "expected a mapping"),
        ("enabled: null", "cannot be null"),
        ("conflict_behavior: unknown", "conflict_behavior"),
        ("include_glob: [true]", "include_glob"),
        ("exclude_regex: ['[']", "Invalid regex"),
        ("exclude_tag: [", "Cannot load"),
    ],
)
def test_invalid_config(tmp_path: Path, text: str, message: str) -> None:
    """Configuration mistakes should be reported by MkDocs, not as Python tracebacks."""
    path = tmp_path / "filter.yml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(PluginError, match=message):
        ExternalConfig().load(path)


def test_env_is_local_to_external_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Support !ENV without adding a constructor to PyYAML's global safe loader."""
    path = tmp_path / "filter.yml"
    monkeypatch.setenv("FILTER_ENABLED", "false")
    path.write_text("enabled: !ENV FILTER_ENABLED", encoding="utf-8")
    assert ExternalConfig().load(path) == {"enabled": False}
    with pytest.raises(yaml.constructor.ConstructorError):
        yaml.safe_load("!ENV FILTER_ENABLED")
