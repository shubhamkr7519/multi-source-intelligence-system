import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { chatAPI, documentsAPI } from '../services/api';
import ThemeDetectionModal from '../components/ThemeDetectionModal';

const AppContainer = styled.div`
  display: flex;
  height: 100vh;
  background: #0a0a0a;
  color: #fff;
  overflow: hidden;
`;

const Sidebar = styled.div`
  width: 280px;
  height: 100vh;
  background: #1a1a1a;
  border-right: 1px solid #333;
  display: flex;
  flex-direction: column;
  overflow: hidden;
`;

const SidebarHeader = styled.div`
  padding: 20px;
  border-bottom: 1px solid #333;
  flex-shrink: 0;
`;

const Logo = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1.2rem;
  font-weight: 700;
  color: #fff;
  margin-bottom: 20px;
`;

const NewChatButton = styled.button`
  width: 100%;
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 8px;
  padding: 12px 16px;
  color: #fff;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;

  &:hover {
    background: #333;
    border-color: #555;
  }
`;

const ThemeDetectionButton = styled.button`
  width: 100%;
  background: linear-gradient(135deg, #007bff, #0056b3);
  border: none;
  border-radius: 8px;
  padding: 12px 16px;
  color: #fff;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;

  &:hover {
    background: linear-gradient(135deg, #0056b3, #004085);
    transform: translateY(-1px);
  }
`;

const ChatHistory = styled.div`
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  min-height: 0;
`;

const HistoryTitle = styled.h3`
  color: #888;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 16px;
  position: sticky;
  top: 0;
  background: #1a1a1a;
  padding-bottom: 8px;
`;

const ChatItem = styled.div`
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 8px;
  background: ${props => props.active ? '#333' : 'transparent'};
  border: 1px solid ${props => props.active ? '#555' : 'transparent'};
  display: flex;
  align-items: flex-start;
  gap: 8px;
  word-wrap: break-word;
  overflow-wrap: break-word;
  max-width: 100%;
  box-sizing: border-box;

  &:hover {
    background: #2a2a2a;
  }
`;

const ChatItemTitle = styled.div`
  color: #fff;
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 4px;
  word-wrap: break-word;
  overflow-wrap: break-word;
  word-break: break-word;
  white-space: normal;
  line-height: 1.3;
  max-width: 100%;
`;

const ChatTime = styled.div`
  color: #666;
  font-size: 0.8rem;
`;

const MainContent = styled.div`
  flex: 1;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #0a0a0a;
  overflow: hidden;
`;

const ChatHeader = styled.div`
  padding: 20px;
  border-bottom: 1px solid #333;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
`;

const ChatTitle = styled.h1`
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0;
`;

const UserInfo = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  color: #888;
  font-size: 0.9rem;
`;

const RoleSelector = styled.select`
  background: #1a1a1a;
  color: #fff;
  border: 1px solid #333;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  outline: none;
  transition: all 0.2s ease;

  &:hover {
    border-color: #555;
  }

  &:focus {
    border-color: #667eea;
  }

  option {
    background: #1a1a1a;
    color: #fff;
  }
`;

const ChatArea = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 0;
`;

const MessagesContainer = styled.div`
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 0;
  max-width: 100%;
  box-sizing: border-box;
`;

const Message = styled(motion.div)`
  display: flex;
  flex-direction: column;
  align-items: ${props => props.isUser ? 'flex-end' : 'flex-start'};
  max-width: 80%;
  margin-left: ${props => props.isUser ? 'auto' : '0'};
`;

const MessageBubble = styled.div`
  background: ${props => props.isUser ? '#667eea' : '#1a1a1a'};
  border: 1px solid ${props => props.isUser ? '#667eea' : '#333'};
  border-radius: 12px;
  padding: 16px 20px;
  color: #fff;
  font-size: 1rem;
  line-height: 1.6;
  word-wrap: break-word;
  overflow-wrap: break-word;
  word-break: break-word;
  white-space: pre-wrap;
  user-select: text;
  -webkit-user-select: text;
  -moz-user-select: text;
  -ms-user-select: text;
  cursor: text;
  max-width: 100%;
  width: 100%;
  box-sizing: border-box;

  /* Handle long URLs and text overflow */
  a {
    word-break: break-all;
    overflow-wrap: break-word;
  }

  /* Ensure text selection works properly */
  &::selection {
    background: rgba(255, 255, 255, 0.3);
    color: #fff;
  }

  &::-moz-selection {
    background: rgba(255, 255, 255, 0.3);
    color: #fff;
  }
`;


const InputContainer = styled.div`
  padding: 20px;
  border-top: 1px solid #333;
  background: #0a0a0a;
  flex-shrink: 0;
`;

const InputWrapper = styled.div`
  position: relative;
  display: flex;
  align-items: center;
  background: #1a1a1a;
  border: 1px solid #333;
  border-radius: 12px;
  padding: 12px 16px;
  transition: all 0.2s ease;
  min-height: 48px;

  &:focus-within {
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  }
`;

const Input = styled.textarea`
  flex: 1;
  background: transparent;
  border: none;
  color: #fff;
  font-size: 1rem;
  resize: none;
  outline: none;
  min-height: 24px;
  max-height: 120px;
  font-family: inherit;
  line-height: 1.5;
  padding: 0;
  margin: 0;
  display: block;

  &::placeholder {
    color: #666;
    line-height: 1.5;
  }
`;

const InputActions = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 12px;
`;

const ActionButton = styled.button`
  background: transparent;
  border: 1px solid #444;
  border-radius: 6px;
  padding: 8px;
  color: #888;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;

  &:hover:not(:disabled) {
    border-color: #667eea;
    color: #667eea;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  &.active {
    border-color: #667eea;
    color: #667eea;
    background: rgba(102, 126, 234, 0.1);
  }
`;

const SendButton = styled.button`
  background: #667eea;
  border: none;
  border-radius: 6px;
  padding: 8px 12px;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;

  &:hover {
    background: #5a67d8;
  }

  &:disabled {
    background: #444;
    cursor: not-allowed;
  }
`;


const LoadingSpinner = styled.div`
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid #f3f3f3;
  border-top: 2px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;

  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;


const EmptyState = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: #888;
  padding: 40px;

  h2 {
    color: #fff;
    margin-bottom: 16px;
  }

  p {
    margin-bottom: 24px;
    max-width: 400px;
  }
`;

function PerplexityChat({ user, onLogout }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [webSearchEnabled, setWebSearchEnabled] = useState(false);
  const [uploadedDocuments, setUploadedDocuments] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [currentChatId, setCurrentChatId] = useState(null);
  const [currentRole, setCurrentRole] = useState(user.role);
  const [isUploading, setIsUploading] = useState(false);
  const [isThemeModalOpen, setIsThemeModalOpen] = useState(false);
  const messagesEndRef = useRef(null);

  const roles = [
    { value: 'user', label: 'General User' },
    { value: 'product_lead', label: 'Product Lead' },
    { value: 'tech_lead', label: 'Tech Lead' },
    { value: 'compliance_lead', label: 'Compliance Lead' },
    { value: 'bank_alliance_lead', label: 'Bank Alliance Lead' }
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Load chat history from API
    loadChatHistory();
  }, []);

  const loadChatHistory = async () => {
    try {
      const response = await chatAPI.getChats();
      setChatHistory(response.data);
    } catch (error) {
      console.error('Failed to load chat history:', error);
    }
  };

  const saveChatHistory = (history) => {
    setChatHistory(history);
    localStorage.setItem('chatHistory', JSON.stringify(history));
  };

  const startNewChat = () => {
    setMessages([]);
    setCurrentChatId(null);
    setUploadedDocuments([]);
    // setDocumentMode(false);
    setWebSearchEnabled(false);
  };

  const loadChat = async (chatId) => {
    try {
      const response = await chatAPI.getChatMessages(chatId);
      setMessages(response.data);
      setCurrentChatId(chatId);
      // Note: Document mode and web search state would need to be stored in chat metadata
      setUploadedDocuments([]);
      // setDocumentMode(false);
      setWebSearchEnabled(false);
    } catch (error) {
      console.error('Failed to load chat:', error);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputValue.trim(),
      timestamp: new Date()
    };

    const newMessages = [...messages, userMessage];
    setMessages(newMessages);
    setInputValue('');
    setIsLoading(true);

    try {
      const mode = webSearchEnabled ? 'web_search' : (uploadedDocuments.length > 0 ? 'document' : 'simple');
      const documentIds = uploadedDocuments.length > 0 ? uploadedDocuments.map(doc => doc.id) : [];
      
      const response = await chatAPI.sendMessage(
        inputValue.trim(),
        currentChatId,
        mode,
        documentIds
      );

      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date()
      };

      const finalMessages = [...newMessages, assistantMessage];
      setMessages(finalMessages);

      // Update current chat ID if it's a new chat
      if (!currentChatId) {
        setCurrentChatId(response.data.chat_id);
      }

      // Reload chat history to get updated data
      loadChatHistory();

    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: `Error: ${error.message}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleDocumentUpload = async (e) => {
    const files = Array.from(e.target.files);
    
    if (files.length === 0) return;
    
    setIsUploading(true);

    for (const file of files) {
      try {
        const response = await documentsAPI.upload(file);

        setUploadedDocuments(prev => [...prev, {
          id: response.data.document_id,
          name: file.name,
          type: file.type,
          size: file.size
        }]);
      } catch (error) {
        console.error('Upload error:', error);
        alert(`Failed to upload ${file.name}: ${error.message}`);
      }
    }
    
    setIsUploading(false);
    
    // Clear the file input
    e.target.value = '';
  };

  const removeDocument = (documentId) => {
    setUploadedDocuments(prev => prev.filter(doc => doc.id !== documentId));
  };

  const deleteChat = async (chatId, e) => {
    e.stopPropagation(); // Prevent triggering the chat load
    try {
      await chatAPI.deleteChat(chatId);
      // Reload chat history
      loadChatHistory();
      // If this was the current chat, start a new one
      if (currentChatId === chatId) {
        startNewChat();
      }
    } catch (error) {
      console.error('Error deleting chat:', error);
      alert('Failed to delete chat');
    }
  };

  return (
    <AppContainer>
      <Sidebar>
        <SidebarHeader>
          <Logo>
            <span>🧠</span>
            Finance AI
          </Logo>
          <NewChatButton onClick={startNewChat}>
            <span>+</span>
            New Chat
          </NewChatButton>
          <ThemeDetectionButton onClick={() => setIsThemeModalOpen(true)}>
            <span>🎨</span>
            Theme Detection
          </ThemeDetectionButton>
        </SidebarHeader>

        <ChatHistory>
          <HistoryTitle>Recent Chats</HistoryTitle>
          {chatHistory.map((chat) => (
            <ChatItem
              key={chat.id}
              active={currentChatId === chat.id}
              onClick={() => loadChat(chat.id)}
            >
              <div style={{ flex: 1 }}>
                <ChatItemTitle>{chat.title}</ChatItemTitle>
                <ChatTime>{new Date(chat.created_at).toLocaleDateString()}</ChatTime>
              </div>
              <button
                onClick={(e) => deleteChat(chat.id, e)}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: '#666',
                  cursor: 'pointer',
                  padding: '4px',
                  borderRadius: '4px',
                  fontSize: '14px',
                  opacity: 0.7,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
                onMouseEnter={(e) => {
                  e.target.style.background = '#333';
                  e.target.style.color = '#ff6b6b';
                }}
                onMouseLeave={(e) => {
                  e.target.style.background = 'transparent';
                  e.target.style.color = '#666';
                }}
                title="Delete chat"
              >
                🗑️
              </button>
            </ChatItem>
          ))}
        </ChatHistory>
      </Sidebar>

      <MainContent>
        <ChatHeader>
          <ChatTitle>
            {messages.length === 0 ? 'Finance Intelligence Chat' : 'Chat'}
          </ChatTitle>
          <UserInfo>
            <span>{user.name}</span>
            <span>•</span>
            <RoleSelector
              value={currentRole}
              onChange={(e) => setCurrentRole(e.target.value)}
            >
              {roles.map(role => (
                <option key={role.value} value={role.value}>
                  {role.label}
                </option>
              ))}
            </RoleSelector>
            <button onClick={onLogout} style={{ marginLeft: '16px', background: 'transparent', border: '1px solid #444', color: '#888', padding: '4px 8px', borderRadius: '4px', cursor: 'pointer' }}>
              Logout
            </button>
          </UserInfo>
        </ChatHeader>

        <ChatArea>
          {messages.length === 0 ? (
            <EmptyState>
              <h2>Welcome to Finance AI</h2>
              <p>Ask me anything about payments, finance, or upload documents for analysis. I can help with UPI, banking, compliance, and more.</p>
            </EmptyState>
          ) : (
            <MessagesContainer>
              <AnimatePresence>
                {messages.map((message) => (
                  <Message
                    key={message.id}
                    isUser={message.role === 'user'}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                  >
                    <MessageBubble isUser={message.role === 'user'}>
                      {message.role === 'user' ? (
                        message.content
                      ) : (
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            p: ({ children }) => <p style={{ margin: '0 0 4px 0', lineHeight: '1.4' }}>{children}</p>,
                            strong: ({ children }) => <strong style={{ fontWeight: '600', color: '#fff' }}>{children}</strong>,
                            h1: ({ children }) => <h1 style={{ fontSize: '1.1rem', fontWeight: '600', margin: '8px 0 4px 0', color: '#fff' }}>{children}</h1>,
                            h2: ({ children }) => <h2 style={{ fontSize: '1rem', fontWeight: '600', margin: '6px 0 3px 0', color: '#fff' }}>{children}</h2>,
                            h3: ({ children }) => <h3 style={{ fontSize: '0.95rem', fontWeight: '600', margin: '4px 0 2px 0', color: '#fff' }}>{children}</h3>,
                            ul: ({ children }) => <ul style={{ margin: '2px 0 4px 0', paddingLeft: '16px', lineHeight: '1.3' }}>{children}</ul>,
                            ol: ({ children }) => <ol style={{ margin: '2px 0 4px 0', paddingLeft: '16px', lineHeight: '1.3' }}>{children}</ol>,
                            li: ({ children }) => <li style={{ margin: '1px 0', lineHeight: '1.3' }}>{children}</li>,
                            br: () => <br style={{ margin: '2px 0' }} />,
                            blockquote: ({ children }) => (
                              <blockquote style={{ 
                                margin: '8px 0', 
                                padding: '6px 10px', 
                                borderLeft: '3px solid #667eea', 
                                background: '#1a1a1a',
                                borderRadius: '4px',
                                fontStyle: 'italic'
                              }}>
                                {children}
                              </blockquote>
                            ),
                            code: ({ children }) => (
                              <code style={{ 
                                background: '#2a2a2a', 
                                padding: '1px 4px', 
                                borderRadius: '3px', 
                                fontFamily: 'monospace',
                                fontSize: '0.85rem',
                                color: '#667eea'
                              }}>
                                {children}
                              </code>
                            ),
                            pre: ({ children }) => (
                              <pre style={{ 
                                background: '#1a1a1a', 
                                padding: '8px', 
                                borderRadius: '4px', 
                                overflow: 'auto',
                                margin: '8px 0',
                                border: '1px solid #333'
                              }}>
                                {children}
                              </pre>
                            ),
                            table: ({ children }) => (
                              <div style={{ 
                                overflow: 'auto', 
                                margin: '12px 0',
                                borderRadius: '8px',
                                border: '1px solid #333'
                              }}>
                                <table style={{
                                  width: '100%',
                                  borderCollapse: 'collapse',
                                  background: '#1a1a1a',
                                  fontSize: '0.9rem'
                                }}>
                                  {children}
                                </table>
                              </div>
                            ),
                            thead: ({ children }) => (
                              <thead style={{ 
                                background: '#2a2a2a',
                                borderBottom: '2px solid #444'
                              }}>
                                {children}
                              </thead>
                            ),
                            tbody: ({ children }) => (
                              <tbody>
                                {children}
                              </tbody>
                            ),
                            tr: ({ children }) => (
                              <tr style={{ 
                                borderBottom: '1px solid #333'
                              }}>
                                {children}
                              </tr>
                            ),
                            th: ({ children }) => (
                              <th style={{
                                padding: '12px 16px',
                                textAlign: 'left',
                                fontWeight: '600',
                                color: '#fff',
                                background: '#2a2a2a',
                                borderRight: '1px solid #444'
                              }}>
                                {children}
                              </th>
                            ),
                            td: ({ children }) => (
                              <td style={{
                                padding: '12px 16px',
                                color: '#ccc',
                                borderRight: '1px solid #333',
                                verticalAlign: 'top',
                                lineHeight: '1.4'
                              }}>
                                {children}
                              </td>
                            ),
                            del: ({ children }) => (
                              <del style={{ 
                                textDecoration: 'line-through',
                                color: '#888',
                                opacity: 0.7
                              }}>
                                {children}
                              </del>
                            ),
                            hr: () => (
                              <hr style={{ 
                                border: 'none',
                                borderTop: '1px solid #333',
                                margin: '16px 0',
                                background: 'none'
                              }} />
                            ),
                            a: ({ children, href }) => (
                              <a 
                                href={href} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                style={{ 
                                  color: '#667eea',
                                  textDecoration: 'underline',
                                  wordBreak: 'break-all'
                                }}
                              >
                                {children}
                              </a>
                            )
                          }}
                        >
                          {message.content.replace(/\n\s*\n\s*\n/g, '\n\n').trim()}
                        </ReactMarkdown>
                      )}
                    </MessageBubble>
                  </Message>
                ))}
              </AnimatePresence>

              {isLoading && (
                <Message isUser={false}>
                  <MessageBubble isUser={false}>
                    <LoadingSpinner />
                    <span style={{ marginLeft: '8px' }}>Thinking...</span>
                  </MessageBubble>
                </Message>
              )}

              <div ref={messagesEndRef} />
            </MessagesContainer>
          )}

          <InputContainer>
            {uploadedDocuments.length > 0 && (
              <div style={{ marginBottom: '12px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                {uploadedDocuments.map(doc => (
                  <div key={doc.id} style={{ background: '#2a2a2a', border: '1px solid #444', borderRadius: '6px', padding: '6px 12px', fontSize: '0.8rem', color: '#888', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {doc.name}
                    <button onClick={() => removeDocument(doc.id)} style={{ background: 'none', border: 'none', color: '#ff6b6b', cursor: 'pointer' }}>×</button>
                  </div>
                ))}
              </div>
            )}

            <InputWrapper>
              <Input
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={webSearchEnabled ? "Search the web for finance information..." : uploadedDocuments.length > 0 ? "Ask about your uploaded documents..." : "Ask me anything about finance..."}
                disabled={isLoading}
              />
              <InputActions>
                {!webSearchEnabled && (
                  <ActionButton as="label" htmlFor="file-upload" disabled={isUploading}>
                    {isUploading ? <LoadingSpinner /> : '📄'}
                    <input
                      id="file-upload"
                      type="file"
                      multiple
                      accept=".pdf,.doc,.docx,.txt"
                      onChange={handleDocumentUpload}
                      disabled={isUploading}
                      style={{ display: 'none' }}
                    />
                  </ActionButton>
                )}
                <ActionButton 
                  onClick={() => setWebSearchEnabled(!webSearchEnabled)}
                  style={{ background: webSearchEnabled ? '#667eea' : 'transparent' }}
                >
                  {webSearchEnabled ? '🌐' : '🔍'}
                </ActionButton>
                <SendButton onClick={handleSendMessage} disabled={isLoading || !inputValue.trim()}>
                  {isLoading ? <LoadingSpinner /> : '→'}
                </SendButton>
              </InputActions>
            </InputWrapper>
          </InputContainer>
        </ChatArea>
      </MainContent>
      
      <ThemeDetectionModal 
        isOpen={isThemeModalOpen}
        onClose={() => setIsThemeModalOpen(false)}
      />
    </AppContainer>
  );
}

export default PerplexityChat;
