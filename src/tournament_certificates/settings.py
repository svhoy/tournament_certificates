import json


def get_settings():
    return json.load(open("config/settings.json"))


def get_setting(key: str) -> str | int:
    settings = get_settings()
    return settings.get(key)


def set_setting(key: str, value) -> None:
    settings = get_settings()
    settings[key] = value
    with open("config/settings.json", "w") as f:
        json.dump(settings, f, indent=4)
