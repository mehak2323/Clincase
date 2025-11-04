"""Test case generator using Vertex AI with RAG"""
import os
import json
from typing import List, Dict, Optional
import vertexai
from vertexai.generative_models import GenerativeModel
from google.auth import default
from services.rag_service import RAGService

class TestCaseGenerator:
    def __init__(self, rag_service: RAGService):
        """Initialize Vertex AI model"""
        self.rag_service = rag_service
        self.project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
        self.location = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
        
        if not self.project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT_ID must be set")
        
        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.location)
        
        # Use Gemini model for test case generation
        self.model_name = os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro')
        self.model = GenerativeModel(self.model_name)
    
    def generate_test_cases(
        self,
        document_id: Optional[str] = None,
        requirements: str = '',
        generate_datasets: bool = False,
        include_traceability: bool = True
    ) -> List[Dict]:
        """
        Generate test cases using Vertex AI with RAG context
        
        Args:
            document_id: ID of the uploaded document
            requirements: Additional requirements text
            generate_datasets: Whether to generate test datasets
            include_traceability: Whether to include requirement traceability
            
        Returns:
            List of test cases in the required format
        """
        # Retrieve relevant compliance standards from RAG
        search_query = requirements if requirements else "healthcare software test case requirements"
        compliance_context = self.rag_service.get_compliance_context(search_query)
        
        # Get document content if document_id is provided
        document_content = ""
        if document_id:
            # Retrieve document chunks from vector store
            try:
                all_ids = self.rag_service.collection.get()['ids']
                document_chunk_ids = [doc_id for doc_id in all_ids if doc_id.startswith(document_id)]
                
                if document_chunk_ids:
                    results = self.rag_service.collection.get(ids=document_chunk_ids)
                    if results and 'documents' in results:
                        document_content = "\n\n".join(results['documents'])
            except Exception as e:
                print(f"Warning: Could not retrieve document content: {str(e)}")
                document_content = ""
        
        # Construct prompt
        prompt = self._construct_prompt(
            document_content=document_content,
            requirements=requirements,
            compliance_context=compliance_context,
            generate_datasets=generate_datasets,
            include_traceability=include_traceability
        )
        
        try:
            # Generate test cases using Vertex AI
            response = self.model.generate_content(prompt)
            
            # Extract text from response
            response_text = ""
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'candidates') and response.candidates:
                if hasattr(response.candidates[0], 'content'):
                    if hasattr(response.candidates[0].content, 'parts'):
                        response_text = ''.join([part.text for part in response.candidates[0].content.parts if hasattr(part, 'text')])
            
            # Parse response to extract test cases
            test_cases = self._parse_response(response_text)
            
            return test_cases
            
        except Exception as e:
            raise Exception(f"Error generating test cases: {str(e)}")
    
    def _construct_prompt(
        self,
        document_content: str,
        requirements: str,
        compliance_context: str,
        generate_datasets: bool,
        include_traceability: bool
    ) -> str:
        """Construct the prompt for test case generation"""
        
        prompt = f"""You are a test case generation expert specializing in healthcare software compliance testing.

{compliance_context}

"""
        
        if document_content:
            prompt += f"""Document Content:
{document_content}

"""
        
        if requirements:
            prompt += f"""Additional Requirements:
{requirements}

"""
        
        prompt += f"""Based on the above document content, compliance standards, and requirements, generate comprehensive test cases for healthcare software.

Requirements for test case generation:
1. Each test case must align with relevant compliance standards (FDA, IEC 62304, ISO 13485, GDPR, HIPAA, ISO 27001, etc.)
2. Test cases should be specific, actionable, and verifiable
3. Include test steps that are clear and sequential
4. Specify expected results for each test case
5. Assign appropriate priority levels (High, Medium, Low)
6. Categorize test cases appropriately (Security, Privacy, Integration, Validation, etc.)
7. {'Include requirement traceability mapping if possible. ' if include_traceability else ''}
8. {'Generate test datasets if applicable. ' if generate_datasets else ''}

Output Format (JSON array):
[
  {{
    "id": "TC001",
    "title": "Test Case Title",
    "description": "Detailed description of what is being tested",
    "category": "Category name",
    "priority": "High|Medium|Low",
    "compliance": ["Standard 1", "Standard 2"],
    "steps": ["Step 1", "Step 2", "Step 3"],
    "expectedResults": ["Result 1", "Result 2", "Result 3"]
  }}
]

Generate at least 3-5 comprehensive test cases. Ensure they cover different aspects like security, privacy, functionality, and compliance.
"""
        
        return prompt
    
    def _parse_response(self, response_text: str) -> List[Dict]:
        """Parse the AI response to extract test cases"""
        try:
            # Try to extract JSON from the response
            # Sometimes the response includes markdown code blocks
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            else:
                # Try to find JSON array in the response
                json_start = response_text.find("[")
                json_end = response_text.rfind("]") + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = response_text[json_start:json_end]
                else:
                    raise ValueError("No JSON array found in response")
            
            test_cases = json.loads(json_str)
            
            # Validate and format test cases
            formatted_test_cases = []
            for i, tc in enumerate(test_cases):
                formatted_tc = {
                    "id": tc.get("id", f"TC{i+1:03d}"),
                    "title": tc.get("title", "Untitled Test Case"),
                    "description": tc.get("description", ""),
                    "category": tc.get("category", "General"),
                    "priority": tc.get("priority", "Medium"),
                    "compliance": tc.get("compliance", []),
                    "steps": tc.get("steps", []),
                    "expectedResults": tc.get("expectedResults", [])
                }
                formatted_test_cases.append(formatted_tc)
            
            return formatted_test_cases
            
        except json.JSONDecodeError as e:
            # Fallback: Create test cases from text if JSON parsing fails
            return self._create_fallback_test_cases(response_text)
    
    def _create_fallback_test_cases(self, response_text: str) -> List[Dict]:
        """Create test cases from text response if JSON parsing fails"""
        # This is a fallback mechanism
        # In production, you might want to retry with a different prompt
        return [
            {
                "id": "TC001",
                "title": "Generated Test Case",
                "description": response_text[:200] + "..." if len(response_text) > 200 else response_text,
                "category": "General",
                "priority": "Medium",
                "compliance": [],
                "steps": ["Review generated content", "Validate requirements"],
                "expectedResults": ["Test case is valid", "Requirements are met"]
            }
        ]

