# Cloud Deployment Guide

## Quick Deploy Options (Free Tier)

### 1. Railway (Recommended - Easy)
1. Push code to GitHub
2. Go to [railway.app](https://railway.app)
3. Connect GitHub repo
4. Deploy automatically
5. Get live URL

### 2. Render
1. Push to GitHub
2. Go to [render.com](https://render.com)
3. Create new Web Service
4. Connect repo
5. Deploy with render.yaml config

### 3. Heroku
```bash
# Install Heroku CLI
heroku create bj-hotel-bot
git push heroku main
```

### 4. Google Cloud Run
```bash
# Build and deploy
gcloud run deploy --source .
```

### 5. AWS Lambda (Serverless)
```bash
# Install serverless
npm install -g serverless
serverless deploy
```

## Docker Deployment
```bash
# Build image
docker build -t bj-hotel-bot .

# Run locally
docker run -p 8000:8000 bj-hotel-bot

# Deploy to any cloud with Docker support
```

## Environment Variables
Set these in your cloud platform:
- `PORT` (auto-set by most platforms)
- `PYTHONPATH=/app` (if needed)

## Notes
- First request may be slow (model loading)
- Free tiers have cold starts
- Railway/Render are easiest for beginners