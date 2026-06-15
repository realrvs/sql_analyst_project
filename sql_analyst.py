# sql_analyst.py
import ollama
from typing import Dict, Optional, Tuple
from db_schema import get_sample_schema, format_schema_for_prompt
from sql_validator import SQLValidator

class SQLAnalyst:
    def __init__(self, model_name: str = "codellama:7b"):
        self.model_name = model_name
        self.schema = get_sample_schema()
        self.schema_text = format_schema_for_prompt(self.schema)
        self.validator = SQLValidator()
        
        # Проверяем доступность модели
        self._check_model()
    
    def _check_model(self):
        """Проверяет, установлена ли модель в Ollama"""
        try:
            ollama.list()
            print(f"✓ Using model: {self.model_name}")
        except Exception as e:
            print(f"⚠️  Ollama not running or model not found: {e}")
            print("  Please run: ollama pull codellama:7b")
    
    def _build_prompt(self, user_question: str) -> str:
        """Строит промпт для CodeLlama"""
        return f"""You are an expert SQL analyst. Given the database schema below, generate a SQL query that answers the user's question.

{self.schema_text}

User question: {user_question}

Instructions:
1. Return ONLY the SQL query, no explanations
2. Use appropriate JOINs when needed
3. Use aggregate functions (COUNT, SUM, AVG) when necessary
4. Add meaningful aliases
5. The query must be valid SQLite syntax

SQL query:"""

    def generate_sql(self, user_question: str) -> str:
        """Генерирует SQL запрос на основе вопроса"""
        prompt = self._build_prompt(user_question)
        
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.1,  # Низкая температура для детерминированных ответов
                    "num_predict": 512,
                }
            )
            sql = response['response'].strip()
            
            # Очищаем от маркеров кода
            sql = sql.replace("```sql", "").replace("```", "").strip()
            return sql
            
        except Exception as e:
            return f"-- ERROR generating SQL: {e}"
    
    def analyze_query(self, user_question: str) -> Dict:
        """Полный цикл: генерация -> валидация -> EXPLAIN -> результат"""
        print(f"\n📝 Question: {user_question}")
        
        # Шаг 1: Генерация SQL
        print("🤖 Generating SQL with CodeLlama...")
        sql_query = self.generate_sql(user_question)
        print(f"\n📊 Generated SQL:\n{sql_query}\n")
        
        # Шаг 2: Валидация
        print("🔍 Validating with EXPLAIN...")
        is_valid, error, explain = self.validator.validate_sql(sql_query)
        
        result = {
            "question": user_question,
            "sql": sql_query,
            "is_valid": is_valid,
            "explain_plan": explain,
            "error": error
        }
        
        if is_valid:
            print("✅ SQL is valid!")
            print(f"\n📈 Execution Plan:\n{explain}")
            result["status"] = "success"
        else:
            print(f"❌ SQL validation failed: {error}")
            result["status"] = "failed"
        
        return result
    
    def interactive_mode(self):
        """Интерактивный режим работы"""
        print("\n" + "="*60)
        print("🤖 SQL Analyst Assistant (CodeLlama + EXPLAIN)")
        print("="*60)
        print("\nAsk questions about the e-commerce database.")
        print("Type 'exit' to quit.\n")
        
        examples = [
            "Show total sales per user",
            "Find top 5 best-selling products",
            "How many orders were placed last month?",
            "List users who have never placed an order"
        ]
        
        print("💡 Example questions:")
        for ex in examples:
            print(f"  • {ex}")
        print()
        
        while True:
            question = input("\n❓ Your question: ").strip()
            if question.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
            
            if not question:
                continue
            
            result = self.analyze_query(question)
            
            if result["is_valid"]:
                print("\n✅ Final validated SQL:")
                print("-" * 40)
                print(result["sql"])
                print("-" * 40)

def main():
    analyst = SQLAnalyst(model_name="codellama:7b")
    analyst.interactive_mode()

if __name__ == "__main__":
    main()