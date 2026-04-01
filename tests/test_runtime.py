from __future__ import annotations

from pipeline.runtime import prepare_latex_env, prepare_runtime_cache


def test_prepare_runtime_cache_sets_expected_paths(app_settings, monkeypatch) -> None:
    monkeypatch.delenv("PIX2TEXT_HOME", raising=False)

    prepare_runtime_cache(app_settings)

    assert app_settings.runtime_cache_dir.exists()
    assert (app_settings.runtime_cache_dir / "pix2text").exists()


def test_prepare_latex_env_sets_tex_paths(app_settings) -> None:
    env = prepare_latex_env(app_settings)

    assert "TEXMFVAR" in env
    assert "TEXMFCONFIG" in env
    assert "TEXMFHOME" in env
