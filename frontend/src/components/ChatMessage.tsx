import { useState } from 'react';
import type { Message } from '../services/chatService';

interface ChatMessageProps {
  message: Message;
  isLoading?: boolean;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message, isLoading }) => {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div
        className={`flex gap-3 max-w-md lg:max-w-2xl ${isUser ? 'flex-row-reverse' : 'flex-row'}`}
      >
        {!isUser && (
          <div className="w-8 h-8 rounded-full bg-red-900 flex-shrink-0 flex items-center justify-center text-white text-sm font-bold">
            N
          </div>
        )}

        <div className="flex-1">
          <div
            className={`rounded-lg p-4 ${
              isUser
                ? 'bg-red-900 text-white rounded-br-none'
                : 'bg-slate-100 text-gray-900 rounded-bl-none'
            }`}
          >
            <div className="markdown-content">
              {isLoading ? (
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-current rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-current rounded-full animate-bounce delay-100"></div>
                  <div className="w-2 h-2 bg-current rounded-full animate-bounce delay-200"></div>
                </div>
              ) : (
                <p className="whitespace-pre-wrap text-sm leading-relaxed">{message.content}</p>
              )}
            </div>

            {!isUser && !isLoading && message.sources && message.sources.length > 0 && (
              <div className="mt-3 pt-3 border-t border-gray-300">
                <p className="text-xs font-semibold text-gray-600 mb-2">Sources:</p>
                <div className="space-y-1">
                  {message.sources.map((url, index) => (
                    <a
                      key={index}
                      href={url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-red-900 hover:text-red-900-dark underline break-all block"
                    >
                      {url}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>

          {!isLoading && (
            <div className={`flex gap-2 mt-2 ${isUser ? 'justify-end' : 'justify-start'}`}>
              <button
                onClick={handleCopy}
                className="text-xs text-gray-500 hover:text-red-900 transition-colors p-1"
                title="Copy message"
              >
                {copied ? '✓ Copied' : 'Copy'}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
