from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import json
from services.document_processor import DocumentProcessor
from services.rag_service import RAGService
from services.test_case_generator import TestCaseGenerator
from services.storage_service import StorageService

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'xml', 'md', 'txt'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize services
document_processor = DocumentProcessor()
rag_service = RAGService()
test_case_generator = TestCaseGenerator(rag_service)
storage_service = StorageService()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Backend API is running"})

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload and process a document using Document AI"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "File type not allowed"}), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process document using Document AI
        document_id, extracted_text = document_processor.process_document(filepath)
        
        # Store document in vector store for RAG
        rag_service.add_document(document_id, filename, extracted_text)
        
        # Store document metadata in storage
        storage_service.store_document_metadata(document_id, {
            'filename': filename,
            'size': os.path.getsize(filepath),
            'processed': True
        })
        
        # Clean up temporary file
        os.remove(filepath)
        
        return jsonify({
            "success": True,
            "documentId": document_id,
            "filename": filename,
            "message": "Document processed successfully"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/documents', methods=['GET'])
def get_documents():
    """Get list of all uploaded documents"""
    try:
        documents = storage_service.get_all_documents()
        return jsonify({
            "success": True,
            "documents": documents
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-test-cases', methods=['POST'])
def generate_test_cases():
    """Generate test cases using Vertex AI with RAG for compliance"""
    try:
        data = request.json
        
        document_id = data.get('documentId')
        requirements = data.get('requirements', '')
        generate_datasets = data.get('generateDatasets', False)
        include_traceability = data.get('includeTraceability', True)
        
        if not document_id and not requirements:
            return jsonify({"error": "Either document ID or requirements must be provided"}), 400
        
        # Generate test cases using Vertex AI with RAG
        test_cases = test_case_generator.generate_test_cases(
            document_id=document_id,
            requirements=requirements,
            generate_datasets=generate_datasets,
            include_traceability=include_traceability
        )
        
        return jsonify({
            "success": True,
            "testCases": test_cases
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/test-cases/<document_id>', methods=['GET'])
def get_test_cases(document_id):
    """Get test cases for a specific document"""
    try:
        test_cases = storage_service.get_test_cases(document_id)
        return jsonify({
            "success": True,
            "testCases": test_cases
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

