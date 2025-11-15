const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface User {
  id: string;
  email: string;
  name: string;
  email_verified: boolean;
  created_at: string;
  updated_at: string;
}

export interface Ingredient {
  name: string;
  quantity: string;
  unit: string;
}

export interface Recipe {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  ingredients: Ingredient[];
  instructions: string;
  prep_time: number;
  cook_time: number;
  servings: number;
  cuisine_type: string;
  difficulty: 'easy' | 'medium' | 'hard';
  image_url?: string;
  created_at: string;
  updated_at: string;
  average_rating?: number;
  review_count: number;
  user_name?: string;
}

export interface Review {
  id: string;
  user_id: string;
  recipe_id: string;
  rating: number;
  comment?: string;
  created_at: string;
  updated_at: string;
  user_name?: string;
}

export interface Collection {
  id: string;
  user_id: string;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
  recipe_count: number;
  recipes?: Recipe[];
}

export interface UserStats {
  total_recipes: number;
  total_favorites: number;
  total_collections: number;
  total_reviews: number;
}

class ApiClient {
  private token: string | null = null;

  constructor() {
    this.token = localStorage.getItem('token');
  }

  setToken(token: string | null) {
    this.token = token;
    if (token) {
      localStorage.setItem('token', token);
    } else {
      localStorage.removeItem('token');
    }
  }

  getToken() {
    return this.token;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }));
      throw new Error(error.detail || 'An error occurred');
    }

    if (response.status === 204) {
      return {} as T;
    }

    return response.json();
  }

  async register(email: string, name: string, password: string): Promise<User> {
    return this.request<User>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, name, password }),
    });
  }

  async login(email: string, password: string): Promise<{ access_token: string; token_type: string }> {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const response = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Login failed' }));
      throw new Error(error.detail || 'Login failed');
    }

    return response.json();
  }

  async getCurrentUser(): Promise<User> {
    return this.request<User>('/api/auth/me');
  }

  async getRecipes(params?: {
    skip?: number;
    limit?: number;
    search?: string;
    cuisine?: string;
    difficulty?: string;
    max_prep_time?: number;
    max_cook_time?: number;
  }): Promise<Recipe[]> {
    const queryParams = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          queryParams.append(key, value.toString());
        }
      });
    }
    const query = queryParams.toString();
    return this.request<Recipe[]>(`/api/recipes${query ? `?${query}` : ''}`);
  }

  async getRecipe(id: string): Promise<Recipe> {
    return this.request<Recipe>(`/api/recipes/${id}`);
  }

  async createRecipe(recipe: Omit<Recipe, 'id' | 'user_id' | 'created_at' | 'updated_at' | 'average_rating' | 'review_count'>): Promise<Recipe> {
    return this.request<Recipe>('/api/recipes', {
      method: 'POST',
      body: JSON.stringify(recipe),
    });
  }

  async updateRecipe(id: string, recipe: Partial<Omit<Recipe, 'id' | 'user_id' | 'created_at' | 'updated_at'>>): Promise<Recipe> {
    return this.request<Recipe>(`/api/recipes/${id}`, {
      method: 'PUT',
      body: JSON.stringify(recipe),
    });
  }

  async deleteRecipe(id: string): Promise<void> {
    return this.request<void>(`/api/recipes/${id}`, {
      method: 'DELETE',
    });
  }

  async getFavorites(): Promise<Recipe[]> {
    return this.request<Recipe[]>('/api/favorites');
  }

  async addFavorite(recipeId: string): Promise<void> {
    return this.request<void>(`/api/favorites/${recipeId}`, {
      method: 'POST',
    });
  }

  async removeFavorite(recipeId: string): Promise<void> {
    return this.request<void>(`/api/favorites/${recipeId}`, {
      method: 'DELETE',
    });
  }

  async checkFavoriteStatus(recipeId: string): Promise<{ is_favorite: boolean }> {
    return this.request<{ is_favorite: boolean }>(`/api/favorites/${recipeId}/status`);
  }

  async getReviews(recipeId: string): Promise<Review[]> {
    return this.request<Review[]>(`/api/recipes/${recipeId}/reviews`);
  }

  async createReview(recipeId: string, rating: number, comment?: string): Promise<Review> {
    return this.request<Review>(`/api/recipes/${recipeId}/reviews`, {
      method: 'POST',
      body: JSON.stringify({ rating, comment }),
    });
  }

  async updateReview(reviewId: string, rating?: number, comment?: string): Promise<Review> {
    return this.request<Review>(`/api/reviews/${reviewId}`, {
      method: 'PUT',
      body: JSON.stringify({ rating, comment }),
    });
  }

  async deleteReview(reviewId: string): Promise<void> {
    return this.request<void>(`/api/reviews/${reviewId}`, {
      method: 'DELETE',
    });
  }

  async getCollections(): Promise<Collection[]> {
    return this.request<Collection[]>('/api/collections');
  }

  async getCollection(id: string): Promise<Collection> {
    return this.request<Collection>(`/api/collections/${id}`);
  }

  async createCollection(name: string, description?: string): Promise<Collection> {
    return this.request<Collection>('/api/collections', {
      method: 'POST',
      body: JSON.stringify({ name, description }),
    });
  }

  async updateCollection(id: string, name?: string, description?: string): Promise<Collection> {
    return this.request<Collection>(`/api/collections/${id}`, {
      method: 'PUT',
      body: JSON.stringify({ name, description }),
    });
  }

  async deleteCollection(id: string): Promise<void> {
    return this.request<void>(`/api/collections/${id}`, {
      method: 'DELETE',
    });
  }

  async addRecipeToCollection(collectionId: string, recipeId: string): Promise<void> {
    return this.request<void>(`/api/collections/${collectionId}/recipes/${recipeId}`, {
      method: 'POST',
    });
  }

  async removeRecipeFromCollection(collectionId: string, recipeId: string): Promise<void> {
    return this.request<void>(`/api/collections/${collectionId}/recipes/${recipeId}`, {
      method: 'DELETE',
    });
  }

  async getMyRecipes(): Promise<Recipe[]> {
    return this.request<Recipe[]>('/api/users/me/recipes');
  }

  async getMyStats(): Promise<UserStats> {
    return this.request<UserStats>('/api/users/me/stats');
  }
}

export const api = new ApiClient();
