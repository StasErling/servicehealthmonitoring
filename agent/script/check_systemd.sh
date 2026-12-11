#!/bin/bash
# Проверка состояния systemd-службы
# Аргументы: $1 = service_name
# Вывод: JSON в stdout {"status": "OK"|"FAIL"|"ERROR", "message": "..."}

SERVICE_NAME=$1

# TODO: Проверить, что передан ровно 1 аргумент
# TODO: Выполнить systemctl is-active "$SERVICE_NAME"
# TODO: Если active -> {"status": "OK", "message": "Service is active"}
# TODO: Если inactive/failed -> {"status": "FAIL", "message": "Service is ..."}
# TODO: Если службы нет -> {"status": "ERROR", "message": "Unit not found"}