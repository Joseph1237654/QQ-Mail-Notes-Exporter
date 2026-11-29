from __future__ import annotations

import pytest

from qq_notebook_exporter.config import Settings

qt_core = pytest.importorskip("PySide6.QtCore")

from qq_notebook_exporter.desktop import workers  # noqa: E402


@pytest.mark.parametrize(
    ("switch_account", "expected_events"),
    [
        (False, ["goto"]),
        (True, ["clear", "goto"]),
    ],
)
def test_login_worker_clears_session_only_when_switching_account(
    tmp_path,
    monkeypatch,
    switch_account: bool,
    expected_events: list[str],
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
        def goto(_url: str) -> None:
            events.append("goto")

        @staticmethod
        def wait_for_valid_sid(_timeout, validator) -> None:
            validator("sid")

    class FakeGateway:
        def __init__(self, _session, sid: str, **_kwargs) -> None:
            assert sid == "sid"

        @staticmethod
        def validate_session() -> int:
            return 2

    monkeypatch.setattr(workers, "BrowserSession", FakeSession)
    monkeypatch.setattr(workers, "QQMailNotebookGateway", FakeGateway)
    settings = Settings(
        output_dir=tmp_path / "exports",
        profile_dir=tmp_path / "profile",
        login_timeout=1,
    )
    worker = workers.LoginWorker(settings, switch_account=switch_account)

    worker.run()

    assert events == expected_events
