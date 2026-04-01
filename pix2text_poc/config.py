from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path


ENV_PREFIX = "P2T_"


@dataclass(frozen=True)
class AppSettings:
    input_pdf: Path | None
    pages: str | None
    output_dir: Path
    device: str
    max_pages: int
    pandoc_bin: str
    xelatex_bin: str
    runtime_cache_dir: Path
    latex_cache_dir: Path


def load_dotenv(dotenv_path: Path = Path(".env")) -> None:
    if not dotenv_path.exists():
        return

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key:
            os.environ.setdefault(key, value)


def _get_env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(f"{ENV_PREFIX}{name}", default)


def _get_path_env(name: str, default: Path | None = None) -> Path | None:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return Path(value)


def _get_int_env(name: str, default: int) -> int:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return int(value)


def load_settings() -> AppSettings:
    load_dotenv()

    temp_root = Path(tempfile.gettempdir())
    return AppSettings(
        input_pdf=_get_path_env("INPUT"),
        pages=_get_env("PAGES"),
        output_dir=_get_path_env("OUTPUT_DIR", Path("output")) or Path("output"),
        device=_get_env("DEVICE", "cpu") or "cpu",
        max_pages=_get_int_env("MAX_PAGES", 2),
        pandoc_bin=_get_env("PANDOC_BIN", "pandoc") or "pandoc",
        xelatex_bin=_get_env("XELATEX_BIN", "xelatex") or "xelatex",
        runtime_cache_dir=_get_path_env(
            "RUNTIME_CACHE_DIR", temp_root / "pix2text_poc_cache"
        )
        or (temp_root / "pix2text_poc_cache"),
        latex_cache_dir=_get_path_env(
            "LATEX_CACHE_DIR", temp_root / "pix2text_poc_tex"
        )
        or (temp_root / "pix2text_poc_tex"),
    )
