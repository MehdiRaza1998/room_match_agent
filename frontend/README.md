# Room Matcher AI - Frontend

Beautiful, modern React frontend for the Room Matcher AI system.

## Features

- 🎨 Modern, responsive design with glassmorphism effects
- ⚡ Smooth animations with Framer Motion
- 🔍 Real-time roommate matching
- 📱 Mobile-friendly interface
- 🎯 Intuitive user experience
- 📊 Detailed match analysis and scoring

## Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
npm start
```

The app will be available at http://localhost:3000

## Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm eject` - Eject from Create React App

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/     # Reusable components
│   ├── pages/         # Page components
│   ├── services/      # API services
│   ├── styles/        # Global styles
│   ├── App.js         # Main app component
│   └── index.js       # Entry point
├── package.json
└── README.md
```

## Key Components

### Pages
- **HomePage** - Main search interface
- **ResultsPage** - Display matching results
- **AboutPage** - Information about the service

### Services
- **roomMatcherService** - API communication layer

## Environment Variables

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000/api/v1
```

## Styling

The app uses:
- **Styled Components** for component styling
- **Framer Motion** for animations
- **Lucide React** for icons
- **Custom CSS** for global styles

## Features in Detail

### Home Page
- Clean, intuitive search interface
- Mode selection (Detailed Analysis vs Quick Match)
- Real-time form validation
- Loading states and animations

### Results Page
- Beautiful match cards with compatibility scores
- Detailed analysis and explanations
- Visual compatibility indicators
- Responsive grid layout

### About Page
- Feature highlights
- How it works explanation
- Modern card-based layout

## Production Build

```bash
npm run build
```

This creates an optimized production build in the `build` folder.

## Deployment

The frontend can be deployed to:
- **Vercel** (recommended for React apps)
- **Netlify**
- **AWS S3 + CloudFront**
- **GitHub Pages**

Example Vercel deployment:
```bash
npm install -g vercel
vercel --prod
```
