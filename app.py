from __future__ import annotations
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy import DateTime, Float, ForeignKey, Table, Column, String, Integer, select
from marshmallow import ValidationError
from typing import List, Optional

# Initialize Flask app
app = Flask(__name__)

# MySQL database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:newpassword@localhost/flask_api_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Creating our Base Model
class Base(DeclarativeBase):
    pass

# Initialize SQLAlchemy and Marshmallow
db = SQLAlchemy(model_class=Base)
db.init_app(app)
ma = Marshmallow(app)


# Models
class User(Base):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    address: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(100), unique=True)

    # make the relationship from the User side too
    orders: Mapped[List["Order"]] = relationship("Order", back_populates="user")                        

class Order(Base):
    __tablename__ = "order"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_date: Mapped[DateTime] = mapped_column(DateTime, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)

    # optional but slay: create the relationship to User model
    user: Mapped["User"] = relationship("User", back_populates="orders")

class Product(Base):
    __tablename__ = "product"
    id: Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(30), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)

# Association Table
order_product  = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("order.id"), primary_key=True),
    Column("product_id", ForeignKey("product.id"), primary_key=True)
)

#========= Schemas ==========
# User Schema
class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        
# Order Schema
class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order

# Product Schema
class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
            
# Initialize Schemas
user_schema = UserSchema()
users_schema = UserSchema(many=True) 
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
product_schema = ProductSchema()
product_schema = ProductSchema(many=True)

#	GET /users: Retrieve all users
@app.route('/users/<int:id>', methods=['GET'])
def get_user(id):
    user = db.session.get(User, id)
    return user_schema.jsonify(user), 200

#  GET /users/<id>: Retrieve a user by ID
@app.route('/users', methods=['GET'])
def get_users():
    query = select(User)
    users = db.session.execute(query).scalars().all()

    return users_schema.jsonify(users), 200

#  POST /users: Create a new user
@app.route('/users', methods=['POST'])
def create_user():
    try:
        user_data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    new_user = User(name=user_data['name'], email=user_data['email'], address=user_data['address'])
    db.session.add(new_user)
    db.session.commit()

    return user_schema.jsonify(new_user), 201

#	PUT /users/<id>: Update a user by ID
@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    try:
        user_data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    user.name = user_data['name']
    user.address = user_data['address']
    user.email = user_data['email']

    db.session.commit()
    return user_schema.jsonify(user), 200

#   DELETE /users/<id>: Delete a user by ID
@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"succefully deleted user {id}"}), 200



# Product endpoints

#	GET /users: Retrieve all users
@app.route('/products/<int:id>', methods=['GET'])
def get_product(id):
    product = db.session.get(Product, id)
    return product_schema.jsonify(Product), 200

#  GET /users/<id>: Retrieve a user by ID
@app.route('/products', methods=['GET'])
def get_products():
    query = select(Product)
    products = db.session.execute(query).scalars().all()

    return product_schema.jsonify(products), 200

# #  POST /users: Create a new user
# @app.route('/users', methods=['POST'])
# def create_user():
#     try:
#         user_data = user_schema.load(request.json)
#     except ValidationError as e:
#         return jsonify(e.messages), 400
    
#     new_user = User(name=user_data['name'], email=user_data['email'], address=user_data['address'])
#     db.session.add(new_user)
#     db.session.commit()

#     return user_schema.jsonify(new_user), 201

# #	PUT /users/<id>: Update a user by ID
# @app.route('/users/<int:id>', methods=['PUT'])
# def update_user(id):
#     user = db.session.get(User, id)

#     if not user:
#         return jsonify({"message": "Invalid user id"}), 400
    
#     try:
#         user_data = user_schema.load(request.json)
#     except ValidationError as e:
#         return jsonify(e.messages), 400
    
#     user.name = user_data['name']
#     user.address = user_data['address']
#     user.email = user_data['email']

#     db.session.commit()
#     return user_schema.jsonify(user), 200

# #   DELETE /users/<id>: Delete a user by ID
# @app.route('/users/<int:id>', methods=['DELETE'])
# def delete_user(id):
#     user = db.session.get(User, id)

#     if not user:
#         return jsonify({"message": "Invalid user id"}), 400
    
#     db.session.delete(user)
#     db.session.commit()
#     return jsonify({"message": f"succefully deleted user {id}"}), 200



if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)


