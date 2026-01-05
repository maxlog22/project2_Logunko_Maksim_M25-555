"""Основная бизнес-логика (создание/удаление таблиц, CRUD-операции)"""

from .constants import DATA_DIR, META_FILE, VALID_TYPES
from .parser import QueryParser
from .utils import load_metadata, load_table_data, save_metadata, save_table_data

# Пытаемся импортировать декораторы разными способами
try:
    # Способ 1: из src
    from src.decorators import confirm_action, create_cacher, handle_db_errors, log_time
except ImportError:
    try:
        # Способ 2: абсолютный импорт
        from decorators import confirm_action, create_cacher, handle_db_errors, log_time
    except ImportError:
        # Способ 3: относительный импорт с изменением sys.path
        import os
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from decorators import confirm_action, create_cacher, handle_db_errors, log_time


class Database:
    """Класс для управления базой данных"""
    
    def __init__(self, meta_file=META_FILE):
        self.meta_file = meta_file
        self.metadata = load_metadata(meta_file)
        self.parser = QueryParser()
        # Создаем кэшер для кэширования запросов
        self.cacher = create_cacher()
    
    def _validate_column_spec(self, column_spec):
        """Проверяет корректность спецификации столбца"""
        if ':' not in column_spec:
            return False, f"Некорректный формат столбца: {column_spec}"
        
        col_name, col_type = column_spec.split(':', 1)
        if col_type not in VALID_TYPES:
            return False, f"Неподдерживаемый тип данных: {col_type}"
        
        return True, (col_name.strip(), col_type)
    
    @handle_db_errors
    def create_table(self, table_name, columns_spec):
        """Создает новую таблицу."""
        # Проверяем, существует ли уже таблица
        if table_name in self.metadata:
            return False, f'Таблица "{table_name}" уже существует.'
        
        # Обрабатываем столбцы
        columns = [('ID', 'int')]  # Автоматически добавляем ID
        for col_spec in columns_spec:
            is_valid, result = self._validate_column_spec(col_spec)
            if not is_valid:
                return False, result
            columns.append(result)
        
        # Сохраняем таблицу в метаданных
        self.metadata[table_name] = {
            'columns': columns,
            'data_file': f"{DATA_DIR}/{table_name}.json"
        }
        
        save_metadata(self.metadata, self.meta_file)
        
        # Формируем сообщение об успехе
        columns_str = ', '.join([f'{col}:{typ}' for col, typ in columns])
        return True, f'Таблица "{table_name}" успешно создана со столбцами: {columns_str}' # noqa: E501
    
    @handle_db_errors
    @confirm_action("удаление таблицы")
    def drop_table(self, table_name):
        """Удаляет таблицу."""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        # Удаляем файл с данными, если он существует
        import os
        data_file = self.metadata[table_name].get('data_file', f"{DATA_DIR}/{table_name}.json") # noqa: E501
        if os.path.exists(data_file):
            os.remove(data_file)
        
        del self.metadata[table_name]
        save_metadata(self.metadata, self.meta_file)
        
        # Очищаем кэш при удалении таблицы
        self.cacher['clear_cache']()
        
        return True, f'Таблица "{table_name}" успешно удалена.'
    
    @handle_db_errors
    def list_tables(self):
        """Возвращает список всех таблиц"""
        return list(self.metadata.keys())
    
    def get_metadata(self):
        """Возвращает текущие метаданные"""
        return self.metadata
    
    @handle_db_errors
    def table_info(self, table_name):
        """Возвращает информацию о таблице"""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        table_meta = self.metadata[table_name]
        columns = table_meta['columns']
        
        # Загружаем данные для подсчета записей
        data = load_table_data(table_name)
        record_count = len(data)
        
        columns_str = ', '.join([f'{col}:{typ}' for col, typ in columns])
        return True, f'Таблица: {table_name}\nСтолбцы: {columns_str}\nКоличество записей: {record_count}' # noqa: E501
    
    @handle_db_errors
    @log_time
    def insert(self, table_name, values):
        """Добавляет запись в таблицу."""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        table_meta = self.metadata[table_name]
        columns = table_meta['columns']
        
        # Проверяем количество значений (без ID)
        if len(values) != len(columns) - 1:
            return False, f'Неверное количество значений. Ожидается {len(columns)-1}, получено {len(values)}.' # noqa: E501
        
        # Загружаем существующие данные
        data = load_table_data(table_name)
        
        # Генерируем ID
        next_id = 1
        if data:
            next_id = max(record['ID'] for record in data) + 1
        
        # Создаем новую запись
        new_record = {'ID': next_id}
        
        # Проверяем типы и добавляем значения
        for i, (col_name, col_type) in enumerate(columns[1:], 0):
            value_str = values[i]
            value = self.parser.parse_value(value_str)
            
            # Проверяем тип
            if col_type == 'int' and not isinstance(value, int):
                return False, f'Неверный тип для столбца {col_name}. Ожидается int.'
            elif col_type == 'str' and not isinstance(value, str):
                # Если передано число или булево значение в строковом поле
                if isinstance(value, bool):
                    value = str(value)
                elif isinstance(value, int):
                    value = str(value)
            elif col_type == 'bool' and not isinstance(value, bool):
                # Пытаемся преобразовать строку в bool
                if isinstance(value, str):
                    if value.lower() in ['true', '1', 'yes']:
                        value = True
                    elif value.lower() in ['false', '0', 'no']:
                        value = False
                    else:
                        return False, f'Неверный тип для столбца {col_name}. Ожидается bool.' # noqa: E501
                elif isinstance(value, int):
                    value = bool(value)
                else:
                    return False, f'Неверный тип для столбца {col_name}. Ожидается bool.' # noqa: E501
            
            new_record[col_name] = value
        
        # Добавляем запись
        data.append(new_record)
        save_table_data(table_name, data)
        
        # Очищаем кэш для этой таблицы
        self.cacher['clear_cache']()
        
        return True, f'Запись с ID={next_id} успешно добавлена в таблицу "{table_name}".' # noqa: E501
    
    @handle_db_errors
    @log_time
    def select(self, table_name, where_clause=None):
        """Выбирает записи из таблицы."""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        # Создаем ключ для кэша
        if where_clause:
            cache_key = f"select_{table_name}_where_{where_clause['column']}_{where_clause['value']}" # noqa: E501
        else:
            cache_key = f"select_{table_name}_all"
        
        # Используем кэшер
        def fetch_data():
            # Загружаем данные
            data = load_table_data(table_name)
            
            if not data:
                return True, []  # Пустой результат
            
            # Фильтруем данные по условию WHERE
            if where_clause:
                column = where_clause['column']
                value = self.parser.parse_value(where_clause['value'])
                
                # Преобразуем значение для сравнения
                if isinstance(value, str):
                    # Для строковых значений
                    filtered_data = [
                        record for record in data 
                        if str(record.get(column, '')) == value
                    ]
                else:
                    # Для числовых и булевых значений
                    filtered_data = [
                        record for record in data 
                        if record.get(column) == value
                    ]
                data = filtered_data
            
            return True, data
        
        # Получаем данные через кэшер
        return self.cacher['cache_result'](cache_key, fetch_data)
    
    @handle_db_errors
    def update(self, table_name, set_clause, where_clause):
        """Обновляет записи в таблице"""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        table_meta = self.metadata[table_name]
        columns_dict = dict(table_meta['columns'])
        
        # Проверяем существование столбца для SET
        set_column = set_clause['column']
        if set_column not in columns_dict:
            return False, f'Столбец "{set_column}" не существует в таблице "{table_name}".' # noqa: E501
        
        # Загружаем данные
        data = load_table_data(table_name)
        
        if not data:
            return False, f'В таблице "{table_name}" нет данных для обновления.'
        
        # Преобразуем новое значение
        new_value = self.parser.parse_value(set_clause['value'])
        
        # Проверяем тип нового значения
        col_type = columns_dict[set_column]
        if col_type == 'int' and not isinstance(new_value, int):
            return False, f'Неверный тип для столбца {set_column}. Ожидается int.'
        elif col_type == 'bool' and not isinstance(new_value, bool):
            # Пытаемся преобразовать
            if isinstance(new_value, str):
                if new_value.lower() in ['true', '1', 'yes']:
                    new_value = True
                elif new_value.lower() in ['false', '0', 'no']:
                    new_value = False
                else:
                    return False, f'Неверный тип для столбца {set_column}. Ожидается bool.' # noqa: E501
            else:
                return False, f'Неверный тип для столбца {set_column}. Ожидается bool.'
        
        # Фильтруем записи для обновления
        updated_ids = []
        if where_clause:
            where_column = where_clause['column']
            where_value = self.parser.parse_value(where_clause['value'])
            
            for record in data:
                # Сравниваем значения с учетом типа
                record_value = record.get(where_column)
                if isinstance(record_value, bool) or isinstance(where_value, bool):
                    # Для булевых значений сравниваем как булевы
                    if str(record_value).lower() == str(where_value).lower():
                        record[set_column] = new_value
                        updated_ids.append(record['ID'])
                elif record_value == where_value:
                    record[set_column] = new_value
                    updated_ids.append(record['ID'])
        else:
            # Обновляем все записи
            for record in data:
                record[set_column] = new_value
                updated_ids.append(record['ID'])
        
        if updated_ids:
            save_table_data(table_name, data)
            
            # Очищаем кэш при обновлении данных
            self.cacher['clear_cache']()
            
            if len(updated_ids) == 1:
                return True, f'Запись с ID={updated_ids[0]} в таблице "{table_name}" успешно обновлена.' # noqa: E501
            else:
                return True, f'{len(updated_ids)} записей в таблице "{table_name}" успешно обновлены.' # noqa: E501
        else:
            return False, f'Не найдено записей для обновления в таблице "{table_name}".'
    
    @handle_db_errors
    @confirm_action("удаление записей")
    def delete(self, table_name, where_clause):
        """Удаляет записи из таблицы."""
        if table_name not in self.metadata:
            return False, f'Таблица "{table_name}" не существует.'
        
        # Загружаем данные
        data = load_table_data(table_name)
        
        if not data:
            return False, f'В таблице "{table_name}" нет данных для удаления.'
        
        # Фильтруем записи для удаления
        if where_clause:
            column = where_clause['column']
            value = self.parser.parse_value(where_clause['value'])
            
            # Находим ID удаляемых записей
            deleted_ids = []
            new_data = []
            
            for record in data:
                if record.get(column) == value:
                    deleted_ids.append(record['ID'])
                else:
                    new_data.append(record)
            
            if deleted_ids:
                save_table_data(table_name, new_data)
                
                # Очищаем кэш при удалении данных
                self.cacher['clear_cache']()
                
                return True, f'Запись(и) с ID={", ".join(map(str, deleted_ids))} успешно удалена(ы) из таблицы "{table_name}".' # noqa: E501
            else:
                return False, f'Не найдено записей для удаления в таблице "{table_name}".' # noqa: E501
        else:
            # Если нет условия WHERE, не позволяем удалять все
            return False, 'Для удаления всех записей используйте явное условие или команду drop_table' # noqa: E501
    
    def get_cache_stats(self):
        """Получить статистику кэша"""
        return self.cacher['get_stats']()
    
    def clear_cache(self):
        """Очистить кэш"""
        return self.cacher['clear_cache']()