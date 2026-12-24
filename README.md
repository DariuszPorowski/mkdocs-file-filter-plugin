# MkDocs File Filter Plugin

[![PyPI - version][pypi-version-image]][pypi-version-link]
[![PyPI - python version][pypi-pyversions-image]][pypi-pyversions-link]
[![PyPI - downloads][pypi-stats-image]][pypi-stats-link]
[![GitHub - ci][github-ci-image]][github-ci-link]

> ❗ **This plugin is under early Alpha stage.** Significant changes may occur. It may not yet be fully compatible with other MkDocs configurations and thus may break with some advanced configs. Once these have been resolved and all bugs have been ironed out, it will be moved to an upper stage.

---

`mkdocs-file-filter-plugin` is a [mkdocs plugin][mkdocs-plugins] that allows you to exclude/include files using Unix-style wildcards (`globs`), regular expressions (`regexes`), `.mkdocsignore` ([gitignore-style][gitignore] file) or Markdown/FrontMatter `tags` metadata.

- [Installation](#installation)
  - [uv](#uv)
  - [pip](#pip)
- [Configuration](#configuration)
  - [Basic](#basic)
  - [External config](#external-config)
  - [Options](#options)
- [Usage](#usage)
  - [Globs](#globs)
  - [Regexes](#regexes)
  - [Tags](#tags)
    - [Tags metadata property](#tags-metadata-property)
    - [Custom metadata list](#custom-metadata-list)
  - [.mkdocsignore](#mkdocsignore)
  - [Navigation filtering](#navigation-filtering)
  - [Filter only documentation pages](#filter-only-documentation-pages)
  - [Conflict behavior](#conflict-behavior)
- [3rd party plugins compatibility](#3rd-party-plugins-compatibility)
- [License](#license)

## Installation

The plugin requires Python 3.12 or later and MkDocs 1.6.x or a newer 1.x release.

### uv

Add the plugin to your [uv][uv] project:

```console
uv add mkdocs-file-filter-plugin
uv run mkdocs build
```

### pip

Install the plugin using [pip][pip]:

```console
pip install mkdocs-file-filter-plugin
```

Or include it in a `requirements.txt` file in your project:

```text
mkdocs>=1.6,<2
mkdocs-file-filter-plugin
```

and run

```console
pip install -r requirements.txt
```

## Configuration

### Basic

Add `file-filter` (also available as `file_filter`) to `mkdocs.yml`. All options are optional. See [Usage](#usage) for smaller examples.

```yaml
# mkdocs.yml
plugins:
  - search # if you include another plugin, and want search you have to add it again
  - file-filter:
      filter_nav: true # default value
      exclude_glob:
        - 'exclude/this/path/**'
        - 'exclude/this/file/draft.md'
        - '*.tmp'
      exclude_regex:
        - '.*\.(tmp|bin|tar)$'
      exclude_tag:
        - draft
        - preview
      include_glob:
        - 'include/this/path/**'
        - 'include/this/file/Code-of-Conduct.md'
        - '*.png'
        - 'assets/**' # the material theme requires this folder
      include_regex:
        - '.*\.(js|css)$'
      include_tag:
        - released
```

> ⚠️ **NOTE**
>
> If you have no `plugins` entry in your config file yet, you'll likely also want to add the `search` plugin. MkDocs enables it by default if there is no `plugins` entry set, but now you have to enable it explicitly.
>
> More information about plugins in the [MkDocs documentation][mkdocs-plugins].

### External config

An external YAML file overrides only the options it specifies. Other settings in `mkdocs.yml` are preserved. Both `config` and `mkdocsignore_file` paths are relative to `mkdocs.yml`, even when the latter is set in an external file.

```yaml
# mkdocs.yml
plugins:
  - search # if you include another plugin, and want search you have to add it again
  - file-filter:
      config: !ENV [MY_FILE_FILTER_CONFIG, '.file-filter.yml']
      # config: path/to/config/file/.file-filter.yml
```

> 💡 **HINT**
>
> For external file config, you can use [MkDocs Environment Variables][mkdocs-envs] to set the desired file dynamically. A useful case for serving the site with different content based on stage/environment/etc. Works well with CI/CD automation.

External plugin config file example:

```yaml
# .file-filter.yml
enabled: !ENV [CI, true]
enabled_on_serve: true
filter_nav: true
mkdocsignore: false
exclude_glob:
  - 'exclude/this/path/*'
  - 'exclude/this/file/draft.md'
  - '*.tmp'
exclude_regex:
  - '.*\.(tmp|bin|tar)$'
exclude_tag:
  - draft
include_glob:
  - 'include/this/path/*'
  - 'include/this/file/Code-of-Conduct.md'
  - '*.png'
  - 'assets/**' # the material theme requires this folder
include_regex:
  - '.*\.(js|css)$'
include_tag:
  - prod
```

> ⚠️ **NOTE**
>
> External files support the same options as `mkdocs.yml` except `config`, and the same [environment variable syntax][mkdocs-envs].

### Options

The below table shows all supported options by the plugin.

| Option              | Type     | Default         | Description                                                                                       |
|---------------------|----------|-----------------|---------------------------------------------------------------------------------------------------|
| `config`            | string   | *none*          | Path to external plugin's configuration file                                                      |
| `enabled`           | bool     | `true`          | Turn on/off plugin without removing/adding plugin's config from `mkdocs.yml`                      |
| `enabled_on_serve`  | bool     | `true`          | Turn on/off plugin on `serve` command                                                             |
| `only_doc_pages`    | bool     | `false`         | Filtering limited only to the documentation pages (markdown files), the rest included by default. |
| `conflict_behavior` | string   | `include`       | [Resolve conflicting rules](#conflict-behavior) with `include`, `exclude`, or `error`              |
| `filter_nav`        | bool     | `true`          | Remove `nav` items pointed to excluded files                                                      |
| `filter_nav_tag`    | [string] | *none*          | Hide matching pages from navigation without excluding them from the build when `filter_nav` is on |
| `mkdocsignore`      | bool     | `false`         | Use gitignore-style file for patterns                                                             |
| `mkdocsignore_file` | string   | `.mkdocsignore` | Path to gitignore-style file with patterns                                                        |
| `metadata_property` | string   | `tags`          | What Markdown/FrontMatter metadata property list will be used for checking keywords               |
| `exclude_tag`       | [string] | *none*          | List of excluded tags                                                                             |
| `include_tag`       | [string] | *none*          | List of included tags                                                                             |
| `exclude_glob`      | [string] | *none*          | Exclude glob patterns                                                                             |
| `include_glob`      | [string] | *none*          | Include glob patterns                                                                             |
| `exclude_regex`     | [string] | *none*          | Exclude regex patterns                                                                            |
| `include_regex`     | [string] | *none*          | Include regex patterns                                                                            |

## Usage

> ⚠️ **NOTE**
>
> - Files are included by default. `include_*` rules are not an allowlist. To include only matching pages, see [Filter only documentation pages](#filter-only-documentation-pages).
>
> - Because of the YAML syntax specifics, glob/regex patterns that start with a punctuation mark must be quoted.
>
> - The preferred way for quotes is to use single quotes `'` rather than double quotes `"` - regex backslash escapes are preserved correctly without being doubled up.
>
> - You can combine globs, regexes, tags and `.mkdocsignore`. Use `/` in patterns on all platforms, including Windows.

### Globs

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      filter_nav: true # default value
      exclude_glob:
        - 'drafts/**'
      include_glob:
        - 'drafts/preview-*.md'
        - 'drafts/**/preview-*.md'
```

**RESULT:** exclude all content from `drafts` and related subdirectories, but include all markdown files with prefix starting `preview` from `drafts` and related subdirectories.

> ⚠️ **NOTE**
>
> Globs use case-sensitive `fnmatch` matching on the full path relative to [docs_dir][mkdocs-docs-dir]. `*` can match `/`.

Markdown extensions such as Snippets expand references after file filtering. Embedding a snippet does not automatically publish its source file. If you also need a downloadable copy, list that file's exact path in `include_glob` instead of allowing its entire extension.

### Regexes

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      filter_nav: true # default value
      exclude_regex:
        - '.*\.(tmp|bin|tar)$'
      include_regex:
        - '.*\.(js|css)$'
```

**RESULT:** exclude all files with `tmp`, `bin` or `tar` extension and include all files with `js`, or `css` extension.

> ⚠️ **NOTE**
>
> Regexes match from the beginning of the path relative to [docs_dir][mkdocs-docs-dir]. Use `.*` to match anywhere in the path.

### Tags

You can filter your content based on the [Markdown metadata][mkdocs-metadata] (often called front-matter) keywords.

#### Tags metadata property

By default, the plugin reads `tags` from Markdown metadata. A list of strings or a single string is matched by exact, case-sensitive value. YAML front matter must start on the first line.

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      filter_nav: true # default value
      exclude_tag:
        - abc
        - draft
        - alpha
      include_tag:
        - foo
        - release
        - beta
```

`fileA.md` metadata example:

```markdown
---
tags:
  - foo
  - bar
---

# Markdown with tags metadata

Lorem ipsum dolor sit amet...
```

`fileB.md` metadata example:

```markdown
---
tags:
  - abc
  - xyz
---

# Markdown with tags metadata

Lorem ipsum dolor sit amet...
```

**RESULT:** only `fileA.md` will be included.

#### Custom metadata list

Because the `tags` property is very often used to render tags on the site, in some scenarios, you'd like to filter files using specific tag keywords and avoid rendering them. In that case, you can create a custom metadata list and use it for filtering without affecting tags' used for rendering.

Set `metadata_property` with your custom list property, e.g., `labels` for this example.

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      filter_nav: true # default value
      metadata_property: labels
      exclude_tag:
        - foo
        - draft
        - alpha
      include_tag:
        - xyz
        - release
        - beta
```

`fileA.md` metadata example:

```markdown
---
tags:
  - foo
  - bar
labels:
  - draft
  - internal
---

# Markdown with metadata - tags and custom list

Lorem ipsum dolor sit amet...
```

`fileB.md` metadata example:

```markdown
---
tags:
  - foo
  - bar
labels:
  - release
  - v1
---

# Markdown with metadata - tags and custom list

Lorem ipsum dolor sit amet...
```

**RESULT:** only `fileB.md` will be included.

### .mkdocsignore

Setting `mkdocsignore` to `true` will exclude the dirs/files specified in the `.mkdocsignore`. Use the same syntax as you use for [gitignore][gitignore].

Optionally you can set `mkdocsignore_file` parameter with your path to `.mkdocsignore` file. By default, the plugin uses `.mkdocsignore` from the root of your MkDocs.

Example config for mkdocsignore.

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      filter_nav: true # default value
      mkdocsignore: true # default: false
      mkdocsignore_file: 'custom/path/.mkdocsignore' # optional, relative to mkdocs.yml, default: .mkdocsignore
```

Example `.mkdocsignore` file.

```bash
# MkDocs
docs/test/**
docs/**/draft-*.md
```

**RESULT:** exclude all content from `docs/test` and related subdirectories and all markdown files with prefix starting `draft` from `docs` and related subdirectories.

> ⚠️ **NOTE**
>
> `.mkdocsignore` patterns are relative to the directory containing `mkdocs.yml`, so include the `docs/` prefix when using the default `docs_dir`. Negated patterns (`!`) can re-include files.

### Navigation filtering

By default, the plugin removes links to filtered files and any sections left empty from your [MkDocs navigation][mkdocs-nav] before MkDocs validates it. This preserves configured titles and nested sections. Unrelated links are left to MkDocs to validate, so mistakes in `nav` still surface in strict builds.

Set `filter_nav: false` to keep explicit navigation unchanged. Links to files excluded from the build may then cause warnings or 404s.

Example `mkdocs.yml` config.

```yaml
# mkdocs.yml
nav:
- Foo: exclude/this/path/foo.md
- Bar: exclude/this/file/draft.md
- Abc:
    - About: exclude/this/path/about.md
    - Contact: include/this/file/contact.md
- Xyz: path/xyz.md

plugins:
  - file-filter:
      filter_nav: true # default value
      exclude_glob:
        - 'exclude/this/path/**'
        - 'exclude/this/file/draft.md'
```

Nav **results** with `filter_nav: false`:

```yaml
- Foo: exclude/this/path/foo.md # -> 404
- Bar: exclude/this/file/draft.md # -> 404
- Abc:
    - About: exclude/this/path/about.md # -> 404
    - Contact: include/this/file/contact.md
- Xyz: path/xyz.md
```

Nav **results** with `filter_nav: true`:

```yaml
- Abc:
    - Contact: include/this/file/contact.md
- Xyz: path/xyz.md
```

To keep pages accessible by URL but out of both automatic and explicit navigation, use `filter_nav_tag`:

```yaml
plugins:
  - file-filter:
      filter_nav_tag: [hidden]
```

This uses `metadata_property` just like `exclude_tag`, and has no effect when `filter_nav` is `false`. Hidden pages are still published and can appear in search. An exclusion still removes the page entirely.

### Filter only documentation pages

By default, the plugin analyzes all files required to build a site. It includes the theme and all files inside docs like jpg, png, etc. By setting the `only_doc_pages` option to `true`, the plugin will only analyze and applies rules to documentation pages (markdown files). All rules that apply to non-documentation pages, such as regexes or globs with patterns related to jpg, png, tmp, css, etc, will be omitted.

Example `mkdocs.yml` config.

```yaml
# mkdocs.yml
plugins:
  - file-filter:
      only_doc_pages: true # default value is false
      exclude_regex:
        - '.*\.md$'
      include_tag:
        - released
```

**RESULT:** Include only markdown files with the meta-data tag `released` and all theme and other files under the docs folder like images, etc.

### Conflict behavior

`conflict_behavior` applies when a file matches both an `include_*` rule and an `exclude_*` rule or `.mkdocsignore` in the same filter instance. For example, `drafts/guide.md` matches both rules below:

```yaml
plugins:
  - file-filter:
      conflict_behavior: exclude
      exclude_glob: ['drafts/**']
      include_glob: ['*.md']
```

- `include` (default) keeps `drafts/guide.md`, preserving the original behavior.
- `exclude` removes `drafts/guide.md` from the build.
- `error` stops the build and reports the conflicting file's path, even without `--strict`.

Files that match neither rule are still included. `filter_nav_tag` only controls navigation and never creates a file conflict.

You can also list `file-filter` more than once. Each instance has its own conflict setting and sees only the files retained by the previous instance. Later includes cannot restore a removed file.

```yaml
plugins:
  - file-filter:
      exclude_glob: ['drafts/**']
      include_tag: [released]
  - file-filter:
      exclude_tag: [internal]
```

This keeps released drafts unless they are also tagged `internal`.

## 3rd party plugins compatibility

This plugin has been tested with [Material for MkDocs][mkdocs-material-link] theme, and two 3rd party plugins that nicely complement each other.

- [mkdocs-awesome-pages-plugin][mkdocs-awesome-pages-plugin-pypi] plugin allows you to customize how your pages show up in the navigation of your MkDocs without having to configure the entire structure in your `mkdocs.yml`
- [mkdocs-exclude-unused-files][mkdocs-exclude-unused-files-pypi] cleans up mkdocs output from files that are not referenced in pages (useful to have the smaller artifact and not exposing not attached files after filtration with the file-filter).

Place plugins that generate files before `file-filter`, and plugins that consume the filtered files after it. Navigation generated later by another plugin is controlled by that plugin. For example:

```yaml
# mkdocs.yml
plugins:
  - search
  - awesome-pages #before file-filter
    # awesome-pages config
  - file-filter:
      only_doc_pages: true
      mkdocsignore: true
      exclude_glob:
        - "**/draft-*.md"
        - "**/preview-*.md"
      include_regex:
        - "tags.md"
      include_tag:
        - released
        - public preview
      exclude_tag:
        - draft
  - mkdocs_exclude_unused_files #after file-filter
    # exclude-unused-files config
```

## License

`mkdocs-file-filter-plugin` is distributed under the terms of the [MIT][mit] license.

[pypi-version-image]: https://img.shields.io/pypi/v/mkdocs-file-filter-plugin?style=flat-square
[pypi-version-link]: https://pypi.org/project/mkdocs-file-filter-plugin
[pypi-pyversions-image]: https://img.shields.io/pypi/pyversions/mkdocs-file-filter-plugin?style=flat-square
[pypi-pyversions-link]: https://pypi.org/project/mkdocs-file-filter-plugin
[pypi-stats-image]: https://img.shields.io/pypi/dm/mkdocs-file-filter-plugin?style=flat-square
[pypi-stats-link]: https://pypistats.org/packages/mkdocs-file-filter-plugin
[github-ci-image]: https://img.shields.io/github/actions/workflow/status/DariuszPorowski/mkdocs-file-filter-plugin/ci.yml?style=flat-square&branch=main&event=push
[github-ci-link]: https://github.com/DariuszPorowski/mkdocs-file-filter-plugin/actions/workflows/ci.yml?query=branch%3Amain+event%3Apush
[mkdocs-plugins]: https://www.mkdocs.org/user-guide/plugins/
[mkdocs-envs]: https://www.mkdocs.org/user-guide/configuration/#environment-variables
[mkdocs-metadata]: https://www.mkdocs.org/user-guide/writing-your-docs/#meta-data
[mkdocs-docs-dir]: https://www.mkdocs.org/user-guide/configuration/#docs_dir
[mkdocs-nav]: https://www.mkdocs.org/user-guide/writing-your-docs/#configure-pages-and-navigation
[uv]: https://docs.astral.sh/uv/
[pip]: https://pip.pypa.io
[gitignore]: https://git-scm.com/docs/gitignore#_pattern_format
[mit]: https://opensource.org/licenses/MIT
[mkdocs-material-link]: https://squidfunk.github.io/mkdocs-material
[mkdocs-awesome-pages-plugin-pypi]: https://pypi.org/project/mkdocs-awesome-pages-plugin
[mkdocs-exclude-unused-files-pypi]: https://pypi.org/project/mkdocs-exclude-unused-files
