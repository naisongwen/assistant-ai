import wave
import requests
import os
import json
from urllib.parse import urlparse
from util import storage_util
from util import file_util
import streamlit as st
    
import logging
logger = logging.getLogger(__name__)
    

def load_copywriting(host,headers,serviceName):
    response = requests.post(host+"/copywriting/load",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data = response.json()
        logger.info("load_copywriting:"+(str)(json_data))
        #st.info(json_data)
        if json_data["code"]=="0":
            data=json_data['data']
            result_video_url = data['resultUrl']
            remote_url=storage_util.get_url(result_video_url)
            st.info('文案URL：'+remote_url)
            response = requests.get(remote_url)
            if response.status_code == 200:
                # 直接以utf-8格式进行解码处理
                text = response.content.decode('utf-8')
                st.info(text)
        else:
            st.error(json_data["msg"])

    else:
        logger.error(f'{response.status_code},{response.text}')
        raise  ValueError(f'{response.status_code},{response.text}')

def get_history_records(host,headers,serviceName):
    response = requests.get(host+"/copywriting/get_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data=response.json()
        if json_data["code"]=="0":
            subject=[file_util.get_file_name(video["prompt"]) for video in json_data["data"]]
            status=[image["status"] for image in json_data["data"]]
            createdDate=[video["createDate"] for video in json_data["data"]]
            resultUrl=[video["resultUrl"] for video in json_data["data"]]

            data = {
                '主题名称': subject,
                '处理状态': status,
                '提交时间': createdDate,
                '查看文案': resultUrl
            }
            import pandas as pd
            df = pd.DataFrame(data)
            def generate_link(url):
                if not url:
                    return ""
                if not url.startswith('http'):
                    url=storage_util.get_url(url)
            
                return f'<a href="{url}">查看</a>'
                    
                
            df['查看文案'] = df['查看文案'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
            st.write("注：请及时下载保存，过期清理")
        else:
            st.error(json_data["msg"])
