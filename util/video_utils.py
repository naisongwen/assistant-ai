import wave
import requests
import os
import json
from urllib.parse import urlparse
import tempfile
from util import storage_util
from util import file_util
import streamlit as st
import re


def get_wav_duration(file_path):
    with wave.open(file_path,'r') as wav_file:
        frames = wav_file.getnframes()
        rate = wav_file.getframerate()
        duration = frames / float(rate)
        return duration
    
import logging
import subprocess
logger = logging.getLogger(__name__)

def get_duration(file_path):
    # command = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', file_path]
    command = 'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 '+file_path
    process = subprocess.run(command, cwd='.',shell=True,capture_output=True, text=True)
    logging.info("Command:%s", command)
    if process.returncode == 0:
        duration = float(process.stdout.strip())
        return duration
    else:
        logging.info("Exit code:%d", process.returncode)
        logging.info("Output:%s", process.stdout)
        logging.info("Error:%s", process.stderr)
        raise Exception('ffprobe')
    
def get_meta_info(file_path):
    # command = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', file_path]
    command = 'ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of json '+file_path
    result = subprocess.run(command, cwd='.',shell=True,capture_output=True, text=True)
    logging.info("Command:%s", command)
    if result.returncode == 0:
        output_json = json.loads(result.stdout)
        video_info = output_json['streams'][0]
        print(output_json)
        width = video_info['width']
        height = video_info['height']
        frame_rate = video_info['r_frame_rate']
        frame_rate_int = int(eval(frame_rate))
        duration = float(output_json['format']['duration'])
        total_frames = int(frame_rate_int * duration)
        return width,height,frame_rate_int,duration,total_frames
    else:
        logging.info("Exit code:%d", result.returncode)
        logging.info("Output:%s", result.stdout)
        logging.info("Error:%s", result.stderr)
        raise Exception('ffprobe')
    
def replace_audio_in_video(input_video,input_audio,result_video):
    command = f'ffmpeg -i {input_video}  -i {input_audio} -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 -y {result_video}'
    process = subprocess.run(command, cwd='.',shell=True,capture_output=True, text=True)
    logging.info("Command:%s", command)
    
def rest_video_fps(input_video,result_video):
    command = f'ffmpeg -i {input_video} -r 25 -y {result_video}'
    process = subprocess.run(command, cwd='.',shell=True,capture_output=True, text=True)
    logging.info("Command:%s", command)

from moviepy.editor import VideoFileClip

def get_video_duration(file_path):

    # 使用VideoFileClip加载视频
    clip = VideoFileClip(file_path)

    # 获取视频时长
    duration = clip.duration

    # 关闭视频文件
    clip.close()
    return duration

def normalize_file_name(file_name):
    # 去掉特殊符号
    cleaned_file_name = re.sub(r'[!@#$%^&*()+={}\s[\];:"<>?【】,]', '', file_name)
    return cleaned_file_name

def download_video(video_url,dir='/tmp'):
    parsed_url = urlparse(video_url)
    file_name = parsed_url.path.split('/')[-1]

    # 本地文件路径来保存视频
    local_file_path =  os.path.join(dir,file_name)

    # 发起 GET 请求下载视频
    response = requests.get(video_url)

    # 检查响应状态码是否为 200 (成功)
    if response.status_code == 200:
        # 将视频内容写入本地文件
        with open(local_file_path, 'wb') as f:
            f.write(response.content)
        logging.info(f'视频已成功保存到本地文件：{local_file_path}')
        return local_file_path
    else:
        raise EOFError('下载视频时出现错误，无法保存到本地文件。')
    

