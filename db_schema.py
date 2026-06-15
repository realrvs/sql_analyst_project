# db_schema.py
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class Column:
    name: str
    data_type: str
    is_nullable: bool = True
    is_primary_key: bool = False
    is_foreign_key: bool = False
    references: str = None  # table.column

@dataclass
class Table:
    name: str
    columns: List[Column]
    description: str = ""
    
    def get_schema_ddl(self) -> str:
        cols = []
        for col in self.columns:
            null_str = "NULL" if col.is_nullable else "NOT NULL"
            pk_str = " PRIMARY KEY" if col.is_primary_key else ""
            cols.append(f"    {col.name} {col.data_type} {null_str}{pk_str}")
        
        # foreign keys
        fks = []
        for col in self.columns:
            if col.is_foreign_key and col.references:
                fks.append(f"    FOREIGN KEY ({col.name}) REFERENCES {col.references}")
        
        all_cols = cols + fks
        return f"CREATE TABLE {self.name} (\n" + ",\n".join(all_cols) + "\n);"

# Пример схемы интернет-магазина
def get_sample_schema() -> Dict[str, Table]:
    return {
        "users": Table(
            name="users",
            description="Зарегистрированные пользователи",
            columns=[
                Column("user_id", "INTEGER", is_primary_key=True, is_nullable=False),
                Column("email", "VARCHAR(255)", is_nullable=False),
                Column("name", "VARCHAR(100)"),
                Column("created_at", "TIMESTAMP", is_nullable=False),
                Column("country", "VARCHAR(2)")
            ]
        ),
        "orders": Table(
            name="orders",
            description="Заказы пользователей",
            columns=[
                Column("order_id", "INTEGER", is_primary_key=True, is_nullable=False),
                Column("user_id", "INTEGER", is_nullable=False, 
                       is_foreign_key=True, references="users(user_id)"),
                Column("order_date", "TIMESTAMP", is_nullable=False),
                Column("total_amount", "DECIMAL(10,2)", is_nullable=False),
                Column("status", "VARCHAR(20)")  # new, paid, shipped, delivered, cancelled
            ]
        ),
        "products": Table(
            name="products",
            description="Товары",
            columns=[
                Column("product_id", "INTEGER", is_primary_key=True, is_nullable=False),
                Column("name", "VARCHAR(200)", is_nullable=False),
                Column("price", "DECIMAL(10,2)", is_nullable=False),
                Column("category", "VARCHAR(50)"),
                Column("stock_quantity", "INTEGER")
            ]
        ),
        "order_items": Table(
            name="order_items",
            description="Позиции в заказе",
            columns=[
                Column("order_id", "INTEGER", is_nullable=False, 
                       is_foreign_key=True, references="orders(order_id)"),
                Column("product_id", "INTEGER", is_nullable=False,
                       is_foreign_key=True, references="products(product_id)"),
                Column("quantity", "INTEGER", is_nullable=False),
                Column("price_at_time", "DECIMAL(10,2)", is_nullable=False)
            ]
        )
    }

def format_schema_for_prompt(schema: Dict[str, Table]) -> str:
    """Форматирует схему для передачи в LLM"""
    result = "Database Schema:\n"
    for table_name, table in schema.items():
        result += f"\nTable: {table_name}\n"
        result += f"Description: {table.description}\n"
        result += "Columns:\n"
        for col in table.columns:
            fk = f" -> FK to {col.references}" if col.is_foreign_key else ""
            pk = " (PK)" if col.is_primary_key else ""
            result += f"  - {col.name}: {col.data_type}{pk}{fk}\n"
        result += "\n"
    return result