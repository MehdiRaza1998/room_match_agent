# 🏠 Room Matcher AI

AI-powered roommate matching system using semantic search, compatibility scoring, and intelligent matching algorithms.

## 🌟 Features

- 🤖 **AI-Powered Matching**: Advanced machine learning algorithms analyze compatibility
- 🔍 **Semantic Search**: Vector-based similarity search using Pinecone
- 🧠 **Google Gemini Integration**: State-of-the-art language models for embeddings
- 🎯 **Compatibility Scoring**: Multi-dimensional analysis of lifestyle, habits, and preferences
- 🎨 **Beautiful Frontend**: Modern React interface with smooth animations
- 🚀 **FastAPI Backend**: High-performance API with automatic documentation
- 🔒 **Input Validation**: Guardrails to ensure relevant roommate-related queries

## 🏗️ Architecture

```
room_matcher_agent/
├── fastapi_backend.py              # Main FastAPI backend server
├── room_matcher_only_roommates.py  # Core AI agents and matching logic
├── requirements.txt                # Python dependencies
├── fastapi_requirements.txt       # FastAPI-specific dependencies
├── start.sh                       # Setup and startup script
├── docker-compose.yml             # Docker orchestration
├── frontend/                      # React frontend
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── pages/               # Page components (HomePage, ResultsPage, AboutPage)
│   │   ├── services/            # API services (roomMatcherService.js)
│   │   └── styles/              # Global styles
│   ├── package.json             # Frontend dependencies
│   └── Dockerfile               # Frontend Docker configuration
├── synthetic_roommate_profiles_pakistan_400.json  # Sample data
├── housing_listings_pakistan_400.json             # Housing data
└── room_matcher_results/         # Generated match results
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn
- API keys for Gemini, Pinecone, and Tavily

### 1. Clone and Setup

```bash
git clone <repository-url>
cd room_matcher_agent
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Create .env file with your API keys
cat > .env << EOF
GEMINI_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENAI_API_KEY=your_openai_api_key
EOF

# Run the backend
python fastapi_backend.py
```

Backend will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# Start the frontend
npm start
```

Frontend will be available at http://localhost:3000

### 4. Quick Setup (Automated)

```bash
# Run the automated setup script
chmod +x start.sh
./start.sh
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Required API Keys
GEMINI_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key

# Optional API Keys
TAVILY_API_KEY=your_tavily_api_key
OPENAI_API_KEY=your_openai_api_key

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true
```

### Frontend Environment

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
```

## 📚 API Documentation

### Endpoints

- `GET /` - API information and available endpoints
- `GET /health` - Health check
- `POST /match` - Complete roommate matching workflow
- `POST /parse-profile` - Parse user input into structured profile
- `POST /search-roommates` - Search for potential roommates
- `POST /get-profile-details` - Get detailed profile information
- `POST /score-compatibility` - Score compatibility between profiles
- `POST /explain-matches` - Explain and recommend matches
- `POST /validate-input` - Validate input relevance

### Example Request

```json
{
  "user_input": "I'm a 25-year-old software engineer looking for a roommate in Karachi. My budget is 25,000 PKR per month. I prefer DHA area. I'm a night owl, very clean, and need quiet for studying.",
  "mode": "simple"
}
```

### Example Response

```json
{
  "success": true,
  "result": {
    "top_matches": [
      {
        "profile_id": "roommate_123",
        "similarity_score": 0.85,
        "profile_data": {
          "name": "Alex",
          "city": "Karachi",
          "area": "DHA",
          "budget_PKR": 25000,
          "sleep_schedule": "night owl",
          "cleanliness": "very clean"
        },
        "match_reasons": [
          "Similar budget range",
          "Same area preference",
          "Compatible sleep schedule"
        ]
      }
    ],
    "explanation": "Based on your preferences, we found highly compatible matches...",
    "recommendations": "Consider reaching out to these matches...",
    "conflicts_summary": "Minor differences in...",
    "positives_summary": "Strong alignment in lifestyle and habits..."
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "mode": "simple"
}
```

## 🎨 Frontend Features

### Home Page
- Clean, intuitive search interface
- Mode selection (Simple vs Detailed Analysis)
- Real-time form validation
- Beautiful glassmorphism design
- Animated background patterns

### Results Page
- Match cards with compatibility scores
- Detailed analysis and explanations
- Visual compatibility indicators
- Responsive design with smooth animations
- Markdown rendering for rich content

### About Page
- Feature highlights
- How it works explanation
- Modern card-based layout

## 🔬 How It Works

1. **User Input**: User describes their preferences and lifestyle
2. **Profile Parsing**: AI extracts structured data from free-form text using Gemini
3. **Vector Search**: Semantic similarity search in Pinecone database
4. **Compatibility Scoring**: Multi-dimensional analysis of matches
5. **Explanation**: AI provides detailed explanations and recommendations

## 🛠️ Development

### Backend Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
python fastapi_backend.py
```

### Frontend Development

```bash
cd frontend
# Install dependencies
npm install

# Start development server
npm start
```

### Testing

```bash
# Test API endpoints
python test_api.py

# Test frontend integration
python test_frontend_integration.py

# Test markdown rendering
python test_markdown_rendering.py
```

## 🐳 Docker Deployment

### Using Docker Compose

```bash
# Build and run all services
docker-compose up --build

# Run in background
docker-compose up -d --build
```

### Individual Services

```bash
# Backend only
docker-compose up backend

# Frontend only
docker-compose up frontend
```

## 📦 Dependencies

### Backend Dependencies
- **FastAPI**: Modern web framework for building APIs
- **Google Gemini**: AI language model for embeddings and text processing
- **Pinecone**: Vector database for semantic search
- **LangChain**: Framework for building AI applications
- **Pydantic**: Data validation and settings management
- **Uvicorn**: ASGI server for FastAPI

### Frontend Dependencies
- **React**: UI library
- **React Router**: Client-side routing
- **Framer Motion**: Animation library
- **Styled Components**: CSS-in-JS styling
- **Axios**: HTTP client
- **React Hook Form**: Form handling
- **React Hot Toast**: Notifications
- **React Markdown**: Markdown rendering
- **Lucide React**: Icon library

## 🚀 Deployment

### Backend Deployment

The backend can be deployed to:
- **Docker** containers
- **AWS EC2** or **Google Cloud Run**
- **Heroku** or **Railway**
- **Kubernetes** clusters

### Frontend Deployment

The frontend can be deployed to:
- **Vercel** (recommended)
- **Netlify**
- **AWS S3 + CloudFront**
- **GitHub Pages**

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Google Gemini** for AI capabilities
- **Pinecone** for vector database
- **FastAPI** for the backend framework
- **React** for the frontend framework
- **Framer Motion** for animations
- **LangChain** for AI agent orchestration

## 🔗 Links

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health