def load_video(host,headers,serviceName):
    response = requests.post(host+"/video/load_video",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data = response.json()
        logger.info("load_video:"+(str)(json_data))
        if json_data["code"]=="0":
            data=json_data['data']
            result_video_url = data['resultUrl']
            remote_url=storage_util.get_url(result_video_url)
            st.info('视频URL：'+remote_url)
                #st.video(remote_url,format='video/mp4')

                # local_video_path=f"{tempdir}/{video_name}{extension}"
                # logger.info(f'downloading video from {result_video_url} to {local_video_path}')
                # ssh_connection.fetch_file(f'{result_video_url}',local_video_path)   
                # if os.path.exists(local_video_path):
                #     if extension =='.mp4':
                #         st.video(local_video_path, format='video/mp4')
                #     else:
                #         st.image(local_video_path, use_column_width=True)
                # else:
                #     st.error('视频加载失败')
        else:
            raise  ValueError(json_data["msg"])

    else:
        logger.error(f'{response.status_code},{response.text}')
        raise  ValueError(f'{response.status_code},{response.text}')
   
def get_lip_sync(host,headers,serviceName):
    response = requests.post(host+"/lip_sync/get_lip_sync",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data = response.json()
        logger.info("load_lip_sync:"+(str)(json_data))
        if json_data["code"]=="0":
            data=json_data['data']
            result_video_url = data['resultUrl']
            #remote_url=storage_util.get_url(result_video_url)
            st.info('视频URL：'+result_video_url)
                #st.video(remote_url,format='video/mp4')

                # local_video_path=f"{tempdir}/{video_name}{extension}"
                # logger.info(f'downloading video from {result_video_url} to {local_video_path}')
                # ssh_connection.fetch_file(f'{result_video_url}',local_video_path)   
                # if os.path.exists(local_video_path):
                #     if extension =='.mp4':
                #         st.video(local_video_path, format='video/mp4')
                #     else:
                #         st.image(local_video_path, use_column_width=True)
                # else:
                #     st.error('视频加载失败')
        else:
            raise  ValueError(json_data["msg"])

    else:
        logger.error(f'{response.status_code},{response.text}')
        raise  ValueError(f'{response.status_code},{response.text}')

def get_avatars(host,headers,serviceName):
    response = requests.get(host+"/video/get_video_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data=response.json()
        if json_data["code"]=="0":
            videoName=[file_util.get_file_name(video["prompt"]) for video in json_data["data"]]
            status=[image["status"] for image in json_data["data"]]
            avatarId=[image["resultUrl"] for image in json_data["data"]]
            createdDate=[video["createDate"] for video in json_data["data"]]
            
            data = {
                '形象名称': videoName,
                '形象ID': avatarId,
                '处理状态': status,
                '提交时间': createdDate
            }
            import pandas as pd
            df = pd.DataFrame(data)
                
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
        else:
            st.error(json_data["msg"])

def get_lipsync_records(host,headers,serviceName):
    response = requests.get(host+"/lip_sync/get_video_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data=response.json()
        if json_data["code"]=="0":
            videoName=[file_util.get_file_name(video["prompt"]) for video in json_data["data"]]
            quota=[video["quota"] for video in json_data["data"]]
            status=[image["status"] for image in json_data["data"]]
            createdDate=[video["createDate"] for video in json_data["data"]]
            resultUrl=[video["resultUrl"] for video in json_data["data"]]

            data = {
                '视频名称': videoName,
                '视频帧': quota,
                '处理状态': status,
                '提交时间': createdDate,
                '查看视频': resultUrl
            }
            import pandas as pd
            df = pd.DataFrame(data)
            def generate_link(url):
                if not url or url=='' or not url.endswith('.mp4'):
                    return ""
                elif not url.startswith('http'):
                    addr=storage_util.get_url(url)
                    return f'<a href="{addr}">查看</a>'
                else:
                    return f'<a href="{url}">查看</a>'
                    
                
            df['查看视频'] = df['查看视频'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
            st.write("注：请及时下载保存，过期清理")
        else:
            st.error(json_data["msg"])
            
def get_history_records(host,headers,serviceName):
    response = requests.get(host+"/video/get_video_records",headers=headers,params={'serviceName':serviceName})
    if response.status_code == 200:
        json_data=response.json()
        if json_data["code"]=="0":
            videoName=[file_util.get_file_name(video["prompt"]) for video in json_data["data"]]
            quota=[video["quota"] for video in json_data["data"]]
            status=[image["status"] for image in json_data["data"]]
            createdDate=[video["createDate"] for video in json_data["data"]]
            resultUrl=[video["resultUrl"] for video in json_data["data"]]

            data = {
                '视频名称': videoName,
                '视频帧': quota,
                '处理状态': status,
                '提交时间': createdDate,
                '查看视频': resultUrl
            }
            import pandas as pd
            df = pd.DataFrame(data)
            def generate_link(url):
                if not url or url=='' or not url.endswith('.mp4'):
                    return ""
                elif not url.startswith('http'):
                    addr=storage_util.get_url(url)
                    return f'<a href="{addr}">查看</a>'
                else:
                    return f'<a href="{url}">查看</a>'
                    
                
            df['查看视频'] = df['查看视频'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
            st.write("注：请及时下载保存，过期清理")
        else:
            st.error(json_data["msg"])

def get_img_sync_history_records(host,headers):
    response = requests.get(host+"/video/get_video_records",headers=headers,params={'serviceName':'IMAGE_LIP_SYNC'})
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
                '音频时长（取整的分钟）': quota,
                '处理状态': status,
                '提交时间': createdDate,
                '查看视频': resultUrl
            }
            import pandas as pd
            df = pd.DataFrame(data)
            def generate_link(url):
                if not url or not url.endswith('.mp4'):
                    return ""
                else:
                    #key=file_util.get_file_name(url)
                    return f'<a href="{url}">查看</a>'
                
            df['查看视频'] = df['查看视频'].apply(generate_link)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
            st.write("注：请及时下载保存，过期清理")
        else:
            st.error(json_data["msg"])
