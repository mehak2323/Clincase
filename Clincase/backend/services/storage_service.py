"""Simple storage service for document and test case metadata"""
import json
import os
from typing import List, Dict, Optional

class StorageService:
    def __init__(self):
        """Initialize storage with JSON file (could be replaced with database)"""
        self.storage_file = 'storage/documents.json'
        os.makedirs('storage', exist_ok=True)
        
        # Initialize storage file if it doesn't exist
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, 'w') as f:
                json.dump({"documents": {}, "test_cases": {}}, f)
    
    def _load_storage(self) -> Dict:
        """Load storage data from file"""
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"documents": {}, "test_cases": {}}
    
    def _save_storage(self, data: Dict):
        """Save storage data to file"""
        with open(self.storage_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def store_document_metadata(self, document_id: str, metadata: Dict):
        """Store document metadata"""
        storage = self._load_storage()
        storage["documents"][document_id] = metadata
        self._save_storage(storage)
    
    def get_all_documents(self) -> List[Dict]:
        """Get all stored documents"""
        storage = self._load_storage()
        documents = []
        for doc_id, metadata in storage["documents"].items():
            documents.append({
                "id": doc_id,
                **metadata
            })
        return documents
    
    def get_document(self, document_id: str) -> Optional[Dict]:
        """Get a specific document by ID"""
        storage = self._load_storage()
        if document_id in storage["documents"]:
            return {
                "id": document_id,
                **storage["documents"][document_id]
            }
        return None
    
    def store_test_cases(self, document_id: str, test_cases: List[Dict]):
        """Store test cases for a document"""
        storage = self._load_storage()
        if "test_cases" not in storage:
            storage["test_cases"] = {}
        storage["test_cases"][document_id] = test_cases
        self._save_storage(storage)
    
    def get_test_cases(self, document_id: str) -> List[Dict]:
        """Get test cases for a document"""
        storage = self._load_storage()
        return storage.get("test_cases", {}).get(document_id, [])

