# NSUT Chatbot - Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Python 3.9+
- Node.js 16+
- GPU recommended (but CPU works)

### Step 1: Backend Setup (Terminal 1)

```bash
# Navigate to project root
cd /path/to/NSUT-Chatbot

# Install Python dependencies
pip install fastapi uvicorn sentence-transformers faiss-cpu torch transformers

# Start backend server
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
Uvicorn running on http://0.0.0.0:8000
Press CTRL+C to quit
```

### Step 2: Frontend Setup (Terminal 2)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Start dev server
npm run dev
```

**Expected Output:**
```
VITE v8.x.x  ready in xxx ms
➜  Local:   http://localhost:5173/
```

### Step 3: Test the App

1. Open `http://localhost:5173` in your browser
2. You should see the NSUT AI Assistant welcome screen
3. Click on a suggested topic (e.g., "Admissions")
4. Wait for response with sources
5. Try typing your own question

---

## Troubleshooting Quick Fixes

### Backend won't start?
```bash
# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +

# Verify FAISS index exists
ls -lh faiss_index.bin metadata.json

# Install specific versions
pip install fastapi==0.104.1 uvicorn==0.24.0 torch==2.1.0
```

### Frontend connection error?
```bash
# Check backend is running
curl http://localhost:8000/docs

# Update .env.local
echo "VITE_API_URL=http://localhost:8000" > frontend/.env.local

# Restart dev server
npm run dev
```

### CUDA out of memory?
```bash
# Use CPU (slower but works)
export CUDA_VISIBLE_DEVICES=-1
# Then restart backend
```

---

## File Structure Overview

```
NSUT-Chatbot/
├── app.py                           ← FastAPI server
├── rag_chat.py                      ← RAG logic
├── faiss_index.bin                  ← Vector index
├── metadata.json                    ← Document metadata
│
└── frontend/                        ← React app
    ├── src/
    │   ├── components/              ← UI components
    │   ├── hooks/useChat.ts         ← State management
    │   ├── services/chatService.ts  ← API calls
    │   └── App.tsx                  ← Main component
    ├── vite.config.ts
    ├── tailwind.config.js
    └── package.json
```

---

## Key Endpoints

### API
- `POST /chat` - Send question, get answer + sources
- `GET /docs` - Interactive API documentation

### Frontend
- `http://localhost:5173` - Main app
- `http://localhost:5173/` - Welcome screen on page load

---

## Common Tasks

### Adding New Chat Topics
Edit `WelcomeScreen.tsx`:
```typescript
const suggestedQuestions = [
  { title: 'Admissions', emoji: '📝' },
  { title: 'Your Topic', emoji: '🎯' },  // ← Add here
];
```

### Changing Colors
Edit `tailwind.config.js`:
```javascript
colors: {
  nsut: {
    maroon: "#8B0000",  // ← Change primary color
  }
}
```

### Configuring Backend URL
Edit `frontend/.env.local`:
```
VITE_API_URL=https://your-backend.com
```

---

## Build for Production

### Frontend Build
```bash
cd frontend
npm run build

# Output in: frontend/dist/
```

### Deploy Frontend
```bash
# Vercel
vercel

# Netlify
netlify deploy --prod --dir=frontend/dist

# AWS S3 + CloudFront
aws s3 sync frontend/dist s3://your-bucket
```

---

## Development Workflow

1. **Make changes** to components in `src/components/`
2. **Test locally** - changes auto-reload in browser
3. **Check types** - TypeScript catches errors
4. **Build** - `npm run build` to verify
5. **Deploy** - Push to production

---

## Performance Tips

- **Slow responses?** Check if GPU is being used
- **High memory?** Reduce `max_new_tokens` in `rag_chat.py`
- **Many users?** Deploy multiple backend instances with load balancer

---

## Next Steps

1. ✅ Get basic setup working
2. 📚 Read `IMPLEMENTATION_GUIDE.md` for full architecture
3. 🎨 Customize colors and branding in `tailwind.config.js`
4. 🚀 Deploy to production
5. 📊 Add analytics and monitoring
6. 🔐 Implement user authentication

---

## Support

- **Backend issues**: Check `app.py` logs in terminal
- **Frontend issues**: Open browser DevTools (F12)
- **API errors**: Visit `http://localhost:8000/docs` for interactive docs
- **CUDA issues**: Check NVIDIA driver - `nvidia-smi`

---

**Ready to chat?** Go to `http://localhost:5173` and start asking questions about NSUT! 🎓
