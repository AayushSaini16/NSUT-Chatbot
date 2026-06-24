import { useState } from 'react';
import type { ChatSession } from './components/Sidebar';
import { Sidebar } from './components/Sidebar';
import { ChatContainer } from './components/ChatContainer';
import { useChat } from './hooks/useChat';
import './index.css';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const {
    sessions,
    currentSessionId,
    currentMessages,
    isLoading,
    error,
    sendMessage,
    createNewSession,
    selectSession,
    deleteSession,
  } = useChat();

  const handleSendMessage = (message: string) => {
    sendMessage(message);
  };

  const handleSuggestedQuestion = (question: string) => {
    if (!currentSessionId) {
      createNewSession();
    }
    handleSendMessage(question);
  };

  const handleNewChat = () => {
    createNewSession();
    setSidebarOpen(false);
  };

  const sidebarSessions: ChatSession[] = sessions.map((s) => ({
    id: s.id,
    title: s.title,
    timestamp: s.timestamp,
  }));

  return (
    <div className="flex h-screen bg-white">
      {/* Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
        sessions={sidebarSessions}
        currentSessionId={currentSessionId || undefined}
        onNewChat={handleNewChat}
        onSelectSession={selectSession}
        onDeleteSession={deleteSession}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative">
        {/* Header */}
        <header className="border-b border-gray-200 bg-white px-4 py-3 flex items-center gap-4">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="lg:hidden p-2 hover:bg-slate-100 rounded-lg transition-colors"
            title="Toggle sidebar"
          >
            ☰
          </button>
          <h1 className="text-2xl font-bold text-red-900">NSUT AI Assistant</h1>
        </header>

        {/* Chat Container */}
        <ChatContainer
          messages={currentMessages}
          isLoading={isLoading}
          onSendMessage={handleSendMessage}
          onSuggestedQuestion={handleSuggestedQuestion}
          error={error}
        />
      </div>
    </div>
  );
}

export default App;
