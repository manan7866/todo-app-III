import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useAuth } from '@/components/Auth/AuthProvider';
import { connectWebSocket, subscribeToTaskUpdates, disconnectWebSocket } from '@/services/chat';

// Define styles as objects
const styles = {
  overlay: {
    position: 'fixed' as const,
    top: 0,
    left: 0,
    width: '100%',
    height: '100%',
    background: 'transparent',
    zIndex: 10000,
    pointerEvents: 'none' as const,
  },
  container: {
    position: 'fixed' as const,
    bottom: '20px',
    right: '20px',
    width: '400px',
    height: '600px',
    zIndex: 10001,
    display: 'flex' as const,
    flexDirection: 'column' as const,
    background: 'white',
    borderRadius: '16px',
    boxShadow: '0 10px 50px rgba(0, 0, 0, 0.2)',
    border: '1px solid #e1e5e9',
    pointerEvents: 'auto' as const,
    overflow: 'hidden' as const,
    maxHeight: 'calc(100vh - 40px)',
    maxWidth: 'calc(100vw - 40px)',
  },
  header: {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    padding: '16px',
    display: 'flex' as const,
    justifyContent: 'space-between' as const,
    alignItems: 'center' as const,
  },
  headerText: {
    margin: 0,
    fontSize: '16px',
    fontWeight: 600 as const,
  },
  closeButton: {
    background: 'none',
    border: 'none',
    color: 'white',
    fontSize: '20px',
    cursor: 'pointer',
    padding: 0,
    marginLeft: '8px',
    width: '24px',
    height: '24px',
    display: 'flex' as const,
    alignItems: 'center' as const,
    justifyContent: 'center' as const,
    borderRadius: '50%' as const,
    transition: 'background-color 0.2s',
  },
  messages: {
    flex: 1,
    overflowY: 'auto' as const,
    padding: '16px',
    background: '#f8f9fa',
    display: 'flex' as const,
    flexDirection: 'column' as const,
    gap: '12px',
  },
  message: {
    maxWidth: '80%',
    padding: '12px 16px',
    borderRadius: '18px',
    fontSize: '14px',
    lineHeight: 1.4,
    position: 'relative' as const,
    marginBottom: '8px',
  },
  userMessage: {
    alignSelf: 'flex-end' as const,
    background: '#007AFF',
    color: 'white',
    borderBottomRightRadius: '4px',
  },
  assistantMessage: {
    alignSelf: 'flex-start' as const,
    background: 'white',
    color: '#333',
    border: '1px solid #e1e5e9',
    borderBottomLeftRadius: '4px',
  },
  systemMessage: {
    alignSelf: 'center' as const,
    background: '#f0f0f0',
    color: '#666',
    fontSize: '12px',
    padding: '8px 12px',
  },
  messageContent: {
    marginBottom: '4px',
  },
  timestamp: {
    fontSize: '10px',
    opacity: 0.7,
    textAlign: 'right' as const,
    marginTop: '2px',
  },
  welcomeMessage: {
    textAlign: 'center' as const,
    padding: '20px',
    color: '#666',
    fontSize: '14px',
    lineHeight: 1.6,
    alignSelf: 'center' as const,
    width: '100%',
  },
  welcomeList: {
    textAlign: 'left' as const,
    margin: '15px 0',
    paddingLeft: '20px',
  },
  welcomeListItem: {
    margin: '5px 0',
    color: '#555',
  },
  inputForm: {
    padding: '16px',
    background: 'white',
    borderTop: '1px solid #e1e5e9',
    display: 'flex' as const,
    gap: '8px',
  },
  input: {
    flex: 1,
    padding: '12px 16px',
    border: '1px solid #ddd',
    borderRadius: '20px',
    outline: 'none',
    fontSize: '14px',
    resize: 'none' as const,
    height: 'auto',
    maxHeight: '100px',
    overflowY: 'auto' as const,
    minHeight: '40px',
    maxWidth: '100%',
  },
  sendButton: {
    background: '#667eea',
    color: 'white',
    border: 'none',
    borderRadius: '20px',
    padding: '12px 20px',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: 600 as const,
    transition: 'background-color 0.2s',
    minWidth: '70px',
    height: '44px',
    alignSelf: 'flex-end' as const,
  },
  sendButtonHover: {
    backgroundColor: '#5a6fd8',
  },
  sendButtonDisabled: {
    background: '#ccc',
    cursor: 'not-allowed' as const,
  },
  typingIndicator: {
    display: 'inlineFlex' as const,
    alignSelf: 'flexStart' as const,
    background: 'white',
    padding: '12px 16px',
    borderRadius: '18px',
    border: '1px solid #e1e5e9',
    marginBottom: '12px',
  },
  typingDot: {
    width: '8px',
    height: '8px',
    background: '#666',
    borderRadius: '50%',
    display: 'inlineBlock' as const,
    margin: '0 2px',
  },
  openButton: {
    position: 'fixed' as const,
    bottom: '20px',
    right: '20px',
    width: '60px',
    height: '60px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    borderRadius: '50%',
    cursor: 'pointer',
    zIndex: 10002,
    boxShadow: '0 4px 20px rgba(0, 0, 0, 0.3)',
    display: 'flex' as const,
    alignItems: 'center' as const,
    justifyContent: 'center' as const,
    fontSize: '24px',
    transition: 'transform 0.2s, box-shadow 0.2s',
  },
  openButtonHover: {
    transform: 'scale(1.05)',
    boxShadow: '0 6px 25px rgba(0, 0, 0, 0.4)',
  }
};

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

