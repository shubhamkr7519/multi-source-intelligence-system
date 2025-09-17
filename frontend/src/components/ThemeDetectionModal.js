import React, { useState } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { themeDetectionAPI } from '../services/api';

const ModalOverlay = styled(motion.div)`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
`;

const ModalContent = styled(motion.div)`
  background: #1a1a1a;
  border-radius: 16px;
  border: 1px solid #333;
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
`;

const ModalHeader = styled.div`
  padding: 24px 24px 0;
  border-bottom: 1px solid #333;
  margin-bottom: 24px;
`;

const ModalTitle = styled.h2`
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 8px 0;
  display: flex;
  align-items: center;
  gap: 12px;
`;

const ModalSubtitle = styled.p`
  color: #888;
  font-size: 0.9rem;
  margin: 0 0 24px 0;
  line-height: 1.4;
`;

const CloseButton = styled.button`
  position: absolute;
  top: 20px;
  right: 20px;
  background: none;
  border: none;
  color: #888;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: all 0.2s ease;

  &:hover {
    background: #333;
    color: #fff;
  }
`;

const ModalBody = styled.div`
  padding: 0 24px 24px;
`;

const FormGroup = styled.div`
  margin-bottom: 24px;
`;

const Label = styled.label`
  display: block;
  color: #fff;
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 8px;
`;

const Input = styled.input`
  width: 100%;
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 8px;
  padding: 12px 16px;
  color: #fff;
  font-size: 0.9rem;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: #007bff;
    box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25);
  }

  &::placeholder {
    color: #666;
  }
`;

const AnalyzeButton = styled.button`
  width: 100%;
  background: linear-gradient(135deg, #007bff, #0056b3);
  border: none;
  border-radius: 8px;
  padding: 14px 20px;
  color: #fff;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;

  &:hover:not(:disabled) {
    background: linear-gradient(135deg, #0056b3, #004085);
    transform: translateY(-1px);
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

const LoadingSpinner = styled.div`
  width: 20px;
  height: 20px;
  border: 2px solid #fff;
  border-top: 2px solid transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;

  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;

const ResultsSection = styled.div`
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #333;
`;

const ResultsTitle = styled.h3`
  color: #fff;
  font-size: 1.2rem;
  font-weight: 600;
  margin: 0 0 16px 0;
  display: flex;
  align-items: center;
  gap: 8px;
`;

const ColorPalette = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
`;

const ColorCard = styled.div`
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
`;

const ColorSwatch = styled.div`
  width: 100%;
  height: 60px;
  background: ${props => props.color || '#333'};
  border-radius: 6px;
  margin-bottom: 8px;
  border: 1px solid #444;
`;

const ColorName = styled.div`
  color: #fff;
  font-size: 0.8rem;
  font-weight: 500;
  margin-bottom: 4px;
`;

const ColorValue = styled.div`
  color: #888;
  font-size: 0.7rem;
  font-family: monospace;
`;

const TypographySection = styled.div`
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
`;

const TypographyItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #333;

  &:last-child {
    border-bottom: none;
  }
`;

const TypographyLabel = styled.span`
  color: #fff;
  font-size: 0.9rem;
`;

const TypographyValue = styled.span`
  color: #888;
  font-size: 0.8rem;
  font-family: monospace;
`;

const PaymentSuggestions = styled.div`
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
`;

const SuggestionItem = styled.div`
  background: #1a1a1a;
  border: 1px solid #333;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 12px;
  font-size: 0.9rem;
  color: #fff;

  &:last-child {
    margin-bottom: 0;
  }
`;

const ErrorMessage = styled.div`
  background: #dc3545;
  color: #fff;
  padding: 12px 16px;
  border-radius: 8px;
  margin-top: 16px;
  font-size: 0.9rem;
`;

const SuccessMessage = styled.div`
  background: #28a745;
  color: #fff;
  padding: 12px 16px;
  border-radius: 8px;
  margin-top: 16px;
  font-size: 0.9rem;
`;

const ConfidenceScore = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
`;

const ConfidenceBar = styled.div`
  flex: 1;
  height: 8px;
  background: #333;
  border-radius: 4px;
  overflow: hidden;
