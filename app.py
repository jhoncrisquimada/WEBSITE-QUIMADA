from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json
import os

# --- 1. App Initialization and Configuration ---
app = Flask(__name__)

# Configure the SQLite database file
# Use absolute path to ensure the database file is always found
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'totong_apparel.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# --- 2. Database Models ---
# Define the tables/schemas for the database

class Product(db.Model):
    # This table stores the available products (pre-filled data)
    id = db.Column(db.String(50), primary_key=True) # Use data-id from HTML as primary key
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(250), nullable=True)
    img_path = db.Column(db.String(250), nullable=True) # Store image path

    def __repr__(self):
        return f'<Product {self.name}>'


class Order(db.Model):
    # This table stores the successful purchase/checkout records
    id = db.Column(db.Integer, primary_key=True)

    # Customer Details from the form
    customer_name = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    delivery_address = db.Column(db.String(200), nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)

    # Order details
    total_amount = db.Column(db.Float, nullable=False)
    order_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Stores JSON string of purchased items (id, Name, Qty, Price)
    items_json = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f'<Order {self.id} - {self.customer_name}>'


# --- 3. Database Initialization Function ---

# Function to run once to create the database and pre-fill products
@app.before_request
def create_tables_and_fill_products():
    if not app.config.get('DB_INITIALIZED'):
        with app.app_context():
            # Create all tables defined in the models (Product, Order)
            db.create_all()

            # Pre-fill products if the table is empty
            if Product.query.count() == 0:
                print("Adding Totong Apparel products to the database...")

                # Product data matching the latest HTML list
                initial_products = [
                    Product(id='baggy-denim', name='The OG Baggy Denim', price=2299.00, description='Ultra-relaxed, wide-leg denim. Classic 90s fit for a perfect street look.', img_path='../static/image/totong_baggy_denim.jpg'),
                    Product(id='oversized-tee', name='Heavy Oversized Tee', price=999.00, description='Thick, boxy, and dropped shoulder. Essential for the oversized aesthetic.', img_path='../static/image/totong_oversized_tee.jpg'),
                    Product(id='baggy-jorts', name='Distressed Baggy Jorts', price=1899.00, description='Knee-length, wide-cut shorts. Distressed finish for an authentic Y2K vibe.', img_path='../static/image/totong_baggy_jorts.jpg'),
                    Product(id='oversized-hoodie', name='Luxury Drop-Shoulder Hoodie', price=2550.00, description='Super heavyweight fleece with a dramatic drop shoulder. Ultimate cozy streetwear.', img_path='../static/image/totong_hoodie.jpg'),
                    Product(id='cargo-pants', name='Wide Fit Parachute Cargo', price=1999.00, description='Adjustable waist and ankles. Lightweight nylon fabric for a voluminous silhouette.', img_path='../static/image/totong_cargo_pants.jpg'),
                    Product(id='graphic-tee', name='Oversized Graphic Tee', price=1150.00, description='Vintage wash with a bold back print. Perfect fade for a worn-in, baggy look.', img_path='../static/image/totong_graphic_tee.jpg'),
                    Product(id='crewneck', name='Super-Baggy Crewneck', price=1799.00, description='Extra wide and long fit. The ultimate layering piece for warmth and style.', img_path='../static/image/totong_crewneck.jpg'),
                    Product(id='bucket-hat', name='Washed Canvas Bucket Hat', price=750.00, description='Relaxed fit bucket hat. Essential streetwear accessory.', img_path='../static/image/totong_bucket_hat.jpg'),
                    Product(id='skater-tee', name='Heavy Skater L/S Shirt', price=1250.00, description='Long sleeve with thick cuffs and neck. Built for the oversized, skater silhouette.', img_path='../static/image/totong_longsleeve.jpg'),
                    Product(id='belt-bag', name='Tactical Crossbody Bag', price=1050.00, description='Large capacity sling/belt bag. Perfect for securing essentials while keeping the outfit loose.', img_path='../static/image/totong_belt_bag.jpg'),
                    Product(id='oversized-flannel', name='Brushed Oversized Flannel', price=1599.00, description='Heavy flannel shirt, ideal for wearing open over a tee or layering up.', img_path='../static/image/totong_flannel.jpg'),
                    Product(id='socks-baggy', name='Chunky Crew Socks (3-Pack)', price=499.00, description='Extra thick socks designed to bunch up neatly over the hem of baggy pants.', img_path='../static/image/totong_socks.jpg'),
                ]
                db.session.add_all(initial_products)
                db.session.commit()
                print("Products added.")
        app.config['DB_INITIALIZED'] = True

@app.route('/')
def index():
    # Pass product data from the database to the HTML template
    products = Product.query.all()
    # Convert list of Product objects to a list of dictionaries for JavaScript use
    product_data = [{
        'id': p.id,
        'name': p.name,
        'price': p.price,
        'desc': p.description,
        'img_src': p.img_path
    } for p in products]

    # Render the main page and pass the product data as a JSON string
    return render_template('index.html', products_json=json.dumps(product_data))


@app.route('/about')
def about():

    return render_template('about.html')


@app.route('/services')
def services():

    return render_template('services.html')

@app.route('/contact')
def contact():

    return render_template('contact.html')

@app.route('/sizing')
def sizing():

    return render_template('sizing.html')

@app.route('/collection')
def collection():
    return render_template('collection.html')

@app.route('/place_order', methods=['POST'])
def place_order():
    # 1. Get data from the POST request (sent via JavaScript)
    data = request.json

    customer_name = data.get('deliveryName')
    contact_number = data.get('deliveryContact')
    delivery_address = data.get('deliveryAddress')
    payment_method = data.get('paymentMethod')
    total_amount = data.get('totalAmount')
    cart_items = data.get('cartItems')  # This is the list of purchased items

    # Basic validation
    if not all([customer_name, contact_number, delivery_address, total_amount is not None, cart_items]):
        return jsonify({'success': False, 'message': 'Missing required order details.'}), 400

    try:
        # 2. Create a new Order entry
        new_order = Order(
            customer_name=customer_name,
            contact_number=contact_number,
            delivery_address=delivery_address,
            payment_method=payment_method,
            total_amount=total_amount,
            items_json=json.dumps(cart_items)  # Store the cart items as a JSON string
        )

        # 3. Add to session and commit to the database
        db.session.add(new_order)
        db.session.commit()

        # 4. Return success response to the client
        return jsonify({
            'success': True,
            'message': 'Order successfully placed!',
            'order_id': new_order.id
        })

    except Exception as e:
        db.session.rollback()
        print(f"Database error: {e}")
        return jsonify({'success': False, 'message': f'Order failed: {str(e)}'}), 500


if __name__ == '__main__':
    # When running the app, it will automatically create the database
    with app.app_context():
        create_tables_and_fill_products()
    app.run(debug=True)
