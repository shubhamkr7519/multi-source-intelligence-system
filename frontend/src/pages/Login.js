import React, { useState } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { authAPI } from '../services/api';

const LoginContainer = styled.div`
  display: flex;
  min-height: 100vh;
  background: #0a0a0a;
  color: #fff;
`;

const LeftPanel = styled.div`
  flex: 1;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.1"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.1"/><circle cx="50" cy="10" r="0.5" fill="white" opacity="0.1"/><circle cx="10" cy="60" r="0.5" fill="white" opacity="0.1"/><circle cx="90" cy="40" r="0.5" fill="white" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
    opacity: 0.3;
  }
`;

const RightPanel = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px;
  background: #0a0a0a;
`;

const Logo = styled.div`
  font-size: 2.5rem;
  font-weight: 700;
  color: #fff;
  margin-bottom: 20px;
  text-align: center;
  z-index: 1;
`;

const Tagline = styled.div`
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.9);
  text-align: center;
  margin-bottom: 40px;
  z-index: 1;
`;

const FeaturesList = styled.div`
  display: flex;
  flex-direction: column;
  gap: 20px;
  z-index: 1;
`;

const FeatureItem = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  color: rgba(255, 255, 255, 0.9);
  font-size: 1rem;
`;

const FeatureIcon = styled.div`
  width: 24px;
  height: 24px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
`;

const LoginForm = styled.div`
  width: 100%;
  max-width: 400px;
`;

const Title = styled.h1`
  font-size: 2rem;
  font-weight: 700;
  color: #fff;
  margin-bottom: 8px;
  text-align: center;
`;

const Subtitle = styled.p`
  color: #888;
  text-align: center;
  margin-bottom: 40px;
  font-size: 1rem;
`;

const FormGroup = styled.div`
  margin-bottom: 24px;
`;

const Label = styled.label`
  display: block;
  color: #ccc;
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 8px;
`;

const Input = styled.input`
  width: 100%;
  padding: 12px 16px;
  background: #1a1a1a;
  border: 1px solid #333;
  border-radius: 8px;
  color: #fff;
  font-size: 1rem;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  }

  &::placeholder {
    color: #666;
  }
`;

const Select = styled.select`
  width: 100%;
  padding: 12px 16px;
  background: #1a1a1a;
  border: 1px solid #333;
  border-radius: 8px;
  color: #fff;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  }

  option {
    background: #1a1a1a;
    color: #fff;
  }
`;

const Button = styled.button`
  width: 100%;
  padding: 14px;
  background: #667eea;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 16px;

  &:hover {
    background: #5a6fd8;
    transform: translateY(-1px);
  }

  &:active {
    transform: translateY(0);
  }

  &:disabled {
    background: #444;
    cursor: not-allowed;
    transform: none;
  }
`;

const ErrorMessage = styled.div`
  color: #ff6b6b;
  font-size: 0.9rem;
  margin-top: 8px;
  text-align: center;
`;

const SuccessMessage = styled.div`
  color: #51cf66;
  font-size: 0.9rem;
  margin-top: 8px;
  text-align: center;
`;

const InfoMessage = styled.div`
  color: #667eea;
  font-size: 0.9rem;
  margin-top: 8px;
  text-align: center;
  background: rgba(102, 126, 234, 0.1);
  padding: 12px;
  border-radius: 8px;
  border: 1px solid rgba(102, 126, 234, 0.3);
`;

const ToggleText = styled.div`
  text-align: center;
  color: #888;
  font-size: 0.9rem;
  margin-top: 20px;

  span {
    color: #667eea;
    cursor: pointer;
    font-weight: 500;

    &:hover {
      text-decoration: underline;
    }
  }
`;

