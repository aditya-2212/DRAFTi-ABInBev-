# DRAFT Platform

**Data-driven Regional Analytics & Field Trade Intelligence**

An AI-powered business intelligence platform designed to accelerate Corona and Hoegaarden growth in Northeast India through automated data collection, intelligent analysis, and actionable insights delivery.

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DRAFT
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create .env file
   cp .env.example .env
   
   # Edit .env with your API keys
   OPENAI_API_KEY=your_openai_api_key_here
   PINECONE_API_KEY=your_pinecone_api_key_here
   DATABASE_URL=sqlite:///./draft.db
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Access the platform**
   - API Documentation: http://localhost:8000/docs
   - Dashboard: http://localhost:8000
   - Health Check: http://localhost:8000/health

## 🏗️ Architecture

```
DRAFT/
├── app/
│   ├── api/
│   │   └── routes/          # API endpoints
│   ├── core/
│   │   ├── config.py       # Configuration settings
│   │   └── database.py      # Database models and setup
│   ├── services/
│   │   ├── data_collector.py      # Web scraping service
│   │   ├── pricing_intelligence.py # Pricing analysis
│   │   ├── event_intelligence.py   # Event analysis
│   │   └── ai_query.py            # AI query processing
│   └── frontend/           # Dashboard interface
├── data/                   # Data storage
├── tests/                  # Test suite
├── docs/                   # Documentation
├── scripts/                # Utility scripts
├── config/                 # Configuration files
├── main.py                 # FastAPI application
└── requirements.txt        # Python dependencies
```

## 🎯 Features

### Core Capabilities

1. **Multi-Platform Data Collection**
   - Automated scraping from Zomato, Swiggy, Google Maps, Justdial
   - Real-time pricing and outlet data collection
   - Event intelligence from Facebook and local platforms

2. **Pricing Intelligence**
   - Anomaly detection for pricing deviations
   - Competitive analysis across cities
   - Pricing trend analysis and forecasting
   - Automated pricing recommendations

3. **Event Intelligence**
   - Upcoming event detection and analysis
   - Opportunity scoring for brand activations
   - Geographic proximity analysis
   - Event-driven partnership recommendations

4. **AI-Powered Query Interface**
   - Natural language query processing
   - Intelligent insights generation
   - Contextual recommendations
   - Query history and analytics

5. **Strategic Dashboard**
   - Real-time market intelligence
   - Interactive visualizations
   - KPI tracking and reporting
   - Export capabilities

### Target Cities

- Guwahati
- Shillong
- Imphal
- Aizawl
- Itanagar
- Kohima
- Agartala

### Target Brands

- Corona
- Hoegaarden

## 📊 API Endpoints

### Core Endpoints

- `GET /` - Platform information
- `GET /health` - Health check
- `GET /api/v1/dashboard` - Dashboard data

### Outlets

- `GET /api/v1/outlets` - List outlets
- `GET /api/v1/outlets/{id}` - Get outlet details
- `GET /api/v1/outlets/cities/{city}/summary` - City summary
- `GET /api/v1/outlets/stats/overview` - Overview statistics

### Pricing

- `GET /api/v1/pricing/anomalies` - Pricing anomalies
- `GET /api/v1/pricing/trends` - Pricing trends
- `GET /api/v1/pricing/competitive/{city}` - Competitive analysis
- `GET /api/v1/pricing/recommendations/{outlet_id}` - Pricing recommendations

### Events

- `GET /api/v1/events/upcoming` - Upcoming events
- `GET /api/v1/events/{id}` - Event details
- `GET /api/v1/events/opportunities` - Event opportunities
- `GET /api/v1/events/calendar` - Events calendar

### Insights

- `GET /api/v1/insights/dashboard` - Dashboard insights
- `GET /api/v1/insights/analytics/pricing` - Pricing analytics
- `GET /api/v1/insights/analytics/market-coverage` - Market coverage
- `GET /api/v1/insights/recommendations` - Strategic recommendations

### AI Queries

- `POST /api/v1/query` - Process natural language query
- `GET /api/v1/query/history` - Query history
- `GET /api/v1/query/examples` - Example queries
- `GET /api/v1/query/suggestions` - Query suggestions

