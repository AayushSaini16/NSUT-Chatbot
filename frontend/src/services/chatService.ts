// Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const CHAT_ENDPOINT = `${API_BASE_URL}/chat`;

// Types
export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: string[];
  timestamp: number;
}

export interface ChatRequest {
  question: string;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
}

export interface ChatError {
  message: string;
  code: string;
}

// Chat service
export const chatService = {
  async sendMessage(question: string): Promise<ChatResponse> {
    try {
      const response = await fetch(CHAT_ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question } as ChatRequest),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.detail || `HTTP Error: ${response.status}`
        );
      }

      const data: ChatResponse = await response.json();
      return data;
    } catch (error) {
      if (error instanceof Error) {
        throw {
          message: error.message,
          code: 'API_ERROR',
        } as ChatError;
      }
      throw {
        message: 'An unexpected error occurred',
        code: 'UNKNOWN_ERROR',
      } as ChatError;
    }
  },

  generateMessageId(): string {
    return `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  },
};
