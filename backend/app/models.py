from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid

class DifficultyLevel(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class Ingredient(BaseModel):
    name: str
    quantity: str
    unit: str

class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: str
    email_verified: bool = False
    created_at: datetime
    updated_at: datetime

class UserInDB(User):
    password_hash: str

class Token(BaseModel):
    access_token: str
    token_type: str

class RecipeBase(BaseModel):
    title: str
    description: Optional[str] = None
    ingredients: List[Ingredient]
    instructions: str
    prep_time: int
    cook_time: int
    servings: int
    cuisine_type: str
    difficulty: DifficultyLevel
    image_url: Optional[str] = None

class RecipeCreate(RecipeBase):
    pass

class RecipeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    ingredients: Optional[List[Ingredient]] = None
    instructions: Optional[str] = None
    prep_time: Optional[int] = None
    cook_time: Optional[int] = None
    servings: Optional[int] = None
    cuisine_type: Optional[str] = None
    difficulty: Optional[DifficultyLevel] = None
    image_url: Optional[str] = None

class Recipe(RecipeBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    average_rating: Optional[float] = None
    review_count: int = 0

class RecipeWithUser(Recipe):
    user_name: str

class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None

class Review(ReviewBase):
    id: str
    user_id: str
    recipe_id: str
    created_at: datetime
    updated_at: datetime

class ReviewWithUser(Review):
    user_name: str

class CollectionBase(BaseModel):
    name: str
    description: Optional[str] = None

class CollectionCreate(CollectionBase):
    pass

class CollectionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class Collection(CollectionBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    recipe_count: int = 0

class CollectionWithRecipes(Collection):
    recipes: List[Recipe] = []

class UserStats(BaseModel):
    total_recipes: int
    total_favorites: int
    total_collections: int
    total_reviews: int

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str