function Login({ onLogin }) {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [switchedToSignup, setSwitchedToSignup] = useState(false);


  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    setError('');
    setSuccess('');
    setSwitchedToSignup(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    console.log('🚀 [LOGIN] Form submitted:', { isLogin, formData });
    setIsLoading(true);
    setError('');
    setSuccess('');

    try {
      if (isLogin) {
        // Login
        console.log('🔐 [LOGIN] Attempting login with:', formData.email);
        const response = await authAPI.login(formData.email, formData.password);
        console.log('✅ [LOGIN] Login response received:', response.data);
        
        const userData = {
          id: response.data.user.id,
          name: response.data.user.name,
          email: response.data.user.email,
          role: response.data.user.role,
          token: response.data.access_token
        };
        
        console.log('💾 [LOGIN] Saving user data to localStorage');
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('user', JSON.stringify(userData));
        
        console.log('🔄 [LOGIN] Calling onLogin callback');
        onLogin(userData);
        setSuccess('Login successful!');
      } else {
        // Register
        console.log('📝 [REGISTER] Attempting registration with:', formData.email);
        const response = await authAPI.register({
          name: formData.name,
          email: formData.email,
          password: formData.password
        });
        console.log('✅ [REGISTER] Registration successful:', response.data);
        
        // Auto login after registration
        console.log('🔐 [REGISTER] Auto-login after registration');
        const loginResponse = await authAPI.login(formData.email, formData.password);
        const userData = {
          id: loginResponse.data.user.id,
          name: loginResponse.data.user.name,
          email: loginResponse.data.user.email,
          role: loginResponse.data.user.role,
          token: loginResponse.data.access_token
        };
        
        console.log('💾 [REGISTER] Saving user data to localStorage');
        localStorage.setItem('token', loginResponse.data.access_token);
        localStorage.setItem('user', JSON.stringify(userData));
        
        console.log('🔄 [REGISTER] Calling onLogin callback');
        onLogin(userData);
        setSuccess('Registration successful!');
      }
    } catch (err) {
      console.error('❌ [LOGIN] Error occurred:', err);
      
      // Check if user doesn't exist (404 error)
      if (err.response?.status === 404) {
        console.log('📝 [LOGIN] User not found, switching to signup mode');
        setIsLogin(false);
        setSwitchedToSignup(true);
        setError('Email not registered. Please create an account below.');
        // Pre-fill the email field
        setFormData(prev => ({
          ...prev,
          email: formData.email
        }));
      } else {
        setError(err.response?.data?.detail || 'An error occurred. Please try again.');
        setSwitchedToSignup(false);
      }
    } finally {
      console.log('🏁 [LOGIN] Setting loading to false');
      setIsLoading(false);
    }
  };

  return (
    <LoginContainer>
      <LeftPanel>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <Logo>Finance AI</Logo>
          <Tagline>Intelligent Finance Assistant</Tagline>
          <FeaturesList>
            <FeatureItem>
              <FeatureIcon>💬</FeatureIcon>
              <span>Smart Chat Interface</span>
            </FeatureItem>
            <FeatureItem>
              <FeatureIcon>📄</FeatureIcon>
              <span>Document Analysis</span>
            </FeatureItem>
            <FeatureItem>
              <FeatureIcon>🔍</FeatureIcon>
              <span>Web Search Integration</span>
            </FeatureItem>
            <FeatureItem>
              <FeatureIcon>🎯</FeatureIcon>
              <span>Role-Based Responses</span>
            </FeatureItem>
          </FeaturesList>
        </motion.div>
      </LeftPanel>

      <RightPanel>
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
        >
          <LoginForm>
            <Title>{isLogin ? 'Welcome Back' : 'Create Account'}</Title>
            <Subtitle>
              {isLogin 
                ? 'Sign in to continue to Finance AI' 
                : 'Join Finance AI to get started'
              }
            </Subtitle>

            <form onSubmit={handleSubmit}>
              {!isLogin && (
                <FormGroup>
                  <Label htmlFor="name">Full Name</Label>
                  <Input
                    type="text"
                    id="name"
                    name="name"
                    value={formData.name}
                    onChange={handleInputChange}
                    placeholder="Enter your full name"
                    required={!isLogin}
                  />
                </FormGroup>
              )}

              <FormGroup>
                <Label htmlFor="email">Email</Label>
                <Input
                  type="email"
                  id="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  placeholder="Enter your email"
                  required
                />
              </FormGroup>

              <FormGroup>
                <Label htmlFor="password">Password</Label>
                <Input
                  type="password"
                  id="password"
                  name="password"
                  value={formData.password}
                  onChange={handleInputChange}
                  placeholder="Enter your password"
                  required
                />
              </FormGroup>


              {error && <ErrorMessage>{error}</ErrorMessage>}
              {success && <SuccessMessage>{success}</SuccessMessage>}
              {switchedToSignup && (
                <InfoMessage>
                  💡 We've switched you to signup mode since this email isn't registered yet.
                </InfoMessage>
              )}

              <Button type="submit" disabled={isLoading}>
                {isLoading ? 'Please wait...' : (isLogin ? 'Sign In' : 'Create Account')}
              </Button>
            </form>

            <ToggleText>
              {isLogin ? "Don't have an account? " : "Already have an account? "}
              <span onClick={() => {
                setIsLogin(!isLogin);
                setSwitchedToSignup(false);
                setError('');
                setSuccess('');
              }}>
                {isLogin ? 'Sign up' : 'Sign in'}
              </span>
            </ToggleText>
          </LoginForm>
        </motion.div>
      </RightPanel>
    </LoginContainer>
  );
}

export default Login;