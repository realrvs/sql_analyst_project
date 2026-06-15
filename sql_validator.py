# sql_validator.py
import sqlite3
import sqlparse
from typing import Tuple, Optional

class SQLValidator:
    def __init__(self, db_path: str = ":memory:"):
        """Создает временную БД для валидации запросов"""
        self.conn = sqlite3.connect(db_path)
        self._setup_test_schema()
    
    def _setup_test_schema(self):
        """Создает тестовую схему (можно заменить на реальную БД)"""
        cursor = self.conn.cursor()
        
        # Создаем тестовые таблицы
        cursor.execute("""
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY,
                email TEXT NOT NULL,
                name TEXT,
                created_at TIMESTAMP NOT NULL,
                country TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                order_date TIMESTAMP NOT NULL,
                total_amount DECIMAL(10,2) NOT NULL,
                status TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                category TEXT,
                stock_quantity INTEGER
            )
        """)
        
        cursor.execute("""
            CREATE TABLE order_items (
                order_id INTEGER,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                price_at_time DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id),
                PRIMARY KEY (order_id, product_id)
            )
        """)
        
        self.conn.commit()
    
    def validate_sql(self, sql_query: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Валидирует SQL запрос через EXPLAIN QUERY PLAN
        Returns: (is_valid, error_message, explain_output)
        """
        # Очищаем и форматируем запрос
        cleaned = sqlparse.format(sql_query, strip_comments=True)
        
        if not cleaned or cleaned.upper().strip() == "":
            return False, "Empty query", None
        
        # Проверяем базовый синтаксис (только SELECT для безопасности)
        if not cleaned.upper().lstrip().startswith("SELECT"):
            return False, "Only SELECT queries are allowed", None
        
        try:
            cursor = self.conn.cursor()
            # Получаем план выполнения
            cursor.execute(f"EXPLAIN QUERY PLAN {cleaned}")
            explain_result = cursor.fetchall()
            explain_str = "\n".join([str(row) for row in explain_result])
            
            # Проверяем, может ли запрос выполниться (без выборки данных)
            # Используем LIMIT 0
            test_query = cleaned
            if "LIMIT" not in test_query.upper():
                test_query = f"{test_query.rstrip(';')} LIMIT 0"
            
            cursor.execute(test_query)
            
            return True, None, explain_str
            
        except sqlite3.Error as e:
            return False, str(e), None
    
    def close(self):
        self.conn.close()