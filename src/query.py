"""
========================================================
  CyberEye - Test Script (Deprecated)

 NOTE:
  This script was created only for testing purposes.
  It has NO production use and should not be relied on.
  
   The backend now handles embeddings, database 
     connections, and retrieval directly.
     
   This file exists only as a reference or sandbox 
     for experiments and quick testing.
========================================================
"""
import os
from langchain_postgres import PGVector
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_community.llms import Ollama

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONNECTION_STRING = "postgresql://cybereye_user:3BGqXDe77heXUuyJwHTo5SfTeKGHNqF7@dpg-d2k4jl3uibrs73effuig-a.singapore-postgres.render.com/cybereye"
COLLECTION_NAME = "it_act_2000"

EMBEDDING_MODEL = "BAAI/bge-small-en" 

embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

print("Connecting to database...")


db = PGVector(
    connection=CONNECTION_STRING,
    collection_name=COLLECTION_NAME,
    embeddings=embeddings,
)
print("Connection successful.")


# --- 3. Set up the RAG Chain ---
llm = Ollama(model="llama2:7b")

retriever = db.as_retriever(
    search_type="mmr", # You can also use "similarity"
    search_kwargs={'k': 5, 'fetch_k': 20, 'lambda_mult': 0.5}
)

# Create the Question-Answering chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True
)
print("RAG chain is ready.")

# --- 4. Ask a Question ---
if __name__ == "__main__":
    # Your question about the IT Act 2000
    question = "What is the penalty for cyber terrorism?"

    print(f"\n❓ Sending question: {question}")
    response = qa_chain.invoke(question)

    # Print the answer and the sources used to generate it
    print("\n--- Answer ---")
    print(f"{response['result']}\n")
    print("--- Source Documents Used ---")
    for i, source in enumerate(response['source_documents']):
        print(f"Source {i+1} (from {source.metadata.get('source', 'N/A')}):")
        print(f"{source.page_content}")
        print("-" * 25)