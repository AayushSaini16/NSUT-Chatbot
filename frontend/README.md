# NSUT Chatbot Frontend

A production-ready React + TypeScript + Vite frontend for the NSUT AI Assistant chatbot. Built with modern best practices, responsive design, and NSUT branding.

## Features

- 🎯 **ChatGPT-like Interface**: Clean, intuitive chat UI similar to industry standards
- 📱 **Fully Responsive**: Mobile-first design that works on all devices
- 🎨 **NSUT Branding**: Professional maroon and white color scheme
- 💾 **Chat History**: Local storage persistence for chat sessions
- 📚 **Source Citations**: Display document references and sources
- ⚡ **Fast & Lightweight**: Built with Vite for optimal performance
- 🔒 **Type-Safe**: Full TypeScript support for reliability
- 🎭 **Dark Mode Ready**: CSS prepared for dark mode theming
- ♿ **Accessible**: Semantic HTML and ARIA labels

## Tech Stack

- **React 19.2** - UI framework
- **TypeScript** - Type safety
- **Vite 8** - Build tool
- **Tailwind CSS 4** - Utility-first CSS
- **React Markdown** - Markdown rendering
- **ESLint/Oxlint** - Code quality

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatContainer.tsx    # Main chat area with messages
│   │   ├── ChatInput.tsx        # Message input with auto-expand
│   │   ├── ChatMessage.tsx      # Individual message with sources
│   │   ├── Sidebar.tsx          # Chat history sidebar
│   │   └── WelcomeScreen.tsx    # Initial welcome screen
│   ├── hooks/
│   │   └── useChat.ts           # Chat state management & persistence
│   ├── services/
│   │   └── chatService.ts       # API communication layer
│   ├── App.tsx                  # Main app component
│   ├── main.tsx                 # React entry point
│   └── index.css                # Global styles & Tailwind
├── vite.config.ts               # Vite configuration
├── tailwind.config.js           # Tailwind theming
├── tsconfig.json                # TypeScript configuration
└── package.json
```

## Setup & Installation

### Prerequisites
- Node.js 16+ 
- npm or yarn

### Installation

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Create environment file:**
   ```bash
   cp .env.example .env.local
   ```

4. **Configure API endpoint in `.env.local`:**
   ```
   VITE_API_URL=http://localhost:8000
   ```

## Running the Application

### Development Server

```bash
npm run dev
```

The app will start at `http://localhost:5173`

### Production Build

```bash
npm run build
```

Creates optimized build in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## API Integration

The frontend communicates with the FastAPI backend via the `chatService`:

### Endpoint: `POST /chat`

**Request:**
```json
{
  "question": "What are NSUT admission requirements?"
}
```

**Response:**
```json
{
  "answer": "NSUT admission is based on NEET scores...",
  "sources": [
    "https://example.com/admissions",
    "https://example.com/guidelines"
  ]
}
```

## Component Architecture

### Data Flow
```
App (main state)
 ├── useChat (state management)
 │   ├── ChatContainer (display)
 │   │   ├── WelcomeScreen
 │   │   ├── ChatMessage
 │   │   └── ChatInput
 │   └── Sidebar (history)
```

### State Management
- **useChat Hook**: Manages sessions, messages, and API calls
- **LocalStorage**: Persists chat history (max 20 sessions)
- **Error Handling**: Graceful error display with retry capability

## Customization

### Colors & Branding
Edit `tailwind.config.js`:
```javascript
colors: {
  nsut: {
    maroon: "#8B0000",
    maroon_dark: "#6B0000",
    white: "#FFFFFF",
    gray: "#F5F5F5",
  }
}
```

### Styling
Global styles in `src/index.css` using Tailwind components and layers.

## Deployment

### Vercel (Recommended)
```bash
npm install -g vercel
vercel
```

### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Troubleshooting

### Backend Connection Issues
- Verify `VITE_API_URL` matches your backend URL
- Check backend CORS settings
- Ensure backend is running on the specified port

### Build Errors
- Clear `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf dist && npm run build`

### Performance Issues
- Run Vite build analysis: `npm run build -- --analyze`
- Check for large dependencies in `package.json`

## Contributing

1. Create a feature branch
2. Make changes with TypeScript and follow ESLint rules
3. Test responsive design on mobile
4. Submit pull request

## License

MIT - NSUT AI Assistant Project

## Support

For issues or questions:
- Check backend logs at `/vercel/share/v0-project/app.py`
- Review browser console for errors
- Verify API endpoint configuration
