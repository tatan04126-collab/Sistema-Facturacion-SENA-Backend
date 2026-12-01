from flask import Flask
from src.models import Base,engine


from src.routes import register_routes

app = Flask (__name__)

register_routes(app)

app.config['JWT_SECRET_KEY'] = 'your_secret_key'  # Change this to a secure secret key in production

Base.metadata.create_all(engine)



@app.route('/')
def health():
    return {
        'success': True,
        'message': 'API is running'
    }



if __name__ == '__main__':
    app.run(debug=True)