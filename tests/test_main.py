import json
from typing import Any

import pytest

import main
import rclone_config

TOKEN = {
    "access_token": "access",
    "token_type": "Bearer",
    "refresh_token": "refresh",
    "expiry": "2026-12-03T00:00:00Z",
}


@pytest.fixture
def secret(monkeypatch, tmp_path):
    """A fake Secrets Manager holding one secret; run in an empty directory."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AWS_SECRET_ARN", "test-secret")
    monkeypatch.setattr(main, "_init_secrets_manager_client", lambda: object())
    store: dict[str, Any] = {"value": dict(TOKEN), "writes": 0}

    def get(client, name):
        return json.loads(json.dumps(store["value"]))

    def update(client, name, token):
        store["value"] = token
        store["writes"] += 1

    monkeypatch.setattr(main, "get_drive_token", get)
    monkeypatch.setattr(main, "save_drive_token", update)
    return store


def test_round_trip_keeps_every_token_field(secret):
    # A newer rclone may add fields this code doesn't know about; they must survive.
    secret["value"] = {**TOKEN, "expires_in": 3599}

    main.setup()
    main.clean()

    assert secret["value"] == {**TOKEN, "expires_in": 3599}
    assert secret["writes"] == 1


def test_clean_saves_the_token_rclone_refreshed(secret):
    main.setup()
    config = rclone_config.CONFIG_PATH.read_text()
    rclone_config.CONFIG_PATH.write_text(config.replace('"access"', '"refreshed"'))

    main.clean()

    assert secret["value"]["access_token"] == "refreshed"


def test_setup_refuses_a_secret_without_refresh_token(secret):
    secret["value"] = {**TOKEN, "refresh_token": ""}

    with pytest.raises(SystemExit):
        main.setup()
    assert not rclone_config.CONFIG_PATH.exists()


def test_clean_without_config_keeps_the_stored_token(secret):
    with pytest.raises(SystemExit):
        main.clean()
    assert secret["writes"] == 0


@pytest.mark.parametrize(
    "token_line",
    [
        "",  # no token key at all
        "token = {not json\n",
        'token = {"access_token": "access", "refresh_token": ""}\n',
        'token = ["not", "a", "dict"]\n',
    ],
)
def test_clean_with_unusable_token_keeps_the_stored_token(secret, token_line):
    rclone_config.CONFIG_PATH.write_text(f"[GDrive]\ntype = drive\n{token_line}")

    with pytest.raises(SystemExit):
        main.clean()
    assert secret["writes"] == 0
