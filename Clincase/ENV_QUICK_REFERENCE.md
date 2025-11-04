# Environment Variables Quick Reference

## 📂 Where to Store

### Backend (Required)
**File:** `backend/.env`

### Frontend (Optional)
**File:** `frontend/.env`

---

## 🔑 Required Variables (Backend)

| Variable | Required | Where to Get It |
|----------|----------|----------------|
| `GOOGLE_CLOUD_PROJECT_ID` | ⭐ YES | Google Cloud Console → Select Project → Project ID |
| `GOOGLE_APPLICATION_CREDENTIALS` | ⭐ YES | Service Account → Keys → Create JSON key → Save path |
| `DOCUMENT_AI_PROCESSOR_ID` | ⭐ YES | Document AI Console → Create Processor → Copy Processor ID |

## 📝 Optional Variables (Backend)

| Variable | Default | Options |
|----------|---------|---------|
| `DOCUMENT_AI_LOCATION` | `us` | `us`, `eu`, `asia1` |
| `VERTEX_AI_LOCATION` | `us-central1` | `us-central1`, `us-east1`, `us-west1`, `europe-west4`, etc. |
| `VERTEX_AI_MODEL` | `gemini-1.5-pro` | `gemini-1.5-pro`, `gemini-1.5-flash`, `gemini-pro` |

## 🎨 Optional Variables (Frontend)

| Variable | Default | When to Change |
|----------|---------|----------------|
| `VITE_API_BASE_URL` | `http://localhost:5000/api` | If backend runs on different URL |

---

## 📋 Quick Setup Steps

1. **Create `.env` file:**
   ```bash
   cd backend
   cp .env.example .env
   ```

2. **Get Google Cloud Project ID:**
   - Go to: https://console.cloud.google.com/
   - Copy Project ID from top bar

3. **Create Service Account:**
   - Go to: IAM & Admin → Service Accounts
   - Create service account
   - Grant roles: Document AI API User, Vertex AI User
   - Create JSON key → Download → Save path

4. **Create Document AI Processor:**
   - Go to: Document AI Console
   - Create processor
   - Copy Processor ID

5. **Fill in `.env` file** with all values

---

## ✅ Template `.env` File

```env
# Backend .env file
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
DOCUMENT_AI_PROCESSOR_ID=your-processor-id
DOCUMENT_AI_LOCATION=us
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_MODEL=gemini-1.5-pro
```

---

## 🔗 Helpful Links

- **Full Guide:** See `CREDENTIALS.md` for detailed instructions
- **Google Cloud Console:** https://console.cloud.google.com/
- **Document AI:** https://console.cloud.google.com/ai/document-ai
- **Service Accounts:** https://console.cloud.google.com/iam-admin/serviceaccounts

