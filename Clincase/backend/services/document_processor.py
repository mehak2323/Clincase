"""Document AI service for processing documents"""
import os
import uuid
from google.cloud import documentai
from google.auth import default
from typing import Tuple

class DocumentProcessor:
    def __init__(self):
        """Initialize Document AI client"""
        # Get project ID from environment
        self.project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
        self.location = os.getenv('DOCUMENT_AI_LOCATION', 'us')
        self.processor_id = os.getenv('DOCUMENT_AI_PROCESSOR_ID')
        
        if not self.project_id or not self.processor_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT_ID and DOCUMENT_AI_PROCESSOR_ID must be set")
        
        # Initialize Document AI client
        try:
            credentials, _ = default()
            self.client = documentai.DocumentProcessorServiceClient(
                credentials=credentials
            )
        except Exception as e:
            # Fallback: try without explicit credentials
            self.client = documentai.DocumentProcessorServiceClient()
        
        # Construct processor name
        self.processor_name = self.client.processor_path(
            self.project_id, self.location, self.processor_id
        )
    
    def process_document(self, file_path: str) -> Tuple[str, str]:
        """
        Process a document using Document AI
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Tuple of (document_id, extracted_text)
        """
        try:
            # Read the file
            with open(file_path, 'rb') as file:
                file_content = file.read()
            
            # Create raw document
            raw_document = documentai.RawDocument(
                content=file_content,
                mime_type=self._get_mime_type(file_path)
            )
            
            # Configure the process request
            request = documentai.ProcessRequest(
                name=self.processor_name,
                raw_document=raw_document
            )
            
            # Process the document
            result = self.client.process_document(request=request)
            document = result.document
            
            # Extract text
            extracted_text = document.text
            
            # Generate unique document ID
            document_id = str(uuid.uuid4())
            
            return document_id, extracted_text
            
        except Exception as e:
            raise Exception(f"Error processing document: {str(e)}")
    
    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type from file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        mime_types = {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.xml': 'application/xml'
        }
        return mime_types.get(ext, 'application/octet-stream')

