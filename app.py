from datetime import date
from decimal import Decimal
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import func
from models import db, Customer, Restaurant, MenuItem, Order, OrderItem, Payment

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///food_ordering.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def parse_date(value):
    return date.fromisoformat(value) if value else date.today()

def required(value, name):
    if not value or not value.strip():
        return f'{name} is required.'
    return None

@app.route('/')
def dashboard():
    total_customers = db.session.query(func.count(Customer.customer_id)).scalar() or 0
    total_restaurants = db.session.query(func.count(Restaurant.restaurant_id)).scalar() or 0
    total_orders = db.session.query(func.count(Order.order_id)).scalar() or 0
    total_revenue = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).scalar() or 0
    average_payment = db.session.query(func.coalesce(func.avg(Payment.amount), 0)).scalar() or 0
    orders_by_customer = db.session.query(Customer.customer_name, func.count(Order.order_id).label('order_count')).outerjoin(Order).group_by(Customer.customer_id).all()
    return render_template('dashboard.html', total_customers=total_customers, total_restaurants=total_restaurants, total_orders=total_orders, total_revenue=total_revenue, average_payment=average_payment, orders_by_customer=orders_by_customer)

@app.route('/customers', methods=['GET', 'POST'])
def customers():
    if request.method == 'POST':
        name = request.form.get('customer_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        for msg in [required(name, 'Customer name'), required(email, 'Email'), required(phone, 'Phone')]:
            if msg:
                flash(msg, 'danger'); return redirect(url_for('customers'))
        if Customer.query.filter_by(email=email).first():
            flash('Email already exists.', 'danger'); return redirect(url_for('customers'))
        db.session.add(Customer(customer_name=name, email=email, phone=phone, registered_date=parse_date(request.form.get('registered_date')), metadata_created_by=request.form.get('metadata_created_by', 'admin') or 'admin'))
        db.session.commit(); flash('Customer added successfully.', 'success')
        return redirect(url_for('customers'))
    return render_template('customers.html', customers=Customer.query.order_by(Customer.customer_id.desc()).all())

@app.route('/customers/<int:customer_id>/delete', methods=['POST'])
def delete_customer(customer_id):
    db.session.delete(Customer.query.get_or_404(customer_id)); db.session.commit()
    flash('Customer deleted successfully.', 'success'); return redirect(url_for('customers'))

@app.route('/restaurants', methods=['GET', 'POST'])
def restaurants():
    if request.method == 'POST':
        name = request.form.get('restaurant_name', '').strip(); location = request.form.get('location', '').strip()
        for msg in [required(name, 'Restaurant name'), required(location, 'Location')]:
            if msg:
                flash(msg, 'danger'); return redirect(url_for('restaurants'))
        db.session.add(Restaurant(restaurant_name=name, location=location, open_date=parse_date(request.form.get('open_date')), metadata_source=request.form.get('metadata_source', 'manual') or 'manual'))
        db.session.commit(); flash('Restaurant added successfully.', 'success')
        return redirect(url_for('restaurants'))
    return render_template('restaurants.html', restaurants=Restaurant.query.order_by(Restaurant.restaurant_id.desc()).all())

@app.route('/restaurants/<int:restaurant_id>/delete', methods=['POST'])
def delete_restaurant(restaurant_id):
    db.session.delete(Restaurant.query.get_or_404(restaurant_id)); db.session.commit()
    flash('Restaurant deleted successfully.', 'success'); return redirect(url_for('restaurants'))

@app.route('/menu-items', methods=['GET', 'POST'])
def menu_items():
    restaurants_list = Restaurant.query.order_by(Restaurant.restaurant_name).all()
    if request.method == 'POST':
        item_name = request.form.get('item_name', '').strip(); category = request.form.get('category', '').strip()
        for msg in [required(item_name, 'Item name'), required(category, 'Category')]:
            if msg:
                flash(msg, 'danger'); return redirect(url_for('menu_items'))
        try: price = Decimal(request.form.get('price', '0'))
        except Exception:
            flash('Price must be valid.', 'danger'); return redirect(url_for('menu_items'))
        if price <= 0:
            flash('Price must be greater than zero.', 'danger'); return redirect(url_for('menu_items'))
        db.session.add(MenuItem(restaurant_id=int(request.form.get('restaurant_id')), item_name=item_name, category=category, price=price, created_at=parse_date(request.form.get('created_at')), metadata_added_by=request.form.get('metadata_added_by', 'admin') or 'admin'))
        db.session.commit(); flash('Menu item added successfully.', 'success')
        return redirect(url_for('menu_items'))
    return render_template('menu_items.html', menu_items=MenuItem.query.order_by(MenuItem.item_id.desc()).all(), restaurants=restaurants_list)

@app.route('/menu-items/<int:item_id>/delete', methods=['POST'])
def delete_menu_item(item_id):
    db.session.delete(MenuItem.query.get_or_404(item_id)); db.session.commit()
    flash('Menu item deleted successfully.', 'success'); return redirect(url_for('menu_items'))

@app.route('/orders', methods=['GET', 'POST'])
def orders():
    customers_list = Customer.query.order_by(Customer.customer_name).all(); menu_items_list = MenuItem.query.order_by(MenuItem.item_name).all()
    if request.method == 'POST':
        qty = int(request.form.get('quantity', 1))
        if qty <= 0:
            flash('Quantity must be greater than zero.', 'danger'); return redirect(url_for('orders'))
        item = MenuItem.query.get_or_404(int(request.form.get('item_id')))
        order = Order(customer_id=int(request.form.get('customer_id')), order_date=parse_date(request.form.get('order_date')), delivery_date=parse_date(request.form.get('delivery_date')), order_status=request.form.get('order_status', 'Pending') or 'Pending', metadata_order_channel=request.form.get('metadata_order_channel', 'Website') or 'Website')
        order.order_items.append(OrderItem(menu_item=item, quantity=qty, line_total=Decimal(item.price) * qty, created_at=date.today(), metadata_added_by='system'))
        db.session.add(order); db.session.commit(); flash('Order created successfully.', 'success')
        return redirect(url_for('orders'))
    return render_template('orders.html', orders=Order.query.order_by(Order.order_id.desc()).all(), customers=customers_list, menu_items=menu_items_list)

@app.route('/orders/<int:order_id>/delete', methods=['POST'])
def delete_order(order_id):
    db.session.delete(Order.query.get_or_404(order_id)); db.session.commit()
    flash('Order deleted successfully.', 'success'); return redirect(url_for('orders'))

@app.route('/payments', methods=['GET', 'POST'])
def payments():
    unpaid_orders = Order.query.outerjoin(Payment).filter(Payment.payment_id.is_(None)).all()
    if request.method == 'POST':
        order = Order.query.get_or_404(int(request.form.get('order_id')))
        method = request.form.get('payment_method', '').strip()
        if not method:
            flash('Payment method is required.', 'danger'); return redirect(url_for('payments'))
        if order.payment:
            flash('This order already has a payment.', 'danger'); return redirect(url_for('payments'))
        amount = sum(Decimal(oi.line_total) for oi in order.order_items)
        try:
            payment = Payment(order_id=order.order_id, amount=amount, payment_method=method, payment_status='Paid', created_at=date.today(), metadata_entry_source='system')
            order.order_status = 'Paid'
            db.session.add(payment)
            db.session.commit()
            flash('Payment processed successfully using a transaction.', 'success')
        except Exception as exc:
            db.session.rollback(); flash(f'Payment failed: {exc}', 'danger')
        return redirect(url_for('payments'))
    return render_template('payments.html', payments=Payment.query.order_by(Payment.payment_id.desc()).all(), unpaid_orders=unpaid_orders)

@app.route('/seed')
def seed_data():
    if Customer.query.count() > 0:
        flash('Sample data already exists.', 'info'); return redirect(url_for('dashboard'))
    c1 = Customer(customer_name='Alice Johnson', email='alice@email.com', phone='555-1001', registered_date=date(2024,1,1), metadata_created_by='admin')
    c2 = Customer(customer_name='Bob Smith', email='bob@email.com', phone='555-1002', registered_date=date(2024,1,2), metadata_created_by='admin')
    r1 = Restaurant(restaurant_name='Pizza Palace', location='Chicago', open_date=date(2020,5,1), metadata_source='manual')
    r2 = Restaurant(restaurant_name='Burger Hub', location='Dallas', open_date=date(2021,6,15), metadata_source='manual')
    m1 = MenuItem(restaurant=r1, item_name='Pepperoni Pizza', category='Main Course', price=Decimal('15.99'), created_at=date(2024,1,10), metadata_added_by='admin')
    m2 = MenuItem(restaurant=r2, item_name='Cheese Burger', category='Main Course', price=Decimal('10.50'), created_at=date(2024,1,11), metadata_added_by='admin')
    db.session.add_all([c1,c2,r1,r2,m1,m2]); db.session.commit()
    flash('Sample data inserted successfully.', 'success'); return redirect(url_for('dashboard'))

@app.cli.command('init-db')
def init_db():
    db.drop_all(); db.create_all(); print('Database initialized successfully.')

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(debug=True)
