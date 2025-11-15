# Recipe Storage Website

A modern, full-stack recipe storage and management application built with React, TypeScript, FastAPI, and shadcn/ui components.

## Features

### Core Features
- **Recipe Management**: Create, read, update, and delete recipes with rich details
  - Title, description, ingredients with quantities
  - Step-by-step instructions
  - Prep time, cook time, servings
  - Cuisine type and difficulty level
  - Optional recipe images

- **User Authentication**: Secure user registration and login with JWT tokens
  - Email and password authentication
  - Protected routes for authenticated users
  - Password hashing with bcrypt

- **Recipe Discovery**: Search and filter recipes
  - Search by recipe name, ingredient, or cuisine
  - Filter by difficulty level (easy, medium, hard)
  - Filter by prep time and cook time
  - Pagination for recipe listings

- **User Features**:
  - Save favorite recipes to your wishlist
  - Rate recipes (1-5 stars)
  - Write and read reviews with comments
  - Create custom recipe collections/cookbooks
  - Personal dashboard with statistics

- **Dashboard**: User dashboard showing:
  - Total recipes created
  - Total favorites saved
  - Total collections
  - Total reviews written
  - Recently added recipes

## Tech Stack

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Routing**: React Router v6
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (Button, Card, Dialog, Form, Input, Select, Textarea, Tabs, Badge, Toast, Dropdown Menu, Skeleton, Alert Dialog)
- **Icons**: Lucide React
- **Notifications**: Sonner (toast notifications)

### Backend
- **Framework**: FastAPI (Python)
- **Authentication**: JWT tokens with bcrypt password hashing
- **Validation**: Pydantic models
- **Database**: In-memory database (proof of concept - data resets on server restart)
- **CORS**: Configured for cross-origin requests

## Project Structure

```
recipe-app/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI application and API endpoints
│   │   ├── models.py        # Pydantic models for request/response
│   │   ├── database.py      # In-memory database implementation
│   │   └── auth.py          # Authentication utilities (JWT, password hashing)
│   ├── pyproject.toml       # Python dependencies
│   └── .env.example         # Example environment variables
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/          # shadcn/ui components
│   │   │   └── Navbar.tsx   # Navigation component
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx  # Authentication context
│   │   ├── lib/
│   │   │   └── api.ts       # API client for backend communication
│   │   ├── pages/
│   │   │   ├── HomePage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── RecipesPage.tsx
│   │   │   ├── RecipeDetailPage.tsx
│   │   │   ├── RecipeFormPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── FavoritesPage.tsx
│   │   │   ├── MyRecipesPage.tsx
│   │   │   └── CollectionsPage.tsx
│   │   ├── App.tsx          # Main app component with routing
│   │   └── main.tsx         # Application entry point
│   ├── package.json         # Node dependencies
│   └── .env.example         # Example environment variables
└── README.md                # This file
```

## Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Poetry (Python package manager)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
poetry install
```

3. Create a `.env` file (optional, defaults are provided):
```bash
cp .env.example .env
```

4. Start the development server:
```bash
poetry run fastapi dev app/main.py
```

The backend API will be available at `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Update the `.env` file with your backend URL:
```
VITE_API_URL=http://localhost:8000
```

5. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and receive JWT token
- `GET /api/auth/me` - Get current user information

### Recipes
- `GET /api/recipes` - Get all recipes (with search and filters)
- `GET /api/recipes/{id}` - Get a specific recipe
- `POST /api/recipes` - Create a new recipe (authenticated)
- `PUT /api/recipes/{id}` - Update a recipe (authenticated, owner only)
- `DELETE /api/recipes/{id}` - Delete a recipe (authenticated, owner only)
- `GET /api/recipes/my` - Get current user's recipes (authenticated)

### Favorites
- `GET /api/favorites` - Get user's favorite recipes (authenticated)
- `POST /api/favorites/{recipe_id}` - Add recipe to favorites (authenticated)
- `DELETE /api/favorites/{recipe_id}` - Remove recipe from favorites (authenticated)
- `GET /api/favorites/{recipe_id}/status` - Check if recipe is favorited (authenticated)

### Reviews
- `GET /api/recipes/{recipe_id}/reviews` - Get all reviews for a recipe
- `POST /api/recipes/{recipe_id}/reviews` - Create a review (authenticated)
- `PUT /api/reviews/{review_id}` - Update a review (authenticated, owner only)
- `DELETE /api/reviews/{review_id}` - Delete a review (authenticated, owner only)

### Collections
- `GET /api/collections` - Get user's collections (authenticated)
- `GET /api/collections/{id}` - Get a specific collection (authenticated)
- `POST /api/collections` - Create a new collection (authenticated)
- `PUT /api/collections/{id}` - Update a collection (authenticated, owner only)
- `DELETE /api/collections/{id}` - Delete a collection (authenticated, owner only)
- `POST /api/collections/{collection_id}/recipes/{recipe_id}` - Add recipe to collection (authenticated)
- `DELETE /api/collections/{collection_id}/recipes/{recipe_id}` - Remove recipe from collection (authenticated)

### User Stats
- `GET /api/users/me/stats` - Get user statistics (authenticated)

## Deployment

### Backend Deployment
The backend is deployed using Fly.io:
```bash
# Deploy backend (from backend directory)
fly deploy
```

### Frontend Deployment
The frontend is deployed as a static site:

1. Build the frontend:
```bash
cd frontend
npm run build
```

2. Deploy the `dist` folder to your hosting provider (Vercel, Netlify, etc.)

3. Update the `VITE_API_URL` environment variable to point to your deployed backend URL

## Important Notes

- **In-Memory Database**: This application uses an in-memory database for the proof of concept. All data will be reset when the backend server restarts. For production use, you should integrate a persistent database like PostgreSQL.

- **Environment Variables**: Never commit `.env` files to version control. Use `.env.example` as a template.

- **CORS Configuration**: The backend is configured to allow cross-origin requests. Update the CORS settings in `backend/app/main.py` for production use.

## Development Tips

- The backend auto-reloads when you make changes (using `fastapi dev`)
- The frontend auto-reloads when you make changes (using Vite)
- Use the FastAPI docs at `http://localhost:8000/docs` to test API endpoints
- Check browser console for frontend errors
- Check terminal output for backend errors

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please open an issue on GitHub.
