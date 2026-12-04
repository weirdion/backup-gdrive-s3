from configparser import ConfigParser

from rclone_config import DEFAULTS, read_token, write_config

TOKEN = {"access_token": "a%b", "refresh_token": "refresh", "expiry": "2026-12-03T00:00:00Z"}


def _read(path):
    config = ConfigParser(interpolation=None)
    config.read(path)
    return config


def test_new_file_has_both_remotes_with_defaults(tmp_path):
    path = tmp_path / ".rclone.conf"

    write_config(TOKEN, path)

    config = _read(path)
    for section, defaults in DEFAULTS.items():
        assert dict(config[section]).items() >= defaults.items()
    assert read_token(path) == TOKEN  # '%' survives: no interpolation


def test_existing_values_override_defaults_and_unknown_keys_are_kept(tmp_path):
    path = tmp_path / ".rclone.conf"
    path.write_text(
        "[AWSS3]\nstorage_class = STANDARD\n\n"
        '[GDrive]\ntoken = {"refresh_token": "old"}\nroot_folder_id = abc\n'
    )

    write_config(TOKEN, path)

    config = _read(path)
    assert config["AWSS3"]["storage_class"] == "STANDARD"
    assert config["AWSS3"]["provider"] == "AWS"
    assert config["GDrive"]["root_folder_id"] == "abc"
    assert read_token(path) == TOKEN
