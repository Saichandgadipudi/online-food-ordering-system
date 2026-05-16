from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

class Customer(db.Model):
    __tablename__ = 'customers'
    customer_id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    phone = db.Column(db.String(20), nullable=False)
    registered_date = db.Column(db.Date, nullable=False, default=date.today)
    metadata_created_by = db.Column(db.String(50), nullable=False, default='system')
    orders = db.relationship('Order', back_populates='customer', cascade='all, delete-orphan')

class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    restaurant_id = db.Column(db.Integer, primary_key=True)
    restaurant_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    open_date = db.Column(db.Date, nullable=False)
    metadata_source = db.Column(db.String(50), nullable=False, default='manual')
    menu_items = db.relationship('MenuItem', back_populates='restaurant', cascade='all, delete-orphan')

class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    item_id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.restaurant_id'), nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.Date, nullable=False, default=date.today)
    metadata_added_by = db.Column(db.String(50), nullable=False, default='admin')
    restaurant = db.relationship('Restaurant', back_populates='menu_items')
    order_items = db.relationship('OrderItem', back_populates='menu_item')

class Order(db.Model):
    __tablename__ = 'orders'
    order_id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.customer_id'), nullable=False)
    order_date = db.Column(db.Date, nullable=False, default=date.today)
    delivery_date = db.Column(db.Date, nullable=True)
    order_status = db.Column(db.String(50), nullable=False, default='Pending')
    metadata_order_channel = db.Column(db.String(50), nullable=False, default='Website')
    customer = db.relationship('Customer', back_populates='orders')
    order_items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
    payment = db.relationship('Payment', back_populates='order', uselist=False, cascade='all, delete-orphan')

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    order_item_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.order_id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('menu_items.item_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    line_total = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.Date, nullable=False, default=date.today)
    metadata_added_by = db.Column(db.String(50), nullable=False, default='system')
    order = db.relationship('Order', back_populates='order_items')
    menu_item = db.relationship('MenuItem', back_populates='order_items')

class Payment(db.Model):
    __tablename__ = 'payments'
    payment_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.order_id'), nullable=False, unique=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)
    payment_status = db.Column(db.String(50), nullable=False, default='Paid')
    created_at = db.Column(db.Date, nullable=False, default=date.today)
    metadata_entry_source = db.Column(db.String(50), nullable=False, default='system')
    order = db.relationship('Order', back_populates='payment')
