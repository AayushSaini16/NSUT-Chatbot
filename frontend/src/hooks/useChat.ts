import { useState, useCallback, useEffect } from 'react';
import { chatService } from '../services/chatService';
import type { Message, ChatError } from '../services/chatService';

const STORAGE_KEY = 'nsut_chat_sessions';
const MAX_SESSIONS = 20;

export interface ChatSession {
  id: string;
  title: string;
  messages: Message[];
  timestamp: number;
}

export const useChat = () => {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load sessions from localStorage on mount
  useEffect(() => {
    const savedSessions = localStorage.getItem(STORAGE_KEY);
    if (savedSessions) {
      try {
        const parsed = JSON.parse(savedSessions) as ChatSession[];
        setSessions(parsed);
        if (parsed.length > 0) {
          setCurrentSessionId(parsed[0].id);
        }
      } catch (e) {
        console.error('Failed to load sessions:', e);
      }
    }
  }, []);

  // Save sessions to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
  }, [sessions]);

  const getCurrentSession = (): ChatSession | undefined => {
    return sessions.find((s) => s.id === currentSessionId);
  };

  const createNewSession = useCallback(() => {
    const newSessionId = chatService.generateMessageId();
    const newSession: ChatSession = {
      id: newSessionId,
      title: 'New Chat',
      messages: [],
      timestamp: Date.now(),
    };

    setSessions((prev) => {
      const updated = [newSession, ...prev];
      return updated.slice(0, MAX_SESSIONS);
    });

    setCurrentSessionId(newSessionId);
    setError(null);
  }, []);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!currentSessionId) {
        createNewSession();
        return;
      }

      const userMessage: Message = {
        id: chatService.generateMessageId(),
        role: 'user',
        content,
        timestamp: Date.now(),
      };

      setSessions((prev) =>
        prev.map((session) =>
          session.id === currentSessionId
            ? {
                ...session,
                messages: [...session.messages, userMessage],
                title:
                  session.messages.length === 0
                    ? content.substring(0, 50)
                    : session.title,
              }
            : session
        )
      );

      setIsLoading(true);
      setError(null);

      try {
        const response = await chatService.sendMessage(content);

        const assistantMessage: Message = {
          id: chatService.generateMessageId(),
          role: 'assistant',
          content: response.answer,
          sources: response.sources,
          timestamp: Date.now(),
        };

        setSessions((prev) =>
          prev.map((session) =>
            session.id === currentSessionId
              ? {
                  ...session,
                  messages: [...session.messages, assistantMessage],
                }
              : session
          )
        );
      } catch (err) {
        const chatError = err as ChatError;
        const errorMessage =
          chatError.message || 'Failed to get response from the server.';
        setError(errorMessage);
        console.error('Chat error:', err);
      } finally {
        setIsLoading(false);
      }
    },
    [currentSessionId, createNewSession]
  );

  const deleteSession = useCallback((sessionId: string) => {
    setSessions((prev) => prev.filter((s) => s.id !== sessionId));
    if (currentSessionId === sessionId) {
      setCurrentSessionId(null);
    }
  }, [currentSessionId]);

  const selectSession = useCallback((sessionId: string) => {
    setCurrentSessionId(sessionId);
    setError(null);
  }, []);

  const currentMessages = getCurrentSession()?.messages || [];

  return {
    sessions,
    currentSessionId,
    currentMessages,
    isLoading,
    error,
    sendMessage,
    createNewSession,
    selectSession,
    deleteSession,
  };
};
