"""--use-padding is a deprecated no-op: still accepted, announced once by main()."""

import pytest

from maia3 import uci


@pytest.fixture
def fake_engine(monkeypatch):
    ran = []

    class FakeEngine:
        def __init__(self, cfg):
            self.cfg = cfg

        def run(self):
            ran.append(self.cfg)

    monkeypatch.setattr(uci, "Maia3UCIEngine", FakeEngine)
    return ran


def test_parse_args_accepts_flag_silently(capsys):
    cfg = uci.parse_args(["--checkpoint-path", "x.pt", "--use-padding"])
    assert cfg.use_padding is True
    assert capsys.readouterr().err == ""  # no side effect for library/test callers


@pytest.mark.parametrize("flag", ["--use-padding", "--use_padding"])
def test_main_prints_deprecation_notice(fake_engine, capsys, flag):
    uci.main(["--checkpoint-path", "x.pt", flag])
    err = capsys.readouterr().err
    assert "--use-padding" in err and "no effect" in err
    assert len(fake_engine) == 1


def test_main_silent_without_flag(fake_engine, capsys):
    uci.main(["--checkpoint-path", "x.pt"])
    assert capsys.readouterr().err == ""


def test_model_preset_does_not_trigger_notice(fake_engine, capsys):
    # the registry presets set use_padding=True; that must not look like a user request
    uci.main(["--model", "3m"])
    assert fake_engine[0].use_padding is True
    assert capsys.readouterr().err == ""


def test_model_preset_with_explicit_flag_still_notices(fake_engine, capsys):
    uci.main(["--model", "3m", "--use-padding"])
    assert "no effect" in capsys.readouterr().err
