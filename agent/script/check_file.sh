#!/bin/bash
# Проверка свежести файла
# Аргументы: $1 = file_path, $2 = max_age_sec
# Вывод: JSON в stdout {"status": "OK"|"FAIL"|"ERROR", "message": "..."}

FILE_PATH=$1
MAX_AGE=$2


if [ ! "$#" -eq 2 ]; then
  echo '{"status": "ERROR", "message": "exactly two arguments required."}'
  exit 1
fi

if [[ ! "$MAX_AGE" =~ ^[0-9]+$ ]]; then
  echo '{"status": "ERROR", "message": "second argument is not a number."}'
  exit 1
fi

# TODO: Проверить существование файла
if [[ ! -f "$FILE_PATH" ]]; then
  echo '{"status": "ERROR", "message": "file does not exist."}'
  exit 1
fi


# TODO: Получить время модификации (stat -c %Y)
FILE_TIME=$(stat -c %Y "$FILE_PATH")

# TODO: Сравнить с текущим временем (date +%s)
CURRENT_TIME=$(date +%s)
FILE_AGE=$((CURRENT_TIME - FILE_TIME))
if [[ "$FILE_AGE" -le "$MAX_AGE" ]]; then
  echo '{"status": "OK", "message": "file is up-to-date"}'
else
  echo  '{"status": "FAIL", "message": "file is outdated"}'
  exit 1
fi
# TODO: Вернуть соответствующий JSON