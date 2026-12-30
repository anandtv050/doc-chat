from pipeline.generation.answer import answer
from pipeline.storage.pg_store import get_conn

conn = get_conn()
for q in [
    "Who should an employee notify if they will be absent from work?",
    "What is the Employee Assistance Program (EAP)?",
    "What does the handbook say about workers' compensation?",
    "What is the company's work from home policy?",   # handbook-ൽ ഇല്ല (control: refuse ചെയ്യണം)
]:
    result = answer(conn, q)
    pages = ", ".join(str(p) for p in result["pages"]) or "-"
    print(f"\nQ: {q}\nA: {result['answer']}\npages: {pages} | llm_called: {result['llm_called']}")
