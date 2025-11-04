"""RAG service for compliance standards retrieval"""
import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import uuid

class RAGService:
    def __init__(self):
        """Initialize ChromaDB for vector storage"""
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory="./chroma_db"
        ))
        
        # Get or create collection for documents
        self.collection = self.client.get_or_create_collection(
            name="compliance_documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize with compliance standards if collection is empty
        if self.collection.count() == 0:
            self._initialize_compliance_standards()
    
    def _initialize_compliance_standards(self):
        """Initialize vector store with common compliance standards"""
        compliance_standards = [
            {
                "text": "FDA 21 CFR Part 820 requires that medical device manufacturers establish and maintain quality systems. This includes design controls, documentation, and validation procedures for software used in medical devices.",
                "metadata": {"standard": "FDA 21 CFR Part 820", "type": "compliance"}
            },
            {
                "text": "IEC 62304 standard specifies lifecycle processes for medical device software. It requires software architecture design, detailed design, unit implementation and verification, integration and integration testing, system testing, and software release.",
                "metadata": {"standard": "IEC 62304", "type": "compliance"}
            },
            {
                "text": "ISO 13485 establishes requirements for a quality management system for organizations involved in medical device design, development, production, installation, and servicing.",
                "metadata": {"standard": "ISO 13485", "type": "compliance"}
            },
            {
                "text": "GDPR requires that personal data processing must be lawful, fair, and transparent. Organizations must implement appropriate technical and organizational measures to ensure data protection.",
                "metadata": {"standard": "GDPR", "type": "compliance"}
            },
            {
                "text": "HIPAA Security Rule requires covered entities to implement administrative, physical, and technical safeguards to protect electronic protected health information (ePHI).",
                "metadata": {"standard": "HIPAA", "type": "compliance"}
            },
            {
                "text": "ISO 27001 specifies requirements for establishing, implementing, maintaining, and continually improving an information security management system.",
                "metadata": {"standard": "ISO 27001", "type": "compliance"}
            }
        ]
        
        ids = [str(uuid.uuid4()) for _ in compliance_standards]
        texts = [item["text"] for item in compliance_standards]
        metadatas = [item["metadata"] for item in compliance_standards]
        
        self.collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas
        )
    
    def add_document(self, document_id: str, filename: str, text: str):
        """Add a processed document to the vector store"""
        # Split text into chunks (simple chunking by paragraphs)
        chunks = self._chunk_text(text, chunk_size=500, overlap=50)
        
        ids = [f"{document_id}_{i}" for i in range(len(chunks))]
        metadatas = [
            {"document_id": document_id, "filename": filename, "chunk_index": i}
            for i in range(len(chunks))
        ]
        
        self.collection.add(
            ids=ids,
            documents=chunks,
            metadatas=metadatas
        )
    
    def retrieve_relevant_compliance(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Retrieve relevant compliance standards for a given query
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant compliance standards with metadata
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        relevant_standards = []
        if results['documents'] and len(results['documents'][0]) > 0:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                relevant_standards.append({
                    "text": doc,
                    "metadata": metadata
                })
        
        return relevant_standards
    
    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            if current_length + word_length > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                # Overlap: keep last few words
                overlap_words = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_words + [word]
                current_length = sum(len(w) + 1 for w in current_chunk)
            else:
                current_chunk.append(word)
                current_length += word_length
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def get_compliance_context(self, query: str) -> str:
        """Get formatted compliance context for prompt"""
        relevant = self.retrieve_relevant_compliance(query, n_results=5)
        context = "Relevant Compliance Standards:\n\n"
        
        for item in relevant:
            standard = item['metadata'].get('standard', 'Unknown')
            context += f"- {standard}: {item['text']}\n\n"
        
        return context

