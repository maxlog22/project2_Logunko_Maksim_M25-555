# project2_Logunko_Maksim_M25-555

# Проект "Примитивная база данных"
## Описание проекта:
Проект представляет собой разработку полноценного консольного приложения-базы данных на Python, упакованного как самостоятельный пакет. Приложение имитирует работу с базой данных через интерактивный командный интерфейс.

### Ключевые цели проекта
1. Освоение современных инструментов разработки Python-пакетов
2. Практическое применение продвинутых возможностей Python
3. Создание полностью автономного приложения, готового к установке и использованию

## Технологический стек
### Основные инструменты:
- Poetry - управление зависимостями, сборка и публикация пакетов
- Ruff - линтинг и форматирование кода (аналог flake8 + black)
- Git - контроль версий с применением Gitflow/GitHub Flow
- Makefile - автоматизация рутинных задач

### Библиотеки:
- prompt - интерактивный ввод данных от пользователя
- prettytable - форматированный вывод табличных данных
- json - работа с файлами данных
- shlex - безопасный парсинг команд (Unix-only)
- time - измерение времени выполнения

## Особенности реализации
### Подход к программированию:
Основной подход - процедурное программирование, но опытные разработчики могут использовать ООП-парадигму для отдельных компонентов.

### Системные требования:
- ОС: желательно Linux (Ubuntu, Debian, Kali, Manjaro) или macOS
- Python: версия 3.12 и выше
- Pip: версия 19 и выше
- Poetry: версия 1.2.0 и выше


**Примечание:** Проект был реализован на ОС Windows через Git-Bas MINGW64. Поэтому сценарий с *Makefile не работает* - для работы с poetry команды выполняются напрямую. Также *на Windows отсутствует возможность записывать код через asciinema*, поэтому запись будет осуществленая через обычную запись с экрана компьютера.

## Инструкция по установке poetry и созданию архитектуры проекта
1. Предварительная проверка наличия установленной свежей версии pip
```bash
$  python -m pip --version
'''pip 25.3 from C:\Users\logun\project2_Logunko_Maksim_M25-555\.venv\Lib\site-packages
\pip (python 3.12)'''
```
2. Установка pipx с помощью pip
```bash
$ pip install pipx
```
3.  Добавление директории pipx в PATH
Эта команда гарантирует, что исполняемые файлы, установленные через pipx, будут доступны из любой точки в командной строке.
```bash
$ pipx ensurepath
```
3. Для вступления изменений в переменной PATH силу необходимо перезапустить Git Bash.
4. Уставновка Poetry с помощью pipx
```bash
$ pipx install poetry
''''poetry' already seems to be installed. Not modifying existing installation in
'C:\Users\logun\pipx\venvs\poetry'. Pass '--force' to force installation.'''
```
5. Проверка завершения установки Poetry
```bash
$ poetry --version
'''Poetry (version 2.2.1)'''
```
6. Созданим репозиторий на GitHub и клонируем его локально
```bash
$  git clone https://github.com/maxlog22/project2_Logunko_Maksim_M25-555.git
```
7. Настройка poetry так, чтобы тот создавал виртуальные окружения в директории проекта 
```bash
$  poetry config virtualenvs.in-project true
```
8. Инициализируем наш python-пакет внутри корневой директории проекта
```bash
$   poetry init 
```
9. Внутри корневой директории создадим директорию src, а в ней поддиректорию primitive_db
```bash
$   mkdir src
$   cd src/
$   mkdir primitive_db 
```
10. Добавим в директории src/ и src/primitive_db/ по пустому файлу __init__.py, т.к. эти директории образуют иерархию python packages
```bash
$   touch __init__.py
$   cd primitive_db/
$   touch __init__.py
```
11. Добавим в директорию src/primitive_db/ модуль main.py
```bash
$   touch main.py
```
12. Добавим в модуль main.py следующую конструкцию:
def main():
    print("DB project is running!")


if __name__ == "__main__":
    main()

13. Сформируем файл pyproject.toml следующим образом:
[project]
name = "project2-logunko-maksim-m25-555"
version = "0.1.0"
description = ""
authors = [
    {name = "Maksim"}
]
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "prompt (>=0.4.1,<0.5.0)",
    "prettytable (>=3.17.0,<4.0.0)"
]


[build-system]
requires = ["poetry-core>=2.0.0,<3.0.0"]
build-backend = "poetry.core.masonry.api"

[tool.poetry]
 packages = [
     { include = "src" },
 ]
 
[tool.poetry.scripts]
project = "src.primitive_db.main:main"

14. Запустим модуль main.py:
```bash
$   poetry run python -m src.primitive_db.main
'''DB project is running!'''
```

15. Выполним установку пакета:
```bash
$   poetry install
'''Installing dependencies from lock file

No dependencies to install or update

Installing the current project: project2-logunko-maksim-m25-555 (0.1.0)
'''
```
Poetry создал виртуальное окружение и установил в него пакет.

15. Проверим работает ли скрипт после успешной установки пакета:
```bash
$   poetry run project
'''DB project is running!'''
```

## Итоговая версия иерархии проекта:

```bash
project2_Logunko_Maksim_M25-555/
├── dist/
├── data/
├── src/
│   ├── __init__.py
│   ├── decorators.py
│   └── primitive_db/
│       ├── __init__.py
│       ├── constants.py
│       ├── engine.py
│       ├── parser.py
│       ├── utils.py
│       ├── core.py
│       └── main.py
│
├── Makefile
├── poetry.lock
├── pyproject.toml
├── README.md
├── db_meta.json
└── .gitignore 
```

## Файл Makefile
Файл Makefile заполнен, но на Windows не получилось его реализовать, 
поэтому все команды выполнялись через явное их указание

C:\Users\logun\project2_Logunko_Maksim_M25-555\Makefile
```bash
install:
    poetry install

project:
    poetry run project

build:
    poetry build

publish:
    poetry publish --dry-run

package-install:
    python -m pip install dist/*.whl

lint:
    poetry run ruff check .
```

## Демонстрация записи
Т.к. проект был реализован на Windows, то продемонстрировать запись кода через asciinema не получится,
поэтому было принято решение продемонстрировать напрямую через запись экрана. 
Ссылка на запись: https://drive.google.com/file/d/1i87CBQpnBtKGsoxIte-rIrjYwn2NGTJt/view?usp=sharing


