import { useRef, useEffect, useState } from 'react';

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
  disabled?: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSend, isLoading, disabled = false }) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [message, setMessage] = useState('');

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [message]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSend = () => {
    const trimmedMessage = message.trim();
    if (trimmedMessage && !isLoading && !disabled) {
      onSend(trimmedMessage);
      setMessage('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto px-4">
      <div className="bg-white border-2 border-slate-200 rounded-lg p-3 flex gap-3 hover:border-red-900 transition-colors focus-within:border-red-900 focus-within:shadow-md">
        <textarea
          ref={textareaRef}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question about NSUT... (Press Enter to send, Shift+Enter for new line)"
          disabled={isLoading || disabled}
          rows={1}
          className="flex-1 resize-none outline-none bg-transparent text-gray-900 placeholder-gray-400 disabled:opacity-50"
        />
        <button
          onClick={handleSend}
          disabled={isLoading || !message.trim() || disabled}
          className="btn-primary flex-shrink-0 h-10 w-10 p-0 flex items-center justify-center"
          title="Send message"
        >
          {isLoading ? (
            <span className="animate-spin">⟳</span>
          ) : (
            <span>⬆</span>
          )}
        </button>
      </div>
      <p className="text-xs text-gray-500 mt-2 text-center">
        Responses generated using NSUT Knowledge Base • Always verify important information
      </p>
    </div>
  );
};
