/**
 * API Client for Python Backend
 * Replaces direct ASTRIA API calls with Python backend endpoints
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface TrainModelRequest {
  user_id: string;
  model_name: string;
  image_urls: string[];
  gender_type: 'man' | 'woman' | 'person';
}

export interface TrainModelResponse {
  model_id: string;
  status: string;
  analysis: {
    age?: string;
    gender?: string;
    ethnicity?: string;
    hair_color?: string;
    hair_length?: string;
    eye_color?: string;
    facial_hair?: string;
    glasses?: string;
    description: string;
  };
  message: string;
}

export interface GenerateHeadshotsRequest {
  model_id: string;
  user_id: string;
  num_images?: number;
  style?: 'professional_business' | 'linkedin' | 'casual' | 'corporate';
}

export interface GenerateHeadshotsResponse {
  model_id: string;
  images: string[];
  status: string;
}

export class APIClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  /**
   * Train model (analyze photos with Gemini)
   */
  async trainModel(request: TrainModelRequest): Promise<TrainModelResponse> {
    const response = await fetch(`${this.baseUrl}/api/train-model`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to train model');
    }

    return response.json();
  }

  /**
   * Generate headshots using Imagen 3
   */
  async generateHeadshots(request: GenerateHeadshotsRequest): Promise<GenerateHeadshotsResponse> {
    const response = await fetch(`${this.baseUrl}/api/generate-headshots`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to generate headshots');
    }

    return response.json();
  }

  /**
   * Upload image to blob storage
   */
  async uploadImage(file: File): Promise<{ url: string; filename: string }> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${this.baseUrl}/api/upload-image`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload image');
    }

    return response.json();
  }

  /**
   * Health check
   */
  async healthCheck(): Promise<{ status: string; services: Record<string, string> }> {
    const response = await fetch(`${this.baseUrl}/health`);

    if (!response.ok) {
      throw new Error('Backend unhealthy');
    }

    return response.json();
  }
}

// Export singleton instance
export const apiClient = new APIClient();
