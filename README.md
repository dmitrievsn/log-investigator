# Log Investigator (Python)

Учебная CLI-утилита для анализа логов: фильтры и отчёт по частым событиям/ошибкам.
Ориентирована на Linux-логи, удобно использовать с `journalctl`.

## Возможности
- Чтение логов из файла или из stdin (`-`)
- Фильтры: `--contains`, `--exclude`
- Отчёт Top-N частых событий
- Режимы ключа подсчёта (`--key`):
  - `svcmsg` (по умолчанию): `service: message`
  - `svc`: только сервис
  - `msg`: только сообщение
  - `line`: вся строка
- Нормализация динамических частей (числа, hex, uuid, ip) для группировки похожих событий  
  (можно отключить `--no-normalize`)

## Требования
- Python 3.x (stdlib)

## Запуск
### Из файла
```bash
python3 log_investigator.py examples/sample.log --key svcmsg --top 10
