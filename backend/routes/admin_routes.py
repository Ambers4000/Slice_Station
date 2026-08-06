from functools import wraps
from datetime import datetime, date
from flask import Blueprint, request, jsonify
from models import db
from models.admin import Admin
from models.customer import Customer
from models.loyalty_rule import LoyaltyRule
from services.auth_service import verify_password, generate_jwt_token, decode_jwt_token, hash_password
from services.loyalty_service import get_active_loyalty_rules

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Authorization token is missing'}), 401
        
        token_parts = auth_header.split(' ')
        if len(token_parts) != 2 or token_parts[0].lower() != 'bearer':
            return jsonify({'error': 'Invalid Authorization header format'}), 401
        
        token = token_parts[1]
        payload = decode_jwt_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        request.admin = payload
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json() or {}
        username = (data.get('username') or '').strip()
        password = (data.get('password') or '').strip()

        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400

        admin = Admin.query.filter_by(username=username).first()
        if not admin or not verify_password(admin.password_hash, password):
            return jsonify({'error': 'Invalid credentials'}), 401

        token = generate_jwt_token(admin.admin_id, admin.username)
        return jsonify({
            'message': 'Admin login successful',
            'token': token,
            'username': admin.username
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Login error: {str(e)}'}), 500

@admin_bp.route('/customers', methods=['GET'])
@admin_required
def get_customers():
    try:
        query = request.args.get('q', '').strip()
        
        customers_query = Customer.query
        if query:
            search_filter = f"%{query}%"
            customers_query = customers_query.filter(
                (Customer.name.ilike(search_filter)) | (Customer.mobile.ilike(search_filter))
            )
        
        customers = customers_query.order_by(Customer.created_at.desc()).all()
        
        # Calculate Dashboard KPIs
        rules = get_active_loyalty_rules()
        threshold = rules.get('reward_threshold', 500)
        
        all_customers = Customer.query.all()
        total_customers = len(all_customers)
        
        total_points_issued = sum(c.current_points for c in all_customers)
        total_rewards_redeemed = sum(c.available_rewards for c in all_customers)
        eligible_customers = sum(1 for c in all_customers if c.current_points >= threshold and c.status == 'active')
        
        today_start = datetime.combine(date.today(), datetime.min.time())
        todays_new_customers = sum(1 for c in all_customers if c.created_at and (c.created_at >= today_start if isinstance(c.created_at, datetime) else True))

        return jsonify({
            'customers': [c.to_dict() for c in customers],
            'kpis': {
                'total_customers': total_customers,
                'total_points_issued': total_points_issued,
                'total_rewards_redeemed': total_rewards_redeemed,
                'eligible_customers': eligible_customers,
                'todays_new_customers': todays_new_customers
            },
            'rules': rules
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to fetch customers: {str(e)}'}), 500

@admin_bp.route('/customer/<int:customer_id>/points', methods=['PUT'])
@admin_required
def update_customer_points(customer_id):
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        data = request.get_json() or {}
        action = data.get('action') # 'add' or 'deduct' or 'set'
        amount = data.get('amount')

        try:
            amount = int(amount)
            if amount < 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Valid numerical amount required'}), 400

        if action == 'add':
            customer.current_points += amount
        elif action == 'deduct':
            customer.current_points = max(0, customer.current_points - amount)
        elif action == 'set':
            customer.current_points = max(0, amount)
        else:
            return jsonify({'error': 'Action must be "add", "deduct", or "set"'}), 400

        db.session.commit()
        return jsonify({
            'message': f'Points updated successfully for {customer.name}',
            'customer': customer.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update points: {str(e)}'}), 500

@admin_bp.route('/customer/<int:customer_id>/reward', methods=['PUT'])
@admin_required
def update_customer_reward(customer_id):
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        data = request.get_json() or {}
        action = data.get('action') # 'redeem' or 'add_reward'

        rules = get_active_loyalty_rules()
        threshold = rules.get('reward_threshold', 500)

        if action == 'redeem':
            if customer.current_points >= threshold:
                customer.current_points -= threshold
                customer.available_rewards += 1
                msg = f'{threshold} points successfully converted to 1 Free Pizza reward for {customer.name}!'
            else:
                return jsonify({'error': f'Customer needs at least {threshold} points to redeem a free pizza reward'}), 400
        elif action == 'add_reward':
            customer.available_rewards += 1
            msg = f'1 Free Pizza reward added for {customer.name}!'
        elif action == 'deduct_reward':
            customer.available_rewards = max(0, customer.available_rewards - 1)
            msg = f'1 Free Pizza reward deducted for {customer.name}'
        else:
            return jsonify({'error': 'Invalid reward action'}), 400

        db.session.commit()
        return jsonify({
            'message': msg,
            'customer': customer.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update reward: {str(e)}'}), 500

@admin_bp.route('/customer/<int:customer_id>/status', methods=['PUT'])
@admin_required
def toggle_customer_status(customer_id):
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        data = request.get_json() or {}
        status = data.get('status')
        if status not in ['active', 'disabled']:
            return jsonify({'error': 'Status must be active or disabled'}), 400

        customer.status = status
        db.session.commit()
        return jsonify({
            'message': f'Customer status updated to {status}',
            'customer': customer.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to toggle customer status: {str(e)}'}), 500

@admin_bp.route('/customer/<int:customer_id>', methods=['DELETE'])
@admin_required
def delete_customer(customer_id):
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        db.session.delete(customer)
        db.session.commit()
        return jsonify({'message': f'Customer {customer.name} deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete customer: {str(e)}'}), 500

@admin_bp.route('/loyalty-rules', methods=['GET'])
def get_loyalty_rules():
    try:
        rules = get_active_loyalty_rules()
        return jsonify({'rules': rules}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to fetch loyalty rules: {str(e)}'}), 500

@admin_bp.route('/loyalty-rules', methods=['PUT'])
@admin_required
def update_loyalty_rules():
    try:
        data = request.get_json() or {}
        
        rule = LoyaltyRule.query.first()
        if not rule:
            rule = LoyaltyRule()
            db.session.add(rule)

        if 'minimum_purchase' in data:
            try:
                rule.minimum_purchase = float(data['minimum_purchase'])
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid minimum_purchase value'}), 400

        if 'points_per_purchase' in data:
            try:
                rule.points_per_purchase = int(data['points_per_purchase'])
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid points_per_purchase value'}), 400

        if 'reward_threshold' in data:
            try:
                rule.reward_threshold = int(data['reward_threshold'])
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid reward_threshold value'}), 400

        if 'reward_name' in data and data['reward_name'].strip():
            rule.reward_name = data['reward_name'].strip()

        db.session.commit()
        return jsonify({
            'message': 'Loyalty rules updated successfully',
            'rules': rule.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update rules: {str(e)}'}), 500

@admin_bp.route('/credentials', methods=['PUT'])
@admin_required
def update_admin_credentials():
    try:
        data = request.get_json() or {}
        current_password = (data.get('current_password') or '').strip()
        new_username = (data.get('new_username') or '').strip()
        new_password = (data.get('new_password') or '').strip()

        admin_id = request.admin.get('admin_id')
        admin = Admin.query.get(admin_id) if admin_id else Admin.query.first()

        if not admin:
            admin = Admin.query.first()

        if not admin:
            return jsonify({'error': 'Admin account not found'}), 404

        if not current_password or not verify_password(admin.password_hash, current_password):
            return jsonify({'error': 'Current password is required and must be correct'}), 400

        if new_username:
            existing = Admin.query.filter_by(username=new_username).first()
            if existing and existing.admin_id != admin.admin_id:
                return jsonify({'error': 'Username already taken'}), 400
            admin.username = new_username

        if new_password:
            if len(new_password) < 4:
                return jsonify({'error': 'New password must be at least 4 characters long'}), 400
            admin.password_hash = hash_password(new_password)

        db.session.commit()

        new_token = generate_jwt_token(admin.admin_id, admin.username)

        return jsonify({
            'message': 'Admin credentials updated successfully!',
            'username': admin.username,
            'token': new_token
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update credentials: {str(e)}'}), 500

