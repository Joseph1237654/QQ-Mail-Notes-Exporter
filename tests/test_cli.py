from __future__ import annotations

from types import SimpleNamespace

from qq_notebook_exporter import cli
from qq_notebook_exporter.config import Settings


def test_login_parser_accepts_switch_account() -> None:
    args = cli.build_parser().parse_args(["login", "--switch-account"])

    assert args.command == "login"
    assert args.switch_account is True


def test_run_login_clears_existing_session_before_opening_mail(
    tmp_path,
    monkeypatch,
) -> None:
    events: list[str] = []

    class FakeSession:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args) -> None:
            pass

        @staticmethod
        def clear_login_state() -> None:
            events.append("clear")

        @staticmethod
        def goto(url: str) -> None:
            events.append(f"goto:{url}")

        @staticmethod
        def wait_for_valid_sid(_timeout, validator) -> None:
            validator("sid")

    class FakeGateway:
        def __init__(self, _session, sid: str, **_kwargs) -> None:
            assert sid == "sid"

        @staticmethod
        def validate_session() -> int:
            return 3

    monkeypatch.setattr(cli, "BrowserSession", FakeSession)
    monkeypatch.setattr(cli, "QQMailNotebookGateway", FakeGateway)
    settings = Settings(
        output_dir=tmp_path / "exports",
        profile_dir=tmp_path / "profile",
    )

    result = cli._run_login(SimpleNamespace(switch_account=True), settings)

    assert result == 0
    assert events == ["clear", "goto:https://mail.qq.com/"]
