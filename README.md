# xpx-pre-commit

A [pre-commit](https://pre-commit.com/) hook repository for [`xpx`](https://github.com/bjoernaagaard/xpx).

Distributed as a standalone mirror so `pre-commit` and `prek` install prebuilt `xpx` wheels from [PyPI](https://pypi.org/project/xpx/) without requiring a Rust toolchain.

## Using `xpx` with `pre-commit`

Add the following to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/bjoernaagaard/xpx-pre-commit
    rev: v0.2.0
    hooks:
      - id: xpx-check
```

To apply safe autofixes automatically, pass `--fix`:

```yaml
repos:
  - repo: https://github.com/bjoernaagaard/xpx-pre-commit
    rev: v0.2.0
    hooks:
      - id: xpx-check
        args: [--fix]
```

To select specific packs or ignore rules, pass CLI flags via `args`:

```yaml
repos:
  - repo: https://github.com/bjoernaagaard/xpx-pre-commit
    rev: v0.2.0
    hooks:
      - id: xpx-check
        args: ["--select=pandas,numpy"]
```

## Using `xpx` with `prek`

If you use [prek](https://github.com/j178/prek) with `prek.toml`:

```toml
[[repos]]
repo = "https://github.com/bjoernaagaard/xpx-pre-commit"
rev = "v0.2.0"
hooks = [
  { id = "xpx-check" },
]
```

## Wheel-only installation

`xpx` publishes prebuilt wheels for Linux (`x86_64` and `aarch64`, glibc and musl), macOS (`arm64` and `x86_64`), and Windows (`x86_64`). On unsupported platforms where no wheel is published, `pip`/`uv` may attempt to build the source distribution unless you enforce wheel-only installs via `PIP_ONLY_BINARY=xpx` (for `pre-commit` / `pip`) or a `uv.toml` with `[pip]` and `only-binary = ["xpx"]` (via `UV_CONFIG_FILE` for `prek` / `uv`).

## License

MIT — see [LICENSE](LICENSE).
