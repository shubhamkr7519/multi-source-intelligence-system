import React, { useState, useEffect } from 'react';
import Login from './pages/Login';
import PerplexityChat from './pages/PerplexityChat';

function App() {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check if user is already logged in
    const checkAuth = async () => {
      const savedUser = localStorage.getItem('user');
      const token = localStorage.getItem('token');
      
      console.log('Checking auth on page load:', { savedUser: !!savedUser, token: !!token });
      
      if (savedUser && token) {
        try {
          const userData = JSON.parse(savedUser);
          console.log('Validating token with backend...');
          
          // Use the existing API service for consistency
          const { authAPI } = await import('./services/api');
          const response = await authAPI.getCurrentUser();
          
          console.log('Token validation response:', response.status);
          console.log('User data from backend:', response.data);
          
          if (response.status === 200) {
            console.log('Token is valid, setting user');
            setUser(userData);
          } else {
            console.log('Token is invalid, clearing storage');
            // Token is invalid, clear storage
            localStorage.removeItem('user');
            localStorage.removeItem('token');
            localStorage.removeItem('chatHistory');
          }
        } catch (error) {
          console.error('Error validating token:', error);
          console.error('Error details:', error.response?.data);
          localStorage.removeItem('user');
          localStorage.removeItem('token');
          localStorage.removeItem('chatHistory');
        }
      } else {
        console.log('No saved user or token found');
      }
      setIsLoading(false);
    };
    
    checkAuth();
  }, []);

  const handleLogin = (userData) => {
    console.log('🔄 [APP] handleLogin called with:', userData);
    setUser(userData);
    console.log('🔄 [APP] User state updated');
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    localStorage.removeItem('chatHistory');
  };

  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh',
        background: '#0a0a0a',
        color: '#fff'
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{
            width: '40px',
            height: '40px',
            border: '3px solid #333',
            borderTop: '3px solid #667eea',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite',
            margin: '0 auto 20px'
          }}></div>
          <p>Loading Finance AI...</p>
        </div>
        <style>{`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    );
  }

  return (
    <>
      {user ? (
        <PerplexityChat user={user} onLogout={handleLogout} />
      ) : (
        <Login onLogin={handleLogin} />
      )}
    </>
  );
}

export default App;