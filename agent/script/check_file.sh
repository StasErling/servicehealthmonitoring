#!/bin/bash
# Проверка свежести файла
# Аргументы: $1 = file_path, $2 = max_age_sec
# Вывод: JSON в stdout {"status": "OK"|"FAIL"|"ERROR", "message": "..."}

FILE_PATH=$1
MAX_AGE=$2

# TODO: Проверить существование файла
# TODO: Получить время модификации (stat -c %Y)
# TODO: Сравнить с текущим временем (date +%s)
# TODO: Вернуть соответствующий JSON