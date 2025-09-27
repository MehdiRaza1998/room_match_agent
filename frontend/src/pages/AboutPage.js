import React from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { Brain, Search, Users, Shield, Zap, Target } from 'lucide-react';

const PageContainer = styled(motion.div)`
  min-height: 100vh;
  padding: 8rem 2rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
`;

const Title = styled.h1`
  color: white;
  font-size: 3rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 2rem;
`;

const Subtitle = styled.p`
  color: rgba(255, 255, 255, 0.8);
  font-size: 1.25rem;
  text-align: center;
  margin-bottom: 4rem;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
`;

const Section = styled(motion.section)`
  margin-bottom: 4rem;
`;

const SectionTitle = styled.h2`
  color: white;
  font-size: 2rem;
  font-weight: 600;
  margin-bottom: 2rem;
  text-align: center;
`;

const FeaturesGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
  margin-bottom: 3rem;
`;

const FeatureCard = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  text-align: center;
`;

const FeatureIcon = styled.div`
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1.5rem;
`;

const FeatureTitle = styled.h3`
  color: white;
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 1rem;
`;

const FeatureDescription = styled.p`
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.6;
`;

const HowItWorksGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
  margin-bottom: 3rem;
`;

const StepCard = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  text-align: center;
  position: relative;
`;

const StepNumber = styled.div`
  position: absolute;
  top: -15px;
  left: 50%;
  transform: translateX(-50%);
  width: 30px;
  height: 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1.1rem;
`;

const StepTitle = styled.h3`
  color: white;
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 1rem;
  margin-top: 1rem;
`;

const StepDescription = styled.p`
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.6;
`;

const AboutPage = () => {
  return (
    <PageContainer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <motion.div
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6 }}
      >
        <Title>About Room Matcher AI</Title>
        <Subtitle>
          We use cutting-edge AI technology to help you find the perfect roommate. 
          Our system analyzes compatibility using semantic search, lifestyle matching, 
          and intelligent scoring to ensure you find someone you'll truly get along with.
        </Subtitle>
      </motion.div>

      <Section>
        <SectionTitle>How It Works</SectionTitle>
        <HowItWorksGrid>
          <StepCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            <StepNumber>1</StepNumber>
            <StepTitle>Tell Us About Yourself</StepTitle>
            <StepDescription>
              Describe your lifestyle, preferences, budget, and what you're looking for in a roommate.
            </StepDescription>
          </StepCard>

          <StepCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <StepNumber>2</StepNumber>
            <StepTitle>AI Analysis</StepTitle>
            <StepDescription>
              Our AI analyzes your profile and searches our database for compatible roommates using semantic matching.
            </StepDescription>
          </StepCard>

          <StepCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <StepNumber>3</StepNumber>
            <StepTitle>Compatibility Scoring</StepTitle>
            <StepDescription>
              We score matches based on budget, location, lifestyle, habits, and other key factors.
            </StepDescription>
          </StepCard>

          <StepCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.4 }}
          >
            <StepNumber>4</StepNumber>
            <StepTitle>Get Your Matches</StepTitle>
            <StepDescription>
              Receive ranked matches with detailed explanations of why they're compatible with you.
            </StepDescription>
          </StepCard>
        </HowItWorksGrid>
      </Section>

      <Section>
        <SectionTitle>Key Features</SectionTitle>
        <FeaturesGrid>
          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Brain size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>AI-Powered Matching</FeatureTitle>
            <FeatureDescription>
              Advanced machine learning algorithms analyze compatibility across multiple dimensions to find your perfect match.
            </FeatureDescription>
          </FeatureCard>

          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Search size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>Semantic Search</FeatureTitle>
            <FeatureDescription>
              Our system understands context and meaning, not just keywords, to find truly compatible roommates.
            </FeatureDescription>
          </FeatureCard>

          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Users size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>Lifestyle Matching</FeatureTitle>
            <FeatureDescription>
              We consider sleep schedules, cleanliness levels, study habits, and social preferences for optimal compatibility.
            </FeatureDescription>
          </FeatureCard>

          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Shield size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>Privacy & Security</FeatureTitle>
            <FeatureDescription>
              Your personal information is protected with enterprise-grade security and privacy measures.
            </FeatureDescription>
          </FeatureCard>

          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.5 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Zap size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>Fast Results</FeatureTitle>
            <FeatureDescription>
              Get your matches in seconds with our optimized AI processing and real-time analysis.
            </FeatureDescription>
          </FeatureCard>

          <FeatureCard
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.6 }}
            whileHover={{ y: -5 }}
          >
            <FeatureIcon>
              <Target size={32} color="white" />
            </FeatureIcon>
            <FeatureTitle>Precise Matching</FeatureTitle>
            <FeatureDescription>
              Our compatibility scoring system ensures you get matches that truly align with your preferences and lifestyle.
            </FeatureDescription>
          </FeatureCard>
        </FeaturesGrid>
      </Section>
    </PageContainer>
  );
};

export default AboutPage;
