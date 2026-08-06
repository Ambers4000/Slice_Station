from models import db
from models.loyalty_rule import LoyaltyRule

def get_active_loyalty_rules():
    try:
        rule = LoyaltyRule.query.first()
    except Exception:
        db.session.rollback()
        db.create_all()
        rule = LoyaltyRule.query.first()

    if not rule:
        # Default rules if none exists
        rule = LoyaltyRule(
            minimum_purchase=300.0,
            points_per_purchase=100,
            reward_threshold=500,
            reward_name='Free Regular Pizza'
        )
        db.session.add(rule)
        db.session.commit()
    return rule.to_dict()
