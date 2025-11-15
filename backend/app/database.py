from typing import Dict, List, Optional, Set, Tuple
from datetime import datetime
import uuid
from app.models import (
    UserInDB, User, Recipe, Review, Collection, 
    RecipeCreate, UserCreate, ReviewCreate, CollectionCreate,
    RecipeUpdate, ReviewUpdate, CollectionUpdate, DifficultyLevel
)
from app.auth import get_password_hash

users: Dict[str, UserInDB] = {}
users_by_email: Dict[str, str] = {}
recipes: Dict[str, Recipe] = {}
favorites: Dict[str, Set[str]] = {}
reviews: Dict[str, Review] = {}
recipe_reviews: Dict[str, List[str]] = {}
collections: Dict[str, Collection] = {}
collection_recipes: Dict[str, Set[str]] = {}
password_reset_tokens: Dict[str, Tuple[str, datetime]] = {}

def create_user(user_data: UserCreate) -> UserInDB:
    if user_data.email in users_by_email:
        raise ValueError("Email already registered")
    
    user_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    user = UserInDB(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        password_hash=get_password_hash(user_data.password),
        email_verified=False,
        created_at=now,
        updated_at=now
    )
    
    users[user_id] = user
    users_by_email[user_data.email] = user_id
    favorites[user_id] = set()
    
    return user

def get_user_by_email(email: str) -> Optional[UserInDB]:
    user_id = users_by_email.get(email)
    if user_id:
        return users.get(user_id)
    return None

def get_user_by_id(user_id: str) -> Optional[UserInDB]:
    return users.get(user_id)

def create_recipe(user_id: str, recipe_data: RecipeCreate) -> Recipe:
    recipe_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    recipe = Recipe(
        id=recipe_id,
        user_id=user_id,
        title=recipe_data.title,
        description=recipe_data.description,
        ingredients=recipe_data.ingredients,
        instructions=recipe_data.instructions,
        prep_time=recipe_data.prep_time,
        cook_time=recipe_data.cook_time,
        servings=recipe_data.servings,
        cuisine_type=recipe_data.cuisine_type,
        difficulty=recipe_data.difficulty,
        image_url=recipe_data.image_url,
        created_at=now,
        updated_at=now,
        average_rating=None,
        review_count=0
    )
    
    recipes[recipe_id] = recipe
    recipe_reviews[recipe_id] = []
    
    return recipe

def get_recipe(recipe_id: str) -> Optional[Recipe]:
    return recipes.get(recipe_id)

def update_recipe(recipe_id: str, recipe_data: RecipeUpdate) -> Optional[Recipe]:
    recipe = recipes.get(recipe_id)
    if not recipe:
        return None
    
    update_data = recipe_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(recipe, field, value)
    
    recipe.updated_at = datetime.utcnow()
    return recipe

def delete_recipe(recipe_id: str) -> bool:
    if recipe_id in recipes:
        del recipes[recipe_id]
        if recipe_id in recipe_reviews:
            for review_id in recipe_reviews[recipe_id]:
                if review_id in reviews:
                    del reviews[review_id]
            del recipe_reviews[recipe_id]
        
        for user_favs in favorites.values():
            user_favs.discard(recipe_id)
        
        for coll_recipes in collection_recipes.values():
            coll_recipes.discard(recipe_id)
        
        return True
    return False

def get_all_recipes(
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
    cuisine: Optional[str] = None,
    difficulty: Optional[DifficultyLevel] = None,
    max_prep_time: Optional[int] = None,
    max_cook_time: Optional[int] = None
) -> List[Recipe]:
    filtered_recipes = list(recipes.values())
    
    if search:
        search_lower = search.lower()
        filtered_recipes = [
            r for r in filtered_recipes
            if search_lower in r.title.lower() or
               search_lower in (r.description or "").lower() or
               any(search_lower in ing.name.lower() for ing in r.ingredients)
        ]
    
    if cuisine:
        filtered_recipes = [r for r in filtered_recipes if r.cuisine_type.lower() == cuisine.lower()]
    
    if difficulty:
        filtered_recipes = [r for r in filtered_recipes if r.difficulty == difficulty]
    
    if max_prep_time is not None:
        filtered_recipes = [r for r in filtered_recipes if r.prep_time <= max_prep_time]
    
    if max_cook_time is not None:
        filtered_recipes = [r for r in filtered_recipes if r.cook_time <= max_cook_time]
    
    filtered_recipes.sort(key=lambda x: x.created_at, reverse=True)
    
    return filtered_recipes[skip:skip + limit]

def get_user_recipes(user_id: str) -> List[Recipe]:
    user_recipes = [r for r in recipes.values() if r.user_id == user_id]
    user_recipes.sort(key=lambda x: x.created_at, reverse=True)
    return user_recipes

def add_favorite(user_id: str, recipe_id: str) -> bool:
    if recipe_id not in recipes:
        return False
    
    if user_id not in favorites:
        favorites[user_id] = set()
    
    favorites[user_id].add(recipe_id)
    return True

def remove_favorite(user_id: str, recipe_id: str) -> bool:
    if user_id in favorites:
        favorites[user_id].discard(recipe_id)
        return True
    return False

def get_user_favorites(user_id: str) -> List[Recipe]:
    if user_id not in favorites:
        return []
    
    favorite_recipes = [recipes[rid] for rid in favorites[user_id] if rid in recipes]
    favorite_recipes.sort(key=lambda x: x.created_at, reverse=True)
    return favorite_recipes

def is_favorite(user_id: str, recipe_id: str) -> bool:
    return user_id in favorites and recipe_id in favorites[user_id]

