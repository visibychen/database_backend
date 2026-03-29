import requests

url = "http://127.0.0.1:5000/auth/register"

data = {
    "username": "user_email_1",
    "email": "user_email_1@example.com",
    "password": "123456789"
}

res = requests.post(url, json=data)
print(res.status_code)
print(res.json())

