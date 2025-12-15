from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
api = Api(app)


class UserModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(80), unique=True, nullable=False)

    def __repr__(self):
        return f'{self.name} - {self.email}'

user_args = reqparse.RequestParser()
user_args.add_argument("name", type=str, help="Name of the user cannot be blank", required=True)
user_args.add_argument("email", type=str, help="Email of the user cannot be blank", required=True)


user_fields = {
    'id': fields.Integer,
    'name': fields.String,
    'email': fields.String
}

@app.route('/')
def index():
    return "Hello, World!"

class Users(Resource):
    @marshal_with(user_fields)
    def get(self):
        users = UserModel.query.all()
        return users
    
    @marshal_with(user_fields)
    def post(self):
        args = user_args.parse_args()
        user = UserModel(name=args['name'], email=args['email'])
        db.session.add(user)
        db.session.commit()
        users = UserModel.query.all()
        return users, 201

class User(Resource):
    @marshal_with(user_fields)
    def get(self, id):
        user = UserModel.query.filter_by(id=id).first()
        if not user:
            abort(404, message="User not found.")
        return user
    
    @marshal_with(user_fields)
    def patch(self, id):
        args = user_args.parse_args()
        user = UserModel.query.filter_by(id=id).first()
        if not user:
            abort(404, message="User not found.")
        user.name = args['name']
        user.email = args['email']
        db.session.commit()
        return user

    @marshal_with(user_fields)
    def delete(self, id):
        user = UserModel.query.filter_by(id=id).first()
        if not user:
            abort(404, message="User not found.")
        db.session.delete(user)
        db.session.commit()
        users = UserModel.query.all()
        return users


api.add_resource(Users, "/api/users")
api.add_resource(User, "/api/users/<int:id>")


if __name__ == "__main__":
    app.run(debug=True)