## 🤖 AI Query Examples

### Pricing Analysis
```
"Show me Corona pricing anomalies in Guwahati"
"What are the pricing trends for Hoegaarden in Shillong?"
"Find overpriced outlets in Northeast India"
"Compare pricing across different cities"
```

### Market Opportunities
```
"Find new partnership opportunities in Imphal"
"Show me high-rated venues without premium beer"
"Identify potential new outlets in Aizawl"
"Find venues with high footfall but no Corona"
```

### Event Intelligence
```
"Show me upcoming events in Kohima"
"Find high-attendance events for brand activation"
"What events are happening near our outlets?"
"Identify music festivals in Northeast India"
```

### Competitive Analysis
```
"How does our pricing compare to competitors?"
"Show me market share analysis by city"
"Find competitive gaps in Itanagar"
"Analyze brand penetration across cities"
```

## 📈 Business Impact

### Success Metrics

- **Coverage**: 300+ venues across 7 Northeast capitals mapped
- **Accuracy**: 95%+ data accuracy vs manual verification
- **User Adoption**: 10+ AB InBev stakeholders actively using platform
- **Business Impact**: 3+ pricing optimizations implemented monthly

### Expected Outcomes

- Increase premium beer market penetration by 15% in Northeast India
- Optimize pricing strategies across 300+ outlets
- Identify 50+ new partnership opportunities
- Reduce manual market research time by 80%
- Generate ₹2M+ additional revenue through data-driven decisions

## 🔧 Configuration

### Environment Variables

```env
# Application
APP_NAME=DRAFT Platform
APP_VERSION=1.0.0
DEBUG=true

# Database
DATABASE_URL=sqlite:///./draft.db

# API Keys
OPENAI_API_KEY=your_openai_api_key
PINECONE_API_KEY=your_pinecone_api_key

# Scraping Configuration
SCRAPING_DELAY=2
MAX_RETRIES=3
USER_AGENT=DRAFT-Platform/1.0 (AB InBev Research Tool)

# Pricing Thresholds
CORONA_PRICE_RANGE=250,300
HOEGAARDEN_PRICE_RANGE=350,400
ANOMALY_THRESHOLD=0.3

# AI Configuration
OPENAI_MODEL=gpt-4
MAX_TOKENS=2000
TEMPERATURE=0.7
```

### Target Cities Configuration

```python
TARGET_CITIES = [
    "guwahati", "shillong", "imphal", "aizawl", 
    "itanagar", "kohima", "agartala"
]
```

## 🧪 Testing

### Run Tests
```bash
pytest tests/
```

### Run Specific Test Categories
```bash
pytest tests/test_api/          # API tests
pytest tests/test_services/      # Service tests
pytest tests/test_integration/   # Integration tests
```

## 📚 Documentation

### API Documentation
- Interactive API docs: http://localhost:8000/docs
- ReDoc documentation: http://localhost:8000/redoc

### User Guides
- [Quick Start Guide](docs/quick-start.md)
- [API Reference](docs/api-reference.md)
- [User Manual](docs/user-manual.md)
- [Deployment Guide](docs/deployment.md)

## 🚀 Deployment

### Local Development
```bash
python main.py
```

### Production Deployment
```bash
# Using uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Using Docker
docker build -t draft-platform .
docker run -p 8000:8000 draft-platform
```

### Cloud Deployment
- **Railway**: One-click deployment from GitHub
- **Google Cloud Run**: Container-based deployment
- **AWS Lambda**: Serverless deployment
- **Heroku**: Platform-as-a-Service deployment

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `pytest`
6. Commit your changes: `git commit -am 'Add new feature'`
7. Push to the branch: `git push origin feature/new-feature`
8. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Write docstrings for all functions
- Keep functions small and focused

## 📄 License

This project is proprietary software developed for AB InBev. All rights reserved.

## 👥 Team

- **Project Owner**: AB InBev Global Management Trainee
- **Target Launch**: 30 Days from Kickoff
- **Support**: Contact the development team for technical support

## 📞 Support

For technical support or questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation at `/docs`

---

**DRAFT Platform** - Transforming fragmented Northeast India market data into actionable intelligence that drives premium beer growth through automated insights and AI-powered recommendations.
