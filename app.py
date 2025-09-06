"""
Main application module for EcoFinds – Sustainable Second‑Hand Marketplace.

This module configures and runs the Flask application, sets up the
database and login manager, and defines all view functions.  It
implements user registration/login, product listing and management,
search/filter functionality, cart operations, checkout and purchase
history.  The UI is rendered using Jinja templates and styled with
Bootstrap 5.  Uploaded images are stored in the ``static/images/uploads``
directory.
"""

from __future__ import annotations

import os
import uuid
from typing import List, Optional

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    request,
    flash,
    abort,
    send_from_directory,
)
from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user,
)

from models import db, User, Product, CartItem, Purchase


def create_app() -> Flask:
    """Factory to create and configure the Flask application.

    Returning the app instance from a factory makes it easier to
    configure for testing or different environments.  For this
    assignment we simply initialise the database and login manager
    within this function.

    :returns: Configured Flask application
    """
    app = Flask(__name__)
    # Secret key should be set via environment variable in production
    app.config['SECRET_KEY'] = os.environ.get('ECOFINDS_SECRET', 'change-this-secret')
    # SQLite database stored in the instance folder
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecofinds.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # Directory for uploaded images
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'images', 'uploads')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialise extensions
    db.init_app(app)
    login_manager = LoginManager(app)
    login_manager.login_view = 'login'

    @login_manager.user_loader
    def load_user(user_id: str) -> Optional[User]:
        """Callback to reload the user object from the user ID stored in the session."""
        return User.query.get(int(user_id))

    # Define constants accessible within the app context
    app.config['CATEGORIES'] = [
        'Clothing', 'Electronics', 'Books', 'Home & Kitchen', 'Furniture', 'Toys', 'Other'
    ]
    app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

    with app.app_context():
        db.create_all()

    def allowed_file(filename: str) -> bool:
        """Check whether a filename has an allowed extension."""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    def save_uploaded_file(file) -> Optional[str]:
        """Save an uploaded file to the UPLOAD_FOLDER and return its unique filename.

        If the file is missing or the extension is not allowed the
        function returns ``None``.
        """
        if not file or file.filename == '':
            return None
        if allowed_file(file.filename):
            ext = os.path.splitext(file.filename)[1].lower()
            unique_name = f"{uuid.uuid4().hex}{ext}"
            destination = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            file.save(destination)
            return unique_name
        return None

    # Routes
    @app.route('/')
    def index() -> str:
        """Display the main product feed with optional search and category filtering."""
        search_query = request.args.get('q', '', type=str).strip()
        category_filter = request.args.get('category', '', type=str).strip()
        products_query = Product.query
        # Filter by search terms across title and description
        if search_query:
            like_pattern = f"%{search_query}%"
            products_query = products_query.filter(
                Product.title.ilike(like_pattern) | Product.description.ilike(like_pattern)
            )
        # Filter by category if provided
        if category_filter:
            products_query = products_query.filter_by(category=category_filter)
        products = products_query.order_by(Product.id.desc()).all()
        return render_template(
            'index.html',
            products=products,
            categories=app.config['CATEGORIES'],
            title='Home',
        )

    @app.route('/signup', methods=['GET', 'POST'])
    def signup() -> str:
        """Handle user registration."""
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            # Validate input
            if not username or not email or not password:
                flash('All fields are required.', 'danger')
            elif User.query.filter((User.username == username) | (User.email == email)).first():
                flash('Username or email already exists.', 'danger')
            else:
                new_user = User(username=username, email=email)
                new_user.set_password(password)
                db.session.add(new_user)
                db.session.commit()
                login_user(new_user)
                flash('Account created successfully!', 'success')
                return redirect(url_for('index'))
        return render_template('signup.html', title='Sign Up')

    @app.route('/login', methods=['GET', 'POST'])
    def login() -> str:
        """Handle user login."""
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user)
                flash('Logged in successfully.', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            else:
                flash('Invalid email or password.', 'danger')
        return render_template('login.html', title='Login')

    @app.route('/logout')
    @login_required
    def logout() -> str:
        """Log out the current user."""
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('index'))

    @app.route('/dashboard', methods=['GET', 'POST'])
    @login_required
    def dashboard() -> str:
        """Display and edit the current user's profile information."""
        # Handle profile image upload separately
        if request.method == 'POST':
            # If a file is uploaded, handle it first
            if 'profile_image' in request.files and request.files['profile_image'].filename:
                file = request.files['profile_image']
                filename = save_uploaded_file(file)
                if filename:
                    # Remove old profile image if exists
                    if current_user.profile_image:
                        old_path = os.path.join(app.config['UPLOAD_FOLDER'], current_user.profile_image)
                        if os.path.exists(old_path):
                            try:
                                os.remove(old_path)
                            except OSError:
                                pass
                    current_user.profile_image = filename
                    db.session.commit()
                    flash('Profile image updated.', 'success')
                else:
                    flash('Invalid image format.', 'danger')
            else:
                # Update username and email
                new_username = request.form.get('username', '').strip()
                new_email = request.form.get('email', '').strip().lower()
                if not new_username or not new_email:
                    flash('Username and email cannot be empty.', 'danger')
                else:
                    # Check uniqueness if changed
                    if new_username != current_user.username and User.query.filter_by(username=new_username).first():
                        flash('Username is already taken.', 'danger')
                    elif new_email != current_user.email and User.query.filter_by(email=new_email).first():
                        flash('Email is already registered.', 'danger')
                    else:
                        current_user.username = new_username
                        current_user.email = new_email
                        db.session.commit()
                        flash('Profile updated successfully.', 'success')
        return render_template('dashboard.html', title='Dashboard')

    @app.route('/product/new', methods=['GET', 'POST'])
    @login_required
    def add_product() -> str:
        """Create a new product listing."""
        if request.method == 'POST':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            category = request.form.get('category', '').strip()
            price_str = request.form.get('price', '').strip()
            image_file = request.files.get('image')
            # Validate inputs
            if not title or not description or not category or not price_str:
                flash('All fields except image are required.', 'danger')
                return render_template(
                    'add_product.html', categories=app.config['CATEGORIES'], title='Add Product'
                )
            try:
                price = float(price_str)
            except ValueError:
                flash('Price must be a valid number.', 'danger')
                return render_template(
                    'add_product.html', categories=app.config['CATEGORIES'], title='Add Product'
                )
            filename = save_uploaded_file(image_file)
            new_product = Product(
                title=title,
                description=description,
                category=category,
                price=price,
                image_filename=filename,
                seller_id=current_user.id,
            )
            db.session.add(new_product)
            db.session.commit()
            flash('Product created successfully.', 'success')
            return redirect(url_for('my_listings'))
        return render_template(
            'add_product.html', categories=app.config['CATEGORIES'], title='Add Product'
        )

    @app.route('/product/<int:product_id>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_product(product_id: int) -> str:
        """Edit an existing product listing owned by the current user."""
        product = Product.query.get_or_404(product_id)
        if product.seller_id != current_user.id:
            abort(403)
        if request.method == 'POST':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            category = request.form.get('category', '').strip()
            price_str = request.form.get('price', '').strip()
            if not title or not description or not category or not price_str:
                flash('All fields except image are required.', 'danger')
                return render_template(
                    'edit_product.html', product=product, categories=app.config['CATEGORIES'], title='Edit Product'
                )
            try:
                price = float(price_str)
            except ValueError:
                flash('Price must be a valid number.', 'danger')
                return render_template(
                    'edit_product.html', product=product, categories=app.config['CATEGORIES'], title='Edit Product'
                )
            # Handle optional image replacement
            image_file = request.files.get('image')
            new_filename = save_uploaded_file(image_file) if image_file and image_file.filename else None
            if new_filename:
                # Delete old image
                if product.image_filename:
                    old_path = os.path.join(app.config['UPLOAD_FOLDER'], product.image_filename)
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except OSError:
                            pass
                product.image_filename = new_filename
            product.title = title
            product.description = description
            product.category = category
            product.price = price
            db.session.commit()
            flash('Product updated successfully.', 'success')
            return redirect(url_for('my_listings'))
        return render_template(
            'edit_product.html', product=product, categories=app.config['CATEGORIES'], title='Edit Product'
        )

    @app.route('/product/<int:product_id>/delete', methods=['POST'])
    @login_required
    def delete_product(product_id: int) -> str:
        """Delete a product listing owned by the current user if it hasn't been purchased."""
        product = Product.query.get_or_404(product_id)
        if product.seller_id != current_user.id:
            abort(403)
        # Disallow deletion if the product has been purchased
        if Purchase.query.filter_by(product_id=product.id).first():
            flash('Cannot delete a product that has already been purchased.', 'danger')
            return redirect(url_for('my_listings'))
        # Remove any cart items referencing this product
        CartItem.query.filter_by(product_id=product.id).delete()
        # Delete associated image file
        if product.image_filename:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], product.image_filename)
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except OSError:
                    pass
        db.session.delete(product)
        db.session.commit()
        flash('Product deleted successfully.', 'success')
        return redirect(url_for('my_listings'))

    @app.route('/product/<int:product_id>')
    def product_detail(product_id: int) -> str:
        """Display the details of a single product."""
        product = Product.query.get_or_404(product_id)
        return render_template('product_detail.html', product=product, title=product.title)

    @app.route('/my-listings')
    @login_required
    def my_listings() -> str:
        """Display all products listed by the current user."""
        products = Product.query.filter_by(seller_id=current_user.id).order_by(Product.id.desc()).all()
        return render_template('my_listings.html', products=products, title='My Listings')

    @app.route('/cart/add/<int:product_id>', methods=['POST'])
    @login_required
    def add_to_cart(product_id: int) -> str:
        """Add a product to the current user's cart."""
        product = Product.query.get_or_404(product_id)
        # Prevent seller from adding their own product
        if product.seller_id == current_user.id:
            flash('You cannot add your own product to the cart.', 'warning')
            return redirect(url_for('product_detail', product_id=product_id))
        # Check if already in cart
        existing_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()
        if existing_item:
            existing_item.quantity += 1
            flash('Increased quantity in cart.', 'info')
        else:
            new_item = CartItem(user_id=current_user.id, product_id=product.id, quantity=1)
            db.session.add(new_item)
            flash('Added to cart.', 'success')
        db.session.commit()
        return redirect(url_for('cart'))

    @app.route('/cart/remove/<int:cart_item_id>', methods=['POST'])
    @login_required
    def remove_from_cart(cart_item_id: int) -> str:
        """Remove an item from the cart."""
        item = CartItem.query.get_or_404(cart_item_id)
        if item.user_id != current_user.id:
            abort(403)
        db.session.delete(item)
        db.session.commit()
        flash('Item removed from cart.', 'info')
        return redirect(url_for('cart'))

    @app.route('/cart')
    @login_required
    def cart() -> str:
        """Display the current user's cart with totals."""
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(item.product.price * item.quantity for item in items)
        return render_template('cart.html', items=items, total=total, title='Cart')

    @app.route('/checkout', methods=['POST'])
    @login_required
    def checkout() -> str:
        """Complete the purchase for all items in the cart."""
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        if not items:
            flash('Your cart is empty.', 'warning')
            return redirect(url_for('cart'))
        for item in items:
            purchase = Purchase(
                user_id=current_user.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price * item.quantity,
            )
            db.session.add(purchase)
        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        flash('Thank you for your purchase!', 'success')
        return redirect(url_for('purchases'))

    @app.route('/purchases')
    @login_required
    def purchases() -> str:
        """Display the current user's purchase history."""
        purchases = Purchase.query.filter_by(user_id=current_user.id).order_by(Purchase.purchase_time.desc()).all()
        return render_template('purchases.html', purchases=purchases, title='Purchases')

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename: str) -> str:
        """Serve uploaded files from the upload folder."""
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    return app


if __name__ == '__main__':  # pragma: no cover
    # Run the development server if executed directly.
    application = create_app()
    application.run(debug=True, host='0.0.0.0', port=5000)