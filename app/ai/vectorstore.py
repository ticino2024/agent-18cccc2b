from __future__ import annotations

from functools import lru_cache

from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import FakeEmbeddings, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings


def _get_embeddings():
    settings = get_settings()
    if settings.enable_fake_llm:
        return FakeEmbeddings(size=256)
    return OpenAIEmbeddings()


@lru_cache
def get_vectorstore() -> Chroma:
    settings = get_settings()
    embeddings = _get_embeddings()
    persist_dir = str(settings.chroma_persist_dir)
    settings.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
    if settings.chroma_persist_dir.exists() and any(settings.chroma_persist_dir.iterdir()):
        return Chroma(
            collection_name="commerce-knowledge",
            persist_directory=persist_dir,
            embedding_function=embeddings,
        )
    if settings.knowledge_base_path.exists():
        loader = TextLoader(str(settings.knowledge_base_path), autodetect_encoding=True)
        documents = loader.load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        splits = splitter.split_documents(documents)
        return Chroma.from_documents(
            documents=splits,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_name="commerce-knowledge",
        )
    return Chroma(
        collection_name="commerce-knowledge",
        persist_directory=persist_dir,
        embedding_function=embeddings,
    )

