from src.routes.v1.Categories_routes import Categories_bp
from src.routes.v1.Inventories_routes import Inventories_bp
from src.routes.v1.Clients_routes import Clients_bp
from src.routes.v1.auth_routes import auth_bp  # Import the auth blueprint for authentication routes



def register_routes (app):
    app.register_blueprint(Categories_bp)
    app.register_blueprint(Inventories_bp)
    app.register_blueprint(Clients_bp)
    app.register_blueprint(auth_bp)  # Register the auth blueprint for authentication routes