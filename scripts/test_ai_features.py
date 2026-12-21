#!/usr/bin/env python
"""Integration test script for AI features.

Run this to verify:
1. Ollama is running and models are available
2. Embedding generation works
3. LLM inference works  
4. RAG indexing and retrieval work

Usage:
    python scripts/test_ai_features.py
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

def test_ollama_connection():
    """Test Ollama connectivity and model availability."""
    print("=" * 60)
    print("1. Testing Ollama Connection")
    print("=" * 60)
    
    from app.services.llm import get_language_model_provider
    from app.core.config import get_settings
    
    settings = get_settings()
    provider = get_language_model_provider(settings)
    
    health = provider.health_check()
    
    print(f"Status: {health['status']}")
    print(f"Available: {health['available']}")
    print(f"Base URL: {health.get('base_url', 'N/A')}")
    
    if health.get('code_model_available'):
        print(f"✓ Code model ({health['code_model']}) is available")
    else:
        print(f"✗ Code model ({health.get('code_model', 'unknown')}) is NOT available")
        print(f"  Run: ollama pull {health.get('code_model', 'qwen2.5-coder:3b')}")
    
    if health.get('reasoning_model_available'):
        print(f"✓ Reasoning model ({health['reasoning_model']}) is available")
    else:
        print(f"✗ Reasoning model is NOT available (optional)")
    
    if health['available']:
        print(f"\n✓ Ollama is healthy")
        return True
    else:
        print(f"\n✗ Ollama is not available: {health.get('message', 'Unknown error')}")
        return False


def test_embeddings():
    """Test embedding generation."""
    print("\n" + "=" * 60)
    print("2. Testing Embedding Generation")
    print("=" * 60)
    
    try:
        from app.services.embeddings import get_embedding_service
        
        service = get_embedding_service()
        
        # Test single embedding
        text = "def calculate_sum(numbers: list[int]) -> int:\n    return sum(numbers)"
        embedding = service.embed_text(text)
        
        print(f"✓ Generated embedding with {len(embedding)} dimensions")
        
        # Test batch embeddings
        texts = [
            "class DataProcessor: pass",
            "import numpy as np",
            "def process_data(): return []",
        ]
        embeddings = service.embed_batch(texts)
        
        print(f"✓ Generated {len(embeddings)} batch embeddings")
        
        # Test similarity
        emb1 = service.embed_text("machine learning")
        emb2 = service.embed_text("artificial intelligence")
        similarity = service.cosine_similarity(emb1, emb2)
        
        print(f"✓ Similarity calculation works (score: {similarity:.3f})")
        print("\n✓ Embeddings working correctly")
        return True
        
    except Exception as e:
        print(f"\n✗ Embedding test failed: {e}")
        return False


def test_llm_inference():
    """Test LLM inference."""
    print("\n" + "=" * 60)
    print("3. Testing LLM Inference")
    print("=" * 60)
    
    try:
        from app.services.llm import get_language_model_provider, code_model
        from app.core.config import get_settings
        
        settings = get_settings()
        provider = get_language_model_provider(settings)
        model = code_model(settings)
        
        print(f"Using model: {model}")
        print("Sending test query to LLM...")
        
        response = provider.chat(
            [
                {"role": "system", "content": "You are a helpful coding assistant. Be concise."},
                {"role": "user", "content": "What is a Python decorator? Answer in one sentence."},
            ],
            model=model,
        )
        
        print(f"\nLLM Response ({len(response)} chars):")
        print(f"  {response[:200]}{'...' if len(response) > 200 else ''}")
        print("\n✓ LLM inference working")
        return True
        
    except Exception as e:
        print(f"\n✗ LLM inference failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_system():
    """Test RAG indexing and retrieval (requires database)."""
    print("\n" + "=" * 60)
    print("4. Testing RAG System")
    print("=" * 60)
    
    try:
        from app.services.rag import get_rag_service
        from app.services.parser.python_parser import parse_python_repository, RepositoryFile
        from app.services.ingestion.repository_import import RepositoryFileContent
        from app.core.database import get_session_factory
        
        # Create test repository
        test_files = [
            RepositoryFileContent(
                path="utils.py",
                content="def calculate_average(numbers):\n    return sum(numbers) / len(numbers)",
            ),
            RepositoryFileContent(
                path="main.py",
                content="from utils import calculate_average\n\ndef main():\n    print(calculate_average([1, 2, 3]))",
            ),
        ]
        
        parsed_files = [RepositoryFile(path=f.path, content=f.content) for f in test_files]
        from app.services.parser.python_parser import parse_python_repository
        parsed = parse_python_repository(parsed_files)
        
        # Test with database session
        factory = get_session_factory()
        with factory() as db:
            rag_service = get_rag_service(db)
            
            # Index repository
            print("Indexing test repository...")
            stats = rag_service.index_repository(
                repository_id="test_repo_integration",
                files=test_files,
                parsed=parsed,
            )
            
            print(f"✓ Indexed {stats['indexed_chunks']} chunks")
            print(f"  - {stats['indexed_symbols']} symbols")
            print(f"  - {stats['indexed_files']} files")
            
            # Retrieve relevant code
            print("\nTesting retrieval...")
            results = rag_service.retrieve_relevant_code(
                query="How do you calculate average?",
                repository_id="test_repo_integration",
                top_k=5,
            )
            
            print(f"✓ Retrieved {len(results)} relevant chunks")
            if results:
                print(f"  Top result: {results[0]['path']} (similarity: {results[0]['similarity']:.3f})")
            
            print("\n✓ RAG system working")
            return True
            
    except ImportError as e:
        print(f"\n⚠ RAG test skipped: {e}")
        print("  (Database may not be configured)")
        return None
    except Exception as e:
        print(f"\n✗ RAG test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\nCODEMIND AI Features Integration Test")
    print("=" * 60)
    
    results = {
        "Ollama Connection": test_ollama_connection(),
        "Embeddings": test_embeddings(),
        "LLM Inference": test_llm_inference(),
        "RAG System": test_rag_system(),
    }
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        if result is True:
            status = "✓ PASS"
        elif result is False:
            status = "✗ FAIL"
        else:
            status = "⚠ SKIP"
        print(f"{status:10} {test_name}")
    
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    skipped = sum(1 for r in results.values() if r is None)
    
    print(f"\nTotal: {passed} passed, {failed} failed, {skipped} skipped")
    
    if failed > 0:
        print("\n⚠ Some tests failed. Check the output above for details.")
        sys.exit(1)
    elif passed == 0:
        print("\n⚠ No tests passed. Ensure Ollama is running and configured.")
        sys.exit(1)
    else:
        print("\n✓ All critical tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
