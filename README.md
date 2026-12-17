# Транслятор учебного конфигурационного языка в YAML (Вариант №18)

## 1. Общее описание

Инструмент командной строки для разбора, вычисления констант на этапе трансляции и преобразования конфигурационных файлов учебного конфигурационного языка (Вариант №18) в формат YAML.

Синтаксический разбор реализован с использованием специализированной библиотеки `pyparsing`. При обнаружении синтаксических или семантических ошибок (неизвестная или дублирующаяся константа, повторяющийся ключ словаря) программа выводит сообщение об ошибке в `stderr` и завершается с ненулевым кодом возврата.

### Поддерживаемый синтаксис

- **Однострочные комментарии**: `NB. текст комментария`
- **Числа**: положительные целые числа без ведущих нулей (`[1-9][0-9]*`)
- **Строки**: в двойных кавычках (`"Это строка"`)
- **Имена**: заглавные латинские буквы (`[A-Z]+`)
- **Словари**:
  ```text
  {
    имя = значение,
    имя = значение,
  }
  ```
- **Объявление константы на этапе трансляции**: `имя is значение;`
- **Вычисление константы на этапе трансляции**: `^[имя]`

## 2. Описание всех функций и настроек

### Модули проекта

- `src/parser.py`:
  - `build_grammar()` — строит грамматику языка на базе `pyparsing`.
  - `parse_config(source)` — выполняет синтаксический разбор строки и возвращает AST (`ProgramNode`), при ошибке выбрасывает `ConfigSyntaxError` с указанием строки и столбца.
- `src/evaluator.py`:
  - `evaluate_program(program)` — регистрирует объявленные константы и рекурсивно вычисляет итоговое значение конфигурации, проверяя семантические ограничения (`ConfigSemanticError`).
- `src/serializer.py`:
  - `serialize_yaml(value)` — преобразует вычисленную структуру (числа, строки, вложенные словари) в корректный YAML с безопасным экранированием строк.
- `src/cli.py`:
  - `translate_text(source)` — выполняет полный цикл трансляции строки.
  - `translate_file(input_path, output_path)` — читает входной файл и записывает результат в выходной YAML-файл.
  - `main(argv)` — точка входа CLI.

### Параметры командной строки

- `-i`, `--input` — путь к входному файлу на учебном конфигурационном языке (обязательный).
- `-o`, `--output` — путь к выходному файлу в формате YAML (обязательный).
- `-h`, `--help` — вывод справки по использованию.

## 3. Команды для сборки проекта и запуска тестов

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Запуск транслятора

Напрямую через Python:

```bash
python -m src -i examples/web_server.conf -o output.yaml
```

Или с помощью скриптов запуска:

- Linux / macOS:
  ```bash
  ./run.sh -i examples/web_server.conf -o output.yaml
  ```
- Windows:
  ```bat
  run.bat -i examples/web_server.conf -o output.yaml
  ```

### Запуск тестов

```bash
python -m unittest discover -s tests -v
```

## 4. Примеры использования

### Пример 1: Конфигурация веб-сервера (`examples/web_server.conf`)

Входной файл:

```text
NB. Конфигурация веб-сервера и подключения к базе данных

DEFAULTPORT is 8080;
DBHOST is "10.0.1.15";
TIMEOUTS is {
  CONNECT = 5,
  READ = 30,
  WRITE = 30,
};

{
  SERVICE = "billing-api",
  HTTP = {
    HOST = "0.0.0.0",
    PORT = ^[DEFAULTPORT],
    WORKERS = 4,
    TIMEOUTS = ^[TIMEOUTS],
  },
  DATABASE = {
    HOST = ^[DBHOST],
    PORT = 5432,
    NAME = "billing_prod",
    POOL = {
      MIN = 2,
      MAX = 20,
    },
  },
  LOGGING = {
    LEVEL = "info",
    FORMAT = "json",
  },
}
```

Команда:

```bash
python -m src -i examples/web_server.conf -o web_server.yaml
```

Результат (`web_server.yaml`):

```yaml
SERVICE: billing-api
HTTP:
  HOST: 0.0.0.0
  PORT: 8080
  WORKERS: 4
  TIMEOUTS:
    CONNECT: 5
    READ: 30
    WRITE: 30
DATABASE:
  HOST: 10.0.1.15
  PORT: 5432
  NAME: billing_prod
  POOL:
    MIN: 2
    MAX: 20
LOGGING:
  LEVEL: info
  FORMAT: json
```

### Пример 2: Конфигурация системы умного дома (`examples/smart_home.conf`)

Входной файл:

```text
NB. Конфигурация системы умного дома (освещение и климат-контроль)

BROKERHOST is "mqtt.home.local";
DAYTEMP is 22;
NIGHTTEMP is 19;

{
  SYSTEM = "smart-home-hub",
  MQTT = {
    HOST = ^[BROKERHOST],
    PORT = 1883,
    KEEPALIVE = 60,
  },
  ROOMS = {
    LIVING = {
      LIGHT = "warm",
      BRIGHTNESS = 80,
      TARGETTEMP = ^[DAYTEMP],
    },
    BEDROOM = {
      LIGHT = "dim",
      BRIGHTNESS = 25,
      TARGETTEMP = ^[NIGHTTEMP],
    },
  },
}
```

Команда:

```bash
python -m src -i examples/smart_home.conf -o smart_home.yaml
```

Результат (`smart_home.yaml`):

```yaml
SYSTEM: smart-home-hub
MQTT:
  HOST: mqtt.home.local
  PORT: 1883
  KEEPALIVE: 60
ROOMS:
  LIVING:
    LIGHT: warm
    BRIGHTNESS: 80
    TARGETTEMP: 22
  BEDROOM:
    LIGHT: dim
    BRIGHTNESS: 25
    TARGETTEMP: 19
```
