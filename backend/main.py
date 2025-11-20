from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List
import os
import uuid
from dotenv import load_dotenv
import httpx

from models import (
    TrainRequest,
    GenerateRequest,
    TrainResponse,
    GenerateResponse,
    ImageAnalysis
)
from services.gemini_service import GeminiService
from services.imagen_service import ImagenService

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Headshots API - Gemini Backend",
    description="Python backend for personalized headshot generation using Google Gemini & Imagen",
    version="1.0.0"
)

# CORS configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
gemini_service = GeminiService()
imagen_service = ImagenService()

# Supabase client (simplified - in production use proper Supabase Python SDK)
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")


async def update_model_status(model_id: str, status: str, analysis: dict = None):
    """Update model status in Supabase"""
    async with httpx.AsyncClient() as client:
        headers = {
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json"
        }

        data = {"status": status}
        if analysis:
            data["characteristics"] = analysis

        response = await client.patch(
            f"{SUPABASE_URL}/rest/v1/models?id=eq.{model_id}",
            headers=headers,
            json=data
        )
        return response.status_code == 200


async def save_generated_images(model_id: str, user_id: str, image_urls: List[str]):
    """Save generated images to Supabase"""
    async with httpx.AsyncClient() as client:
        headers = {
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json"
        }

        for image_url in image_urls:
            data = {
                "modelId": model_id,
                "uri": image_url,
                "user_id": user_id
            }

            await client.post(
                f"{SUPABASE_URL}/rest/v1/images",
                headers=headers,
                json=data
            )


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Headshots API - Gemini Backend",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "gemini": "configured" if os.getenv("GOOGLE_API_KEY") else "missing",
            "imagen": "configured" if os.getenv("GOOGLE_CLOUD_PROJECT") else "missing",
            "supabase": "configured" if SUPABASE_URL else "missing"
        }
    }


@app.post("/api/train-model", response_model=TrainResponse)
async def train_model(request: TrainRequest):
    """
    Analyze user photos using Gemini Vision
    This replaces ASTRIA's fine-tuning with analysis + description generation
    """
    try:
        # Validate request
        if len(request.image_urls) < 4:
            raise HTTPException(
                status_code=400,
                detail="Minimum 4 photos required for analysis"
            )

        # Generate unique model ID
        model_id = str(uuid.uuid4())

        # Analyze photos with Gemini
        print(f"Analyzing {len(request.image_urls)} photos for model {model_id}...")
        analysis = await gemini_service.analyze_multiple_images(
            request.image_urls,
            request.gender_type
        )

        # Store analysis in database
        async with httpx.AsyncClient() as client:
            headers = {
                "apikey": SUPABASE_SERVICE_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
                "Content-Type": "application/json"
            }

            model_data = {
                "id": model_id,
                "name": request.model_name,
                "user_id": request.user_id,
                "status": "finished",  # No training needed, analysis is instant
                "type": request.gender_type.value,
                "characteristics": analysis.dict()
            }

            response = await client.post(
                f"{SUPABASE_URL}/rest/v1/models",
                headers=headers,
                json=model_data
            )

            if response.status_code not in [200, 201]:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to store model: {response.text}"
                )

        return TrainResponse(
            model_id=model_id,
            status="finished",
            analysis=analysis,
            message=f"Successfully analyzed {len(request.image_urls)} photos. Ready to generate headshots."
        )

    except Exception as e:
        print(f"Error in train_model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-headshots", response_model=GenerateResponse)
async def generate_headshots(request: GenerateRequest):
    """
    Generate headshots using Imagen 3 based on Gemini's analysis
    """
    try:
        # Fetch model data from database
        async with httpx.AsyncClient() as client:
            headers = {
                "apikey": SUPABASE_SERVICE_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
            }

            response = await client.get(
                f"{SUPABASE_URL}/rest/v1/models?id=eq.{request.model_id}",
                headers=headers
            )

            if response.status_code != 200:
                raise HTTPException(status_code=404, detail="Model not found")

            models = response.json()
            if not models:
                raise HTTPException(status_code=404, detail="Model not found")

            model = models[0]

        # Get person description from stored analysis
        characteristics = model.get("characteristics", {})
        person_description = characteristics.get("description", "professional person")

        print(f"Generating {request.num_images} headshots for: {person_description}")

        # Generate images with Imagen
        try:
            generated_images = await imagen_service.generate_headshots(
                person_description=person_description,
                style=request.style,
                num_images=request.num_images
            )

            # Upload to Vercel Blob or Cloud Storage
            # (Simplified - in production, upload to blob storage)
            image_urls = []
            for i, image_bytes in enumerate(generated_images):
                # TODO: Upload to Vercel Blob or Cloud Storage
                # For now, return base64 or placeholder
                image_url = f"data:image/jpeg;base64,{image_bytes.decode() if isinstance(image_bytes, bytes) else image_bytes}"
                image_urls.append(image_url)

            # Save to database
            await save_generated_images(request.model_id, request.user_id, image_urls)

            return GenerateResponse(
                model_id=request.model_id,
                images=image_urls,
                status="completed"
            )

        except Exception as e:
            print(f"Imagen generation failed: {e}")
            # Fallback to placeholder
            placeholders = await imagen_service.generate_headshots_fallback(
                person_description,
                request.style,
                request.num_images
            )

            return GenerateResponse(
                model_id=request.model_id,
                images=placeholders,
                status="completed_with_fallback"
            )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in generate_headshots: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """
    Upload image to blob storage
    Returns URL for use in train-model endpoint
    """
    try:
        # Read file
        contents = await file.read()

        # TODO: Upload to Vercel Blob or Cloud Storage
        # For now, return placeholder
        file_id = str(uuid.uuid4())
        image_url = f"https://placeholder.example.com/{file_id}/{file.filename}"

        return {
            "url": image_url,
            "filename": file.filename,
            "size": len(contents)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    print(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=True)
