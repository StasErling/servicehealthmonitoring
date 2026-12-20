# API веб-панели

| Запрос | Ответ |
| --- | --- |
| GET /api/v1/dashboard | Сводка для панели, включая график за последние 24 часа |
| GET /api/v1/machines/ | Массив машин с проверками |
| GET /api/v1/machines/1/status | Машина с ID 1 и её проверки |

При пустой базе сводка содержит два пустых массива. Для неизвестной машины сервер возвращает 404, при недоступной БД — 503.

## Пример ответа на GET /api/v1/dashboard

```json
{
    "machines": [
        {
            "id": 1,
            "hostname": "debian-01",
            "last_seen": "2026-12-20T07:02:08.242000Z",
            "connection": "ON",
            "checks": [
                {
                    "check_id": "ssh",
                    "check_type": "systemd",
                    "target": "ssh.service",
                    "interval_sec": 20,
                    "stale_after_sec": 60,
                    "executed_at": "2026-12-20T07:02:08.242000Z",
                    "status": "OK",
                    "message": "Служба запущена",
                    "freshness": "FRESH"
                },
                {
                    "check_id": "web",
                    "check_type": "http",
                    "target": "http://localhost:8080/health",
                    "interval_sec": 20,
                    "stale_after_sec": 60,
                    "executed_at": "2026-12-20T06:59:08.242000Z",
                    "status": "FAIL",
                    "message": "HTTP 503",
                    "freshness": "OLD"
                }
            ]
        },
        {
            "id": 2,
            "hostname": "debian-02",
            "last_seen": null,
            "connection": "WAIT",
            "checks": [
                {
                    "check_id": "ssh",
                    "check_type": "systemd",
                    "target": "ssh.service",
                    "interval_sec": 20,
                    "stale_after_sec": 60,
                    "executed_at": null,
                    "status": null,
                    "message": "",
                    "freshness": "WAIT"
                }
            ]
        }
    ],
    "history": [
        {
            "timestamp": "2026-12-20T06:59:00Z",
            "ok": 0,
            "fail": 1,
            "error": 0
        },
        {
            "timestamp": "2026-12-20T07:02:00Z",
            "ok": 1,
            "fail": 0,
            "error": 0
        }
    ]
}
```

## Как читать ответ

Панель запрашивает данные каждые 20 секунд. Время последней связи last_seen задаёт сервер при приёме отчёта. Время выполнения executed_at приходит от агента. При задержке доставки старый результат не должен стать новым.

- connection показывает состояние связи. WAIT — первого отчёта ещё нет, ON — прошло до 90 секунд включительно, LATE — больше 90 и до 300 секунд включительно, OFF — больше 300 секунд. На сервере пороги задают AGENT_TIMEOUT и OFFLINE_TIMEOUT. При изменении нужно согласовать пороги с фронтендом.
- freshness относится к отдельной проверке. WAIT — результата нет, FRESH — результат актуален, OLD — прошло больше stale_after_sec секунд. По умолчанию порог равен трём интервалам проверки.
- status хранит последний известный результат. OK — всё в порядке, FAIL — обнаружена проблема, ERROR — проверку выполнить не удалось. До первого результата status и executed_at равны null.
- history содержит по одной точке за каждую минуту с результатами. Для каждой пары машины и проверки учитывается последний результат за эту минуту. Минуты без данных пропускаются.

## Временное соглашение по базе

Для локальной проверки используем числовой machines.id. В config.type ожидается http, systemd или file. В config.config указываем строковые check_id и target, при необходимости interval_sec и stale_after_sec. ID проверки должен быть уникальным в пределах машины.

В check_results.timestamp записываем время выполнения, в comment — пояснение. Для связи с настройками нужны machine_id и check_id. Результаты без check_id или status пропускаются. При выборе другой схемы нужно обновить запросы, тип ID и локальный пример.
