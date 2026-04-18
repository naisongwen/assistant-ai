import os
import requests

data={
    "id":'107',
    "status":'COMPLETED'
}

API_SERVER = os.environ.get('API_SERVER', 'https://apiservice.zeabur.app')

access_token = os.environ.get('API_TOKEN', '')

headers = {
    "Accept": "application/json",
    "Authorization": "Bearer "+ access_token
}

response = requests.post(API_SERVER+"/user/access_control",headers=headers,params = {"mac": "access_token"})