# Minotaurus

Генератор датапака `minotaurus` для Minecraft Java 26.4.1 (формат датапака 129).

Сейчас функция `minotaurus:maze` — заглушка, которая выводит в чат версию генератора.

## Требования

- Python 3.10+ (стандартная библиотека, сторонних зависимостей нет)

## Сборка

```bash
python3 minotaurus.py                  # собрать датапак в папку dist/
python3 minotaurus.py --datapack DIR   # собрать датапак в указанную папку
```

В результате создаются:

```
dist/
├── pack.mcmeta
└── data/minotaurus/function/maze.mcfunction
```

## Установка

1. Скопируйте папку `dist/` в `saves/<мир>/datapacks/minotaurus/`.
2. В игре выполните `/reload`, затем `/function minotaurus:maze`.

## Структура проекта

- `minotaurus.py` — генератор датапака (настройки: версия, namespace, имя функции, `pack_format`)
- `dist/` — результат сборки (не хранится в git, см. `.gitignore`)
