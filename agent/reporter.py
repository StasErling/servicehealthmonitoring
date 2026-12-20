import requests
import time
import logging
from dataclasses import asdict
from typing import List, Dict, Optional
from agent.config_loader import CheckResult

logger = logging.getLogger(__name__)


def send_report(
        server_url: str,
        machine_id: str,
        token: str,
        results: List[CheckResult]
) -> Dict:
    """
    Отправляет отчет о проверках на центральный сервер.

    Args:
        server_url: Базовый URL центрального сервера.
        machine_id: Идентификатор машины.
        token: Токен авторизации.
        results: Список результатов выполненных проверок.

    Returns:
        Словарь с ответом сервера. В случае сетевой ошибки возвращает
        {"status": "error", "message": "<описание ошибки>"}.
    """
    endpoint = f"{server_url.rstrip('/')}/api/v1/agent/report"

    payload = {
        "machine_id": machine_id,
        "token": token,
        "timestamp": time.time(),
        "results": [asdict(result) for result in results]
    }

    try:
        # Таймаут 10 секунд, чтобы агент не зависал навсегда при проблемах на сервере
        response = requests.post(endpoint, json=payload, timeout=10)
        response.raise_for_status()  # Вызовет исключение для 4xx и 5xx кодов

        return response.json()

    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP ошибка при отправке отчета: {e}. Ответ: {response.text}")
        return {"status": "error", "message": f"HTTP {response.status_code}"}
    except requests.exceptions.ConnectionError:
        logger.error("Ошибка соединения с центральным сервером (нет сети или сервер недоступен)")
        return {"status": "error", "message": "Connection failed"}
    except requests.exceptions.Timeout:
        logger.error("Превышено время ожидания ответа от сервера")
        return {"status": "error", "message": "Request timeout"}
    except requests.exceptions.RequestException as e:
        logger.error(f"Непредвиденная сетевая ошибка: {e}")
        return {"status": "error", "message": str(e)}
    except ValueError:
        # Если сервер вернул не JSON
        logger.error("Сервер вернул ответ, не являющийся валидным JSON")
        return {"status": "error", "message": "Invalid JSON response from server"}


def extract_config_update(response: Dict) -> Optional[Dict]:
    """
    Безопасно извлекает обновление конфигурации из ответа сервера.

    Args:
        response: Словарь, полученный от сервера.

    Returns:
        Словарь с обновлением конфигурации, если статус "accepted" и поле присутствует.
        Иначе возвращает None.
    """
    if not isinstance(response, dict):
        return None

    if response.get("status") == "accepted" and "config_update" in response:
        update = response["config_update"]
        if isinstance(update, dict):
            return update

    return None