`;

const ConfidenceFill = styled.div`
  height: 100%;
  background: linear-gradient(90deg, #dc3545, #ffc107, #28a745);
  width: ${props => props.percentage}%;
  transition: width 0.3s ease;
`;

const ThemeDetectionModal = ({ isOpen, onClose }) => {
  const [url, setUrl] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!url.trim()) {
      setError('Please enter a valid URL');
      return;
    }

    setIsAnalyzing(true);
    setError(null);
    setResults(null);

    try {
      const response = await themeDetectionAPI.analyzeTheme({
        url: url.trim(),
        include_payment_suggestions: true,
        include_color_analysis: true,
        include_typography_analysis: true,
        include_layout_analysis: true
      });

      if (response.success) {
        setResults(response);
      } else {
        setError(response.error_message || 'Failed to analyze theme');
      }
    } catch (err) {
      setError('Failed to analyze theme. Please check the URL and try again.');
      console.error('Theme analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleClose = () => {
    setUrl('');
    setResults(null);
    setError(null);
    onClose();
  };

  const formatConfidenceScore = (score) => {
    return Math.round(score * 100);
  };

  const getConfidenceColor = (score) => {
    if (score < 0.3) return '#dc3545';
    if (score < 0.7) return '#ffc107';
    return '#28a745';
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <ModalOverlay
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={handleClose}
        >
          <ModalContent
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.9, opacity: 0 }}
            onClick={(e) => e.stopPropagation()}
          >
            <ModalHeader>
              <ModalTitle>
                🎨 Theme Detection
              </ModalTitle>
              <ModalSubtitle>
                Analyze any website's theme to customize your payment integration with matching colors, typography, and design patterns.
              </ModalSubtitle>
              <CloseButton onClick={handleClose}>×</CloseButton>
            </ModalHeader>

            <ModalBody>
              <FormGroup>
                <Label htmlFor="url">Website URL</Label>
                <Input
                  id="url"
                  type="url"
                  placeholder="https://example.com or example.com"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  disabled={isAnalyzing}
                />
              </FormGroup>

              <AnalyzeButton onClick={handleAnalyze} disabled={isAnalyzing}>
                {isAnalyzing ? (
                  <>
                    <LoadingSpinner />
                    Analyzing Theme...
                  </>
                ) : (
                  <>
                    🔍 Analyze Theme
                  </>
                )}
              </AnalyzeButton>

              {error && (
                <ErrorMessage>
                  ❌ {error}
                </ErrorMessage>
              )}

              {results && (
                <ResultsSection>
                  <ResultsTitle>
                    🎯 Analysis Results
                  </ResultsTitle>

                  <ConfidenceScore>
                    <span style={{ color: '#fff', fontSize: '0.9rem' }}>
                      Confidence Score: {formatConfidenceScore(results.confidence_score)}%
                    </span>
                    <ConfidenceBar>
                      <ConfidenceFill percentage={formatConfidenceScore(results.confidence_score)} />
                    </ConfidenceBar>
                  </ConfidenceScore>

                  {results.color_palette && (
                    <>
                      <ResultsTitle>
                        🎨 Color Palette
                      </ResultsTitle>
                      <ColorPalette>
                        {results.color_palette.primary && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.primary} />
                            <ColorName>Primary</ColorName>
                            <ColorValue>{results.color_palette.primary}</ColorValue>
                          </ColorCard>
                        )}
                        {results.color_palette.secondary && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.secondary} />
                            <ColorName>Secondary</ColorName>
                            <ColorValue>{results.color_palette.secondary}</ColorValue>
                          </ColorCard>
                        )}
                        {results.color_palette.accent && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.accent} />
                            <ColorName>Accent</ColorName>
                            <ColorValue>{results.color_palette.accent}</ColorValue>
                          </ColorCard>
                        )}
                        {results.color_palette.background && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.background} />
                            <ColorName>Background</ColorName>
                            <ColorValue>{results.color_palette.background}</ColorValue>
                          </ColorCard>
                        )}
                        {results.color_palette.success && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.success} />
                            <ColorName>Success</ColorName>
                            <ColorValue>{results.color_palette.success}</ColorValue>
                          </ColorCard>
                        )}
                        {results.color_palette.error && (
                          <ColorCard>
                            <ColorSwatch color={results.color_palette.error} />
                            <ColorName>Error</ColorName>
                            <ColorValue>{results.color_palette.error}</ColorValue>
                          </ColorCard>
                        )}
                      </ColorPalette>
                    </>
                  )}

                  {results.typography && (
                    <>
                      <ResultsTitle>
                        📝 Typography
                      </ResultsTitle>
                      <TypographySection>
                        <TypographyItem>
                          <TypographyLabel>Primary Font</TypographyLabel>
                          <TypographyValue>{results.typography.primary_font}</TypographyValue>
                        </TypographyItem>
                        <TypographyItem>
                          <TypographyLabel>Secondary Font</TypographyLabel>
                          <TypographyValue>{results.typography.secondary_font}</TypographyValue>
                        </TypographyItem>
                        {results.typography.font_sizes && results.typography.font_sizes.length > 0 && (
                          <TypographyItem>
                            <TypographyLabel>Font Sizes</TypographyLabel>
                            <TypographyValue>{results.typography.font_sizes.join(', ')}</TypographyValue>
                          </TypographyItem>
                        )}
                      </TypographySection>
                    </>
                  )}

                  {results.payment_integration_suggestions && (
                    <>
                      <ResultsTitle>
                        💳 Payment Integration Suggestions
                      </ResultsTitle>
                      <PaymentSuggestions>
                        {results.payment_integration_suggestions.integration_notes && 
                         results.payment_integration_suggestions.integration_notes.map((note, index) => (
                          <SuggestionItem key={index}>
                            💡 {note}
                          </SuggestionItem>
                        ))}
                      </PaymentSuggestions>
                    </>
                  )}

                  <SuccessMessage>
                    ✅ Theme analysis completed successfully! Use these insights to customize your payment integration.
                  </SuccessMessage>
                </ResultsSection>
              )}
            </ModalBody>
          </ModalContent>
        </ModalOverlay>
      )}
    </AnimatePresence>
  );
};

export default ThemeDetectionModal;
