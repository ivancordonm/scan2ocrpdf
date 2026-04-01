from __future__ import annotations

import os

from .config import AppSettings


def prepare_runtime_cache(settings: AppSettings) -> None:
    cache_root = settings.runtime_cache_dir
    matplotlib_dir = cache_root / "matplotlib"
    fontconfig_dir = cache_root / "fontconfig"
    pix2text_dir = cache_root / "pix2text"
    ultralytics_dir = cache_root / "ultralytics"

    for directory in (
        cache_root,
        matplotlib_dir,
        fontconfig_dir,
        pix2text_dir,
        ultralytics_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("XDG_CACHE_HOME", str(cache_root))
    os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_dir))
    os.environ.setdefault("FONTCONFIG_CACHE", str(fontconfig_dir))
    os.environ.setdefault("PIX2TEXT_HOME", str(pix2text_dir))
    os.environ.setdefault("YOLO_CONFIG_DIR", str(ultralytics_dir))


def prepare_latex_env(settings: AppSettings) -> dict[str, str]:
    env = os.environ.copy()
    cache_root = settings.latex_cache_dir
    texmfvar = cache_root / "texmf-var"
    texmfconfig = cache_root / "texmf-config"
    texmfhome = cache_root / "texmf-home"

    for directory in (cache_root, texmfvar, texmfconfig, texmfhome):
        directory.mkdir(parents=True, exist_ok=True)

    env.setdefault("TEXMFVAR", str(texmfvar))
    env.setdefault("TEXMFCONFIG", str(texmfconfig))
    env.setdefault("TEXMFHOME", str(texmfhome))
    return env
