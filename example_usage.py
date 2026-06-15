# example_usage.py
from sql_analyst import SQLAnalyst

def run_examples():
    analyst = SQLAnalyst()
    
    test_questions = [
        "Show total revenue by product category",
        "Find users who spent more than $500 in total",
        "List orders with their items count",
        "What is the average order value?",
        "Show top 3 countries by number of users"
    ]
    
    for question in test_questions:
        result = analyst.analyze_query(question)
        print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    run_examples()