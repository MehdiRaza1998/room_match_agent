import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { ArrowLeft, Star, CheckCircle, XCircle, Users, MapPin, DollarSign, Clock, Heart } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const PageContainer = styled(motion.div)`
  min-height: 100vh;
  padding: 8rem 2rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
`;

const Header = styled.div`
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 2rem;
`;

const BackButton = styled(motion.button)`
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  padding: 0.75rem 1rem;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
  }
`;

const Title = styled.h1`
  color: white;
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 1rem;
`;

const Subtitle = styled.p`
  color: rgba(255, 255, 255, 0.8);
  font-size: 1.1rem;
  margin-bottom: 3rem;
`;

const ResultsContainer = styled.div`
  display: flex;
  flex-direction: column;
  gap: 2rem;
`;

const MatchCard = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  overflow: hidden;
`;

const MatchHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
`;

const MatchInfo = styled.div`
  flex: 1;
`;

const MatchName = styled.h3`
  color: white;
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
`;

const MatchScore = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #4ade80;
  font-weight: 600;
`;

const ScoreBar = styled.div`
  width: 100px;
  height: 8px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 4px;
  overflow: hidden;
`;

const ScoreFill = styled.div`
  height: 100%;
  background: linear-gradient(90deg, #4ade80 0%, #22c55e 100%);
  width: ${props => props.score}%;
  transition: width 0.5s ease;
`;

const MatchDetails = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
`;

const DetailItem = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: rgba(255, 255, 255, 0.9);
`;

const CompatibilitySection = styled.div`
  margin-top: 1.5rem;
`;

const SectionTitle = styled.h4`
  color: white;
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const PositivesList = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
`;

const PositiveTag = styled.div`
  background: rgba(34, 197, 94, 0.2);
  color: #4ade80;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  display: flex;
  align-items: center;
  gap: 0.25rem;
`;

const ConflictsList = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
`;

const ConflictTag = styled.div`
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  display: flex;
  align-items: center;
  gap: 0.25rem;
`;

const AnalysisText = styled.p`
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.6;
  margin-top: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
`;

const MarkdownContainer = styled.div`
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.8;
  
  /* Headings */
  h1, h2, h3, h4, h5, h6 {
    color: white;
    margin-top: 1.5rem;
    margin-bottom: 0.5rem;
    font-weight: 600;
  }
  
  h1 { font-size: 1.8rem; }
  h2 { font-size: 1.5rem; }
  h3 { font-size: 1.3rem; }
  h4 { font-size: 1.1rem; }
  
  /* Paragraphs */
  p {
    margin-bottom: 1rem;
    color: rgba(255, 255, 255, 0.9);
  }
  
  /* Lists */
  ul, ol {
    margin: 1rem 0;
    padding-left: 1.5rem;
  }
  
  li {
    margin-bottom: 0.5rem;
    color: rgba(255, 255, 255, 0.9);
  }
  
  /* Strong/Bold text */
  strong, b {
    color: white;
    font-weight: 600;
  }
  
  /* Code */
  code {
    background: rgba(255, 255, 255, 0.1);
    padding: 0.2rem 0.4rem;
    border-radius: 4px;
    font-family: 'Courier New', monospace;
    color: #4ade80;
  }
  
  /* Blockquotes */
  blockquote {
    border-left: 4px solid #667eea;
    padding-left: 1rem;
    margin: 1rem 0;
    background: rgba(102, 126, 234, 0.1);
    border-radius: 0 8px 8px 0;
    padding: 1rem;
  }
  
  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 1rem 0;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    overflow: hidden;
  }
  
  th, td {
    padding: 0.75rem;
    text-align: left;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }
  
  th {
    background: rgba(102, 126, 234, 0.2);
    color: white;
    font-weight: 600;
  }
  
  /* Horizontal rules */
  hr {
    border: none;
    height: 1px;
    background: rgba(255, 255, 255, 0.2);
    margin: 2rem 0;
  }
`;

const NoResults = styled.div`
  text-align: center;
  padding: 4rem 2rem;
  color: rgba(255, 255, 255, 0.8);
`;

const ResultsPage = () => {
  const [results, setResults] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const storedResults = sessionStorage.getItem('roommateResults');
    if (storedResults) {
      try {
        const parsedResults = JSON.parse(storedResults);
        setResults(parsedResults);
      } catch (error) {
        console.error('Error parsing stored results:', error);
        // If parsing fails, treat as string
        setResults(storedResults);
      }
    } else {
      navigate('/');
    }
  }, [navigate]);

  if (!results) {
    return (
      <PageContainer>
        <NoResults>
          <h2>No results found</h2>
          <p>Please try searching again with different preferences.</p>
        </NoResults>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <Header>
        <BackButton
          onClick={() => navigate('/')}
          whileHover={{ x: -5 }}
          whileTap={{ scale: 0.95 }}
        >
          <ArrowLeft size={20} />
          Back to Search
        </BackButton>
      </Header>

      <Title>Your Perfect Roommate Matches</Title>
      <Subtitle>
        AI-powered analysis of your roommate preferences
      </Subtitle>

      <ResultsContainer>
        {/* Check if result is a string (AI response) or object (structured data) */}
        {typeof results === 'string' ? (
          // Display AI response as formatted markdown
          <MatchCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
            <SectionTitle>🤖 AI Analysis Results</SectionTitle>
            <MarkdownContainer>
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {results}
              </ReactMarkdown>
            </MarkdownContainer>
          </MatchCard>
        ) : (
          // Display structured data (if available)
          <>
            <Subtitle>
              Based on your preferences, we found {results.top_matches?.length || 0} compatible roommates
            </Subtitle>
            
            {results.top_matches?.map((match, index) => (
              <MatchCard
                key={match.profile_id}
                initial={{ y: 50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                whileHover={{ y: -5 }}
              >
                <MatchHeader>
                  <MatchInfo>
                    <MatchName>Roommate Match #{index + 1}</MatchName>
                    <MatchScore>
                      <Star size={16} fill="currentColor" />
                      {Math.round(match.similarity_score * 100)}% Match
                      <ScoreBar>
                        <ScoreFill score={match.similarity_score * 100} />
                      </ScoreBar>
                    </MatchScore>
                  </MatchInfo>
                </MatchHeader>

                <MatchDetails>
                  <DetailItem>
                    <MapPin size={16} />
                    {match.profile_data?.city || 'Unknown'}, {match.profile_data?.area || 'Unknown'}
                  </DetailItem>
                  <DetailItem>
                    <DollarSign size={16} />
                    {match.profile_data?.budget_PKR || 'Unknown'} PKR/month
                  </DetailItem>
                  <DetailItem>
                    <Clock size={16} />
                    {match.profile_data?.sleep_schedule || 'Unknown'} schedule
                  </DetailItem>
                  <DetailItem>
                    <Users size={16} />
                    {match.profile_data?.cleanliness || 'Unknown'} cleanliness
                  </DetailItem>
                </MatchDetails>

                <CompatibilitySection>
                  <SectionTitle>
                    <Heart size={16} />
                    Why This Match Works
                  </SectionTitle>
                  <PositivesList>
                    {match.match_reasons?.map((reason, idx) => (
                      <PositiveTag key={idx}>
                        <CheckCircle size={12} />
                        {reason}
                      </PositiveTag>
                    ))}
                  </PositivesList>
                </CompatibilitySection>

                {match.profile_data?.lifestyle && (
                  <AnalysisText>
                    <strong>Lifestyle:</strong> {match.profile_data.lifestyle}
                  </AnalysisText>
                )}

                {match.profile_data?.habits && (
                  <AnalysisText>
                    <strong>Habits & Preferences:</strong> {match.profile_data.habits}
                  </AnalysisText>
                )}
              </MatchCard>
            ))}

            {results.explanation && (
              <MatchCard
                initial={{ y: 50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.5, delay: 0.5 }}
              >
                <SectionTitle>Overall Analysis</SectionTitle>
                <AnalysisText>{results.explanation}</AnalysisText>
              </MatchCard>
            )}

            {results.recommendations && (
              <MatchCard
                initial={{ y: 50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.5, delay: 0.6 }}
              >
                <SectionTitle>Next Steps</SectionTitle>
                <AnalysisText>{results.recommendations}</AnalysisText>
              </MatchCard>
            )}
          </>
        )}
      </ResultsContainer>
    </PageContainer>
  );
};

export default ResultsPage;
