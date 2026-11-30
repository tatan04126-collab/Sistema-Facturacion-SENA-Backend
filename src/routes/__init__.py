from src.routes.v1.Categories_routes import Categories_bp
from src.routes.v1.Inventories_routes import Inventories_bp
from src.routes.v1.Clients_routes import Clients_bp
from src.routes.v1.auth_routes import auth_bp  # Import the auth blueprint for authentication routes
from src.routes.v1.Users_routes import users_bp  # Import the users blueprint for user management routes
##from src.routes.v1.Invoice_routes import invoice_bp
##from src.routes.v1.InvoiceDetail_routes import invoice_detail_bp



def register_routes (app):
    app.register_blueprint(Categories_bp)
    app.register_blueprint(Inventories_bp)
    app.register_blueprint(Clients_bp)
    app.register_blueprint(auth_bp)  # Register the auth blueprint for authentication routes
    app.register_blueprint(users_bp)  # Register the users blueprint for user management routes
    ##app.register_blueprint(invoice_bp)
    ##app.register_blueprint(invoice_detail_bp)