"""
ACEest Fitness & Gym Management System - Flask Web Application
Version: 1.2.0
Description: Category-based workouts with calorie tracking and MET calculations
"""

from flask import Flask, request, jsonify
from datetime import datetime
import os

app = Flask(__name__)

# In-memory storage (will be replaced with database in later versions)
workouts = {"Warm-up": [], "Workout": [], "Cool-down": []}
users = {}

# MET (Metabolic Equivalent of Task) values for different categories
MET_VALUES = {
    "Warm-up": 3.0,
    "Workout": 6.0,
    "Cool-down": 2.5
}

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'service': 'ACEest Fitness API',
        'version': '1.2.0',
        'timestamp': datetime.now().isoformat()
    }), 200

# Root endpoint
@app.route('/', methods=['GET'])
def index():
    """API information endpoint"""
    return jsonify({
        'service': 'ACEest Fitness & Gym Management System',
        'version': '1.2.0',
        'endpoints': {
            'health': '/health',
            'workouts': '/api/workouts',
            'users': '/api/users',
            'categories': '/api/categories'
        }
    }), 200

# Category endpoints
@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all workout categories"""
    return jsonify({
        'success': True,
        'categories': list(workouts.keys()),
        'met_values': MET_VALUES
    }), 200

# Workout endpoints
@app.route('/api/workouts', methods=['GET'])
def get_workouts():
    """Get all workouts across all categories"""
    all_workouts = []
    for category, workout_list in workouts.items():
        for workout in workout_list:
            workout_copy = workout.copy()
            workout_copy['category'] = category
            all_workouts.append(workout_copy)
    
    return jsonify({
        'success': True,
        'count': len(all_workouts),
        'workouts': all_workouts,
        'by_category': workouts
    }), 200

@app.route('/api/workouts/category/<category>', methods=['GET'])
def get_workouts_by_category(category):
    """Get workouts by category"""
    if category not in workouts:
        return jsonify({
            'success': False,
            'error': f'Category {category} not found. Available: {list(workouts.keys())}'
        }), 404
    
    return jsonify({
        'success': True,
        'category': category,
        'count': len(workouts[category]),
        'workouts': workouts[category]
    }), 200

@app.route('/api/workouts', methods=['POST'])
def add_workout():
    """Add a new workout with category and calorie calculation"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    workout_name = data.get('workout')
    duration = data.get('duration')
    category = data.get('category', 'Workout')
    user_id = data.get('user_id')
    
    if not workout_name or not duration:
        return jsonify({
            'success': False,
            'error': 'Both workout and duration are required'
        }), 400
    
    if category not in workouts:
        return jsonify({
            'success': False,
            'error': f'Invalid category. Available: {list(workouts.keys())}'
        }), 400
    
    try:
        duration = int(duration)
        if duration <= 0:
            raise ValueError("Duration must be positive")
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Duration must be a positive number'
        }), 400
    
    # Calculate calories burned
    weight = 70  # Default weight in kg
    if user_id and user_id in users:
        weight = users[user_id].get('weight', 70)
    
    met = MET_VALUES.get(category, 5.0)
    # Calories = (MET * 3.5 * weight in kg / 200) * duration in minutes
    calories = (met * 3.5 * weight / 200) * duration
    
    # Generate unique ID across all categories
    total_workouts = sum(len(w) for w in workouts.values())
    
    workout_entry = {
        'id': total_workouts + 1,
        'workout': workout_name,
        'duration': duration,
        'category': category,
        'calories': round(calories, 2),
        'met': met,
        'user_id': user_id,
        'timestamp': datetime.now().isoformat()
    }
    
    workouts[category].append(workout_entry)
    
    return jsonify({
        'success': True,
        'message': f'{workout_name} added to {category} successfully',
        'workout': workout_entry
    }), 201

@app.route('/api/workouts/<int:workout_id>', methods=['GET'])
def get_workout(workout_id):
    """Get a specific workout by ID"""
    for category, workout_list in workouts.items():
        workout = next((w for w in workout_list if w['id'] == workout_id), None)
        if workout:
            workout_copy = workout.copy()
            workout_copy['category'] = category
            return jsonify({
                'success': True,
                'workout': workout_copy
            }), 200
    
    return jsonify({
        'success': False,
        'error': 'Workout not found'
    }), 404

