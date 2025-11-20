from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class GenderType(str, Enum):
    MAN = "man"
    WOMAN = "woman"
    PERSON = "person"

class ImageAnalysis(BaseModel):
    """Analysis results from Gemini Vision"""
    age: Optional[str] = None
    gender: Optional[GenderType] = None
    ethnicity: Optional[str] = None
    hair_color: Optional[str] = None
    hair_length: Optional[str] = None
    eye_color: Optional[str] = None
    facial_hair: Optional[str] = None
    glasses: Optional[str] = None
    description: str  # Detailed description for image generation

class TrainRequest(BaseModel):
    """Request to train/analyze user photos"""
    user_id: str
    model_name: str
    image_urls: List[str]  # URLs to uploaded photos
    gender_type: GenderType = GenderType.PERSON

class GenerateRequest(BaseModel):
    """Request to generate headshots"""
    model_id: str
    user_id: str
    num_images: int = 8
    style: str = "professional_business"  # business, linkedin, casual, corporate

class TrainResponse(BaseModel):
    """Response after analyzing photos"""
    model_id: str
    status: str
    analysis: ImageAnalysis
    message: str

class GenerateResponse(BaseModel):
    """Response after generating headshots"""
    model_id: str
    images: List[str]  # URLs to generated images
    status: str
