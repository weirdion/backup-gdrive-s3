import json

import pytest

import main
from rclone_config import GDriveToken, RCloneConfig

TOKEN = GDriveToken(access_token="access", refresh_token="refresh", expiry="2026-12-03T00:00:00Z")


@pytest.fixture
def saved(monkeypatch, tmp_path):
    """Run clean() in an empty directory and record what it would save."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SECRET_NAME", "test-secret")
    monkeypatch.setattr(main, "_init_secrets_manager_client", lambda: object())
    calls = []
    monkeypatch.setattr(main, "update_secrets", lambda client, name, token: calls.append(token))
    return calls


def test_saves_the_refreshed_token(saved):
    config = RCloneConfig()
    config.update_gdrive_token(TOKEN)
    config.save_to_file()

    main.clean()

    assert saved == [
        {
            "access_token": "access",
            "token_type": "Bearer",
            "refresh_token": "refresh",
            "expiry": "2026-12-03T00:00:00Z",
        }
    ]


def test_missing_config_keeps_the_stored_token(saved):
    with pytest.raises(SystemExit):
        main.clean()
    assert saved == []


def test_default_empty_token_keeps_the_stored_token(saved):
    RCloneConfig().save_to_file()

    with pytest.raises(SystemExit):
        main.clean()
    assert saved == []


def test_unparseable_token_keeps_the_stored_token(saved):
    config = RCloneConfig()
    config.save_to_file()
    text = config.file_path.read_text().replace(json.dumps(config.gdrive["token"]), "{not json")
    config.file_path.write_text(text)

    with pytest.raises(SystemExit):
        main.clean()
    assert saved == []
