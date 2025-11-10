"""
Comprehensive unit tests for ACEest Fitness Flask application
"""

import pytest
import json
from datetime import datetime


class TestHealthEndpoints:
    """Test health check and info endpoints"""
    
    def test_health_check(self, client):
        """Test health check endpoint returns 200 and correct data"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'ACEest Fitness API'
        assert 'version' in data
        assert 'timestamp' in data
    
    def test_index(self, client):
        """Test index endpoint returns API information"""
        response = client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['service'] == 'ACEest Fitness & Gym Management System'
        assert 'endpoints' in data
        assert 'health' in data['endpoints']


class TestCategoryEndpoints:
    """Test category-related endpoints"""
    
    def test_get_categories(self, client):
        """Test getting all workout categories"""
        response = client.get('/api/categories')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Warm-up' in data['categories']
        assert 'Workout' in data['categories']
        assert 'Cool-down' in data['categories']
        assert 'met_values' in data


class TestWorkoutEndpoints:
    """Test workout-related endpoints"""
    
    def test_get_workouts_empty(self, client):
        """Test getting workouts when none exist"""
        response = client.get('/api/workouts')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['count'] == 0
        assert len(data['workouts']) == 0
    
    def test_add_workout_success(self, client):
        """Test successfully adding a workout"""
        workout_data = {
            'workout': 'Running',
            'duration': 30,
            'category': 'Workout'
        }
        response = client.post('/api/workouts',
                              data=json.dumps(workout_data),
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['workout']['workout'] == 'Running'
        assert data['workout']['duration'] == 30
        assert data['workout']['category'] == 'Workout'
        assert 'calories' in data['workout']
        assert 'id' in data['workout']
    
    def test_add_workout_missing_data(self, client):
        """Test adding workout with missing data"""
        response = client.post('/api/workouts',
                              data=json.dumps({}),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_add_workout_missing_workout_name(self, client):
        """Test adding workout without workout name"""
        workout_data = {'duration': 30}
        response = client.post('/api/workouts',
                              data=json.dumps(workout_data),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'required' in data['error'].lower()
    
    def test_add_workout_invalid_duration(self, client):
        """Test adding workout with invalid duration"""
        workout_data = {
            'workout': 'Running',
            'duration': 'invalid',
            'category': 'Workout'
        }
        response = client.post('/api/workouts',
                              data=json.dumps(workout_data),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_add_workout_negative_duration(self, client):
        """Test adding workout with negative duration"""
        workout_data = {
            'workout': 'Running',
            'duration': -10,
            'category': 'Workout'
        }
        response = client.post('/api/workouts',
                              data=json.dumps(workout_data),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_add_workout_invalid_category(self, client):
        """Test adding workout with invalid category"""
        workout_data = {
            'workout': 'Running',
            'duration': 30,
            'category': 'InvalidCategory'
        }
        response = client.post('/api/workouts',
                              data=json.dumps(workout_data),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'category' in data['error'].lower()
    
    def test_get_workout_by_id(self, client):
        """Test getting a specific workout by ID"""
        # First add a workout
        workout_data = {
            'workout': 'Cycling',
            'duration': 45,
            'category': 'Workout'
        }
        add_response = client.post('/api/workouts',
                                   data=json.dumps(workout_data),
                                   content_type='application/json')
        workout_id = json.loads(add_response.data)['workout']['id']
        
        # Now get it by ID
        response = client.get(f'/api/workouts/{workout_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['workout']['id'] == workout_id
        assert data['workout']['workout'] == 'Cycling'
    
    def test_get_workout_not_found(self, client):
        """Test getting a non-existent workout"""
        response = client.get('/api/workouts/999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_delete_workout(self, client):
        """Test deleting a workout"""
        # First add a workout
        workout_data = {
            'workout': 'Swimming',
            'duration': 60,
            'category': 'Workout'
        }
        add_response = client.post('/api/workouts',
                                   data=json.dumps(workout_data),
                                   content_type='application/json')
        workout_id = json.loads(add_response.data)['workout']['id']
        
        # Delete it
        response = client.delete(f'/api/workouts/{workout_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        
        # Verify it's deleted
        get_response = client.get(f'/api/workouts/{workout_id}')
        assert get_response.status_code == 404
    
    def test_delete_workout_not_found(self, client):
        """Test deleting a non-existent workout"""
        response = client.delete('/api/workouts/999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_get_workouts_by_category(self, client):
        """Test getting workouts filtered by category"""
        # Add workouts to different categories
        client.post('/api/workouts',
                   data=json.dumps({'workout': 'Stretching', 'duration': 10, 'category': 'Warm-up'}),
                   content_type='application/json')
        client.post('/api/workouts',
                   data=json.dumps({'workout': 'Running', 'duration': 30, 'category': 'Workout'}),
                   content_type='application/json')
        
        # Get Warm-up workouts
        response = client.get('/api/workouts/category/Warm-up')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['category'] == 'Warm-up'
        assert data['count'] == 1
        assert data['workouts'][0]['workout'] == 'Stretching'
    
    def test_get_workouts_by_invalid_category(self, client):
        """Test getting workouts with invalid category"""
        response = client.get('/api/workouts/category/InvalidCategory')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_workout_summary(self, client):
        """Test workout summary endpoint"""
        # Add multiple workouts
        workouts_to_add = [
            {'workout': 'Stretching', 'duration': 10, 'category': 'Warm-up'},
            {'workout': 'Running', 'duration': 30, 'category': 'Workout'},
            {'workout': 'Yoga', 'duration': 15, 'category': 'Cool-down'}
        ]
        for workout in workouts_to_add:
            client.post('/api/workouts',
                       data=json.dumps(workout),
                       content_type='application/json')
        
        # Get summary
        response = client.get('/api/workouts/summary')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['summary']['total_workouts'] == 3
        assert data['summary']['total_duration'] == 55
        assert 'total_calories' in data['summary']
        assert 'by_category' in data['summary']


class TestUserEndpoints:
    """Test user-related endpoints"""
    
    def test_get_users_empty(self, client):
        """Test getting users when none exist"""
        response = client.get('/api/users')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['count'] == 0
    
    def test_create_user_minimal(self, client):
        """Test creating user with minimal data"""
        user_data = {'name': 'John Doe'}
        response = client.post('/api/users',
                              data=json.dumps(user_data),
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['user']['name'] == 'John Doe'
        assert 'id' in data['user']
    
    def test_create_user_complete(self, client):
        """Test creating user with complete profile"""
        user_data = {
            'name': 'Jane Smith',
            'regn_id': 'REG001',
            'age': 25,
            'gender': 'F',
            'height': 165,
            'weight': 60
        }
        response = client.post('/api/users',
                              data=json.dumps(user_data),
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['user']['name'] == 'Jane Smith'
        assert data['user']['age'] == 25
        assert 'bmi' in data['user']
        assert 'bmr' in data['user']
        assert data['user']['bmi'] > 0
        assert data['user']['bmr'] > 0
    
    def test_create_user_missing_name(self, client):
        """Test creating user without name"""
        user_data = {'age': 30}
        response = client.post('/api/users',
                              data=json.dumps(user_data),
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_get_user_by_id(self, client):
        """Test getting a specific user by ID"""
        # Create user
        user_data = {'name': 'Test User'}
        create_response = client.post('/api/users',
                                      data=json.dumps(user_data),
                                      content_type='application/json')
        user_id = json.loads(create_response.data)['user']['id']
        
        # Get user
        response = client.get(f'/api/users/{user_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['user']['id'] == user_id
    
    def test_get_user_not_found(self, client):
        """Test getting a non-existent user"""
        response = client.get('/api/users/999')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_update_user(self, client):
        """Test updating user profile"""
        # Create user
        user_data = {'name': 'Original Name', 'age': 25}
        create_response = client.post('/api/users',
                                      data=json.dumps(user_data),
                                      content_type='application/json')
        user_id = json.loads(create_response.data)['user']['id']
        
        # Update user
        update_data = {'name': 'Updated Name', 'age': 26}
        response = client.put(f'/api/users/{user_id}',
                             data=json.dumps(update_data),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['user']['name'] == 'Updated Name'
        assert data['user']['age'] == 26
    
    def test_update_user_not_found(self, client):
        """Test updating a non-existent user"""
        update_data = {'name': 'Test'}
        response = client.put('/api/users/999',
                             data=json.dumps(update_data),
                             content_type='application/json')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_update_user_recalculate_bmi_bmr(self, client):
        """Test that BMI and BMR are recalculated on update"""
        # Create user with complete profile
        user_data = {
            'name': 'Test User',
            'age': 30,
            'gender': 'M',
            'height': 180,
            'weight': 80
        }
        create_response = client.post('/api/users',
                                      data=json.dumps(user_data),
                                      content_type='application/json')
        user_id = json.loads(create_response.data)['user']['id']
        original_bmi = json.loads(create_response.data)['user']['bmi']
        
        # Update weight
        update_data = {'weight': 75}
        response = client.put(f'/api/users/{user_id}',
                             data=json.dumps(update_data),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['bmi'] != original_bmi
        assert data['user']['weight'] == 75


class TestIntegration:
    """Integration tests combining multiple features"""
    
    def test_user_workout_integration(self, client):
        """Test adding workout with user_id for accurate calorie calculation"""
        # Create user with specific weight
        user_data = {
            'name': 'Fitness User',
            'age': 28,
            'gender': 'M',
            'height': 175,
            'weight': 75
        }
        user_response = client.post('/api/users',
                                    data=json.dumps(user_data),
                                    content_type='application/json')
        user_id = json.loads(user_response.data)['user']['id']
        
        # Add workout with user_id
        workout_data = {
            'workout': 'Running',
            'duration': 30,
            'category': 'Workout',
            'user_id': user_id
        }
        workout_response = client.post('/api/workouts',
                                       data=json.dumps(workout_data),
                                       content_type='application/json')
        assert workout_response.status_code == 201
        workout = json.loads(workout_response.data)['workout']
        assert workout['user_id'] == user_id
        assert workout['calories'] > 0
    
    def test_multiple_workouts_summary(self, client):
        """Test comprehensive workout tracking scenario"""
        # Add multiple workouts across categories
        workouts = [
            {'workout': 'Warm-up Jog', 'duration': 5, 'category': 'Warm-up'},
            {'workout': 'Bench Press', 'duration': 20, 'category': 'Workout'},
            {'workout': 'Squats', 'duration': 15, 'category': 'Workout'},
            {'workout': 'Stretching', 'duration': 10, 'category': 'Cool-down'}
        ]
        
        for workout in workouts:
            client.post('/api/workouts',
                       data=json.dumps(workout),
                       content_type='application/json')
        
        # Check summary
        summary_response = client.get('/api/workouts/summary')
        summary = json.loads(summary_response.data)['summary']
        
        assert summary['total_workouts'] == 4
        assert summary['total_duration'] == 50
        assert summary['by_category']['Warm-up']['count'] == 1
        assert summary['by_category']['Workout']['count'] == 2
        assert summary['by_category']['Cool-down']['count'] == 1
