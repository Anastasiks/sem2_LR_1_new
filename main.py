import csv
import logging
import os
import sqlite3


class SQLTable:
    def __init__(self, db_name):
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

        logging.basicConfig(
            filename="program.log",
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s",
            encoding="utf-8"
        )
        logging.info("Подключение к базе данных выполнено")

    def close(self):
        self.conn.close()
        logging.info("Соединение с базой данных закрыто")

    def create_table(self, table_name):
        query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER
        )
        """
        self.cursor.execute(query)
        self.conn.commit()
        logging.info(f"Таблица {table_name} создана или уже существует")

    def insert_row(self, table_name, name, age):
        query = f"INSERT INTO {table_name} (name, age) VALUES (?, ?)"
        self.cursor.execute(query, (name, age))
        self.conn.commit()
        logging.info(f"Добавлена строка: {name}, {age}")

    def get_all_rows(self, table_name):
        query = f"SELECT * FROM {table_name}"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        logging.info(f"Получены все строки из таблицы {table_name}")
        return rows

    def get_column_sorted(self, table_name, column_name, ascending=True):
        order = "ASC" if ascending else "DESC"
        query = f"SELECT {column_name} FROM {table_name} ORDER BY {column_name} {order}"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        logging.info(f"Выведен столбец {column_name} из {table_name} в порядке {order}")
        return rows

    def get_range_by_id(self, table_name, start_id, end_id):
        query = f"SELECT * FROM {table_name} WHERE id BETWEEN ? AND ? ORDER BY id"
        self.cursor.execute(query, (start_id, end_id))
        rows = self.cursor.fetchall()
        logging.info(f"Выведен диапазон строк по ID от {start_id} до {end_id}")
        return rows

    def delete_range_by_id(self, table_name, start_id, end_id):
        query = f"DELETE FROM {table_name} WHERE id BETWEEN ? AND ?"
        self.cursor.execute(query, (start_id, end_id))
        self.conn.commit()
        logging.info(f"Удалён диапазон строк по ID от {start_id} до {end_id}")

    def get_structure(self, table_name):
        query = f"PRAGMA table_info({table_name})"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        logging.info(f"Получена структура таблицы {table_name}")
        return rows

    def find_by_value(self, table_name, column_name, value):
        query = f"SELECT * FROM {table_name} WHERE {column_name} = ?"
        self.cursor.execute(query, (value,))
        rows = self.cursor.fetchall()
        logging.info(f"Найдены строки, где {column_name} = {value}")
        return rows

    def drop_table(self, table_name):
        query = f"DROP TABLE IF EXISTS {table_name}"
        self.cursor.execute(query)
        self.conn.commit()
        logging.info(f"Таблица {table_name} удалена")

    def add_column(self, table_name, column_name, column_type="TEXT"):
        query = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
        self.cursor.execute(query)
        self.conn.commit()
        logging.info(f"Добавлен столбец {column_name} в таблицу {table_name}")

    def drop_column(self, table_name, column_name):
        query = f"ALTER TABLE {table_name} DROP COLUMN {column_name}"
        self.cursor.execute(query)
        self.conn.commit()
        logging.info(f"Удалён столбец {column_name} из таблицы {table_name}")

    def export_csv(self, table_name, file_path):
        query = f"SELECT * FROM {table_name}"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        headers = [description[0] for description in self.cursor.description]

        os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)

        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(headers)
            for row in rows:
                writer.writerow([row[h] for h in headers])

        logging.info(f"Таблица {table_name} экспортирована в {file_path}")

    def import_csv(self, table_name, file_path, create_if_not_exists=True):
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.reader(file, delimiter=";")
            headers = next(reader, None)

            if not headers:
                logging.warning("CSV-файл пуст")
                return 0

            self.cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,)
            )
            exists = self.cursor.fetchone() is not None

            if not exists and create_if_not_exists:
                columns = ", ".join([f"{h} TEXT" for h in headers])
                self.cursor.execute(f"CREATE TABLE {table_name} ({columns})")

            placeholders = ", ".join(["?"] * len(headers))
            columns = ", ".join(headers)

            count = 0
            for row in reader:
                if len(row) != len(headers):
                    continue
                self.cursor.execute(
                    f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})",
                    row
                )
                count += 1

            self.conn.commit()
            logging.info(f"Импортировано {count} строк из {file_path} в таблицу {table_name}")
            return count


def print_rows(title, rows):
    print(f"\n--- {title} ---")
    if not rows:
        print("Нет данных")
        return

    for row in rows:
        if isinstance(row, sqlite3.Row):
            print(dict(row))
        else:
            print(row)


if __name__ == "__main__":
    db = SQLTable("students.db")
    table_name = "test_users"

    try:
        # Создание таблицы
        db.create_table(table_name)

        # Добавление строк
        db.insert_row(table_name, "Anna", 20)
        db.insert_row(table_name, "Ivan", 25)
        db.insert_row(table_name, "Maria", 22)
        db.insert_row(table_name, "Petr", 30)

        # Все строки
        print_rows("Все строки", db.get_all_rows(table_name))

        # Сортировка столбца age
        print_rows("Столбец age по возрастанию", db.get_column_sorted(table_name, "age", True))
        print_rows("Столбец age по убыванию", db.get_column_sorted(table_name, "age", False))

        # Диапазон строк по ID
        print_rows("Строки с ID от 1 до 3", db.get_range_by_id(table_name, 1, 3))

        # Структура таблицы
        print_rows("Структура таблицы", db.get_structure(table_name))

        # Поиск по значению
        print_rows("Строки, где name = Anna", db.find_by_value(table_name, "name", "Anna"))

        # Добавление нового столбца
        db.add_column(table_name, "email", "TEXT")
        print_rows("Структура после добавления столбца email", db.get_structure(table_name))

        # Экспорт в CSV
        db.export_csv(table_name, "test_users.csv")

        # Удаление диапазона ID
        db.delete_range_by_id(table_name, 1, 2)
        print_rows("После удаления ID от 1 до 2", db.get_all_rows(table_name))

        # Удаление столбца
        db.drop_column(table_name, "email")
        print_rows("Структура после удаления столбца email", db.get_structure(table_name))

        # Удаление таблицы — пока закомментировано
        # db.drop_table(table_name)

    finally:
        db.close()