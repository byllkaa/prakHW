# Учебный конфигурационный язык — вариант 26

CLI-транслятор принимает DSL из stdin, выводит YAML в stdout; специализированный parser — Lark (LALR). Decimal сохраняет десятичную точность, объявления констант вычисляются в исходном порядке.

## Синтаксис

- число: `\d*\.\d+` (например, `.25`, `12.50`);
- имя: `[_a-zA-Z][_a-zA-Z0-9]*`;
- массив: `{ значение. значение. ... }`, в том числе вложенный;
- объявление: `(define имя значение)`;
- ссылка: `|имя|`, только после определения.

Несколько верхнеуровневых значений выводятся YAML-последовательностью; пустой документ — `[]`.

## Установка, тесты и запуск

Python 3.10+: `python -m pip install -r requirements.txt`, `python -m unittest discover -s tests -v`, затем `python src/homework_v26.py < examples/science.dsl`. Windows: `py -m pip install -r requirements.txt`, `py -m unittest discover -s tests -v`, `Get-Content examples/science.dsl | py src/homework_v26.py`.

`examples/science.dsl` описывает калибровку лабораторных наблюдений; `examples/commerce.dsl` — торговые тарифы и лимиты.
