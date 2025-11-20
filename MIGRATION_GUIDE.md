# Migration Guide: ASTRIA → Gemini + Imagen

This project has been updated to replace ASTRIA with a Python backend using Google's Gemini and Imagen APIs.

## What Changed?

### Before (ASTRIA)
```
User uploads photos → ASTRIA fine-tunes model (hours) → Generate headshots
```

### After (Gemini + Imagen)
```
User uploads photos → Gemini analyzes (seconds) → Imagen generates headshots
```

## Key Differences

| Feature | ASTRIA (Old) | Gemini + Imagen (New) |
|---------|--------------|----------------------|
| **Model Training** | Fine-tuned custom model | Description-based generation |
| **Time** | Hours (async webhooks) | Seconds (synchronous) |
| **Personalization** | Same face every time ✓ | Approximate resemblance ⚠️ |
| **Consistency** | Very high | Moderate |
| **Cost** | Per fine-tuning + generation | Per API call |
| **Technology** | ASTRIA API | Google Gemini + Imagen |

## ⚠️ Important Limitations

**The new approach cannot guarantee the same face across all generations** because:
1. Gemini only analyzes photos to create text descriptions
2. Imagen generates images from text, not from a personalized model
3. No actual "training" or "fine-tuning" happens

**For true personalization, you would need:**
- ASTRIA (original approach)
- Replicate with Stable Diffusion fine-tuning
- AWS Bedrock custom models
- DreamBooth or LoRA training

## Setup Instructions

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Add your Google API keys
```

**Required Environment Variables:**
```bash
GOOGLE_API_KEY=your-google-api-key
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
```

**Start Backend:**
```bash
python main.py
```

Backend runs on: http://localhost:8000

### 2. Frontend Setup

```bash
# In root directory
npm install  # or yarn install

# Configure environment
cp .env.local.example .env.local
nano .env.local
```

**Required Environment Variables:**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your-supabase-url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

**Start Frontend:**
```bash
npm run dev
```

Frontend runs on: http://localhost:3000

### 3. Get Google Cloud Credentials

1. **Create Google Cloud Project**: https://console.cloud.google.com/
2. **Enable APIs**:
   - Generative Language API (for Gemini)
   - Vertex AI API (for Imagen)
3. **Get API Key**: https://makersuite.google.com/app/apikey
4. **Enable Billing**: Required for Imagen API

## Code Changes

### Old ASTRIA Integration
```typescript
// app/astria/train-model/route.ts
const response = await fetch("https://api.astria.ai/tunes", {
  method: "POST",
  body: JSON.stringify({
    tune: { /* fine-tuning config */ }
  })
});
```

### New Python Backend Integration
```typescript
// Using lib/api-client.ts
import { apiClient } from '@/lib/api-client';

const response = await apiClient.trainModel({
  user_id: userId,
  model_name: "My Headshots",
  image_urls: [url1, url2, url3, url4],
  gender_type: "person"
});
```

## API Endpoints

### POST /api/train-model
Analyzes photos with Gemini Vision (instant)

**Request:**
```json
{
  "user_id": "user-123",
  "model_name": "John's Headshots",
  "image_urls": ["https://...", "https://..."],
  "gender_type": "man"
}
```

**Response:**
```json
{
  "model_id": "uuid",
  "status": "finished",
  "analysis": {
    "description": "A 30s man with brown hair, blue eyes..."
  }
}
```

### POST /api/generate-headshots
Generates headshots with Imagen 3

**Request:**
```json
{
  "model_id": "uuid",
  "user_id": "user-123",
  "num_images": 8,
  "style": "professional_business"
}
```

## Deployment

### Backend Deployment Options

**Google Cloud Run (Recommended):**
```bash
gcloud run deploy headshots-api \
  --source ./backend \
  --region us-central1 \
  --allow-unauthenticated
```

**Railway:**
1. Connect GitHub repo
2. Set root directory to `/backend`
3. Add environment variables
4. Deploy

**Render:**
1. New Web Service
2. Root directory: `backend`
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Frontend Deployment (Vercel)

```bash
# Update .env.production with your deployed backend URL
NEXT_PUBLIC_API_URL=https://your-backend.run.app

# Deploy
vercel --prod
```

## Rollback to ASTRIA

If you need to revert to ASTRIA:

```bash
git revert HEAD  # Undo latest commit
```

Or restore specific files:
```bash
git checkout origin/main -- app/astria/
```

## Troubleshooting

**"Backend not responding"**
- Ensure Python backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`

**"GOOGLE_API_KEY not set"**
- Verify `backend/.env` file exists
- Check API key at https://makersuite.google.com/app/apikey

**"Images don't look like me"**
- This is expected with the new approach
- Imagen generates from descriptions, not custom models
- Consider reverting to ASTRIA for true personalization

**"Vertex AI quota exceeded"**
- Check Cloud Console quotas
- Request quota increase
- Implement rate limiting

## Cost Comparison

### ASTRIA (Old)
- Fine-tuning: ~$5-10 per model
- Generation: ~$0.50 per 8 images
- Total: ~$5.50-10.50 per user

### Gemini + Imagen (New)
- Gemini Vision: ~$0.002 per image analyzed
- Imagen 3: ~$0.04 per image generated
- Total: ~$0.33 per user (4 analyses + 8 generations)

**New approach is ~90% cheaper but less personalized**

## Support

For issues with:
- **Gemini/Imagen**: https://cloud.google.com/support
- **ASTRIA (old)**: https://docs.astria.ai
- **This project**: Open a GitHub issue

## Next Steps

To improve the new implementation:
1. Add Stable Diffusion fine-tuning via Replicate
2. Implement face embedding similarity checks
3. Use multiple Imagen generations and select best matches
4. Consider hybrid approach (Gemini analysis + Replicate fine-tuning)
