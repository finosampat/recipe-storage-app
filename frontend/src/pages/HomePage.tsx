import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Card, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { ChefHat, BookOpen, Heart, Search, Star, Users } from 'lucide-react';

export function HomePage() {
  return (
    <div className="min-h-screen">
      <section className="container mx-auto px-4 py-20 text-center">
        <div className="max-w-3xl mx-auto">
          <ChefHat className="h-16 w-16 mx-auto mb-6 text-primary" />
          <h1 className="text-5xl font-bold mb-6">
            Your Personal Recipe Collection
          </h1>
          <p className="text-xl text-muted-foreground mb-8">
            Discover, create, and share delicious recipes with our community.
            Organize your favorites and never lose a recipe again.
          </p>
          <div className="flex gap-4 justify-center">
            <Link to="/register">
              <Button size="lg">Get Started</Button>
            </Link>
            <Link to="/recipes">
              <Button size="lg" variant="outline">Browse Recipes</Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="bg-muted py-16">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-12">Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <Card>
              <CardHeader>
                <BookOpen className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Create & Share</CardTitle>
                <CardDescription>
                  Create your own recipes and share them with the community
                </CardDescription>
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <Search className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Smart Search</CardTitle>
                <CardDescription>
                  Find recipes by ingredients, cuisine, difficulty, and more
                </CardDescription>
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <Heart className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Save Favorites</CardTitle>
                <CardDescription>
                  Keep track of your favorite recipes in one place
                </CardDescription>
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <Star className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Rate & Review</CardTitle>
                <CardDescription>
                  Share your experience and help others find great recipes
                </CardDescription>
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <Users className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Collections</CardTitle>
                <CardDescription>
                  Organize recipes into custom collections and cookbooks
                </CardDescription>
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <ChefHat className="h-8 w-8 mb-2 text-primary" />
                <CardTitle>Community</CardTitle>
                <CardDescription>
                  Join a community of food lovers and home cooks
                </CardDescription>
              </CardHeader>
            </Card>
          </div>
        </div>
      </section>

      <section className="container mx-auto px-4 py-16 text-center">
        <h2 className="text-3xl font-bold mb-6">Ready to get started?</h2>
        <p className="text-xl text-muted-foreground mb-8">
          Join thousands of home cooks sharing their favorite recipes
        </p>
        <Link to="/register">
          <Button size="lg">Create Free Account</Button>
        </Link>
      </section>
    </div>
  );
}
