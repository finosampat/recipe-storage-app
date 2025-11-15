from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from typing import List, Optional
from datetime import timedelta

from app.models import (
    User, UserCreate, UserLogin, Token, Recipe, RecipeCreate, RecipeUpdate,
    Review, ReviewCreate, ReviewUpdate, ReviewWithUser,
    Collection, CollectionCreate, CollectionUpdate, CollectionWithRecipes,
    UserStats, PasswordResetRequest, PasswordResetConfirm, DifficultyLevel,
    RecipeWithUser
)
from app.auth import (
    create_access_token, get_current_user, verify_password,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.database import (
    create_user, get_user_by_email, get_user_by_id,
    create_recipe, get_recipe, update_recipe, delete_recipe, get_all_recipes, get_user_recipes,
    add_favorite, remove_favorite, get_user_favorites, is_favorite,
    create_review, update_review, delete_review, get_recipe_reviews,
    create_collection, get_collection, update_collection, delete_collection,
    get_user_collections, add_recipe_to_collection, remove_recipe_from_collection,
    get_collection_recipes, get_user_stats,
    create_password_reset_token, verify_password_reset_token, reset_password,
    users, recipes as all_recipes
)

app = FastAPI(title="Recipe Storage API")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/api/auth/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    try:
        user = create_user(user_data)
        return User(
            id=user.id,
            email=user.email,
            name=user.name,
            email_verified=user.email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.post("/api/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=User)
async def get_me(current_user = Depends(get_current_user)):
    return User(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        email_verified=current_user.email_verified,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

@app.post("/api/auth/reset-password")
async def request_password_reset(data: PasswordResetRequest):
    user = get_user_by_email(data.email)
    if user:
        token = create_password_reset_token(data.email)
        return {"message": "Password reset email sent", "token": token}
    return {"message": "If the email exists, a reset link has been sent"}

@app.post("/api/auth/reset-password/confirm")
async def confirm_password_reset(data: PasswordResetConfirm):
    email = verify_password_reset_token(data.token)
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")
    
    if reset_password(email, data.new_password):
        return {"message": "Password reset successful"}
    
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to reset password")

@app.get("/api/recipes", response_model=List[RecipeWithUser])
async def list_recipes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    cuisine: Optional[str] = None,
    difficulty: Optional[DifficultyLevel] = None,
    max_prep_time: Optional[int] = None,
    max_cook_time: Optional[int] = None
):
    recipes = get_all_recipes(skip, limit, search, cuisine, difficulty, max_prep_time, max_cook_time)
    
    recipes_with_user = []
    for recipe in recipes:
        user = get_user_by_id(recipe.user_id)
        recipes_with_user.append(
            RecipeWithUser(
                **recipe.model_dump(),
                user_name=user.name if user else "Unknown"
            )
        )
    
    return recipes_with_user

@app.get("/api/recipes/{recipe_id}", response_model=RecipeWithUser)
async def get_recipe_by_id(recipe_id: str):
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    
    user = get_user_by_id(recipe.user_id)
    return RecipeWithUser(
        **recipe.model_dump(),
        user_name=user.name if user else "Unknown"
    )

@app.post("/api/recipes", response_model=Recipe, status_code=status.HTTP_201_CREATED)
async def create_new_recipe(recipe_data: RecipeCreate, current_user = Depends(get_current_user)):
    recipe = create_recipe(current_user.id, recipe_data)
    return recipe

@app.put("/api/recipes/{recipe_id}", response_model=Recipe)
async def update_recipe_by_id(recipe_id: str, recipe_data: RecipeUpdate, current_user = Depends(get_current_user)):
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    
    if recipe.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this recipe")
    
    updated_recipe = update_recipe(recipe_id, recipe_data)
    return updated_recipe

@app.delete("/api/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipe_by_id(recipe_id: str, current_user = Depends(get_current_user)):
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    
    if recipe.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this recipe")
    
    delete_recipe(recipe_id)
    return None

@app.get("/api/favorites", response_model=List[RecipeWithUser])
async def get_favorites(current_user = Depends(get_current_user)):
    favorites = get_user_favorites(current_user.id)
    
    favorites_with_user = []
    for recipe in favorites:
        user = get_user_by_id(recipe.user_id)
        favorites_with_user.append(
            RecipeWithUser(
                **recipe.model_dump(),
                user_name=user.name if user else "Unknown"
            )
        )
    
    return favorites_with_user

@app.post("/api/favorites/{recipe_id}", status_code=status.HTTP_201_CREATED)
async def add_to_favorites(recipe_id: str, current_user = Depends(get_current_user)):
    if not add_favorite(current_user.id, recipe_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return {"message": "Recipe added to favorites"}

@app.delete("/api/favorites/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_favorites(recipe_id: str, current_user = Depends(get_current_user)):
    remove_favorite(current_user.id, recipe_id)
    return None

@app.get("/api/favorites/{recipe_id}/status")
async def check_favorite_status(recipe_id: str, current_user = Depends(get_current_user)):
    return {"is_favorite": is_favorite(current_user.id, recipe_id)}

@app.get("/api/recipes/{recipe_id}/reviews", response_model=List[ReviewWithUser])
async def get_reviews_for_recipe(recipe_id: str):
    if not get_recipe(recipe_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    
    reviews = get_recipe_reviews(recipe_id)
    
    reviews_with_user = []
    for review in reviews:
        user = get_user_by_id(review.user_id)
        reviews_with_user.append(
            ReviewWithUser(
                **review.model_dump(),
                user_name=user.name if user else "Unknown"
            )
        )
    
    return reviews_with_user

@app.post("/api/recipes/{recipe_id}/reviews", response_model=Review, status_code=status.HTTP_201_CREATED)
async def create_review_for_recipe(recipe_id: str, review_data: ReviewCreate, current_user = Depends(get_current_user)):
    review = create_review(current_user.id, recipe_id, review_data)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return review

@app.put("/api/reviews/{review_id}", response_model=Review)
async def update_review_by_id(review_id: str, review_data: ReviewUpdate, current_user = Depends(get_current_user)):
    from app.database import reviews
    review = reviews.get(review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    
    if review.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this review")
    
    updated_review = update_review(review_id, review_data)
    return updated_review

@app.delete("/api/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review_by_id(review_id: str, current_user = Depends(get_current_user)):
    from app.database import reviews
    review = reviews.get(review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    
    if review.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this review")
    
    delete_review(review_id)
    return None

@app.get("/api/collections", response_model=List[Collection])
async def get_collections(current_user = Depends(get_current_user)):
    return get_user_collections(current_user.id)

@app.get("/api/collections/{collection_id}", response_model=CollectionWithRecipes)
async def get_collection_by_id(collection_id: str, current_user = Depends(get_current_user)):
    collection = get_collection(collection_id)
    if not collection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    
    if collection.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this collection")
    
    recipes = get_collection_recipes(collection_id)
    return CollectionWithRecipes(
        **collection.model_dump(),
        recipes=recipes
    )

@app.post("/api/collections", response_model=Collection, status_code=status.HTTP_201_CREATED)
async def create_new_collection(collection_data: CollectionCreate, current_user = Depends(get_current_user)):
    collection = create_collection(current_user.id, collection_data)
    return collection

@app.put("/api/collections/{collection_id}", response_model=Collection)
async def update_collection_by_id(collection_id: str, collection_data: CollectionUpdate, current_user = Depends(get_current_user)):
    collection = get_collection(collection_id)
    if not collection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    
    if collection.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this collection")
    
    updated_collection = update_collection(collection_id, collection_data)
    return updated_collection

@app.delete("/api/collections/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collection_by_id(collection_id: str, current_user = Depends(get_current_user)):
    collection = get_collection(collection_id)
    if not collection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    
    if collection.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this collection")
    
    delete_collection(collection_id)
    return None

@app.post("/api/collections/{collection_id}/recipes/{recipe_id}", status_code=status.HTTP_201_CREATED)
async def add_recipe_to_collection_endpoint(collection_id: str, recipe_id: str, current_user = Depends(get_current_user)):
    collection = get_collection(collection_id)
    if not collection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    
    if collection.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this collection")
    
    if not add_recipe_to_collection(collection_id, recipe_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    
    return {"message": "Recipe added to collection"}

@app.delete("/api/collections/{collection_id}/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_recipe_from_collection_endpoint(collection_id: str, recipe_id: str, current_user = Depends(get_current_user)):
    collection = get_collection(collection_id)
    if not collection:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found")
    
    if collection.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this collection")
    
    remove_recipe_from_collection(collection_id, recipe_id)
    return None

@app.get("/api/users/me/recipes", response_model=List[Recipe])
async def get_my_recipes(current_user = Depends(get_current_user)):
    return get_user_recipes(current_user.id)

@app.get("/api/users/me/stats", response_model=UserStats)
async def get_my_stats(current_user = Depends(get_current_user)):
    stats = get_user_stats(current_user.id)
    return UserStats(**stats)