@app.route('/api/workouts/<int:workout_id>', methods=['DELETE'])
def delete_workout(workout_id):
    """Delete a workout by ID"""
    for category, workout_list in workouts.items():
        workout = next((w for w in workout_list if w['id'] == workout_id), None)
        if workout:
            workouts[category] = [w for w in workout_list if w['id'] != workout_id]
            return jsonify({
                'success': True,
                'message': 'Workout deleted successfully'
            }), 200
    
    return jsonify({
        'success': False,
        'error': 'Workout not found'
    }), 404

@app.route('/api/workouts/summary', methods=['GET'])
def get_workout_summary():
    """Get workout summary with statistics"""
    total_duration = 0
    total_calories = 0
    category_stats = {}
    
    for category, workout_list in workouts.items():
        cat_duration = sum(w['duration'] for w in workout_list)
        cat_calories = sum(w['calories'] for w in workout_list)
        total_duration += cat_duration
        total_calories += cat_calories
        
        category_stats[category] = {
            'count': len(workout_list),
            'duration': cat_duration,
            'calories': round(cat_calories, 2)
        }
    
    return jsonify({
        'success': True,
        'summary': {
            'total_workouts': sum(len(w) for w in workouts.values()),
            'total_duration': total_duration,
            'total_calories': round(total_calories, 2),
            'by_category': category_stats
        }
    }), 200

# User endpoints
@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user with enhanced profile"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    name = data.get('name')
    regn_id = data.get('regn_id')
    age = data.get('age')
    gender = data.get('gender', 'M').upper()
    height_cm = data.get('height')
    weight_kg = data.get('weight')
    
    if not name:
        return jsonify({
            'success': False,
            'error': 'Name is required'
        }), 400
    
    user_id = len(users) + 1
    user_data = {
        'id': user_id,
        'name': name,
        'regn_id': regn_id,
        'age': age,
        'gender': gender,
        'height': height_cm,
        'weight': weight_kg,
        'created_at': datetime.now().isoformat()
    }
    
    # Calculate BMI and BMR if height and weight provided
    if height_cm and weight_kg:
        try:
            height_m = float(height_cm) / 100
            weight = float(weight_kg)
            bmi = weight / (height_m ** 2)
            user_data['bmi'] = round(bmi, 2)
            
            # Calculate BMR using Mifflin-St Jeor Equation
            if age:
                age_val = int(age)
                if gender == 'M':
                    bmr = 10 * weight + 6.25 * float(height_cm) - 5 * age_val + 5
                else:
                    bmr = 10 * weight + 6.25 * float(height_cm) - 5 * age_val - 161
                user_data['bmr'] = round(bmr, 0)
        except (ValueError, TypeError):
            pass
    
    users[user_id] = user_data
    
    return jsonify({
        'success': True,
        'message': 'User created successfully',
        'user': users[user_id]
    }), 201

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all users"""
    return jsonify({
        'success': True,
        'count': len(users),
        'users': list(users.values())
    }), 200

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID"""
    user = users.get(user_id)
    
    if not user:
        return jsonify({
            'success': False,
            'error': 'User not found'
        }), 404
    
    return jsonify({
        'success': True,
        'user': user
    }), 200

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user profile"""
    user = users.get(user_id)
    
    if not user:
        return jsonify({
            'success': False,
            'error': 'User not found'
        }), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    # Update allowed fields
    for field in ['name', 'age', 'gender', 'height', 'weight']:
        if field in data:
            users[user_id][field] = data[field]
    
    # Recalculate BMI and BMR if needed
    if 'height' in data or 'weight' in data:
        height_cm = users[user_id].get('height')
        weight_kg = users[user_id].get('weight')
        if height_cm and weight_kg:
            try:
                height_m = float(height_cm) / 100
                weight = float(weight_kg)
                bmi = weight / (height_m ** 2)
                users[user_id]['bmi'] = round(bmi, 2)
                
                age = users[user_id].get('age')
                gender = users[user_id].get('gender', 'M')
                if age:
                    age_val = int(age)
                    if gender == 'M':
                        bmr = 10 * weight + 6.25 * float(height_cm) - 5 * age_val + 5
                    else:
                        bmr = 10 * weight + 6.25 * float(height_cm) - 5 * age_val - 161
                    users[user_id]['bmr'] = round(bmr, 0)
            except (ValueError, TypeError):
                pass
    
    users[user_id]['updated_at'] = datetime.now().isoformat()
    
    return jsonify({
        'success': True,
        'message': 'User updated successfully',
        'user': users[user_id]
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
