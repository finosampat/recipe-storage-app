# Recipe Storage API Endpoints

## Authentication Endpoints
- POST /api/auth/register - Register new user
- POST /api/auth/login - Login user (returns JWT token)
- POST /api/auth/verify-email - Verify email address
- POST /api/auth/reset-password - Request password reset
- POST /api/auth/reset-password/confirm - Confirm password reset with token
- GET /api/auth/me - Get current user info

## Recipe Endpoints
- GET /api/recipes - List all recipes (with pagination, search, filters)
- GET /api/recipes/{id} - Get single recipe by ID
- POST /api/recipes - Create new recipe (authenticated)
- PUT /api/recipes/{id} - Update recipe (authenticated, owner only)
- DELETE /api/recipes/{id} - Delete recipe (authenticated, owner only)

## Favorites Endpoints
- GET /api/favorites - Get user's favorite recipes (authenticated)
- POST /api/favorites/{recipe_id} - Add recipe to favorites (authenticated)
- DELETE /api/favorites/{recipe_id} - Remove recipe from favorites (authenticated)

## Reviews Endpoints
- GET /api/recipes/{recipe_id}/reviews - Get reviews for a recipe
- POST /api/recipes/{recipe_id}/reviews - Add review (authenticated)
- PUT /api/reviews/{id} - Update review (authenticated, owner only)
- DELETE /api/reviews/{id} - Delete review (authenticated, owner only)

## Collections Endpoints
- GET /api/collections - Get user's collections (authenticated)
- GET /api/collections/{id} - Get single collection with recipes
- POST /api/collections - Create new collection (authenticated)
- PUT /api/collections/{id} - Update collection (authenticated, owner only)
- DELETE /api/collections/{id} - Delete collection (authenticated, owner only)
- POST /api/collections/{id}/recipes/{recipe_id} - Add recipe to collection
- DELETE /api/collections/{id}/recipes/{recipe_id} - Remove recipe from collection

## User Endpoints
- GET /api/users/me/recipes - Get current user's recipes
- GET /api/users/me/stats - Get user dashboard stats
- PUT /api/users/me - Update user profile

## Database Schema

### Users
- id: UUID (primary key)
- email: String (unique)
- password_hash: String
- name: String
- email_verified: Boolean
- created_at: DateTime
- updated_at: DateTime

### Recipes
- id: UUID (primary key)
- user_id: UUID (foreign key to Users)
- title: String
- description: String (optional)
- ingredients: JSON (array of {name, quantity, unit})
- instructions: Text (rich text)
- prep_time: Integer (minutes)
- cook_time: Integer (minutes)
- servings: Integer
- cuisine_type: String
- difficulty: Enum (easy, medium, hard)
- image_url: String (optional)
- created_at: DateTime
- updated_at: DateTime

### Favorites
- user_id: UUID (foreign key to Users)
- recipe_id: UUID (foreign key to Recipes)
- created_at: DateTime
- Primary key: (user_id, recipe_id)

### Reviews
- id: UUID (primary key)
- user_id: UUID (foreign key to Users)
- recipe_id: UUID (foreign key to Recipes)
- rating: Integer (1-5)
- comment: Text (optional)
- created_at: DateTime
- updated_at: DateTime

### Collections
- id: UUID (primary key)
- user_id: UUID (foreign key to Users)
- name: String
- description: Text (optional)
- created_at: DateTime
- updated_at: DateTime

### CollectionRecipes
- collection_id: UUID (foreign key to Collections)
- recipe_id: UUID (foreign key to Recipes)
- added_at: DateTime
- Primary key: (collection_id, recipe_id)
