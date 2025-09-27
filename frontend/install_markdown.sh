#!/bin/bash

echo "📦 Installing react-markdown dependencies..."
echo "=========================================="

# Navigate to frontend directory
cd "$(dirname "$0")"

# Install react-markdown and remark-gfm
npm install react-markdown@^8.0.7 remark-gfm@^3.0.1

echo ""
echo "✅ Installation complete!"
echo ""
echo "🚀 You can now start the frontend with:"
echo "   npm start"
echo ""
echo "📝 The AI responses will now be rendered as beautiful markdown!"
