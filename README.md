# DSL to YAML — домашняя работа, вариант 26

CLI на Python читает из stdin и выводит YAML в stdout. Синтаксический разбор выполняется специализированной библиотекой Lark (LALR).

На этапе 2 добавлены вложенные массивы: `{ значение. значение. }`. Пример: `python src/homework_v26.py < input.dsl`. Установите `lark` по `requirements.txt`.
