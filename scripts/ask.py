import sys

from pipeline.generation.answer import answer
from pipeline.storage.pg_store import get_conn, get_or_create_user, list_documents

email, question = sys.argv[1], sys.argv[2]
conn = get_conn()
user_id = get_or_create_user(conn, email)
docs = list_documents(conn, user_id)
print("documents:", [(d[1], d[3]) for d in docs])

result = answer(conn, question, user_id, [str(d[0]) for d in docs])
print("A:", result["answer"], "\npages:", result["pages"])
