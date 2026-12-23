Push-Location $PSScriptRoot
try {
  uv run --locked pre-commit run --all-files --hook-stage pre-push
  if ($LASTEXITCODE) { exit $LASTEXITCODE }
  uv run --locked pytest
  if ($LASTEXITCODE) { exit $LASTEXITCODE }
  uv build --no-sources
  if ($LASTEXITCODE) { exit $LASTEXITCODE }
  uv run --locked mkdocs serve --config-file tests\fixtures\mkdocs.plugins.yml --verbose
  exit $LASTEXITCODE
} finally {
  Pop-Location
}
