import google.generativeai as genai
import base64
import httpx
from typing import List, Dict
from models import ImageAnalysis, GenderType
import os
import json

class GeminiService:
    """Service for analyzing photos using Gemini Vision API"""

    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def download_image(self, url: str) -> bytes:
        """Download image from URL"""
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content

    async def analyze_single_image(self, image_url: str) -> Dict:
        """Analyze a single image using Gemini Vision"""

        # Download image
        image_bytes = await self.download_image(image_url)

        # Prepare prompt for analysis
        prompt = """Analyze this person's photo and provide detailed characteristics:

1. Estimate their age range (e.g., "20s", "30s", "40s")
2. Gender presentation
3. Ethnicity/skin tone
4. Hair color and length
5. Eye color (if visible)
6. Facial hair (if present)
7. Glasses (if wearing)
8. Overall facial structure and distinctive features

Provide this as JSON with keys: age, gender, ethnicity, hair_color, hair_length, eye_color, facial_hair, glasses, facial_features

Focus on factual, objective observations that would help generate a consistent portrait."""

        # Analyze with Gemini
        response = self.model.generate_content([
            prompt,
            {"mime_type": "image/jpeg", "data": image_bytes}
        ])

        # Parse response (Gemini may return markdown JSON)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Fallback: extract key information from text
            return {"raw_analysis": text}

    async def analyze_multiple_images(self, image_urls: List[str], gender_type: GenderType) -> ImageAnalysis:
        """Analyze multiple photos and aggregate characteristics"""

        analyses = []
        for url in image_urls[:5]:  # Analyze up to 5 images to save API calls
            try:
                analysis = await self.analyze_single_image(url)
                analyses.append(analysis)
            except Exception as e:
                print(f"Error analyzing image {url}: {e}")
                continue

        if not analyses:
            raise ValueError("Could not analyze any images")

        # Aggregate results
        aggregated = self._aggregate_analyses(analyses, gender_type)

        # Generate detailed description for image generation
        description = self._create_generation_prompt(aggregated, gender_type)

        return ImageAnalysis(
            age=aggregated.get("age"),
            gender=gender_type,
            ethnicity=aggregated.get("ethnicity"),
            hair_color=aggregated.get("hair_color"),
            hair_length=aggregated.get("hair_length"),
            eye_color=aggregated.get("eye_color"),
            facial_hair=aggregated.get("facial_hair"),
            glasses=aggregated.get("glasses"),
            description=description
        )

    def _aggregate_analyses(self, analyses: List[Dict], gender_type: GenderType) -> Dict:
        """Aggregate multiple analyses into consensus characteristics"""

        def most_common(items: List[str]) -> str:
            """Get most common non-None value"""
            filtered = [i for i in items if i]
            if not filtered:
                return None
            return max(set(filtered), key=filtered.count)

        return {
            "age": most_common([a.get("age") for a in analyses]),
            "ethnicity": most_common([a.get("ethnicity") for a in analyses]),
            "hair_color": most_common([a.get("hair_color") for a in analyses]),
            "hair_length": most_common([a.get("hair_length") for a in analyses]),
            "eye_color": most_common([a.get("eye_color") for a in analyses]),
            "facial_hair": most_common([a.get("facial_hair") for a in analyses]),
            "glasses": most_common([a.get("glasses") for a in analyses]),
            "facial_features": "; ".join([
                a.get("facial_features", "") for a in analyses if a.get("facial_features")
            ][:2])  # Take first 2 feature descriptions
        }

    def _create_generation_prompt(self, characteristics: Dict, gender_type: GenderType) -> str:
        """Create detailed prompt for image generation"""

        parts = []

        # Gender and age
        parts.append(f"A {characteristics.get('age', 'adult')} {gender_type.value}")

        # Physical characteristics
        if characteristics.get("ethnicity"):
            parts.append(f"of {characteristics['ethnicity']} ethnicity")

        if characteristics.get("hair_color") and characteristics.get("hair_length"):
            parts.append(f"with {characteristics['hair_length']} {characteristics['hair_color']} hair")
        elif characteristics.get("hair_color"):
            parts.append(f"with {characteristics['hair_color']} hair")

        if characteristics.get("eye_color"):
            parts.append(f"{characteristics['eye_color']} eyes")

        if characteristics.get("facial_hair"):
            parts.append(f"{characteristics['facial_hair']}")

        if characteristics.get("glasses"):
            parts.append(f"wearing {characteristics['glasses']}")

        # Facial features
        if characteristics.get("facial_features"):
            parts.append(f"Distinctive features: {characteristics['facial_features']}")

        return ", ".join(parts)
