import streamlit as st
from pydantic import BaseModel, constr
import requests
import os
import tempfile
import streamlit_antd_components as sac
import pandas as pd
from util import video_utils
from util import file_util
from util import storage_util

import traceback

st.subheader('唱歌数字人：支持多语言 :sunglasses:')

import logging
logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

host=st.secrets["host"]

class TextInput(BaseModel):
    text_input: constr(min_length=1)
    
class EnglishInput(BaseModel):
    text_input: constr(max_length=16)

# https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html

def main():
    # container = st.container()
    # col1, col2 = container.columns([5,5])
    
    # with col1:
    #     # 显示视频文件
    #     col1.markdown("<h3 style='font-size: 16px;'>效果1</h3>", unsafe_allow_html=True)
    #     col1.video("assets/videos/liudehua.mp4", format='video/mp4')
    
    # with col2:
    #     # 显示视频文件
    #     col2.markdown("<h3 style='font-size: 16px;'>效果2</h3>", unsafe_allow_html=True)
    #     col2.video("assets/videos/denglijun.mp4", format='video/mp4')
    
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }  

    chosen_id = sac.tabs([
    sac.TabsItem(label="✍️ 歌声视频"),
    sac.TabsItem(label="🔎 历史记录")], return_index=True)

    if chosen_id == 1:
        form_data = st.form("history")
        
        col1, col2, col3 = form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查历史记录", type="primary")
        access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }   
                video_utils.get_img_sync_history_records(host,headers)
            except Exception as e:
                st.error(file_util.excep(e))
            
    else:
        st.markdown(":green[支持多语言歌声驱动视频形象]") 
        try:
            videoLimit=0
            videoUsed=0
            if access_token_value: 
                data={
                    "serviceName":'JUNIOR_LIP_SYNC'
                }
                response = requests.get(host+"/video/get_video_quota",headers=headers,params=data)
                if response.status_code == 200:
                    json_data = response.json()
                    logger.info(json_data)
                    # Show response message
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        videoLimit=voice_quota["quotaLimit"] if voice_quota["quotaLimit"] else 0
                        videoUsed=voice_quota["quotaUsed"] if voice_quota["quotaUsed"] else 0
                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{videoLimit},已用:{videoUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
                else:
                    st.error('查询服务余额出错')
            else:
                from util import login_util
                login_util.account_tips()

            uploaded_wav_file  =  st.file_uploader(":green[上传说话或者唱歌音频，3分钟以内，mp3,m4a,wav格式]",type=["mp3","wav","m4a"], accept_multiple_files=False)
            uploaded_video_file  = st.file_uploader(":green[上传形象视频，大小200M以内]",type=["mp4"])
            enhance=None

            col9, col10,col11 = st.columns([6,2,2])  
            col9.markdown('<span style="color:red;">提交生成后大约3-5分钟后再点击加载视频！</span>', unsafe_allow_html= True)
        
            submit_video = col10.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col11.button("🔁加载视频", type="primary")

            if submit_video:
                if not access_token_value:
                    raise ValueError('请先登录')
                if videoLimit>0 and (videoLimit-videoUsed)<=0:
                    raise ValueError(f'额度已经用完，请充值后继续使用当前服务')
                st.info("正在上传，请稍后...")
                if uploaded_wav_file is not None and uploaded_video_file is not None:
                    wavfilename=video_utils.normalize_file_name(access_token_value[-10:]+"_"+uploaded_wav_file.name)
                    videofilename=video_utils.normalize_file_name(access_token_value[-10:]+"_"+uploaded_video_file.name)
                    
                    with tempfile.TemporaryDirectory() as tempdir:
                        wav_file_path = os.path.join(tempdir, wavfilename)
                        mp4_file_path = os.path.join(tempdir, videofilename)

                        with open(wav_file_path, 'wb') as f:
                            f.write(uploaded_wav_file.getbuffer())

                        audio_duration=video_utils.get_duration(wav_file_path)
                        logger.info(f'duration：{wavfilename} {audio_duration}')
                        if audio_duration>180:
                            raise ValueError('音频不能超过180秒,请重新上传')
                        
                        audioUrl=storage_util.upload(wav_file_path)
                        logger.info(f"/tmp/{wavfilename} uploaded")
                        st.info("已上传音频："+wavfilename)
                        
                        total_frames=audio_duration*25
                        with open(mp4_file_path, 'wb') as f:
                            f.write(uploaded_video_file.getbuffer())
                        
                        # from PIL import Image
                        # def get_image_size(image_path):
                        #     with Image.open(image_path) as img:
                        #         width, height = img.size
                        #         return width, height
                        #width, height = get_image_size(mp4_file_path)
                        #logger.info(f"Width:, {width},Height:,{height}")
                        # if not width & 1==0 or not height & 1 ==0:
                        #     raise ValueError(f'图片宽和高都应该是2的倍数，当前图像分辨率为{width}*{height}')
   
                        videoUrl=storage_util.upload(mp4_file_path)
                        logger.info(f"/tmp/{videofilename} uploaded")  
                        st.info(f"{videofilename} 已上传...")
                        # if not videoUrl.endswith('.mp4'):
                        #     data = {
                        #         "audioUrl":storage_util.get_url(audioUrl),
                        #         "imgUrl": storage_util.get_url(videoUrl),
                        #     }          
                        #     response = requests.post(host+"/lip_sync/submit_img_lip_sync",headers=headers,data=data)
                        #     if response.status_code == 200:
                        #         logger.info(f"已成功提交图像")
                        #         st.info(f'已成功提交，稍后再加载视频，预计需要等待几分钟')
                        #     else:
                        #         logger.error(f'{response.status_code},{response.text}')
                        #         raise  ValueError(f'{response.status_code},{response.text}')
                        data = {
                            "videoUrl": storage_util.get_url(videoUrl),
                            "audioUrl": storage_util.get_url(audioUrl),
                            "model": "多语言模型"
                        }
                        logger.info(data)
                        response = requests.post(host+"/lip_sync/submit_lip_sync",headers=headers,data=data)
                        if response.status_code == 200:
                            json_data = response.json()
                            logger.info(json_data)
                            if json_data["code"]=="0":
                                logger.info(f"已成功提交视频{json_data['data']}")
                                st.info(f'已成功提交，稍后再加载视频，预计需要等待几分钟')
                            else:
                                logger.error(json_data)
                                raise  ValueError(json_data["msg"])
                        else:
                            logger.error(f'{response.status_code},{response.text}')
                            raise  ValueError(f'{response.status_code},{response.text}')
                            
                else:
                    raise ValueError('请上传音频和视频')
            if load_vdieo:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                video_utils.get_lip_sync(host,headers,'JUNIOR_LIP_SYNC')
                            
        except Exception as e:
           st.error(file_util.excep(e))
