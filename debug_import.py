import sys
import os

print("Current Working Directory:", os.getcwd())
print("Files in CWD:", os.listdir())

try:
    import rag_engine
    print("rag_engine module loaded successfully")
    print("Attributes in rag_engine:", dir(rag_engine))
    from rag_engine import RAGEngine
    print("RAGEngine imported successfully")
except Exception as e:
    print("Import failed with error:", e)
    import traceback
    traceback.print_exc()
