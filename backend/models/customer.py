from datetime import datetime
from . import db

def safe_strftime(dt):
    if not dt:
        return None
    if isinstance(dt, datetime):
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    return str(dt)

class Customer(db.Model):
    __tablename__ = 'customers'

    customer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False, index=True)
    current_points = db.Column(db.Integer, default=0, nullable=False)
    available_rewards = db.Column(db.Integer, default=0, nullable=False)
    status = db.Column(db.String(20), default='active', nullable=False) # active, disabled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'customer_id': self.customer_id,
            'name': self.name,
            'mobile': self.mobile,
            'current_points': self.current_points,
            'available_rewards': self.available_rewards,
            'status': self.status,
            'created_at': safe_strftime(self.created_at),
            'updated_at': safe_strftime(self.updated_at)
        }

