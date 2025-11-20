from google.cloud import aiplatform
from google.cloud.aiplatform.gapic.schema import predict
from typing import List
import base64
import os

class ImagenService:
    """Service for generating images using Google's Imagen 3"""

    def __init__(self):
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

        if not project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT environment variable not set")

        aiplatform.init(project=project_id, location=location)
        self.endpoint = f"projects/{project_id}/locations/{location}/publishers/google/models/imagen-3.0-generate-001"

    async def generate_headshots(
        self,
        person_description: str,
        style: str = "professional_business",
        num_images: int = 8
    ) -> List[bytes]:
        """Generate professional headshots using Imagen 3"""

        # Create style-specific prompts
        style_prompts = {
            "professional_business": "wearing a professional business suit, neutral background, studio lighting, high-quality corporate headshot",
            "linkedin": "professional LinkedIn profile photo, business casual attire, office background, natural lighting",
            "casual": "casual professional attire, relaxed pose, modern office setting",
            "corporate": "formal corporate attire, executive portrait, professional studio setting"
        }

        style_suffix = style_prompts.get(style, style_prompts["professional_business"])

        # Full prompt combining person description and style
        full_prompt = f"Professional headshot photograph: {person_description}, {style_suffix}. Photorealistic, high quality, sharp focus, professional photography."

        # Negative prompt to avoid common issues
        negative_prompt = "cartoon, anime, illustration, painting, drawing, low quality, blurry, distorted, multiple people, text, watermark"

        generated_images = []

        # Generate images (Imagen 3 generates 1 at a time)
        for i in range(num_images):
            try:
                # Note: This is a simplified example. Actual Imagen API may differ
                # You may need to use Vertex AI SDK or REST API
                client = aiplatform.gapic.PredictionServiceClient(
                    client_options={"api_endpoint": f"{os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')}-aiplatform.googleapis.com"}
                )

                instance = {
                    "prompt": full_prompt,
                    "negative_prompt": negative_prompt,
                    "number_of_images": 1,
                    "guidance_scale": 7.5,
                    "seed": i,  # Different seed for variety
                }

                instances = [instance]
                response = client.predict(endpoint=self.endpoint, instances=instances)

                # Extract generated image from response
                for prediction in response.predictions:
                    image_bytes = base64.b64decode(prediction["bytesBase64Encoded"])
                    generated_images.append(image_bytes)

            except Exception as e:
                print(f"Error generating image {i+1}: {e}")
                continue

        return generated_images

    async def generate_headshots_fallback(
        self,
        person_description: str,
        style: str = "professional_business",
        num_images: int = 8
    ) -> List[str]:
        """
        Fallback method returning placeholder info if Imagen is not available
        In production, you could integrate with:
        - Stable Diffusion via Replicate
        - DALL-E 3 via OpenAI
        - Midjourney API
        """
        return [
            f"Generated headshot {i+1} for: {person_description}, style: {style}"
            for i in range(num_images)
        ]
