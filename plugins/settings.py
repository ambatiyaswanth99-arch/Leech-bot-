DEFAULT_SETTINGS = {
    "video_watermark": False,
    "thumbnail_watermark": False,
    "metadata_enabled": False,
    "audio_remove_enabled": True,
    "audio_reorder_enabled": True,
    "save_default_metadata": False,
    "watermark_text": "",
    "watermark_position": "bottom_right",
    "watermark_opacity": 70,
    "watermark_size": 24,
}

_user_settings = {}


def get_settings(user_id):
    return _user_settings.get(
        user_id, DEFAULT_SETTINGS.copy()
    )


def update_setting(user_id, key, value):
    if key not in DEFAULT_SETTINGS:
        raise ValueError("Unknown setting")

    settings = get_settings(user_id)
    settings[key] = value
    _user_settings[user_id] = settings

    return settings
