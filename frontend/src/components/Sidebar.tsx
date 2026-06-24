import { useState } from 'react';

export interface ChatSession {
  id: string;
  title: string;
  timestamp: number;
}

interface SidebarProps {
  isOpen: boolean;
  onToggle: () => void;
  sessions: ChatSession[];
  currentSessionId?: string;
  onNewChat: () => void;
  onSelectSession: (sessionId: string) => void;
  onDeleteSession?: (sessionId: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  isOpen,
  onToggle,
  sessions,
  currentSessionId,
  onNewChat,
  onSelectSession,
  onDeleteSession,
}) => {
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 lg:hidden z-30"
          onClick={onToggle}
        />
      )}

      {/* Sidebar */}
      <div
        className={`fixed lg:relative left-0 top-0 h-screen w-64 bg-slate-100 border-r border-gray-300 flex flex-col transform transition-transform duration-300 z-40 ${
          isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        {/* Header */}
        <div className="p-4 border-b border-gray-300 flex items-center justify-between">
          <h2 className="text-xl font-bold text-red-900">NSUT Chat</h2>
          <button
            onClick={onToggle}
            className="lg:hidden p-2 hover:bg-white rounded-lg transition-colors"
          >
            ✕
          </button>
        </div>

        {/* New Chat Button */}
        <button
          onClick={onNewChat}
          className="m-4 btn-primary w-full flex items-center justify-center gap-2"
        >
          <span>+</span>
          <span>New Chat</span>
        </button>

        {/* Chat History */}
        <div className="flex-1 overflow-y-auto px-4">
          <div className="mb-4">
            <h3 className="text-xs font-semibold text-gray-600 uppercase tracking-wider mb-2">
              Chat History
            </h3>
            {sessions.length === 0 ? (
              <p className="text-xs text-gray-500">No previous chats</p>
            ) : (
              <div className="space-y-2">
                {sessions.map((session) => (
                  <div
                    key={session.id}
                    onMouseEnter={() => setHoveredId(session.id)}
                    onMouseLeave={() => setHoveredId(null)}
                    className={`flex items-center gap-2 p-2 rounded-lg cursor-pointer transition-colors ${
                      currentSessionId === session.id
                        ? 'bg-red-900 text-white'
                        : 'hover:bg-white text-gray-900'
                    }`}
                  >
                    <button
                      onClick={() => onSelectSession(session.id)}
                      className="flex-1 text-left truncate text-sm"
                      title={session.title}
                    >
                      {session.title}
                    </button>
                    {hoveredId === session.id && onDeleteSession && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onDeleteSession(session.id);
                        }}
                        className="p-1 hover:bg-red-500 hover:text-white rounded transition-colors"
                        title="Delete chat"
                      >
                        🗑
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-gray-300 text-xs text-gray-600">
          <p>NSUT AI Assistant v1.0</p>
          <p className="mt-2">© {new Date().getFullYear()} NSUT</p>
        </div>
      </div>
    </>
  );
};
