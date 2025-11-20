# Headshots Starter - Gemini + Imagen Edition

AI-powered professional headshot generation using **Google Gemini** for photo analysis and **Google Imagen 3** for image generation.

> ⚠️ **Important**: This is a modified version that replaces ASTRIA fine-tuning with Gemini + Imagen. See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) for details about the differences.

## Architecture

```
User uploads photos (4-10)
         ↓
Gemini Vision API analyzes each photo
         ↓
Extracts facial characteristics
         ↓
Stores description in database
         ↓
Imagen 3 generates professional headshots
         ↓
Returns 8 high-quality images
```

## Technology Stack

### Backend (Python)
- **FastAPI** - Modern Python web framework
- **Google Gemini Vision** - Photo analysis and characteristic extraction
- **Google Imagen 3** - Professional headshot generation
- **Supabase** - PostgreSQL database for storage

### Frontend (TypeScript/Next.js)
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **Supabase Auth** - Magic link authentication

## Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Google Cloud Project** with:
  - Generative Language API enabled
  - Vertex AI API enabled
  - Valid API key
- **Supabase Project**

### 1. Clone and Install

```bash
git clone <repository-url>
cd headshots-starter-clone

# Install frontend dependencies
npm install

# Setup Python backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

### 2. Configure Environment

**Backend Configuration (`backend/.env`):**
```bash
cp backend/.env.example backend/.env
nano backend/.env
```

Add your credentials:
```bash
GOOGLE_API_KEY=your-google-api-key
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
PORT=8000
ALLOWED_ORIGINS=http://localhost:3000
```

**Frontend Configuration (`.env.local`):**
```bash
cp .env.local.example .env.local
nano .env.local
```

Add:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your-supabase-url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

### 3. Start Development

**Option A: Automatic (Recommended)**
```bash
./start-dev.sh
```

**Option B: Manual**

Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate
python main.py
```

Terminal 2 (Frontend):
```bash
npm run dev
```

### 4. Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## How It Works

### 1. Photo Analysis

User uploads 4-10 photos → Gemini Vision analyzes:
- Age range
- Gender presentation
- Ethnicity/skin tone
- Hair color and length
- Eye color
- Facial features
- Glasses, facial hair, etc.

### 2. Description Generation

Gemini creates a detailed text description:
```
"A 30s man of Caucasian ethnicity with short brown hair,
blue eyes, clean-shaven, wearing glasses. Distinctive
features: square jawline, friendly expression."
```

### 3. Headshot Generation

Imagen 3 generates professional photos using:
- Person description from Gemini
- Style prompt (business, LinkedIn, casual, corporate)
- Professional photography techniques

### 4. Storage

Generated images stored in:
- Supabase database (metadata)
- Vercel Blob or Cloud Storage (image files)

## API Reference

### POST /api/train-model

Analyze photos with Gemini Vision.

**Request:**
```json
{
  "user_id": "user-123",
  "model_name": "Professional Headshots",
  "image_urls": [
    "https://example.com/photo1.jpg",
    "https://example.com/photo2.jpg",
    "https://example.com/photo3.jpg",
    "https://example.com/photo4.jpg"
  ],
  "gender_type": "person"
}
```

**Response:**
```json
{
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "finished",
  "analysis": {
    "age": "30s",
    "gender": "person",
    "hair_color": "brown",
    "description": "A 30s person with brown hair..."
  },
  "message": "Successfully analyzed 4 photos"
}
```

### POST /api/generate-headshots

Generate professional headshots.

**Request:**
```json
{
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-123",
  "num_images": 8,
  "style": "professional_business"
}
```

**Styles:**
- `professional_business` - Business suit, studio lighting
- `linkedin` - Business casual, office background
- `casual` - Relaxed professional
- `corporate` - Formal executive portrait

**Response:**
```json
{
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "images": [
    "https://storage.googleapis.com/image1.jpg",
    "https://storage.googleapis.com/image2.jpg",
    "..."
  ],
  "status": "completed"
}
```

