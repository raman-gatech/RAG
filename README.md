# PolicyGuard 2.0

A production-grade, AI-driven Compliance & Policy Retrieval System with advanced RAG capabilities, multimodal support, multi-turn reasoning, and analytics dashboard.

## 🚀 Features

### Core Capabilities
- **Advanced RAG Pipeline**: Query classification → Vector search → Temporal filtering → Re-ranking → LLM generation → Decision engine validation
- **Multimodal Policy Support**: Extract and understand text, tables, and images from PDF policy documents
- **Multi-Turn Conversational AI**: Context-aware follow-up questions with conversation memory
- **Temporal Policy Filtering**: Query policies as of specific dates, track changes over time
- **Policy Analytics Dashboard**: Query heatmaps, trending topics, temporal patterns, and usage insights
- **Decision Engine**: Deterministic validation rules to prevent hallucinations and ensure compliance

### Query Modes
- **Standard**: Professional compliance officer responses with citations
- **ELI5 (Explain Like I'm 5)**: Simplified, accessible explanations
- **Comparative**: Analyze policy changes between versions

### Query Types (Auto-Classified)
- Informational queries
- Compliance checks
- Policy update checks
- Contradiction detection
- Timeline-specific queries
- Comparative analysis

## 🏗️ Architecture

```
PolicyGuard 2.0
├── Frontend (React + TypeScript + Vite)
│   ├── Chat Interface (multi-turn, streaming, citations)
│   ├── Admin Panel (policy upload, version management)
│   └── Analytics Dashboard (heatmaps, trends, metrics)
│
├── Backend (Python FastAPI)
│   ├── RAG Pipeline
│   │   ├── Query Classifier
│   │   ├── Vector Retriever (pgvector)
│   │   ├── Prompt Builder
│   │   ├── LLM Client (Gemini)
│   │   └── Decision Engine
│   ├── Ingestion Pipeline
│   │   ├── PDF Processor (PyMuPDF)
│   │   ├── Text Chunker (tiktoken)
│   │   └── Embedding Generator (OpenAI)
│   └── Analytics Service
│
└── Database (PostgreSQL + pgvector)
    ├── policies & policy_versions
    ├── chunks (with embeddings)
    ├── conversations & messages
    ├── analytics_events
    └── jobs
```

## 🔧 Tech Stack

### Frontend
- React 18 + TypeScript
- Vite (build tool)
- TailwindCSS (styling)
- TanStack Query (API caching)
- Axios (HTTP client)
- Recharts (analytics visualizations)

### Backend
- Python 3.11
- FastAPI (async web framework)
- SQLAlchemy 2.0 (async ORM)
- pgvector (vector similarity search)
- LangChain (RAG orchestration)
- PyMuPDF (PDF processing)
- tiktoken (text chunking)

### AI/ML
- **LLM**: Google Gemini 2.0 Flash (multimodal chat)
- **Embeddings**: OpenAI text-embedding-3-small (1536 dimensions)
- **Re-ranking**: Cross-encoder semantic re-ranking

### Database
- PostgreSQL 15+ with pgvector extension

## 📦 Installation & Setup

### 1. Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL with pgvector extension
- OpenAI API Key (for embeddings)
- Google AI API Key (for Gemini chat)

### 2. API Keys
Add the following secrets in Replit Secrets:
- `OPENAI_API_KEY`: Your OpenAI API key
- `GOOGLE_API_KEY`: Your Google AI API key
- `DATABASE_URL`: Auto-configured by Replit Database

### 3. Backend Setup
```bash
# Dependencies are auto-installed
# Database schema is auto-created on startup
```

### 4. Frontend Setup
```bash
cd frontend
npm install
```

### 5. Run the Application
Both backend and frontend run automatically via configured workflows:
- Backend: `http://localhost:8000` (API)
- Frontend: `http://localhost:5000` (Web UI)

## 📚 API Endpoints

### Chat
- `POST /api/chat` - Main chat endpoint with full RAG pipeline

### Policy Management
- `POST /api/upload_policy` - Upload and process PDF policies
- `GET /api/policies` - List all policies
- `GET /api/policies/{id}` - Get specific policy
- `GET /api/policy_versions/{policy_id}` - Get all versions of a policy
- `GET /api/chunks/{policy_version_id}` - Get chunks for a version

### Analytics
- `GET /api/analytics?days=30` - Get analytics summary
- `GET /api/analytics/heatmap?days=30` - Get query heatmap

### Jobs
- `GET /api/jobs` - List recent ingestion jobs
- `GET /api/jobs/{job_id}` - Get specific job status

### Health
- `GET /api/health` - Health check endpoint

## 🎯 Usage Guide

### 1. Upload a Policy
1. Navigate to the **Admin** page
2. Fill in policy details (name, version, valid_from date)
3. Upload a PDF file
4. Monitor ingestion progress in the "Recent Jobs" section

### 2. Query Policies
1. Go to the **Chat** page
2. (Optional) Set a temporal date filter
3. Ask questions like:
   - "What is the travel expense limit?"
   - "How did the remote work policy change between 2023 and 2024?"
   - "Explain the vacation policy like I'm 5"
4. View AI responses with citations

### 3. View Analytics
1. Visit the **Analytics** page
2. See query trends, popular topics, response times
3. Identify frequently asked questions
4. Monitor policy coverage gaps

## 🔍 RAG Pipeline Details

### 1. Query Classification
Automatically classifies queries into types:
- Informational
- Compliance check
- Update check
- Contradiction check
- Timeline-specific
- Comparative

### 2. Vector Retrieval
- Uses pgvector for semantic similarity search
- Applies temporal filtering based on valid_from/valid_to dates
- Retrieves top-k relevant chunks (default: 10)

### 3. Prompt Building
- Constructs prompts with system instructions
- Includes conversation history for multi-turn context
- Adds retrieved chunks with citations
- Adapts to query mode (standard, ELI5, comparative)

### 4. LLM Generation
- Uses Gemini 2.0 Flash for multimodal understanding
- Supports streaming responses
- Handles tables, charts, and images from policies

### 5. Decision Engine Validation
- Validates every claim has citations
- Detects potential hallucinations
- Checks for policy conflicts
- Ensures compliance with rules

### 6. Analytics Logging
- Tracks all queries and responses
- Records retrieval metrics
- Monitors success rates and response times

## 🎨 Frontend Pages

### Chat Page (`/`)
- Multi-turn conversational interface
- Temporal date selector for historical queries
- Real-time streaming responses
- Citation display with source policy details
- Query mode selector (standard, ELI5, comparative)

### Admin Panel (`/admin`)
- Policy upload form with metadata
- Policy version management
- Real-time job monitoring
- Policy list with version tracking

### Analytics Dashboard (`/analytics`)
- Total queries & success rate metrics
- Average response time tracking
- Query type distribution charts
- Temporal query patterns
- Popular queries heatmap

## 🛡️ Security Features

- **Citation Validation**: Every claim requires supporting evidence
- **Hallucination Detection**: Decision engine prevents unsupported responses
- **Temporal Filtering**: Ensures only valid policies are retrieved
- **Input Validation**: Pydantic v2 schema validation
- **SQL Injection Prevention**: SQLAlchemy ORM parameterized queries

## 📊 Database Schema

### policies
- id, name, description, created_at, updated_at

### policy_versions
- id, policy_id, version, valid_from, valid_to, raw_text, file_path, has_images, has_tables, meta_data, created_at

### chunks
- id, policy_version_id, chunk_index, content, embedding (vector), chunk_type, page_number, meta_data, created_at

### conversations
- id, session_id, user_id, title, created_at, updated_at

### conversation_messages
- id, conversation_id, role, content, query_type, citations, retrieval_debug, created_at

### analytics_events
- id, event_type, session_id, user_id, query, query_type, policy_ids, chunk_ids, response_time, success, error_message, meta_data, created_at

### jobs
- id, job_type, status, policy_id, policy_version_id, progress, total_steps, current_step, error_message, details, created_at, updated_at, completed_at

## 🚧 Future Enhancements

- AI-powered policy conflict detection
- Smart citation network visualization
- Role-based policy personalization
- Automated policy quality scoring
- Real-time collaboration features
- Compliance audit report exports
- Support for more document formats (DOCX, HTML)
- Advanced semantic search with hybrid retrieval
- Voice-based query interface

## 📄 License

MIT

## 👥 Support

For questions or issues, please check the API documentation at `/docs` (FastAPI auto-generated docs).
