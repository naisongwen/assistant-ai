import json
import os
import requests
import time

host = os.environ.get('API_HOST', 'https://api.mindtechassist.com:8443')
access_token_value = os.environ.get('API_TOKEN', '')
srcUrl = "http://www.ggniu.cn/test/nv.mp4"
wavUrl = "http://www.ggniu.cn/test/nv_voice.mp3"


headers = {
    "Accept": "application/json",
    "Authorization": "Bearer "+ access_token_value
}


def append_avatar(host, headers, videoUrl, name):
    print("add_avatar")
    data = {
        "avatarName": name,
        "videoUrl": videoUrl,
    }
    response = requests.post(host+"/lip_sync/add_avatar",headers=headers,data=data)
    print(response)
    print(response.json())


def video_create(host, headers, audioUrl, avatarId):
    print("video_create")
    data = {
        "avatarId": avatarId,
        "audioUrl": "",
        "text": "这款一体机设计简约而功能强大，集多种功能于一体，有效节省空间。其高清显示屏与流畅操作体验，为用户带来便捷高效的使用感受。无论是办公还是娱乐，都能轻松应对，是现代生活不可或缺的智能设备。"
    }
    response = requests.post(host+"/lip_sync/video_create",headers=headers,data=data)
    print(response)
    print(response.json())
    if response.status_code == 200:
        json_data = response.json()
        if json_data["code"]=="0":
            id = json_data["data"]["id"]
            return True, id
    return False, ""

data = {"id": 69678}
response = requests.post(host+"/lip_sync/get_lip_sync_by_id",headers=headers,data=data)
print(response)
print(response.json())