import os

upoad_wav_url='https://mindtech4lipsync.s3.us-east-2.amazonaws.com/B463E614DC_108.12.WAV'
upoad_video_url='https://mindtech4lipsync.s3.us-east-2.amazonaws.com/B463E614DC_895027e25995e78e2b2a6db82b621c21.mp4'
duration=79.714104

data = {
  "wavUrl": upoad_wav_url,
  "videoUrl": upoad_video_url,
  "maxSec": (int)(float(duration))
 }

import requests
access_token = os.environ.get('API_TOKEN', '')

headers = {
    "Accept": "application/json",
    "Authorization": "Bearer "+ access_token
}

API_SERVER = os.environ.get('API_SERVER', 'https://apiservice.zeabur.app')

files = [('videoFile', ('FILE2.MP4', open('f:/video/fenged10s.mp4', 'rb')))]

response = requests.post(API_SERVER+"/lip_sync/video_translate_external",files=files, headers=headers)

if response.status_code == 200:
    json_data = response.json()
    print(json_data)
    if json_data["code"] !="0":
        print(json_data["msg"])
else:
    print(f'response code:{response.status_code},response text:{response.text}')

response = requests.post(API_SERVER+"/lip_sync/load_video_external",headers=headers,params={'serviceName':'VIDEO_TRANSLATE'})
if response.status_code == 200:
  import tempfile
  with tempfile.NamedTemporaryFile(suffix='.mp4',delete=False) as tmp_file:
    for chunk in response.iter_content(chunk_size=4096):
        if chunk:
            tmp_file.write(chunk)
    tmp_file.flush()
  video_path = tmp_file.name
  print(video_path)

else:
    print(f'response code:{response.status_code},response text:{response.text}')