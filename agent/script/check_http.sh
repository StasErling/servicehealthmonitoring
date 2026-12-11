#!/bin/bash
# Проверка HTTP-эндпоинта
# Аргументы: $1 = url, $2 = timeout_sec, $3 = expected_code
# Вывод: JSON в stdout {"status": "OK"|"FAIL"|"ERROR", "message": "..."}

URL=$1
TIMEOUT=$2
EXPECTED_CODE=$3

# TODO: Использовать curl с таймаутом
# TODO: Сравнить полученный код с $EXPECTED_CODE
# TODO: Вернуть соответствующий JSON