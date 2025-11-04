# Clincase Backend API

Backend service for generating test cases using Google Cloud Document AI and Vertex AI with RAG for compliance checking.

## Features

- Document processing using Google Cloud Document AI
- RAG (Retrieval-Augmented Generation) for compliance standards retrieval
- Test case generation using Vertex AI (Gemini models)
- File upload and management
- Compliance-aware test case generation

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure Google Cloud:**
   - Create a Google Cloud project
   - Enable Document AI API
   - Enable Vertex AI API
   - Create a Document AI processor
   - Create a service account and download the key JSON file

3. **Set environment variables:**
   - Copy `.env.example` to `.env`
   - Fill in your Google Cloud project details:
     - `GOOGLE_CLOUD_PROJECT_ID`: Your GCP project ID
     - `GOOGLE_APPLICATION_CREDENTIALS`: Path to service account key JSON
     - `DOCUMENT_AI_PROCESSOR_ID`: Your Document AI processor ID
     - `VERTEX_AI_LOCATION`: Location for Vertex AI (default: us-central1)
     - `VERTEX_AI_MODEL`: Model to use (default: gemini-1.5-pro)

4. **Run the server:**
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Health Check
- `GET /api/health` - Check if API is running

### Upload Document
- `POST /api/upload` - Upload and process a document
  - Body: multipart/form-data with `file` field
  - Returns: Document ID and filename

### Get Documents
- `GET /api/documents` - Get list of all uploaded documents

### Generate Test Cases
- `POST /api/generate-test-cases` - Generate test cases
  - Body: JSON
    ```json
    {
      "documentId": "optional-document-id",
      "requirements": "optional-requirements-text",
      "generateDatasets": false,
      "includeTraceability": true
    }
    ```
  - Returns: Array of test cases

### Get Test Cases
- `GET /api/test-cases/<document_id>` - Get test cases for a document

## Test Case Format

Each test case follows this structure:

```json
{
  "id": "TC001",
  "title": "Test Case Title",
  "description": "Detailed description",
  "category": "Security|Privacy|Integration|etc",
  "priority": "High|Medium|Low",
  "compliance": ["FDA 21 CFR Part 820", "ISO 13485"],
  "steps": ["Step 1", "Step 2"],
  "expectedResults": ["Result 1", "Result 2"]
}
```

## Google Cloud Setup Guide

### Step 1: Create a Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note your Project ID

### Step 2: Enable Required APIs
Enable the following APIs in your Google Cloud project:
- **Document AI API** (documentai.googleapis.com)
- **Vertex AI API** (aiplatform.googleapis.com)
- **Cloud Storage API** (storage.googleapis.com) - Optional, for file storage

### Step 3: Create Document AI Processor
1. Go to Document AI in Google Cloud Console
2. Click "Create Processor"
3. Choose a processor type:
   - **General Processor** - For general document processing
   - **Form Parser** - For structured forms
   - **Invoice Parser** - For invoices (not recommended for requirements)
   - **Custom** - For specialized documents
4. Select location (us, eu, asia1)
5. Create the processor and note the Processor ID

### Step 4: Create Service Account
1. Go to "IAM & Admin" > "Service Accounts"
2. Click "Create Service Account"
3. Give it a name (e.g., "clincase-backend")
4. Grant the following roles:
   - **Document AI API User**
   - **Vertex AI User**
   - **Service Account User** (if needed)
5. Click "Done"
6. Go to the service account details > "Keys" tab
7. Click "Add Key" > "Create new key"
8. Choose JSON format
9. Download the key file

### Step 5: Configure Environment Variables
1. Copy `.env.example` to `.env` in the backend directory
2. Fill in the values:
   ```
   GOOGLE_CLOUD_PROJECT_ID=your-project-id
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
   DOCUMENT_AI_LOCATION=us
   DOCUMENT_AI_PROCESSOR_ID=your-processor-id
   VERTEX_AI_LOCATION=us-central1
   VERTEX_AI_MODEL=gemini-1.5-pro
   ```

### Step 6: Verify Installation
1. Install Python dependencies: `pip install -r requirements.txt`
2. Test the connection by running: `python app.py`
3. Check that the server starts without errors

## Troubleshooting

### Common Issues

**1. "GOOGLE_CLOUD_PROJECT_ID must be set"**
- Make sure you've created a `.env` file with all required variables
- Check that `GOOGLE_CLOUD_PROJECT_ID` matches your GCP project ID

**2. "Document AI processor not found"**
- Verify the processor ID in Google Cloud Console
- Check that the location matches (us, eu, asia1)
- Ensure Document AI API is enabled

**3. "Authentication failed"**
- Verify the service account key file path in `GOOGLE_APPLICATION_CREDENTIALS`
- Check that the service account has the required permissions
- Try running `gcloud auth application-default login` as a fallback

**4. "Vertex AI API not enabled"**
- Enable Vertex AI API in Google Cloud Console
- Check that billing is enabled for your project
- Verify the location supports Vertex AI (us-central1, us-east1, etc.)

**5. "Module not found" errors**
- Run `pip install -r requirements.txt` to install all dependencies
- Make sure you're using Python 3.8 or higher
- Consider using a virtual environment

