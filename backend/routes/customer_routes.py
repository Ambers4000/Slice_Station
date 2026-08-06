import re
from flask import Blueprint, request, jsonify, current_app
from models import db
from models.customer import Customer
from models.loyalty_rule import LoyaltyRule
from services.loyalty_service import get_active_loyalty_rules
from database.init_db import init_db

customer_bp = Blueprint('customer', __name__, url_prefix='/api/customer')

def validate_mobile(mobile):
    # Standard 10-digit validation
    clean_mobile = re.sub(r'\D', '', str(mobile or ''))
    return len(clean_mobile) == 10 and clean_mobile.isdigit()

@customer_bp.route('/authenticate', methods=['POST'])
def authenticate_customer():
    try:
        data = request.get_json() or {}
        name = (data.get('name') or '').strip()
        mobile = (data.get('mobile') or '').strip()

        if not name:
            return jsonify({'error': 'Name is required'}), 400
        if not mobile:
            return jsonify({'error': 'Mobile number is required'}), 400
        if not validate_mobile(mobile):
            return jsonify({'error': 'Mobile number must be exactly 10 digits'}), 400

        clean_mobile = re.sub(r'\D', '', mobile)
        try:
            customer = Customer.query.filter_by(mobile=clean_mobile).first()
        except Exception:
            db.session.rollback()
            init_db(current_app)
            customer = Customer.query.filter_by(mobile=clean_mobile).first()

        if customer:
            if customer.status == 'disabled':
                return jsonify({'error': 'Your account has been disabled. Please contact Slice Station admin.'}), 403
            # Update name if changed
            if customer.name != name:
                customer.name = name
                db.session.commit()
        else:
            # Create new customer
            customer = Customer(
                name=name,
                mobile=clean_mobile,
                current_points=0,
                available_rewards=0,
                status='active'
            )
            db.session.add(customer)
            db.session.commit()

        rules = get_active_loyalty_rules()
        return jsonify({
            'message': 'Authentication successful',
            'customer': customer.to_dict(),
            'rules': rules
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Authentication failed: {str(e)}'}), 500

@customer_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    try:
        mobile = request.args.get('mobile')
        customer_id = request.args.get('customer_id')

        customer = None
        if customer_id:
            customer = Customer.query.get(customer_id)
        elif mobile:
            clean_mobile = re.sub(r'\D', '', mobile)
            customer = Customer.query.filter_by(mobile=clean_mobile).first()

        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        if customer.status == 'disabled':
            return jsonify({'error': 'Customer account is disabled'}), 403

        rules = get_active_loyalty_rules()
        return jsonify({
            'customer': customer.to_dict(),
            'rules': rules
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to load dashboard: {str(e)}'}), 500

@customer_bp.route('/redeem', methods=['POST'])
def redeem_reward():
    try:
        data = request.get_json() or {}
        customer_id = data.get('customer_id')
        mobile = data.get('mobile')

        customer = None
        if customer_id:
            customer = Customer.query.get(customer_id)
        elif mobile:
            clean_mobile = re.sub(r'\D', '', mobile)
            customer = Customer.query.filter_by(mobile=clean_mobile).first()

        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        if customer.status == 'disabled':
            return jsonify({'error': 'Customer account is disabled'}), 403

        rules = get_active_loyalty_rules()
        threshold = rules.get('reward_threshold', 500)

        # Allow converting points to rewards OR claiming available rewards
        if customer.current_points >= threshold:
            customer.current_points -= threshold
            customer.available_rewards += 1
            msg = f'{threshold} points successfully converted to 1 Free Pizza reward for {customer.name}!'
        elif customer.available_rewards > 0:
            customer.available_rewards -= 1
            msg = f'Free Pizza reward claimed successfully for {customer.name}!'
        else:
            return jsonify({
                'error': f'Insufficient points or rewards. You need at least {threshold} points or an available free pizza to redeem.'
            }), 400

        db.session.commit()

        return jsonify({
            'message': msg,
            'customer': customer.to_dict(),
            'rules': rules
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Redemption failed: {str(e)}'}), 500

