import streamlit as st
import uuid
import hashlib
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui.sidebar import render_sidebar
from ui.retrieval_insights import render_retrieval_insights
from ui.memory_insights import render_memory_insights 
from ui.analytics import render_analytics
from ui.evaluation_dashboard import render_evaluation_dashboard
from ui.chat import render_chat

from config import get_settings
from ingestion.ingestion_pipeline import ingest_pdf
from ingestion.metadata_extractor import ChunkRecord
from ingestion.chapter_detector import ChapterRecord
from ingestion.page_extractor import PageRecord
from summarizer.chapter_summarizer import ChapterSummarizer
from summarizer.summary_pipeline import SummaryPipeline
from summarizer.summary_store import SummaryStore
from utils.serialization import load_jsonl
from embeddings.embedding_model import EmbeddingModel
from embeddings.embedding_manager import EmbeddingManager
from vector_store.chapter_vector_store import ChapterVectorStore
from vector_store.chunk_vector_store import ChunkVectorStore
from vector_store.index_manager import IndexManager
from keyword_search.inverted_index import InvertedIndex
from keyword_search.keyword_retriever import KeywordRetriever
from retrieval.chunk_retriever import ChunkRetriever
from retrieval.chapter_retriever import ChapterRetriever
from retrieval.hybrid_retriever import HybridRetriever
from retrieval.reranker import Reranker
from retrieval.retrieval_pipeline import RetrievalPipeline
from retrieval.cross_encoder import CrossEncoderModel
from context.context_builder import ContextBuilder
from context.token_counter import TokenCounter
from context.context_window import compute_budget
from generation.response_generator import ResponseGenerator
from generation.hallucination_checker import HallucinationChecker
from summarizer.llm_client import LLMClient
from memory.memory_manager import MemoryManager
from cache.semantic_cache import SemanticCache
from cache.cache_policy import CachePolicy
from cache.cache_manager import CacheManager
from agent.checkpoint_manager import CheckPointManager
from agent.agent import RAGAgent


@st.cache_resource(show_spinner=False)
def _load_models(cfg):
    embedder = EmbeddingModel(cfg.embedding_model)
    reranker = CrossEncoderModel(cfg.reranker_model)
    return embedder, reranker


