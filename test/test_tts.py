import os
import requests,tempfile,logging

host = os.environ.get('API_SERVER', 'https://apiservice.zeabur.app')

logger = logging.getLogger(__name__)

data = {
"voiceId": 'senior_voice_qihang1',
 "text": '测试',
}
headers = {
 "Accept": "application/json",
 "Authorization": "Bearer " + os.environ.get('API_TOKEN', '')
}

response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'GLOBAL_VOICE_CLONE_CHARACTER'},timeout=(120,120))
if response.status_code == 200:
    json_data = response.json()
    if json_data["code"]=="0":
        characterLimit=json_data["data"]["quotaLimit"]
        characterUsed=json_data["data"]["quotaUsed"]
        expireDate=json_data["data"]["expireDate"]
print(response)