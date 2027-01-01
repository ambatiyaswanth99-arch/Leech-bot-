
import json
from pathlib import Path

SETTINGS_FILE = Path("data/user_settings.json")

DEFAULT_SETTINGS = {
    # YouTube
    "youtube_quality": "best",
    "youtube_audio_only": False,
    "youtube_playlist": False,

    # Download
    "download_mode": "leech",
    "upload_as_document": True,
    "custom_filename": True,

    # Torrent
    "torrent_enabled": True,

    # Cloud downloads
    "mega_enabled": True,
    "gdrive_enabled": True,
    "dropbox_enabled": True,
    "mediafire_enabled": True,

    # Archive
    "zip_extract_enabled": True,

    # Audio
    "audio_remove_enabled": True,
    "audio_reorder_enabled": True,

    # Video watermark
    "video_watermark": False,
    "watermark_text": "",
    "watermark_position": "bottom_right",
    "watermark_opacity": 70,
    "watermark_size": 24,

    # Thumbnail watermark
    "thumbnail_watermark": False,

    # Metadata
    "metadata_enabled": False,
    "save_default_metadata": False,
}

_user_settings = {}


def _load_settings():
    global _user_settings

    try:
        if SETTINGS_FILE.exists():
            with SETTINGS_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                _user_settings = data
    except (OSError, json.JSONDecodeError):
        _user_settings = {}


def _save_settings():
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = SETTINGS_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(_user_settings, file, indent=4)

    temporary_file.replace(SETTINGS_FILE)


def get_settings(user_id):
    user_id = str(user_id)

    settings = DEFAULT_SETTINGS.copy()
    saved = _user_settings.get(user_id, {})

    if isinstance(saved, dict):
        settings.update(saved)

    return settings


def update_setting(user_id, key, value):
    user_id = str(user_id)

    if key not in DEFAULT_SETTINGS:
        raise ValueError("Unknown setting")

    if isinstance(DEFAULT_SETTINGS[key], bool):
        if not isinstance(value, bool):
            raise ValueError("Setting must be True or False")

    elif isinstance(DEFAULT_SETTINGS[key], int):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("Setting must be an integer")

    elif isinstance(DEFAULT_SETTINGS[key], str):
        if not isinstance(value, str):
            raise ValueError("Setting must be text")

    if key in ("watermark_opacity",):
        value = max(0, min(100, value))

    if key in ("watermark_size",):
        value = max(1, min(200, value))

    if key == "youtube_quality":
        if value not in ("best", "1080p", "720p", "480p", "360p"):
            raise ValueError("Invalid YouTube quality")

    if key == "watermark_position":
        if value not in (
            "top_left",
            "top_right",
            "bottom_left",
            "bottom_right",
            "center",
        ):
            raise ValueError("Invalid watermark position")

    if user_id not in _user_settings:
        _user_settings[user_id] = {}

    _user_settings[user_id][key] = value
    _save_settings()

    return get_settings(user_id)


_load_settings()
