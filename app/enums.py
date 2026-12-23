from enum import Enum


class CheckType(str, Enum):
    SYSTEMD = "systemd"
    HTTP = "http"
    FILE = "file"


class CheckStatus(str, Enum):
    OK = "OK"
    FAIL = "FAIL"
    ERROR = "ERROR"


class FreshnessStatus(str, Enum):
    FRESH = "FRESH"
    STALE = "STALE"
    OFFLINE = "OFFLINE"


class CombinedStatus(str, Enum):
    WORKS = "Работает"
    PROBLEM = "Проблема"
    CHECK_ERROR = "Ошибка проверки"
    LAST_KNOWN_OK = "Последний известный OK"
    NO_FRESH_DATA = "Нет свежих данных"
    AGENT_UNAVAILABLE = "Агент недоступен"