from pathlib import Path
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")
store = None

def get_store():
    global store
    if store is None:
        splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
        texts, metas = [], []
        for f in (BASE / "docs").glob("*.txt"):
            for chunk in splitter.split_text(f.read_text(encoding="utf-8")):
                texts.append(chunk)
                metas.append({"source": f.name})
        emb = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
        store = FAISS.from_texts(texts, emb, metadatas=metas)
    return store

def ask(q, df):
    # Number wale sawal: dataset se calculate karo, AI se andaza nahi
    low = q.lower()
    if "product" in low and any(w in low for w in ["top", "most", "highest"]):
        d = df
        period = "all data"
        if "quarter" in low:
            months = sorted(df["Month"].unique())[-3:]
            d = df[df["Month"].isin(months)]
            period = f"{months[0]} to {months[-1]}"
        top = d.groupby("Description")["Revenue"].sum().nlargest(5)
        lines = [f"{name}: {value:,.2f}" for name, value in top.items()]
        return {"answer": f"Top products by revenue ({period}):\n" + "\n".join(lines),
                "sources": ["analytics: clean.csv"]}

    found = get_store().similarity_search(q, k=3)
    context = "\n".join(d.page_content for d in found)
    llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash")
    reply = llm.invoke("Answer only from this context. If it is not there, say you do not know.\n"
                       f"Context:\n{context}\nQuestion: {q}")
    return {"answer": reply.text,
            "sources": sorted({d.metadata["source"] for d in found})}