def create_review(user_id: str, recipe_id: str, review_data: ReviewCreate) -> Optional[Review]:
    if recipe_id not in recipes:
        return None
    
    review_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    review = Review(
        id=review_id,
        user_id=user_id,
        recipe_id=recipe_id,
        rating=review_data.rating,
        comment=review_data.comment,
        created_at=now,
        updated_at=now
    )
    
    reviews[review_id] = review
    
    if recipe_id not in recipe_reviews:
        recipe_reviews[recipe_id] = []
    recipe_reviews[recipe_id].append(review_id)
    
    update_recipe_rating(recipe_id)
    
    return review

def update_review(review_id: str, review_data: ReviewUpdate) -> Optional[Review]:
    review = reviews.get(review_id)
    if not review:
        return None
    
    update_data = review_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)
    
    review.updated_at = datetime.utcnow()
    
    update_recipe_rating(review.recipe_id)
    
    return review

def delete_review(review_id: str) -> bool:
    review = reviews.get(review_id)
    if not review:
        return False
    
    recipe_id = review.recipe_id
    
    del reviews[review_id]
    
    if recipe_id in recipe_reviews:
        recipe_reviews[recipe_id] = [rid for rid in recipe_reviews[recipe_id] if rid != review_id]
    
    update_recipe_rating(recipe_id)
    
    return True

def get_recipe_reviews(recipe_id: str) -> List[Review]:
    if recipe_id not in recipe_reviews:
        return []
    
    recipe_review_list = [reviews[rid] for rid in recipe_reviews[recipe_id] if rid in reviews]
    recipe_review_list.sort(key=lambda x: x.created_at, reverse=True)
    return recipe_review_list

def update_recipe_rating(recipe_id: str):
    recipe = recipes.get(recipe_id)
    if not recipe:
        return
    
    recipe_review_list = get_recipe_reviews(recipe_id)
    
    if recipe_review_list:
        total_rating = sum(r.rating for r in recipe_review_list)
        recipe.average_rating = total_rating / len(recipe_review_list)
        recipe.review_count = len(recipe_review_list)
    else:
        recipe.average_rating = None
        recipe.review_count = 0

def create_collection(user_id: str, collection_data: CollectionCreate) -> Collection:
    collection_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    collection = Collection(
        id=collection_id,
        user_id=user_id,
        name=collection_data.name,
        description=collection_data.description,
        created_at=now,
        updated_at=now,
        recipe_count=0
    )
    
    collections[collection_id] = collection
    collection_recipes[collection_id] = set()
    
    return collection

def get_collection(collection_id: str) -> Optional[Collection]:
    return collections.get(collection_id)

def update_collection(collection_id: str, collection_data: CollectionUpdate) -> Optional[Collection]:
    collection = collections.get(collection_id)
    if not collection:
        return None
    
    update_data = collection_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(collection, field, value)
    
    collection.updated_at = datetime.utcnow()
    return collection

def delete_collection(collection_id: str) -> bool:
    if collection_id in collections:
        del collections[collection_id]
        if collection_id in collection_recipes:
            del collection_recipes[collection_id]
        return True
    return False

def get_user_collections(user_id: str) -> List[Collection]:
    user_collections = [c for c in collections.values() if c.user_id == user_id]
    user_collections.sort(key=lambda x: x.created_at, reverse=True)
    return user_collections

def add_recipe_to_collection(collection_id: str, recipe_id: str) -> bool:
    if collection_id not in collections or recipe_id not in recipes:
        return False
    
    if collection_id not in collection_recipes:
        collection_recipes[collection_id] = set()
    
    collection_recipes[collection_id].add(recipe_id)
    collections[collection_id].recipe_count = len(collection_recipes[collection_id])
    
    return True

def remove_recipe_from_collection(collection_id: str, recipe_id: str) -> bool:
    if collection_id in collection_recipes:
        collection_recipes[collection_id].discard(recipe_id)
        collections[collection_id].recipe_count = len(collection_recipes[collection_id])
        return True
    return False

def get_collection_recipes(collection_id: str) -> List[Recipe]:
    if collection_id not in collection_recipes:
        return []
    
    coll_recipes = [recipes[rid] for rid in collection_recipes[collection_id] if rid in recipes]
    coll_recipes.sort(key=lambda x: x.created_at, reverse=True)
    return coll_recipes

def get_user_stats(user_id: str) -> dict:
    total_recipes = len([r for r in recipes.values() if r.user_id == user_id])
    total_favorites = len(favorites.get(user_id, set()))
    total_collections = len([c for c in collections.values() if c.user_id == user_id])
    total_reviews = len([r for r in reviews.values() if r.user_id == user_id])
    
    return {
        "total_recipes": total_recipes,
        "total_favorites": total_favorites,
        "total_collections": total_collections,
        "total_reviews": total_reviews
    }

def create_password_reset_token(email: str) -> str:
    token = str(uuid.uuid4())
    password_reset_tokens[token] = (email, datetime.utcnow())
    return token

def verify_password_reset_token(token: str) -> Optional[str]:
    if token not in password_reset_tokens:
        return None
    
    email, created_at = password_reset_tokens[token]
    
    if (datetime.utcnow() - created_at).total_seconds() > 3600:
        del password_reset_tokens[token]
        return None
    
    return email

def reset_password(email: str, new_password: str) -> bool:
    user = get_user_by_email(email)
    if not user:
        return False
    
    user.password_hash = get_password_hash(new_password)
    user.updated_at = datetime.utcnow()
    
    return True
