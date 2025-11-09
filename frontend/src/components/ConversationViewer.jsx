import { useState, useEffect } from 'react';
import './ConversationViewer.css';

const ConversationViewer = ({ lead, campaignId, onClose }) => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // In a real implementation, fetch conversation from API
    // For now, we'll use mock data
    setLoading(false);
    setMessages([
      {
        id: 1,
        sender_type: 'agent',
        content: 'Hello! Thank you for your interest in our property. How can I help you today?',
        created_at: new Date().toISOString(),
      },
    ]);
  }, [lead, campaignId]);

  return (
    <div className="conversation-overlay" onClick={onClose}>
      <div className="conversation-modal" onClick={(e) => e.stopPropagation()}>
        <div className="conversation-header">
          <h2>Conversation with {lead?.name || 'Lead'}</h2>
          <button onClick={onClose} className="close-button">
            ×
          </button>
        </div>
        <div className="conversation-body">
          {loading ? (
            <div className="loading">Loading conversation...</div>
          ) : messages.length === 0 ? (
            <div className="no-messages">No messages yet</div>
          ) : (
            <div className="messages-list">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`message ${message.sender_type === 'agent' ? 'agent' : 'customer'}`}
                >
                  <div className="message-header">
                    <strong>{message.sender_type === 'agent' ? 'AI Agent' : 'Customer'}</strong>
                    <span className="message-time">
                      {new Date(message.created_at).toLocaleString()}
                    </span>
                  </div>
                  <div className="message-content">{message.content}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ConversationViewer;

