# NSUT Chatbot - Complete Implementation Guide

## Phase 1: Backend Analysis Report

### Architecture Overview

**Framework**: FastAPI (Python)
**Pattern**: RESTful synchronous API
**RAG Stack**: FAISS + Sentence Transformers + Qwen 2.5-7B LLM

### Backend Components

#### 1. **API Layer** (`app.py`)
- Single endpoint: `POST /chat`
- Request: `{ "question": string }`
- Response: `{ "answer": string, "sources": string[] }`
- Framework: FastAPI with Pydantic validation

#### 2. **RAG Pipeline** (`rag_chat.py`)

**Retrieval Stage:**
- **Embedding Model**: BAAI/bge-base-en-v1.5 (sentence-transformers)
- **Vector DB**: FAISS with IndexFlatIP (Inner Product)
- **Initial Search**: Top-15 retrieval with threshold (score > 0.25)

**Reranking Stage:**
- **Reranker**: CrossEncoder (ms-marco-MiniLM-L-6-v2)
- **Strategy**: Semantic relevance scoring
- **Selection**: Top-3 documents after reranking

**Generation Stage:**
- **LLM**: Qwen 2.5-7B (quantized fp16 on GPU)
- **Max Tokens**: 100
- **Temperature**: 0.1 (deterministic)
- **Sampling**: Disabled (greedy decoding)
- **Prompt**: System + Context + Question format

#### 3. **Data Pipeline**
- **Chunking**: `chunk_documents.py` - Break NSUT documents into chunks
- **Embeddings**: `build_embeddings.py` - Create FAISS index + metadata
- **Files**:
  - `faiss_index.bin` - Vector index
  - `metadata.json` - Chunk text + source URLs

### API Contract

```python
# Request
POST /chat HTTP/1.1
Content-Type: application/json

{
  "question": "What are the admission requirements?"
}

# Response
HTTP/1.1 200 OK
Content-Type: application/json

{
  "answer": "NSUT admissions are based on merit through NEET scores...",
  "sources": [
    "https://nsut.ac.in/academics/admissions",
    "https://nsut.ac.in/guidelines/2024"
  ]
}
```

### Environment Variables Required

- `MODEL_PATH`: Path to Qwen2.5-7B model
- `CUDA_VISIBLE_DEVICES`: GPU selection (optional)

---

## Phase 2: Frontend Architecture

### Technology Stack

- **UI Framework**: React 19.2 with Hooks
- **Language**: TypeScript (strict mode)
- **Build Tool**: Vite 8
- **Styling**: Tailwind CSS 4
- **State Management**: React Hooks + localStorage

### Architectural Layers

#### 1. **Service Layer** (`services/chatService.ts`)
```typescript
- API client using Fetch API
- Type-safe request/response handling
- Error transformation and logging
- Singleton instance
```

#### 2. **State Management** (`hooks/useChat.ts`)
```typescript
- Session management (up to 20 sessions)
- Message persistence in localStorage
- Loading and error states
- Side effects management
```

#### 3. **Component Hierarchy**
```
App
├── Sidebar (ChatSession[])
│   └── Chat History + New Chat
└── Main Area
    ├── Header
    └── ChatContainer
        ├── WelcomeScreen (empty state)
        ├── MessageList (ChatMessage[])
        └── ChatInput
```

### Data Flow

```
User Input
    ↓
ChatInput.onSend()
    ↓
App.handleSendMessage()
    ↓
useChat.sendMessage()
    ↓
chatService.sendMessage()
    ↓
FastAPI /chat endpoint
    ↓
RAG Pipeline (Qwen)
    ↓
Response: answer + sources
    ↓
useChat: Update session
    ↓
Re-render ChatContainer
    ↓
Auto-scroll to latest message
```

---

## Phase 3: UI/UX Design

### Design System

