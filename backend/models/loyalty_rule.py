from datetime import datetime
from . import db

class LoyaltyRule(db.Model):
    __tablename__ = 'loyalty_rules'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    minimum_purchase = db.Column(db.Float, default=300.0, nullable=False)
    points_per_purchase = db.Column(db.Integer, default=100, nullable=False)
    reward_threshold = db.Column(db.Integer, default=500, nullable=False)
    reward_name = db.Column(db.String(100), default='Free Regular Pizza', nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'minimum_purchase': self.minimum_purchase,
            'points_per_purchase': self.points_per_purchase,
            'reward_threshold': self.reward_threshold,
            'reward_name': self.reward_name,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }
