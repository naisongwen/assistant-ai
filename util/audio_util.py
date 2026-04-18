import wave
import requests
from urllib.parse import urlparse
import tempfile
from util import storage_util
from util import file_util
import streamlit as st
import html

def get_wav_duration(file_path):
    with wave.open(file_path,'r') as wav_file:
        frames = wav_file.getnframes()
        rate = wav_file.getframerate()
        duration = frames / float(rate)
        return duration
    
import logging
logger = logging.getLogger(__name__)

def get_quota(host,headers,data):
    response = requests.get(host+"/audio/get_audio_quota",headers=headers,params=data)
    if response.status_code == 200:
        json_data = response.json()
        logger.info(json_data)
        if json_data["code"]=="0":
            voice_quota=json_data["data"]
            videoLimit=voice_quota["quotaLimit"] if voice_quota["quotaLimit"] else 0
            videoUsed=voice_quota["quotaUsed"] if voice_quota["quotaUsed"] else 0
            expireDate=voice_quota["expireDate"]
            st.info(f'当前服务可用额度:{videoLimit} 秒,已用:{videoUsed}，有效期至：{expireDate}')
            return videoUsed,videoLimit
        else:
            st.error(json_data['msg'])
            return 0,0

def display(remote_url):
    retries=0
    audio_path=None

    while retries<3:
        try:
            with tempfile.NamedTemporaryFile(suffix='.wav',delete=False) as tmp_file:
                response = requests.get(remote_url)
                for chunk in response.iter_content(chunk_size=4096):
                    if chunk:
                        tmp_file.write(chunk)
                tmp_file.flush()
                audio_path = tmp_file.name
            break
        except Exception as e:
            print(e)
            import time
            time.sleep(1)
            retries+=1
    if audio_path:
        st.audio(audio_path, format='audio/wav')


def tts(host,headers,json):
    response = requests.post(host+"/voice/tts", json=json,headers=headers,stream=True,timeout=(120,120))
    if response.status_code == 200:
        json_data = response.json()
        if json_data["code"]=="0":
            remote_url=json_data["data"]
            from util import storage_util
            remote_url=storage_util.get_url(remote_url)
            st.info('音频URL：'+remote_url)
            display(remote_url)
            
        else:
            st.error(json_data['msg'])
    else:
        logger.info(response.text)
        st.error(response.text)

def fetch_latest_audio(host,headers,serviceName):
    response = requests.post(host+"/voice/query_latest_tts",headers=headers,params={'serviceName':serviceName},timeout=(120,120))
    if response.status_code == 200:
        json_data = response.json()
        if json_data["code"]=="0":
            data=json_data["data"]
            if data['status']=='COMPLETED':
                remote_url=storage_util.get_url(data['resultUrl'])
                st.info('音频URL：'+remote_url)
                display(remote_url)
            elif data['status']=='FAILED':
                st.info('音频生成失败')
            else:
                st.info('音频正在生成，请稍等再试')
            
            
        else:
            raise ValueError(json_data["msg"])

def load_audio(host,headers,serviceName):
    response = requests.post(host+"/audio/load_audio",headers=headers,params={'serviceName':serviceName},timeout=(30,60))
    if response.status_code == 200:
        json_data = response.json()
        if json_data["code"]=="0":
            data=json_data["data"]
            remote_url = data["resultUrl"]
            remote_url=storage_util.get_url(remote_url)
            st.info('音频URL：'+remote_url)
            #display(remote_url)
        else:
            raise  ValueError(json_data["msg"])
    else:
        logger.error(f'{response.status_code},{response.text}')
        raise  ValueError(f'{response.status_code},{response.text}')

def get_history_records(host,headers,serviceName):
    response = requests.get(host+"/audio/get_audio_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data=response.json()
        if json_data["code"]=="0":
            videoName=[file_util.get_file_name(video["prompt"]) for video in json_data["data"]]
            quota=[video["quota"] for video in json_data["data"]]
            status=[image["status"] for image in json_data["data"]]
            createdDate=[video["createDate"] for video in json_data["data"]]
            resultUrl=[video["resultUrl"] for video in json_data["data"]]

            data = {
                '音频名称': videoName,
                '时长（秒）': quota,
                '处理状态': status,
                '提交时间': createdDate,
                '查看音频': resultUrl
            }
            import pandas as pd
            df = pd.DataFrame(data)
            def generate_link(url):
                if not url:
                    return ""
                if not url.startswith('http'):
                    url=storage_util.get_url(url)
                return f'<a href="{url}">查看</a>'
    
            df['查看音频'] = df['查看音频'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
        else:
            st.error(json_data["msg"])

def get_voice_clone_records(host,headers,serviceName):
    response = requests.get(host+"/audio/get_audio_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data = response.json()
        # Show response message
        if json_data["code"]=="0":
            audioName=[file_util.get_file_name(audio["prompt"]) for audio in json_data["data"]]
            status=[audio["status"] for audio in json_data["data"]]
            createdDate=[audio["createDate"] for audio in json_data["data"]]
            data = {
                '声音名称': audioName,
                '处理状态': status,
                '提交时间': createdDate,
            }
            import pandas as pd
            df = pd.DataFrame(data)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
        else:
            st.error(json_data["msg"])


def get_voice_clone_history_records(host,headers,serviceName):
    response = requests.get(host+"/voice/get_voice_clone_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        # 解析响应的JSON数据为Python对象
        json_data = response.json()
        # Show response message
        if json_data["code"]=="0":
            # print(json_data["data"][1]['md5'])
            length=[len(record["prompt"]) for record in json_data["data"]]
            createdDate=[record["createDate"] for record in json_data["data"]]
            prompt=[html.escape(record["prompt"]) for record in json_data["data"]]
            status=[record["status"] for record in json_data["data"]]
            resultUrl=[video["resultUrl"] for video in json_data["data"]]
            data = {
                '生成时间': createdDate,
                '字符数': length,
                '文案内容': prompt,
                '处理状态': status,
                '查看音频': resultUrl
            }
            import pandas as pd
            def generate_link(url):
                url=storage_util.get_url(url)
                return f'<a href="{url}">查看</a>'

                
            df = pd.DataFrame(data)
            df['查看音频'] = df['查看音频'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
            st.write("注：请及时下载保存，过期清理")
        else:
            st.error(json_data["msg"])
