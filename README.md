# 🌿 Jharkhand Eco-Tourism Platform

A comprehensive eco-tourism platform showcasing Jharkhand's natural beauty, rich tribal culture, and sustainable tourism opportunities. Built with React frontend and FastAPI backend.

## ✨ Features

### 🏞️ Destination Discovery
- **Eco-tourism spots**: Waterfalls, national parks, wildlife sanctuaries
- **Cultural heritage**: Tribal museums, traditional villages, artisan workshops
- **Adventure activities**: Trekking, rock climbing, wildlife photography
- **Interactive filtering**: By category, location, and interests

### 🤖 AI-Powered Trip Planning
- **Smart itinerary generation**: Based on user preferences and interests
- **Budget optimization**: Different price ranges and accommodation options
- **Personalized recommendations**: Tailored to individual travel styles
- **Real-time chat assistant**: Get instant help with travel queries

### 🎭 Cultural Events & Festivals
- **Traditional festivals**: Karma, Sarhul, and other tribal celebrations
- **Cultural fairs**: Handicrafts, art exhibitions, folk performances
- **Event registration**: Easy booking for special events
- **Cultural significance**: Learn about the heritage behind each event

### 👥 Community & Local Guides
- **Expert local guides**: Specialized in eco-tourism and tribal culture
- **Artisan marketplace**: Traditional crafts, pottery, bamboo products
- **Homestay options**: Authentic local experiences
- **Community support**: Direct booking with local service providers

### 🌱 Sustainability Hub
- **Carbon footprint tracking**: Monitor your environmental impact
- **Eco-friendly tips**: Sustainable travel guidelines
- **Rewards system**: Earn points for responsible tourism
- **Community impact**: Support local communities through tourism

## 🚀 Quick Start

### Prerequisites
- Node.js (v16 or higher)
- Python 3.8+
- MongoDB
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SIH-main
   ```

2. **Set up the backend**
   ```bash
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r backend/requirements.txt
   
   # Start MongoDB (if not already running)
   brew services start mongodb-community  # macOS
   # or
   sudo systemctl start mongod  # Linux
   ```

3. **Set up the frontend**
   ```bash
   cd frontend
   npm install --legacy-peer-deps
   ```

4. **Configure environment variables**
   
   Backend (`.env` in `backend/` directory):
   ```env
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=jharkhand_tourism
   CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   EMERGENT_LLM_KEY=your_api_key_here  # Optional
   HOST=0.0.0.0
   PORT=8000
   ```
   
   Frontend (`.env` in `frontend/` directory):
   ```env
   REACT_APP_BACKEND_URL=http://localhost:8000
   ```

### Running the Application

1. **Start the backend server**
   ```bash
   source venv/bin/activate
   cd backend
   python server.py
   ```
   Backend will be available at: http://localhost:8000

2. **Start the frontend development server**
   ```bash
   cd frontend
   npm start
   ```
   Frontend will be available at: http://localhost:3000

3. **Seed sample data** (optional)
   ```bash
   curl -X POST http://localhost:8000/api/seed-data
   ```

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with async/await support
- **Database**: MongoDB with Motor (async driver)
- **Authentication**: JWT-based (extensible)
- **API Documentation**: Auto-generated with Swagger UI
- **CORS**: Configured for frontend communication

### Frontend (React)
- **Framework**: React 19 with modern hooks
- **Styling**: Tailwind CSS with custom components
- **UI Components**: Radix UI primitives
- **State Management**: React hooks and context
- **HTTP Client**: Axios for API communication

### Database Schema
- **Destinations**: Tourist spots with eco-tips and cultural info
- **Events**: Festivals and cultural events
- **Guides**: Local tour guides and specialists
- **Itineraries**: Generated travel plans
- **Chat Messages**: AI assistant conversations

## 📚 API Endpoints

### Destinations
- `GET /api/destinations` - List all destinations
- `GET /api/destinations?category=eco` - Filter by category
- `POST /api/destinations` - Create new destination
- `GET /api/destinations/{id}` - Get specific destination

### Events
- `GET /api/events` - List all events
- `GET /api/events?category=festival` - Filter by category
- `POST /api/events` - Create new event

### Guides
- `GET /api/guides` - List all guides
- `GET /api/guides?location=Ranchi` - Filter by location
- `POST /api/guides` - Add new guide

### Trip Planning
- `POST /api/itinerary/generate` - Generate AI-powered itinerary
- `GET /api/itineraries` - List all itineraries

### Chat & Search
- `POST /api/chat` - Chat with AI assistant
- `POST /api/search` - Search across all content
- `GET /api/chat/history/{session_id}` - Get chat history

### Data Management
- `POST /api/seed-data` - Initialize sample data

## 🎨 UI Components

### Pages
- **Home**: Hero section with rotating images and quick features
- **Explore**: Destination grid with filtering and search
- **Plan Trip**: AI-powered itinerary generator
- **Community**: Local guides and artisan marketplace
- **Events**: Cultural events and festival calendar
- **Sustainability**: Eco-tracking and responsible tourism tips

### Interactive Features
- **Image carousel**: Rotating hero images
- **Filter system**: Category-based destination filtering
- **Search functionality**: Real-time search across all content
- **Chat bot**: AI assistant for travel queries
- **Responsive design**: Mobile-first approach

## 🌍 Sustainability Features

### Environmental Impact
- **Carbon footprint calculator**: Track travel emissions
- **Eco-friendly recommendations**: Sustainable travel tips
- **Green accommodation**: Eco-lodges and homestays
- **Local transport**: Public and eco-friendly options

### Community Support
- **Direct booking**: Support local guides and artisans
- **Fair trade**: Ensure fair compensation for local services
- **Cultural preservation**: Promote authentic cultural experiences
- **Education**: Learn about sustainable tourism practices

## 🔧 Development

### Backend Development
```bash
# Install development dependencies
pip install -r backend/requirements.txt

# Run with auto-reload
uvicorn backend.server:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest backend/tests/
```

### Frontend Development
```bash
# Install dependencies
npm install --legacy-peer-deps

# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

### Code Quality
- **Backend**: Black, isort, flake8, mypy
- **Frontend**: ESLint, Prettier
- **Type checking**: TypeScript support
- **Testing**: Pytest (backend), Jest (frontend)

## 🚀 Deployment

### Backend Deployment
1. Set up MongoDB Atlas or local MongoDB instance
2. Configure environment variables for production
3. Deploy to cloud platform (Heroku, AWS, DigitalOcean)
4. Set up domain and SSL certificates

### Frontend Deployment
1. Build production bundle: `npm run build`
2. Deploy to static hosting (Netlify, Vercel, AWS S3)
3. Configure environment variables
4. Set up custom domain

### Docker Deployment (Optional)
```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Run tests: `npm test` and `pytest`
5. Commit changes: `git commit -m 'Add feature'`
6. Push to branch: `git push origin feature-name`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Jharkhand Tourism Department** for inspiration and content
- **Local tribal communities** for cultural insights
- **Eco-tourism organizations** for sustainability guidelines
- **Open source community** for amazing tools and libraries

## 📞 Support

For support, email info@jharkhandtourism.com or create an issue in the repository.

---

**Built with ❤️ for sustainable tourism in Jharkhand**
