import chromadb
from chromadb.config import Settings

# Initialize ChromaDB client
client = chromadb.Client(Settings(is_persistent=True, persist_directory="./chroma_db"))

def index_resume(resume_id: str, text: str):
    """Chunks and indexes the resume text in ChromaDB."""
    # Simple chunking by fixed length for demonstration
    chunk_size = 1000
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    
    collection = client.get_or_create_collection(name="resumes")
    
    ids = [f"{resume_id}_{i}" for i in range(len(chunks))]
    metadatas = [{"resume_id": resume_id} for _ in chunks]
    
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )

def query_resume(resume_id: str, query: str, n_results: int = 3) -> str:
    """Queries the indexed resume for specific information."""
    collection = client.get_collection(name="resumes")
    
    # Guard against empty collection or query errors
    if collection.count() == 0:
        return ""
        
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where={"resume_id": resume_id}
        )
        
        if results['documents'] and results['documents'][0]:
            return "\n\n".join(results['documents'][0])
    except Exception as e:
        print(f"Error querying ChromaDB: {e}")
        
    return ""