def _initialize_document(uploaded_file, top_k):
    cfg = get_settings()
    cfg.ensure_directories()

    raw_path = cfg.raw_dir / uploaded_file.name
    raw_path.write_bytes(uploaded_file.getvalue())

    ingestion = ingest_pdf(raw_path, cfg)
    if not ingestion.success:
        raise RuntimeError(ingestion.error or "Failed to ingest PDF")

    embedder, reranker_model = _load_models(cfg)
    embedding_manager = EmbeddingManager(embedder)

    chapter_rows = load_jsonl(
        cfg.chapters_dir / f"{ingestion.document_id}_{ingestion.document_version}.jsonl"
    )
    page_rows = load_jsonl(
        cfg.pages_dir / f"{ingestion.document_id}_{ingestion.document_version}.jsonl"
    )
    pages = [
        PageRecord(**{k: v for k, v in row.items() if k != "schema_version"})
        for row in page_rows
    ]
    chapters = [
        ChapterRecord(
            chapter_id=row["chapter_id"],
            chapter_index=row["chapter_index"],
            title=row["title"],
            page_start=row["page_start"],
            page_end=row["page_end"],
            confidence=row["confidence"],
            pages=[
                page for page in pages
                if row["page_start"] <= page.page_number <= row["page_end"]
            ],
        )
        for row in chapter_rows
    ]
    chunks = [
        ChunkRecord(**{k: v for k, v in row.items() if k != "schema_version"})
        for row in load_jsonl(
            cfg.chunks_dir / f"{ingestion.document_id}_{ingestion.document_version}.jsonl"
        )
    ]

    llm = LLMClient(cfg)
    summary_pipeline = SummaryPipeline(
        ChapterSummarizer(llm),
        SummaryStore(cfg.summaries_dir),
    )
    summaries = summary_pipeline.run(
        ingestion.document_id,
        ingestion.document_version,
        chapters,
    )

    chapter_store = ChapterVectorStore(cfg.chroma_dir, embedding_manager)
    chapter_store.index_summaries(summaries)

    chunk_store = ChunkVectorStore(cfg.chroma_dir, embedding_manager)
    chunk_store.index_chunks(chunks)

    inverted_index = InvertedIndex()
    inverted_index.build(chunks)
    keyword_index_path = cfg.keyword_index_dir / f"{ingestion.document_id}_{ingestion.document_version}.json"
    inverted_index.save(keyword_index_path)

    chunk_lookup = {chunk.chunk_id: chunk for chunk in chunks}
    chapter_retriever = ChapterRetriever(
        chapter_store,
        embedder,
        cfg.chapter_top_k,
        cfg.chapter_confidence_threshold,
    )
    hybrid_retriever = HybridRetriever(
        ChunkRetriever(chunk_store, embedder),
        KeywordRetriever(inverted_index, chunk_lookup),
    )
    reranker = Reranker(reranker_model, cfg.rerank_pool_size, top_k)
    retrieval = RetrievalPipeline(
        chapter_retriever,
        hybrid_retriever,
        reranker,
        cfg.rrf_k,
        cfg.chunk_top_k,
    )

    budget = compute_budget(
        cfg.model_context_limit,
        cfg.system_budget_tokens,
        cfg.query_budget_tokens,
        cfg.response_reserve_tokens,
        cfg.safety_margin_tokens,
    )
    memory = MemoryManager(cfg.database_dir / "memory.sqlite", cfg.chroma_dir, embedder)
    cache = CacheManager(
        SemanticCache(cfg.chroma_dir, embedder),
        CachePolicy(cfg.cache_similarity_threshold, cfg.cache_ttl_seconds),
    )
    agent = RAGAgent(
        retrieval,
        ContextBuilder(TokenCounter()),
        ResponseGenerator(llm),
        HallucinationChecker(llm),
        memory,
        cache,
        CheckPointManager(cfg.checkpoint_dir),
        budget,
    )

    IndexManager(cfg).save_manifest(
        ingestion.document_id,
        ingestion.document_version,
        cfg.embedding_model,
        ingestion.chunk_count,
        ingestion.chapter_count,
    )
    return agent, ingestion.document_version

st.set_page_config(page_title="Multi Stage RAG" , layout='wide')
st.title('From Scratch Multi Stage Rag System')

uploaded_file, top_k, show_debug = render_sidebar()
tabs = st.tabs(['Chat' , 'Retrieval Insights' , 'Memory' , 'Analytics', 'Evaluation'])

with tabs[0]:
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if 'document_version' not in st.session_state:
        st.session_state.document_version = 'uninitialized'

    agent = st.session_state.get('rag_agent')
    if uploaded_file is not None:
        document_key = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
        initialization_key = f"{document_key}:{top_k}"

        if st.session_state.get('initialization_key') != initialization_key:
            with st.spinner('Ingesting PDF and initializing retrieval indexes...'):
                try:
                    agent, document_version = _initialize_document(uploaded_file, top_k)
                    st.session_state.rag_agent = agent
                    st.session_state.document_version = document_version
                    st.session_state.initialization_key = initialization_key
                    st.session_state.messages = []
                    st.success(f'Ready: {uploaded_file.name}')
                except Exception as exc:
                    st.session_state.rag_agent = None
                    st.session_state.initialization_key = None
                    st.error(f'Failed to initialize RAG agent (ingestion, indexing, or model setup): {exc}')
                    agent = None

    if agent is None:
        st.info('Initialize the RAG agent with your ingested manifest and ChromaDB stores to enable chat.')
        if uploaded_file is not None:
            st.caption(f'Selected document: {uploaded_file.name}')
    else:
        render_chat(
            agent,
            st.session_state.session_id,
            st.session_state.document_version,
        )

with tabs[1]:
    if show_debug:
        render_retrieval_insights(st.session_state.get('last_trace'))
    else:
        st.info('Enable "Show Retrieval Insights" in the sidebar to display this tab.')

with tabs[2]:
    render_memory_insights(st.session_state.get('last_state'))

with tabs[3]:
    render_analytics(st.session_state.get('metrics', {'counters' : {}, 'avg_latency_ms' : {}}))

with tabs[4]:
    render_evaluation_dashboard(st.session_state.get('eval_runs', {}))