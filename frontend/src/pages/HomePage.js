import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { Search, Sparkles, Users, MapPin, DollarSign, Clock } from 'lucide-react';
import toast from 'react-hot-toast';

import { roomMatcherService } from '../services/roomMatcherService';

const PageContainer = styled(motion.div)`
  min-height: 100vh;
  padding: 8rem 2rem 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
`;

const HeroSection = styled(motion.div)`
  text-align: center;
  margin-bottom: 4rem;
`;

const Title = styled(motion.h1)`
  font-size: 3.5rem;
  font-weight: 700;
  color: white;
  margin-bottom: 1rem;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
`;

const Subtitle = styled(motion.p)`
  font-size: 1.25rem;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 2rem;
  max-width: 600px;
  line-height: 1.6;
`;

const SearchContainer = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  width: 100%;
  max-width: 800px;
  margin-bottom: 3rem;
`;

const SearchForm = styled.form`
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
`;

const TextArea = styled.textarea`
  width: 100%;
  min-height: 120px;
  padding: 1rem;
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 1rem;
  resize: vertical;
  font-family: inherit;
  
  &::placeholder {
    color: rgba(255, 255, 255, 0.7);
  }
  
  &:focus {
    outline: none;
    border-color: rgba(255, 255, 255, 0.5);
    background: rgba(255, 255, 255, 0.15);
  }
`;

const ModeSelector = styled.div`
  display: flex;
  gap: 1rem;
  justify-content: center;
`;

const ModeButton = styled.button`
  padding: 0.75rem 1.5rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  background: ${props => props.active ? 'rgba(255, 255, 255, 0.2)' : 'transparent'};
  color: white;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
    transform: translateY(-2px);
  }
`;

const SearchButton = styled(motion.button)`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 12px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin: 0 auto;
  min-width: 200px;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
`;

const FeaturesGrid = styled(motion.div)`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
  width: 100%;
  margin-top: 4rem;
`;

const FeatureCard = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 2rem;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.2);
`;

const FeatureIcon = styled.div`
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
`;

const FeatureTitle = styled.h3`
  color: white;
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
`;

const FeatureDescription = styled.p`
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.5;
`;

const HomePage = () => {
  const [userInput, setUserInput] = useState('Looking for a flat in gulshan e iqbal, I am a fun guy with late night study habits, I would prefer non-vegetarian food, 20k budget');
  const [mode, setMode] = useState('simple');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!userInput.trim()) {
      toast.error('Please describe your roommate preferences');
      return;
    }

    setIsLoading(true);
    
    try {
      const response = await roomMatcherService.findRoommates(userInput, mode);
      
      if (response.success) {
        // Store results in sessionStorage for the results page
        sessionStorage.setItem('roommateResults', JSON.stringify(response.result));
        navigate('/results');
        toast.success('Found perfect roommate matches!');
      } else {
        toast.error(response.message || 'Failed to find matches');
      }
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Something went wrong. Please try again.';
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <PageContainer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <HeroSection
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, delay: 0.2 }}
      >
        <Title
          initial={{ scale: 0.9 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          Find Your Perfect Roommate
        </Title>
        <Subtitle
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          AI-powered roommate matching using semantic search and compatibility scoring. 
          Tell us about yourself and we'll find your ideal living companion.
        </Subtitle>
      </HeroSection>

      <SearchContainer
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, delay: 0.5 }}
      >
        <SearchForm onSubmit={handleSubmit}>
          <TextArea
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            placeholder="Describe yourself and your ideal roommate... 

Example: I'm a 25-year-old software engineer looking for a roommate in Karachi. My budget is 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. Looking for someone responsible with bills and respectful of boundaries."
            disabled={isLoading}
          />
          
          <ModeSelector>
            <ModeButton
              type="button"
              active={mode === 'simple'}
              onClick={() => setMode('simple')}
            >
              <Sparkles size={16} />
              Detailed Analysis
            </ModeButton>
            <ModeButton
              type="button"
              active={mode === 'degraded'}
              onClick={() => setMode('degraded')}
            >
              <Clock size={16} />
              Quick Match (Degraded)
            </ModeButton>
          </ModeSelector>

          <SearchButton
            type="submit"
            disabled={isLoading}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            {isLoading ? (
              <>
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                >
                  <Search size={20} />
                </motion.div>
                Finding Matches...
              </>
            ) : (
              <>
                <Search size={20} />
                Find My Roommate
              </>
            )}
          </SearchButton>
        </SearchForm>
      </SearchContainer>

      <FeaturesGrid
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, delay: 0.6 }}
      >
        <FeatureCard
          whileHover={{ y: -5 }}
          transition={{ duration: 0.2 }}
        >
          <FeatureIcon>
            <Users size={24} color="white" />
          </FeatureIcon>
          <FeatureTitle>Smart Matching</FeatureTitle>
          <FeatureDescription>
            AI analyzes lifestyle, habits, and preferences to find compatible roommates
          </FeatureDescription>
        </FeatureCard>

        <FeatureCard
          whileHover={{ y: -5 }}
          transition={{ duration: 0.2 }}
        >
          <FeatureIcon>
            <MapPin size={24} color="white" />
          </FeatureIcon>
          <FeatureTitle>Location Based</FeatureTitle>
          <FeatureDescription>
            Find roommates in your preferred city and area with budget compatibility
          </FeatureDescription>
        </FeatureCard>

        <FeatureCard
          whileHover={{ y: -5 }}
          transition={{ duration: 0.2 }}
        >
          <FeatureIcon>
            <DollarSign size={24} color="white" />
          </FeatureIcon>
          <FeatureTitle>Budget Friendly</FeatureTitle>
          <FeatureDescription>
            Match with roommates who have similar budget constraints and financial habits
          </FeatureDescription>
        </FeatureCard>
      </FeaturesGrid>
    </PageContainer>
  );
};

export default HomePage;
