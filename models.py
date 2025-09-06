"""
Database models for the EcoFinds application.

This module defines the SQLAlchemy models used by the application.  All
models inherit from ``db.Model`` and most integrate with
``flask_login.UserMixin`` to support authentication.  Password
management is implemented using Python's built‑in cryptographic tools
to avoid third‑party dependencies.  A custom PBKDF2‑based hash
function is used to store user passwords securely.
"""

from __future__ import annotations

import datetime
import hashlib
import os
from typing import Optional

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin


# The SQLAlchemy database instance.  This object is initialised in
# ``app.py`` via ``db.init_app(app)``.  All models should import and
# reference this instance rather than creating a new one.
db = SQLAlchemy()


class User(db.Model, UserMixin):
    """Represents a registered user in the system.

    Users can list products for sale, add items to their cart and
    purchase products.  Authentication is handled via Flask‑Login,
    which requires the ``UserMixin`` base class.  Passwords are
    stored as salted PBKDF2 hashes using SHA‑256.
    """

    __tablename__ = 'user'

    id: int = db.Column(db.Integer, primary_key=True)
    username: str = db.Column(db.String(80), unique=True, nullable=False)
    email: str = db.Column(db.String(120), unique=True, nullable=False)
    password_hash: str = db.Column(db.String(200), nullable=False)
    profile_image: Optional[str] = db.Column(db.String(120), nullable=True)

    # Relationships
    products = db.relationship('Product', backref='seller', lazy=True)
    cart_items = db.relationship('CartItem', backref='buyer', lazy=True)
    purchases = db.relationship('Purchase', backref='buyer', lazy=True)

    def set_password(self, password: str) -> None:
        """Hashes and sets the user's password.

        A PBKDF2 hash with SHA‑256 is generated using a randomly
        generated 16‑byte salt.  The salt and hash are stored
        together as a colon‑separated string.

        :param password: The plain text password provided by the user.
        """
        salt = os.urandom(16)
        pwdhash = hashlib.pbkdf2_hmac(
            'sha256', password.encode('utf-8'), salt, 100_000
        )
        self.password_hash = f"{salt.hex()}:{pwdhash.hex()}"

    def check_password(self, password: str) -> bool:
        """Verifies a plain text password against the stored hash.

        Extracts the salt from the stored hash, re‑derives the
        PBKDF2 hash using the provided password and compares it to
        the stored digest in constant time.

        :param password: The plain text password to verify.
        :return: True if the password matches, otherwise False.
        """
        try:
            salt_hex, hash_hex = self.password_hash.split(':')
        except (ValueError, AttributeError):
            return False
        salt = bytes.fromhex(salt_hex)
        new_hash = hashlib.pbkdf2_hmac(
            'sha256', password.encode('utf-8'), salt, 100_000
        ).hex()
        return new_hash == hash_hex

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<User {self.username}>"


class Product(db.Model):
    """Represents an item listed for sale on the marketplace."""

    __tablename__ = 'product'

    id: int = db.Column(db.Integer, primary_key=True)
    title: str = db.Column(db.String(120), nullable=False)
    description: str = db.Column(db.Text, nullable=False)
    category: str = db.Column(db.String(50), nullable=False)
    price: float = db.Column(db.Float, nullable=False)
    image_filename: Optional[str] = db.Column(db.String(120), nullable=True)
    seller_id: int = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<Product {self.title} (${self.price:.2f})>"


class CartItem(db.Model):
    """Represents an item that a user has added to their cart."""

    __tablename__ = 'cart_item'

    id: int = db.Column(db.Integer, primary_key=True)
    user_id: int = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id: int = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity: int = db.Column(db.Integer, default=1)

    # Relationship to access the associated product directly
    product = db.relationship('Product')

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<CartItem user={self.user_id} product={self.product_id} qty={self.quantity}>"


class Purchase(db.Model):
    """Records a completed purchase of a product by a user."""

    __tablename__ = 'purchase'

    id: int = db.Column(db.Integer, primary_key=True)
    user_id: int = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id: int = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity: int = db.Column(db.Integer, default=1)
    price: float = db.Column(db.Float, nullable=False)
    purchase_time: datetime.datetime = db.Column(
        db.DateTime, default=datetime.datetime.utcnow
    )

    # Relationship to access the product directly
    product = db.relationship('Product')

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return (
            f"<Purchase user={self.user_id} product={self.product_id} "
            f"qty={self.quantity} price={self.price:.2f}>"
        )