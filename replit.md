# PolicyGuard 2.0 - Replit Project

## Project Overview
PolicyGuard 2.0 is a production-grade AI-driven Compliance & Policy Retrieval System built with:
- **Frontend**: React + TypeScript + Vite + TailwindCSS
- **Backend**: Python FastAPI with async capabilities
- **Database**: PostgreSQL with pgvector extension
- **AI**: OpenAI embeddings + Google Gemini for multimodal chat

## Project Structure
```
/
├── backend/               # Python FastAPI backend
│   ├── main.py           # FastAPI app entry point
│   ├── core/             # Config, database setup
│   ├── models/           # SQLAlchemy ORM models
│   ├── schemas/          # Pydantic validation schemas
│   ├── routers/          # API endpoints
│   ├── services/         # Business logic (LLM, analytics)
│   ├── ingestion/        # PDF processing, chunking, embeddings
│   ├── retrieval/        # RAG pipeline (classifier, retriever, prompt builder)
│   └── decision_engine/  # Validation and hallucination prevention
│
├── frontend/             # React TypeScript frontend
│   ├── src/
│   │   ├── App.tsx      # Main app component
│   │   ├── pages/       # Chat, Admin, Analytics pages
│   │   └── components/  # (Future: reusable components)
│   ├── package.json
│   └── vite.config.ts
│
├── docs/                # Documentation
├── uploads/             # Temporary PDF storage
└── README.md
```

## Workflows
Two workflows are configured and running:
1. **backend**: FastAPI server on port 8000
2. **frontend**: Vite dev server on port 5000

## Environment Variables
Required secrets (configure in Replit Secrets):
- `DATABASE_URL`: Auto-configured by Replit PostgreSQL
- `OPENAI_API_KEY`: Required for embeddings generation
- `GOOGLE_API_KEY`: Required for Gemini chat

## Key Features Implemented
✅ Multimodal PDF ingestion (text, tables, images)
✅ Advanced RAG pipeline with 6 stages
✅ Multi-turn conversation with context memory
✅ Query classification (6 types)
✅ Temporal policy filtering
✅ Decision engine with validation rules
✅ Analytics dashboard with visualizations
✅ Admin panel for policy management
✅ Chat interface with citations

## Database Schema
- `policies`: Policy metadata
- `policy_versions`: Versioned policies with temporal validity
- `chunks`: Text chunks with vector embeddings (pgvector)
- `conversations` & `conversation_messages`: Multi-turn chat history
- `analytics_events`: Query tracking and metrics
- `jobs`: Background ingestion job tracking

## API Key Requirements
### OpenAI API Key
- **Used for**: Generating embeddings for policy chunks
- **Model**: text-embedding-3-small (1536 dimensions)
- **Get it from**: https://platform.openai.com/api-keys

### Google AI API Key
- **Used for**: Multimodal chat with Gemini
- **Model**: gemini-2.0-flash-exp
- **Get it from**: https://aistudio.google.com/app/apikey

## Development Notes
- Backend uses async SQLAlchemy with asyncpg
- Frontend uses React Query for API caching
- pgvector extension enabled for vector similarity search
- Database tables auto-created on startup
- CORS configured for frontend-backend communication
- Vite configured with allowedHosts for Replit environment

## User Preferences
None recorded yet.

## Recent Changes
- 2025-11-13: Initial project setup with full RAG system
- Backend RAG pipeline implemented with 6 modules
- Frontend 3 pages built (Chat, Admin, Analytics)
- Database schema with temporal versioning
- Multimodal PDF processing pipeline
- Analytics tracking system
- API keys configured (OpenAI and Google AI)
- Vite host configuration fixed for Replit deployment

## Next Steps
- Upload policy documents via Admin panel
- Test multi-turn conversations and temporal filtering
- Monitor analytics to understand usage patterns
- Consider deploying to production using Replit's deployment features
