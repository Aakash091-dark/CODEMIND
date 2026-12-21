"""RAG (Retrieval-Augmented Generation) service for repository-aware AI assistance."""

import logging
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.code_embedding import CodeEmbedding
from app.services.embeddings import EmbeddingServiceError, get_embedding_service
from app.services.ingestion.repository_import import RepositoryFileContent
from app.services.parser.python_parser import ParsedRepository

logger = logging.getLogger(__name__)

MAX_RETRIEVED_CHUNKS = 10
SIMILARITY_THRESHOLD = 0.3


class RAGServiceError(Exception):
    """Raised when RAG operations fail."""


class RAGService:
    """Repository-Aware Generation service using vector similarity search."""
    
    def __init__(self, db: Session) -> None:
        self.db = db
        self.embedding_service = get_embedding_service()
    
    def index_repository(
        self,
        repository_id: str,
        files: list[RepositoryFileContent],
        parsed: ParsedRepository,
    ) -> dict[str, Any]:
        """
        Index repository code into vector database.
        
        Args:
            repository_id: Unique repository identifier
            files: Repository file contents
            parsed: Parsed repository structure
            
        Returns:
            Indexing statistics
        """
        # Clear existing embeddings for this repository
        self.db.execute(
            text("DELETE FROM code_embeddings WHERE repository_id = :repo_id"),
            {"repo_id": repository_id},
        )
        self.db.commit()
        
        chunks_to_embed: list[tuple[str, dict[str, Any]]] = []
        
        # Index parsed symbols (functions and classes)
        for symbol in parsed.symbols:
            metadata = {
                "repository_id": repository_id,
                "file_path": symbol.path,
                "symbol_name": symbol.name,
                "symbol_kind": symbol.kind,
                "start_line": symbol.start_line,
                "end_line": symbol.end_line,
                "content": symbol.source,
            }
            # Create searchable text: combine name, path, and source
            searchable_text = f"{symbol.name} {symbol.path}\n{symbol.source}"
            chunks_to_embed.append((searchable_text, metadata))
        
        # Index full files that weren't parsed (non-Python or small files)
        parsed_paths = {symbol.path for symbol in parsed.symbols}
        for file in files:
            if file.path not in parsed_paths and len(file.content) < 8000:
                metadata = {
                    "repository_id": repository_id,
                    "file_path": file.path,
                    "symbol_name": None,
                    "symbol_kind": "file",
                    "start_line": 1,
                    "end_line": file.content.count("\n") + 1,
                    "content": file.content,
                }
                searchable_text = f"{file.path}\n{file.content}"
                chunks_to_embed.append((searchable_text, metadata))
        
        if not chunks_to_embed:
            logger.warning(f"No code chunks to index for repository {repository_id}")
            return {
                "indexed_chunks": 0,
                "indexed_symbols": 0,
                "indexed_files": 0,
            }
        
        # Generate embeddings in batch
        try:
            texts = [chunk[0] for chunk in chunks_to_embed]
            embeddings = self.embedding_service.embed_batch(texts)
        except EmbeddingServiceError as exc:
            raise RAGServiceError(f"Failed to generate embeddings: {exc}") from exc
        
        # Store embeddings in database
        embedding_objects = []
        for (_, metadata), embedding in zip(chunks_to_embed, embeddings):
            embedding_obj = CodeEmbedding(
                repository_id=metadata["repository_id"],
                file_path=metadata["file_path"],
                symbol_name=metadata["symbol_name"],
                symbol_kind=metadata["symbol_kind"],
                start_line=metadata["start_line"],
                end_line=metadata["end_line"],
                content=metadata["content"],
                embedding=embedding,
            )
            embedding_objects.append(embedding_obj)
        
        self.db.bulk_save_objects(embedding_objects)
        self.db.commit()
        
        symbols_count = sum(1 for _, meta in chunks_to_embed if meta["symbol_name"])
        files_count = len(chunks_to_embed) - symbols_count
        
        logger.info(
            f"Indexed repository {repository_id}: "
            f"{len(chunks_to_embed)} chunks ({symbols_count} symbols, {files_count} files)"
        )
        
        return {
            "indexed_chunks": len(chunks_to_embed),
            "indexed_symbols": symbols_count,
            "indexed_files": files_count,
        }
    
    def retrieve_relevant_code(
        self,
        query: str,
        repository_id: str,
        top_k: int = MAX_RETRIEVED_CHUNKS,
    ) -> list[dict[str, Any]]:
        """
        Retrieve most relevant code chunks for a query using vector similarity.
        
        Args:
            query: User question or search query
            repository_id: Repository to search within
            top_k: Number of top results to return
            
        Returns:
            List of relevant code chunks with metadata and similarity scores
        """
        # Generate query embedding
        try:
            query_embedding = self.embedding_service.embed_text(query)
        except EmbeddingServiceError as exc:
            raise RAGServiceError(f"Failed to embed query: {exc}") from exc
        
        # Perform vector similarity search using pgvector
        # cosine distance in pgvector: 1 - cosine_similarity
        similarity_query = text("""
            SELECT 
                file_path,
                symbol_name,
                symbol_kind,
                start_line,
                end_line,
                content,
                1 - (embedding <=> :query_embedding) AS similarity
            FROM code_embeddings
            WHERE repository_id = :repo_id
                AND 1 - (embedding <=> :query_embedding) > :threshold
            ORDER BY embedding <=> :query_embedding
            LIMIT :limit
        """)
        
        result = self.db.execute(
            similarity_query,
            {
                "query_embedding": str(query_embedding),
                "repo_id": repository_id,
                "threshold": SIMILARITY_THRESHOLD,
                "limit": top_k,
            },
        )
        
        chunks = []
        for row in result:
            chunks.append({
                "path": row.file_path,
                "symbol_name": row.symbol_name,
                "symbol_kind": row.symbol_kind,
                "start_line": row.start_line,
                "end_line": row.end_line,
                "content": row.content,
                "similarity": float(row.similarity),
            })
        
        logger.debug(f"Retrieved {len(chunks)} relevant chunks for query in {repository_id}")
        return chunks
    
    def is_repository_indexed(self, repository_id: str) -> bool:
        """Check if a repository has been indexed."""
        count = self.db.scalar(
            select(text("COUNT(*)"))
            .select_from(CodeEmbedding)
            .where(CodeEmbedding.repository_id == repository_id)
        )
        return count > 0 if count else False
    
    def get_index_stats(self, repository_id: str) -> dict[str, Any]:
        """Get indexing statistics for a repository."""
        stats_query = text("""
            SELECT 
                COUNT(*) as total_chunks,
                COUNT(*) FILTER (WHERE symbol_name IS NOT NULL) as symbol_chunks,
                COUNT(DISTINCT file_path) as indexed_files
            FROM code_embeddings
            WHERE repository_id = :repo_id
        """)
        
        result = self.db.execute(stats_query, {"repo_id": repository_id}).first()
        
        if not result:
            return {
                "total_chunks": 0,
                "symbol_chunks": 0,
                "indexed_files": 0,
                "is_indexed": False,
            }
        
        return {
            "total_chunks": result.total_chunks,
            "symbol_chunks": result.symbol_chunks,
            "indexed_files": result.indexed_files,
            "is_indexed": result.total_chunks > 0,
        }


def get_rag_service(db: Session) -> RAGService:
    """Factory function to create RAG service."""
    return RAGService(db)