#### Colors
- **Primary**: Maroon (#8B0000)
- **Primary Dark**: Dark Maroon (#6B0000)
- **Background**: White (#FFFFFF)
- **Surface**: Light Gray (#F5F5F5)
- **Text**: Dark Gray (#333333)

#### Typography
- **Font**: Inter (system-ui fallback)
- **Headings**: 2xl-5xl with semibold
- **Body**: 16px with leading-relaxed
- **Code**: Monospace with maroon highlight

#### Spacing
- **Grid**: 4px base unit (Tailwind default)
- **Padding**: 4px to 32px scale
- **Gaps**: Consistent spacing between elements

### Component Specifications

#### WelcomeScreen
- Large NSUT logo badge
- Title + descriptive subtitle
- 8 suggested topic cards (grid layout)
- Mobile responsive (1-4 columns)
- Click-to-send functionality

#### ChatMessage
- User messages: Right-aligned, maroon background
- Assistant messages: Left-aligned, gray background
- Sources displayed as clickable links
- Copy button for easy sharing
- Loading animation (bouncing dots)

#### ChatInput
- Auto-expanding textarea (max 200px)
- Send button with spinner during loading
- Enter to send, Shift+Enter for new line
- Disabled state during API call
- Accessibility label with keyboard hints

#### Sidebar
- Collapsible on mobile (hamburger menu)
- Chat history with timestamps
- New Chat button at top
- Delete button on hover
- Current session highlighting

---

## Phase 4: Project Structure

```
NSUT-Chatbot/
├── app.py                           # FastAPI main server
├── rag_chat.py                      # RAG pipeline logic
├── build_embeddings.py              # FAISS index creation
├── chunk_documents.py               # Document preprocessing
├── faiss_index.bin                  # Vector index
├── metadata.json                    # Chunk metadata
├── requirements.txt                 # Backend dependencies
│
└── frontend/                        # React Vite app
    ├── src/
    │   ├── components/
    │   │   ├── ChatContainer.tsx    # Main chat area
    │   │   ├── ChatInput.tsx        # Input with auto-expand
    │   │   ├── ChatMessage.tsx      # Message bubble
    │   │   ├── Sidebar.tsx          # History sidebar
    │   │   └── WelcomeScreen.tsx    # Welcome screen
    │   ├── hooks/
    │   │   └── useChat.ts           # State & persistence
    │   ├── services/
    │   │   └── chatService.ts       # API client
    │   ├── App.tsx                  # Main component
    │   ├── main.tsx                 # Entry point
    │   └── index.css                # Global styles
    ├── vite.config.ts               # Vite config
    ├── tailwind.config.js           # Tailwind config
    ├── postcss.config.js            # PostCSS config
    ├── tsconfig.json                # TS config
    ├── package.json                 # Dependencies
    └── .env.example                 # Env template
```

---

## Installation & Setup

### Backend Setup

1. **Install Python dependencies** (from project root):
```bash
pip install -r requirements.txt
```

2. **Verify FAISS index exists**:
```bash
ls -la faiss_index.bin metadata.json
```

3. **Start FastAPI server**:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Server will be available at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Configure environment**:
```bash
cp .env.example .env.local
# Edit .env.local and set:
# VITE_API_URL=http://localhost:8000
```

4. **Start dev server**:
```bash
npm run dev
```

App will be available at: `http://localhost:5173`

### Full Stack Testing

1. Open `http://localhost:5173` in browser
2. Type a test question (e.g., "What is NSUT?")
3. Verify response + sources display
4. Test chat history persistence

---

## API Documentation

### Endpoint: POST /chat

**Purpose**: Send question, receive AI response with sources

**URL**: `http://localhost:8000/chat`

**Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "question": "What are the available departments at NSUT?"
}
```

**Response (200 OK)**:
```json
{
  "answer": "NSUT offers departments in...",
  "sources": [
    "https://nsut.ac.in/academics/departments",
    "https://nsut.ac.in/prospectus"
  ]
}
```

**Error Handling**:
- 422: Validation error (invalid request body)
- 500: Internal server error (LLM/FAISS issues)

---

## Production Deployment

### Environment Considerations

#### GPU Requirements
- **For Inference**: RTX 3060 or better (fp16 quantization)
- **Alternative**: CPU (slow, ~30-60s per query)

#### Memory
- **FAISS Index**: ~500MB (19.5M dimensions per chunk)
- **Qwen Model**: ~16GB GPU memory (fp16)
- **Metadata**: ~100MB

### Deployment Checklist

- [ ] Backend: Run on production GPU server
- [ ] CORS: Configure FastAPI CORS for frontend domain
- [ ] Environment: Set `MODEL_PATH` to production location
- [ ] Frontend: Build and serve static files
- [ ] Monitoring: Set up logging and error tracking
- [ ] Database: Optional user session persistence

### Docker Deployment (Backend)

```dockerfile
FROM pytorch/pytorch:2.1-cuda-11.8-runtime-ubuntu22.04

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app.py rag_chat.py chunk_documents.py build_embeddings.py .
COPY faiss_index.bin metadata.json .
COPY Qwen2.5-7B ./Qwen2.5-7B

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Testing

### Frontend Testing Strategy

1. **Component Testing**:
   - ChatInput: Multi-line, send, loading states
   - ChatMessage: User/assistant variants, copy button
   - Sidebar: Create, delete, select sessions

2. **Integration Testing**:
   - Full chat flow: Ask → Wait → Response → Display
   - Persistence: Refresh page, verify history
   - Error handling: Network errors, API failures

3. **E2E Testing**:
   - Welcome screen interaction
   - Chat flow start to finish
   - Sidebar navigation
   - Mobile responsiveness

### Example Test Cases

```typescript
// Chat flow
1. Load page → WelcomeScreen visible
2. Click suggestion → Message sent
3. Wait for response → Assistant message + sources
4. Reload page → Chat history persisted
5. Delete session → Removed from sidebar
```

---

## Troubleshooting

### Common Issues

**Issue**: "Cannot connect to backend"
- **Solution**: Check `VITE_API_URL` in `.env.local`
- **Check**: Backend running on port 8000?

**Issue**: "CUDA out of memory"
- **Solution**: Use CPU inference (slower)
- **Check**: GPU has sufficient memory (16GB+)

**Issue**: "Chat history not persisting"
- **Solution**: Check browser localStorage is enabled
- **Check**: Browser allows localStorage for domain

**Issue**: "Slow responses (30+ seconds)"
- **Solution**: GPU quantization or CPU fallback
- **Check**: Model loaded correctly in VRAM

---

## Performance Optimization

### Frontend Optimizations
- Code splitting with Vite
- Lazy load components (if scale increases)
- Message virtualization (for 1000+ messages)
- Service Worker for offline support

### Backend Optimizations
- Batch embedding processing
- FAISS GPU acceleration (if GPU available)
- Response caching for repeated queries
- Model quantization (int8 or fp16)

---

## Future Enhancements

1. **Authentication**: User accounts + session persistence
2. **Analytics**: Track popular questions and feedback
3. **Multi-language**: Support for Hindi, other languages
4. **Voice Input**: Whisper integration for speech-to-text
5. **Export**: Download chat history as PDF
6. **Real-time**: WebSocket streaming responses
7. **Citations**: Highlight relevant passages
8. **Feedback**: Thumbs up/down for response quality

---

## Conclusion

This full-stack NSUT Chatbot demonstrates:
- ✅ Production-ready React architecture
- ✅ Type-safe TypeScript implementation
- ✅ RAG pipeline with semantic search
- ✅ Responsive UI with Tailwind CSS
- ✅ Error handling & persistence
- ✅ Professional NSUT branding

The codebase is scalable, maintainable, and ready for deployment.
