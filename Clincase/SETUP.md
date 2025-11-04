# Clincase Setup Guide

Complete setup guide for the Clincase test case generation system with Google Cloud integration.

## Prerequisites

- Python 3.8 or higher
- Node.js 18+ and npm/yarn
- Google Cloud account with billing enabled
- Google Cloud Project with APIs enabled

## Backend Setup

### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Or use a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Google Cloud

Follow the detailed guide in `backend/README.md` to:
1. Create a Google Cloud project
2. Enable Document AI and Vertex AI APIs
3. Create a Document AI processor
4. Create a service account and download the key

### 3. Set Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cp backend/.env.example backend/.env
```

Edit `.env` with your Google Cloud credentials:

```env
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
DOCUMENT_AI_LOCATION=us
DOCUMENT_AI_PROCESSOR_ID=your-processor-id
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_MODEL=gemini-1.5-pro
```

### 4. Run Backend Server

```bash
cd backend
python app.py
```

The backend API will be available at `http://localhost:5000`

## Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment Variables

Create a `.env` file in the `frontend` directory:

```bash
cp frontend/.env.example frontend/.env
```

Edit `.env` if needed (default should work):

```env
VITE_API_BASE_URL=http://localhost:5000/api
```

### 3. Run Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:8080`

## Quick Start

1. **Start Backend:**
   ```bash
   cd backend
   python app.py
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Open Browser:**
   Navigate to `http://localhost:8080`

4. **Upload a Document:**
   - Go to File Upload
   - Upload a PDF, DOCX, or other supported file
   - Wait for processing to complete

5. **Generate Test Cases:**
   - Go to Test Case Generation
   - Select the uploaded document or enter requirements
   - Click "Generate Test Cases"
   - Wait for AI generation to complete

## Testing the Integration

### Test Backend API

```bash
# Health check
curl http://localhost:5000/api/health

# Get documents
curl http://localhost:5000/api/documents
```

### Test File Upload

Use the frontend UI or curl:

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@/path/to/your/document.pdf"
```

## Architecture

```
┌─────────────┐         ┌──────────────┐
│   Frontend  │────────▶│    Backend   │
│   (React)   │  HTTP   │   (Flask)    │
└─────────────┘         └──────────────┘
                              │
                              ├──▶ Document AI (Process documents)
                              ├──▶ Vertex AI (Generate test cases)
                              └──▶ ChromaDB (RAG for compliance)
```

## File Structure

```
Clincase/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── services/
│   │   ├── document_processor.py    # Document AI integration
│   │   ├── rag_service.py           # RAG/Vector store service
│   │   ├── test_case_generator.py   # Vertex AI test generation
│   │   └── storage_service.py       # Document metadata storage
│   └── README.md              # Backend documentation
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUpload.tsx         # File upload component
│   │   │   └── TestCaseGeneration.tsx # Test case UI
│   │   ├── lib/
│   │   │   └── api.ts                 # API client
│   │   └── ...
│   └── package.json
│
└── SETUP.md                   # This file
```

## Troubleshooting

See `backend/README.md` for detailed troubleshooting steps.

### Common Issues

1. **Backend won't start:**
   - Check that all environment variables are set
   - Verify Google Cloud credentials
   - Ensure Python dependencies are installed

2. **Frontend can't connect to backend:**
   - Verify backend is running on port 5000
   - Check `VITE_API_BASE_URL` in frontend `.env`
   - Check CORS settings in backend

3. **Document processing fails:**
   - Verify Document AI processor ID is correct
   - Check that Document AI API is enabled
   - Ensure service account has Document AI User role

4. **Test case generation fails:**
   - Verify Vertex AI API is enabled
   - Check that billing is enabled in Google Cloud
   - Ensure service account has Vertex AI User role

## Next Steps

- Review the generated test cases
- Export test cases to your ALM tool
- Configure compliance standards in RAG service
- Customize test case generation prompts

