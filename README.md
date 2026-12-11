# Учебный конфигурационный язык — вариант 26

CLI-транслятор принимает текст DSL из stdin и выводит YAML в stdout. Синтаксический анализ выполняется библиотекой Lark (LALR); числа сохраняются как Decimal без потери точности. Константы вычисляются по порядку объявления.

## Синтаксис

Число: `\d*\.\d+`; имя: `[_a-zA-Z][_a-zA-Z0-9]*`; массив: `{ значение. значение. ... }`; константа: `(define имя значение)`; ссылка: `|имя|` (после определения). YAML-последовательности сохраняют вложенность.

## Установка и запуск

Python 3.10+: `python -m pip install -r requirements.txt`, `python -m unittest discover -s tests -v`, `python src/homework_v26.py < input.dsl`. Windows: `py -m pip install -r requirements.txt`, `py -m unittest discover -s tests -v`, `Get-Content input.dsl | py src/homework_v26.py`. `run.sh`/`run.bat` запускают CLI. Ошибки отправляются в stderr и возвращают ненулевой код.
