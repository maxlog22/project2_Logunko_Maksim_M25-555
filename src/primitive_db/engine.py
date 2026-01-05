"""Основной цикл, обработка ввода пользователя и вызов соответствующих команд"""

import shlex

import prompt
from prettytable import PrettyTable

from .core import Database
from .parser import QueryParser


class DatabaseEngine:
    """Двигатель базы данных для обработки команд"""
    
    def __init__(self):
        self.db = Database()
        self.parser = QueryParser()
        self.running = True
    
    def print_help(self):
        """Выводит справочную информацию"""
        print("\n***Операции с данными***")
        print("Функции:")
        print("<command> insert into <имя_таблицы> values (<значение1>, <значение2>, ...) - создать запись.") # noqa: E501
        print("<command> select from <имя_таблицы> where <столбец> = <значение> - прочитать записи по условию.") # noqa: E501
        print("<command> select from <имя_таблицы> - прочитать все записи.")
        print("<command> update <имя_таблицы> set <столбец1> = <новое_значение1> where <столбец_условия> = <значение_условия> - обновить запись.") # noqa: E501
        print("<command> delete from <имя_таблицы> where <столбец> = <значение> - удалить запись.") # noqa: E501
        print("<command> info <имя_таблицы> - вывести информацию о таблице.")
        print("<command> create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> .. - создать таблицу") # noqa: E501
        print("<command> list_tables - показать список всех таблиц")
        print("<command> drop_table <имя_таблицы> - удалить таблицу")
        print("\nДополнительные команды:")
        print("<command> cache_stats - показать статистику кэша")
        print("<command> clear_cache - очистить кэш")
        print("\nОбщие команды:")
        print("<command> exit - выход из программы")
        print("<command> help - справочная информация\n")
    
    def format_table_output(self, data, table_name):
        """Форматирует данные таблицы для вывода"""
        if not data:
            print("Нет данных для отображения.")
            return
        
        # Получаем метаданные таблицы для названий столбцов
        if table_name in self.db.metadata:
            columns = [col for col, _ in self.db.metadata[table_name]['columns']]
        else:
            # Если нет метаданных, используем ключи первой записи
            columns = list(data[0].keys())
        
        # Создаем таблицу
        table = PrettyTable()
        table.field_names = columns
        
        # Добавляем данные
        for record in data:
            row = []
            for col in columns:
                value = record.get(col, '')
                # Форматируем булевы значения
                if isinstance(value, bool):
                    value = 'True' if value else 'False'
                row.append(value)
            table.add_row(row)
        
        # Выводим таблицу
        print(table)
    
    def process_command(self, command, args):
        """Обрабатывает команду"""
        try:
            # Объединяем команду и аргументы для парсинга
            full_command = ' '.join([command] + args)
            
            # Обрабатываем SQL-подобные команды
            if command.lower() == 'insert':
                parsed = self.parser.parse_insert(full_command)
                if parsed:
                    success, message = self.db.insert(parsed['table'], parsed['values'])
                    print(message)
                else:
                    print("Ошибка: Неверный формат команды INSERT.")
            
            elif command.lower() == 'select':
                parsed = self.parser.parse_select(full_command)
                if parsed:
                    success, result = self.db.select(parsed['table'], parsed.get('where')) # noqa: E501
                    if success:
                        if result:
                            self.format_table_output(result, parsed['table'])
                        else:
                            print("Нет данных, соответствующих условию.")
                    else:
                        print(result)  # В данном случае result содержит сообщение об ошибке # noqa: E501
                else:
                    print("Ошибка: Неверный формат команды SELECT.")
            
            elif command.lower() == 'update':
                parsed = self.parser.parse_update(full_command)
                if parsed:
                    success, message = self.db.update(
                        parsed['table'], 
                        parsed['set'], 
                        parsed.get('where')
                    )
                    print(message)
                else:
                    print("Ошибка: Неверный формат команды UPDATE.")
            
            elif command.lower() == 'delete':
                parsed = self.parser.parse_delete(full_command)
                if parsed:
                    success, message = self.db.delete(parsed['table'], parsed.get('where')) # noqa: E501
                    print(message)
                else:
                    print("Ошибка: Неверный формат команды DELETE.")
            
            # Обрабатываем простые команды
            elif command == "create_table":
                if len(args) < 2:
                    print("Ошибка: Недостаточно аргументов. Используйте: create_table <имя> <столбец1:тип> ...") # noqa: E501
                    return
                
                table_name = args[0]
                columns = args[1:]
                success, message = self.db.create_table(table_name, columns)
                print(message)
            
            elif command == "list_tables":
                tables = self.db.list_tables()
                if tables:
                    for table in tables:
                        print(f"- {table}")
                else:
                    print("В базе данных нет таблиц.")
            
            elif command == "drop_table":
                if len(args) < 1:
                    print("Ошибка: Недостаточно аргументов. Используйте: drop_table <имя_таблицы>") # noqa: E501
                    return
                
                table_name = args[0]
                success, message = self.db.drop_table(table_name)
                print(message)
            
            elif command == "info":
                if len(args) < 1:
                    print("Ошибка: Недостаточно аргументов. Используйте: info <имя_таблицы>") # noqa: E501
                    return
                
                table_name = args[0]
                success, message = self.db.table_info(table_name)
                print(message)
            
            elif command == "cache_stats":
                stats = self.db.get_cache_stats()
                print("Статистика кэша:")
                print(f"  Размер: {stats['size']}")
                print(f"  Ключи: {stats['keys']}")
            
            elif command == "clear_cache":
                self.db.clear_cache()
                print("Кэш очищен.")
            
            elif command == "help":
                self.print_help()
            
            elif command == "exit":
                print("Выход из программы. До свидания!")
                self.running = False
            
            else:
                print(f"Функции '{command}' нет. Попробуйте снова.")
        
        except Exception as e:
            print(f"Ошибка при выполнении команды: {e}")
    
    def run(self):
        """Основной цикл программы"""
        print("\n***Операции с данными***")
        print("Функции:")
        print("<command> insert into <имя_таблицы> values (<значение1>, <значение2>, ...) - создать запись.") # noqa: E501
        print("<command> select from <имя_таблицы> where <столбец> = <значение> - прочитать записи по условию.") # noqa: E501
        print("<command> select from <имя_таблицы> - прочитать все записи.")
        print("<command> update <имя_таблицы> set <столбец1> = <новое_значение1> where <столбец_условия> = <значение_условия> - обновить запись.") # noqa: E501
        print("<command> delete from <имя_таблицы> where <столбец> = <значение> - удалить запись.") # noqa: E501
        print("<command> info <имя_таблицы> - вывести информацию о таблице.")
        print("<command> create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> .. - создать таблицу") # noqa: E501
        print("<command> list_tables - показать список всех таблиц")
        print("<command> drop_table <имя_таблицы> - удалить таблицу")
        print("\nДополнительные команды:")
        print("<command> cache_stats - показать статистику кэша")
        print("<command> clear_cache - очистить кэш")
        print("\nОбщие команды:")
        print("<command> exit - выход из программы")
        print("<command> help - справочная информация")
        
        while self.running:
            try:
                user_input = prompt.string("\n>>>Введите команду: ").strip()
                
                if not user_input:
                    continue
                
                # Разбиваем ввод на команду и аргументы
                parts = shlex.split(user_input, posix=False)
                command = parts[0]
                args = parts[1:] if len(parts) > 1 else []
                
                self.process_command(command, args)
            
            except KeyboardInterrupt:
                print("\n\nВыход из программы.")
                break
            except Exception as e:
                print(f"Произошла ошибка: {e}")