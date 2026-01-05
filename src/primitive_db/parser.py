"""Функции для разбора сложных команд"""
import shlex


class QueryParser:
    """Парсер SQL-подобных команд"""
    
    @staticmethod
    def parse_insert(query):
        """
        Парсит команду INSERT INTO.
        Формат: insert into <table> values (<value1>, <value2>, ...)
        """
        parts = shlex.split(query, posix=False)
        
        if len(parts) < 4 or parts[0].lower() != 'insert' or parts[1].lower() != 'into':
            return None
        
        table_name = parts[2]
        
        # Находим начало values
        values_start = -1
        for i, part in enumerate(parts):
            if part.lower() == 'values':
                values_start = i
                break
        
        if values_start == -1:
            return None
        
        # Объединяем оставшиеся части и удаляем скобки
        values_str = ' '.join(parts[values_start + 1:])
        values_str = values_str.strip('()')
        
        # Парсим значения с учетом кавычек и запятых
        values = []
        current = ''
        in_quotes = False
        quote_char = None
        
        for char in values_str:
            if char in ('"', "'") and not in_quotes:
                in_quotes = True
                quote_char = char
                current += char
            elif char == quote_char and in_quotes:
                in_quotes = False
                current += char
            elif char == ',' and not in_quotes:
                values.append(current.strip())
                current = ''
            else:
                current += char
        
        if current:
            values.append(current.strip())
        
        return {
            'table': table_name,
            'values': values
        }
    
    @staticmethod
    def parse_select(query):
        """
        Парсит команду SELECT FROM.
        Формат: select from <table> [where <column> = <value>]
        """
        parts = shlex.split(query, posix=False)
        
        if len(parts) < 3 or parts[0].lower() != 'select' or parts[1].lower() != 'from':
            return None
        
        table_name = parts[2]
        where_clause = None
        
        if len(parts) > 3 and parts[3].lower() == 'where':
            # Собираем оставшуюся часть условия
            condition_parts = parts[4:]
            if '=' in condition_parts:
                # Находим индекс знака равенства
                eq_index = condition_parts.index('=')
                if eq_index > 0 and eq_index < len(condition_parts) - 1:
                    column = ' '.join(condition_parts[:eq_index]).strip()
                    value = ' '.join(condition_parts[eq_index + 1:]).strip()
                    where_clause = {
                        'column': column,
                        'value': value.strip('"\'')
                    }
        
        return {
            'table': table_name,
            'where': where_clause
        }
    
    @staticmethod
    def parse_update(query):
        """
        Парсит команду UPDATE.
        Формат: update <table> set <column> = <value> where <column> = <value>
        """
        parts = shlex.split(query, posix=False)
        
        if len(parts) < 6 or parts[0].lower() != 'update':
            return None
        
        table_name = parts[1]
        
        # Находим индексы 'set' и 'where'
        set_idx = -1
        where_idx = -1
        
        for i, part in enumerate(parts):
            if part.lower() == 'set':
                set_idx = i
            elif part.lower() == 'where':
                where_idx = i
        
        if set_idx == -1:
            return None
        
        # Парсим SET часть (от set_idx+1 до where_idx или до конца)
        if where_idx != -1:
            set_parts = parts[set_idx + 1:where_idx]
        else:
            set_parts = parts[set_idx + 1:]
        
        # Объединяем и парсим SET условие
        set_str = ' '.join(set_parts)
        if '=' not in set_str:
            return None
        
        set_column, set_value = set_str.split('=', 1)
        set_column = set_column.strip()
        set_value = set_value.strip().strip('"\'')
        
        set_clause = {
            'column': set_column,
            'value': set_value
        }
        
        # Парсим WHERE часть
        where_clause = None
        if where_idx != -1:
            where_parts = parts[where_idx + 1:]
            where_str = ' '.join(where_parts)
            if '=' in where_str:
                where_column, where_value = where_str.split('=', 1)
                where_column = where_column.strip()
                where_value = where_value.strip().strip('"\'')
                where_clause = {
                    'column': where_column,
                    'value': where_value
                }
        
        return {
            'table': table_name,
            'set': set_clause,
            'where': where_clause
        }
    
    @staticmethod
    def parse_delete(query):
        """
        Парсит команду DELETE FROM.
        Формат: delete from <table> where <column> = <value>
        """
        parts = shlex.split(query, posix=False)
        
        if len(parts) < 4 or parts[0].lower() != 'delete' or parts[1].lower() != 'from':
            return None
        
        table_name = parts[2]
        where_clause = None
        
        if len(parts) > 3 and parts[3].lower() == 'where':
            # Собираем оставшуюся часть условия
            condition_parts = parts[4:]
            if '=' in condition_parts:
                # Находим индекс знака равенства
                eq_index = condition_parts.index('=')
                if eq_index > 0 and eq_index < len(condition_parts) - 1:
                    column = ' '.join(condition_parts[:eq_index]).strip()
                    value = ' '.join(condition_parts[eq_index + 1:]).strip()
                    where_clause = {
                        'column': column,
                        'value': value.strip('"\'')
                    }
        
        return {
            'table': table_name,
            'where': where_clause
        }
    
    @staticmethod
    def parse_value(value_str):
        """Преобразует строковое значение в соответствующий тип"""
        value_str = value_str.strip().strip('"\'')
        
        # Проверяем на boolean
        if value_str.lower() == 'true':
            return True
        elif value_str.lower() == 'false':
            return False
        
        # Проверяем на целое число
        try:
            return int(value_str)
        except ValueError:
            pass
        
        # Возвращаем как строку
        return value_str