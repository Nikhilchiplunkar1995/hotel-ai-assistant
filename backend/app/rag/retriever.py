
from app.rag.ingestion import (
    collection,
    generate_embeddings
)


def retrieve_context(question: str) -> str:

    # Check whether documents exist
    if collection.count() == 0:
        return ""

    # Generate question embedding
    query_embedding = generate_embeddings(
        [question],
        task_type="RETRIEVAL_QUERY"
    )

    # Search relevant documents
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(3, collection.count())
    )

    documents = results.get("documents", [[]])[0]

    # Combine retrieved chunks
    return "\n\n".join(documents)