## Deployment

### Backend Deployment

**Google Cloud Run (Recommended):**
```bash
cd backend
gcloud run deploy headshots-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=xxx,SUPABASE_URL=xxx
```

**Railway:**
1. Connect GitHub repository
2. Set root directory: `/backend`
3. Add environment variables
4. Deploy automatically

**Render:**
1. New Web Service
2. Root: `backend`
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Frontend Deployment

**Vercel (Recommended):**
```bash
# Set environment variable
vercel env add NEXT_PUBLIC_API_URL production
# Enter your deployed backend URL: https://your-backend.run.app

# Deploy
vercel --prod
```

## Limitations

### Personalization
Unlike ASTRIA's fine-tuning:
- **No custom model per person**
- **Approximate resemblance only**
- **Varies between generations**
- **Based on text descriptions**

### When to Use This

✓ **Good for:**
- Quick professional photo generation
- Generic headshot styles
- Cost-effective solution (~90% cheaper)
- Fast turnaround (seconds vs hours)

✗ **Not ideal for:**
- Exact face replication
- Consistent personal brand photos
- High-fidelity resemblance
- Multiple photo sessions of same person

### Alternatives for True Personalization

- **ASTRIA** (original implementation)
- **Replicate** + Stable Diffusion fine-tuning
- **AWS Bedrock** custom models
- **DreamBooth** or **LoRA** training

## Cost Comparison

| Service | Analysis | Generation | Total per User |
|---------|----------|-----------|----------------|
| **ASTRIA** | $5-10 (fine-tuning) | $0.50 (8 images) | **$5.50-10.50** |
| **Gemini + Imagen** | $0.01 (4 photos) | $0.32 (8 images) | **$0.33** |

**Savings: ~90% cheaper** (but less personalized)

## Troubleshooting

### Backend Issues

**"GOOGLE_API_KEY not set"**
- Check `backend/.env` exists
- Verify API key at https://makersuite.google.com/app/apikey

**"Vertex AI quota exceeded"**
- Check quotas in Cloud Console
- Request increase or implement rate limiting

**"Model not found"**
- Verify Supabase `models` table exists
- Check service role key permissions

### Frontend Issues

**"Failed to fetch"**
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify CORS settings in backend

**"Images don't look like me"**
- This is expected with description-based generation
- For true personalization, use ASTRIA or fine-tuning

## Development

### Project Structure

```
headshots-starter-clone/
├── app/                    # Next.js App Router
│   ├── astria/            # Legacy ASTRIA routes (deprecated)
│   ├── overview/          # Dashboard
│   └── login/             # Authentication
├── backend/               # Python FastAPI backend
│   ├── main.py           # API endpoints
│   ├── models.py         # Data models
│   ├── services/
│   │   ├── gemini_service.py   # Gemini Vision integration
│   │   └── imagen_service.py   # Imagen 3 integration
│   └── requirements.txt
├── components/            # React components
├── lib/
│   ├── api-client.ts     # Backend API client
│   └── config.ts         # Configuration
└── supabase/             # Database migrations
```

### Adding New Features

**Add new image style:**

1. Update `imagen_service.py`:
```python
style_prompts = {
    "professional_business": "...",
    "your_new_style": "your style description"
}
```

2. Update TypeScript types in `lib/api-client.ts`

**Improve analysis:**

1. Modify prompt in `gemini_service.py`:
```python
prompt = """Analyze this person's photo and provide:
1. Your new analysis criteria...
"""
```

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

MIT

## Support

- **Documentation**: See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- **Backend API**: http://localhost:8000/docs
- **Issues**: Open a GitHub issue
- **Google Cloud**: https://cloud.google.com/support

## Acknowledgments

- Original ASTRIA implementation
- Google Gemini and Imagen teams
- FastAPI and Next.js communities
