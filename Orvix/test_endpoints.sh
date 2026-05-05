#!/bin/bash
set -e

# Register
echo "Registering user..."
REGISTER_RES=$(curl -s -X POST http://localhost:8000/api/auth/register -H "Content-Type: application/json" -d '{"email":"adaptive1@test.com","password":"testpassword123","full_name":"Adaptive User"}')
echo "Register Response: $REGISTER_RES"

# Login
echo "\nLogging in..."
LOGIN_RES=$(curl -s -X POST http://localhost:8000/api/auth/login -H "Content-Type: application/x-www-form-urlencoded" -d "username=adaptive1@test.com&password=testpassword123")
echo "Login Response: $LOGIN_RES"
TOKEN=$(echo $LOGIN_RES | grep -oP '"access_token":"\K[^"]+')

echo "\nToken: $TOKEN"

# Unauthenticated Test
echo "\nTesting unauthenticated access..."
curl -s -w "\nHTTP Status: %{http_code}\n" -X GET http://localhost:8000/api/v1/user/progress

# Authenticated Test
echo "\nTesting roadmap generation..."
curl -s -w "\nHTTP Status: %{http_code}\n" -X POST http://localhost:8000/api/v1/roadmap/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"career_goal":"DevOps Engineer", "experience_level":"Beginner"}'

