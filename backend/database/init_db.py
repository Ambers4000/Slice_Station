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

def init_db(app=None):
    def run_init():
        # Ensure SQLite target directory exists if SQLite is being used
        db_uri = db.engine.url.render_as_string(hide_password=False) if hasattr(db, 'engine') and db.engine else ''
        if not db_uri and app:
            db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        if db_uri and 'sqlite' in db_uri:
            clean_path = db_uri.split('sqlite:///')[-1]
            if clean_path and clean_path != ':memory:':
                os.makedirs(os.path.dirname(os.path.abspath(clean_path)), exist_ok=True)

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

    try:
        if app:
            with app.app_context():
                run_init()
        else:
            run_init()
    except Exception as e:
        print(f"[ERROR] Database initialization failed: {e}", file=sys.stderr)