interface ChatPopupProps {
  isOpen: boolean;
  onClose: () => void;
}

const PopupChatInterface: React.FC<ChatPopupProps> = ({ isOpen, onClose }) => {
  const [inputMessage, setInputMessage] = useState<string>('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [tasks, setTasks] = useState<any[]>([]); // State for tracking tasks
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const { user } = useAuth();

  // Setup WebSocket connection when user is available
  useEffect(() => {
    if (user && isOpen) {
      const ws = connectWebSocket(user.id);

      const unsubscribe = subscribeToTaskUpdates((data) => {
        console.log('Received task update:', data);

        // Add notification message to chat
        const updateMessage: Message = {
          id: `update-${Date.now()}`,
          role: 'assistant',
          content: `Task update: ${data.operation} operation completed.`,
          timestamp: new Date(),
        };

        setMessages(prev => [...prev, updateMessage]);

        // Optionally update local tasks state based on the operation
        if (data.type === 'task_update') {
          // You could update your local tasks state here
          console.log(`Task ${data.operation} operation for task:`, data.task);
        }
      });

      // Cleanup on unmount or when user changes
      return () => {
        unsubscribe();
        // Don't disconnect WebSocket here as other components might be using it
      };
    }
  }, [user, isOpen]);

  // Disconnect WebSocket when component unmounts
  useEffect(() => {
    return () => {
      // Only disconnect if this is the last instance needing the connection
      // For now, we'll leave it connected as other components might use it
    };
  }, []);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Focus input when chat opens
  useEffect(() => {
    if (isOpen && inputRef.current) {
      setTimeout(() => {
        inputRef.current?.focus();
      }, 100);
    }
  }, [isOpen]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await sendMessage();
  };

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;

    if (!user) {
      // Add error message to UI indicating user needs to be logged in
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: 'Please log in to use the AI task assistant.',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
      return;
    }

    if (isLoading) return;

    // Add user message to UI immediately
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const { sendMessage: sendChatMessage } = await import('../services/chat');
      const response = await sendChatMessage(user.id, inputMessage, conversationId);

      // Update conversation ID if it's a new conversation
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant message to UI
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.message,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);

      // Add error message to UI
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleInputResize = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const textarea = e.target;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 100) + 'px';
  };

  if (!isOpen) {
    return null;
  }

  return (
    <div style={styles.overlay}>
      <div style={styles.container}>
        <div style={styles.header}>
          <h3 style={styles.headerText}>AI Task Assistant</h3>
          <button style={styles.closeButton} onClick={onClose}>
            ×
          </button>
        </div>

        <div style={styles.messages}>
          {messages.length === 0 ? (
            <div style={styles.welcomeMessage}>
              <p>Hello! I'm your AI task assistant. You can ask me to:</p>
              <ul style={styles.welcomeList}>
                <li style={styles.welcomeListItem}>Add tasks (e.g., "Add a task to buy groceries")</li>
                <li style={styles.welcomeListItem}>List your tasks (e.g., "What are my tasks?")</li>
                <li style={styles.welcomeListItem}>Update tasks (e.g., "Update my meeting to next week")</li>
                <li style={styles.welcomeListItem}>Complete tasks (e.g., "Mark the grocery task as done")</li>
                <li style={styles.welcomeListItem}>Delete tasks (e.g., "Delete my old task")</li>
              </ul>
              <p>How can I help you today?</p>
            </div>
          ) : (
            messages.map((message) => (
              <div
                key={message.id}
                style={{
                  ...styles.message,
                  ...(message.role === 'user' ? styles.userMessage : {}),
                  ...(message.role === 'assistant' ? styles.assistantMessage : {}),
                  ...(message.role === 'system' ? styles.systemMessage : {}),
                }}
              >
                <div style={styles.messageContent}>
                  {message.content}
                </div>
                <div style={styles.timestamp}>
                  {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>
            ))
          )}
          {isLoading && (
            <div style={{ ...styles.message, ...styles.assistantMessage }}>
              <div style={styles.messageContent}>
                <div style={styles.typingIndicator}>
                  <span style={styles.typingDot}></span>
                  <span style={styles.typingDot}></span>
                  <span style={styles.typingDot}></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSubmit} style={styles.inputForm}>
          <textarea
            ref={inputRef}
            value={inputMessage}
            onChange={(e) => {
              setInputMessage(e.target.value);
              handleInputResize(e);
            }}
            onKeyDown={handleKeyPress}
            placeholder="Type your message here..."
            rows={1}
            disabled={isLoading || !user}
            style={styles.input}
          />
          <button
            type="submit"
            disabled={!inputMessage.trim() || isLoading || !user}
            style={{
              ...styles.sendButton,
              ...(isLoading ? styles.sendButtonDisabled : {}),
            }}
          >
            {isLoading ? 'Sending...' : 'Send'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default PopupChatInterface;