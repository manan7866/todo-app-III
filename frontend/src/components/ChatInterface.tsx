import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '@/components/Auth/AuthProvider';
import { connectWebSocket, subscribeToTaskUpdates } from '@/services/chat';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const ChatInterface: React.FC = () => {
  const [inputMessage, setInputMessage] = useState<string>('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [tasks, setTasks] = useState<any[]>([]); // State for tracking tasks
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { user } = useAuth();

  // Setup WebSocket connection when user is available
  useEffect(() => {
    if (user) {
      const ws = connectWebSocket(user.id);

      const unsubscribe = subscribeToTaskUpdates((data) => {
        console.log('Received task update in ChatInterface:', data);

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
          console.log(`Task ${data.operation} operation for task:`, data.task);
        }
      });

      // Cleanup on unmount
      return () => {
        unsubscribe();
      };
    }
  }, [user]);

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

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

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>AI Task Assistant</h2>
        <p>Manage your tasks with natural language</p>
      </div>

      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="welcome-message">
            <p>Hello! I'm your AI task assistant. You can ask me to:</p>
            <ul>
              <li>Add tasks (e.g., "Add a task to buy groceries")</li>
              <li>List your tasks (e.g., "What are my tasks?")</li>
              <li>Update tasks (e.g., "Update my meeting to next week")</li>
              <li>Complete tasks (e.g., "Mark the grocery task as done")</li>
              <li>Delete tasks (e.g., "Delete my old task")</li>
            </ul>
            <p>How can I help you today?</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`message ${message.role}`}
            >
              <div className="message-content">
                {message.content}
              </div>
              <div className="message-timestamp">
                {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="message assistant">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="chat-input-form">
        <input
          type="text"
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          placeholder="Type your message here..."
          disabled={isLoading || !user}
          className="chat-input"
        />
        <button
          type="submit"
          disabled={!inputMessage.trim() || isLoading || !user}
          className="send-button"
        >
          Send
        </button>
      </form>
    </div>
  );
};

export default ChatInterface;