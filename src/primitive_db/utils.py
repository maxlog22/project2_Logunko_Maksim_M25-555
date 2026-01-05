"""Вспомогательные функции для работы с файловой системой (загрузка/сохранение метаданных и данных таблиц)""" # noqa: E501

import json
import os

from .constants import DATA_DIR, META_FILE


def load_metadata(filepath=META_FILE):
    """Загружает метаданные из JSON-файла"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_metadata(data, filepath=META_FILE):
    """Сохраняет метаданные в JSON-файл"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_table_data(table_name, data_dir=DATA_DIR):
    """Загружает данные таблицы из JSON-файла"""
    os.makedirs(data_dir, exist_ok=True)
    filepath = os.path.join(data_dir, f"{table_name}.json")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_table_data(table_name, data, data_dir=DATA_DIR):
    """Сохраняет данные таблицы в JSON-файл"""
    os.makedirs(data_dir, exist_ok=True)
    filepath = os.path.join(data_dir, f"{table_name}.json")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)