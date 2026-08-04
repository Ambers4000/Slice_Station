import sys
import os

# Add parent dir to path so models and services import cleanly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import db
from models.customer import Customer
from models.reward import Reward
from models.loyalty_rule import LoyaltyRule
from models.admin import Admin
from services.auth_service import hash_password

def init_db(app):
    with app.app_context():
        # Create all tables defined in SQLAlchemy models
        db.create_all()

        # Seed initial loyalty rules if none exist
        if not LoyaltyRule.query.first():
            default_rule = LoyaltyRule(
                minimum_purchase=300.0,
                points_per_purchase=100,
                reward_threshold=500,
                reward_name='Free Regular Pizza'
            )
            db.session.add(default_rule)
            db.session.commit()
            print("[INFO] Initialized default loyalty rules.")

        # Seed initial admin if none exists
        if not Admin.query.filter_by(username='admin').first():
            default_admin = Admin(
                username='admin',
                password_hash=hash_password('admin123')
            )
            db.session.add(default_admin)
            db.session.commit()
            print("[INFO] Initialized default admin (username: admin, password: admin123).")

        # Seed initial sample customers for testing if DB is fresh
        if Customer.query.count() == 0:
            sample_customers = [
                Customer(name='Marco Rossi', mobile='9876543210', current_points=350, available_rewards=0),
                Customer(name='Sofia Chen', mobile='9876543211', current_points=500, available_rewards=1),
                Customer(name='Aarav Patel', mobile='9876543212', current_points=150, available_rewards=0),
            ]
            db.session.add_all(sample_customers)
            db.session.commit()
            print("[INFO] Initialized sample customers.")
