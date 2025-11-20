# Headshots API - Python Backend with Gemini

Python FastAPI backend that uses Google Gemini Vision for photo analysis and Imagen 3 for headshot generation.

## Architecture

This replaces the ASTRIA integration with:
- **Gemini Vision API** - Analyzes uploaded photos to extract facial characteristics
- **Imagen 3 API** - Generates professional headshots based on analysis
- **FastAPI** - Modern Python web framework
- **Supabase** - Database for storing models and generated images

## How It Works

### 1. Photo Analysis (replaces ASTRIA fine-tuning)
```
User uploads 4-10 photos
    ↓
Gemini Vision analyzes each photo
    ↓
Extracts: age, hair color, facial features, etc.
    ↓
Creates detailed description for generation
    ↓
Stores in database (instant, no training)
```

### 2. Headshot Generation
```
User requests headshots
    ↓
Fetches stored description from database
    ↓
Imagen 3 generates professional headshots
    ↓
Saves to blob storage
```

## ⚠️ Important Limitations

Unlike ASTRIA's fine-tuning approach:
- **No personalized model** - Each generation may look slightly different
- **Based on descriptions** - Imagen generates from text prompts, not custom models
- **Consistency issues** - Cannot guarantee the same face across all images
- **No true "learning"** - Doesn't create a model of the specific person

## Setup

### Prerequisites

1. **Google Cloud Project** with:
   - Generative AI API enabled
   - Vertex AI API enabled
   - Service account with permissions

2. **API Keys**:
   - Google API Key (for Gemini)
   - Google Cloud Project ID (for Imagen)

3. **Supabase** database with tables:
   - `models` - Stores analysis results
   - `images` - Stores generated headshots
   - `credits` - User credits (optional)

### Installation

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your credentials
nano .env
```

### Environment Variables

```bash
# Google Cloud
GOOGLE_API_KEY=your-google-api-key
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key

# Application
PORT=8000
ALLOWED_ORIGINS=http://localhost:3000,https://your-app.vercel.app

# Optional: Image storage
BLOB_READ_WRITE_TOKEN=your-vercel-blob-token
```

### Running Locally

```bash
# Development mode with auto-reload
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --port 8000
```

API will be available at: http://localhost:8000

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### POST /api/train-model
Analyze user photos using Gemini Vision

**Request:**
```json
{
  "user_id": "user-123",
  "model_name": "John Doe Headshots",
  "image_urls": [
    "https://example.com/photo1.jpg",
    "https://example.com/photo2.jpg",
    "https://example.com/photo3.jpg",
    "https://example.com/photo4.jpg"
  ],
  "gender_type": "man"
}
```

**Response:**
```json
{
  "model_id": "uuid-here",
  "status": "finished",
  "analysis": {
    "age": "30s",
    "gender": "man",
    "hair_color": "brown",
    "description": "A 30s man with short brown hair, blue eyes..."
  },
  "message": "Successfully analyzed 4 photos"
}
```

### POST /api/generate-headshots
Generate professional headshots using Imagen 3

**Request:**
```json
{
  "model_id": "uuid-from-train-model",
  "user_id": "user-123",
  "num_images": 8,
  "style": "professional_business"
}
```

**Styles:**
- `professional_business` - Business suit, studio lighting
- `linkedin` - Professional casual, office background
- `casual` - Relaxed professional
- `corporate` - Formal executive portrait

**Response:**
```json
{
  "model_id": "uuid",
  "images": [
    "https://storage.googleapis.com/image1.jpg",
    "https://storage.googleapis.com/image2.jpg"
  ],
  "status": "completed"
}
```

## Deployment

### Vercel (Serverless Functions)

Not recommended - FastAPI works best with persistent servers.

### Google Cloud Run

```bash
# Build and deploy
gcloud run deploy headshots-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=xxx,SUPABASE_URL=xxx
```

### Railway / Render

1. Connect GitHub repository
2. Set environment variables
3. Deploy with auto-scaling

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t headshots-api .
docker run -p 8000:8000 --env-file .env headshots-api
```

## Differences from ASTRIA

| Feature | ASTRIA (Original) | Gemini + Imagen (New) |
|---------|------------------|----------------------|
| Model Training | Fine-tunes custom model | No training, just analysis |
| Consistency | Same face every time | Varies per generation |
| Processing Time | Hours (async) | Seconds (near real-time) |
| Cost | Per fine-tuning + generation | Per API call |
| Personalization | True custom model | Description-based |
| API | ASTRIA REST API | Google Gemini + Imagen |

## Troubleshooting

**"GOOGLE_API_KEY not set"**
- Make sure `.env` file exists in backend folder
- Verify API key is valid at https://makersuite.google.com/app/apikey

**"Model not found"**
- Check Supabase `models` table exists
- Verify service role key has read/write permissions

**"Imagen generation failed"**
- Ensure Vertex AI API is enabled
- Check Google Cloud quotas
- Verify billing is enabled

**Images don't look like the person**
- This is expected - Imagen generates from descriptions, not custom models
- For true personalization, consider using Replicate + Stable Diffusion fine-tuning

## Next Steps

To improve personalization:
1. Use Replicate API with Stable Diffusion fine-tuning
2. Integrate DreamBooth or LoRA training
3. Use AWS Bedrock with custom models
4. Return to ASTRIA (original approach)

## License

MIT
