from datetime import datetime
from . import db

class Reward(db.Model):
    __tablename__ = 'rewards'

    reward_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    reward_name = db.Column(db.String(100), nullable=False)
    points_required = db.Column(db.Integer, default=500, nullable=False)
    reward_image = db.Column(db.String(255), default='images/reward_pizza.png')
    status = db.Column(db.String(20), default='active')

    def to_dict(self):
        return {
            'reward_id': self.reward_id,
            'reward_name': self.reward_name,
            'points_required': self.points_required,
            'reward_image': self.reward_image,
            'status': self.status
        }
