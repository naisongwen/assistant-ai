import streamlit as st
from pydantic import BaseModel, constr
import requests
import tempfile
import os
from util import storage_util
import pandas as pd
from util import video_utils
from util import file_util
import logging

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)
import streamlit_antd_components as sac

def main():
    st.subheader('视频创作：现在开始您的数字艺术创作之旅吧 :sunglasses:')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }   

    host=st.secrets["host"]

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 视频创作"),
        sac.TabsItem(label="🔎 创作记录")], return_index=True)

    class TextInput(BaseModel):
        text_input: constr(min_length=1)
        
    class EnglishInput(BaseModel):
        text_input: constr(max_length=16)

    # https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html
    if chosen_id == 1:
        form_data = st.form("history")
        model=form_data.radio('选择使用的模型',['高级模型','专家模型','资深专家模型'])
        col1, col2,col3 = form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查历史记录", type="primary")

        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }
                if model.startswith('专家模型'):   
                    service_name='LIP_SYNC'
                elif model.startswith('资深专家模型'):   
                    service_name='SENIOR_LIP_SYNC'
                else:
                    service_name='SHU_ZI_REN'
                video_utils.get_lipsync_records(host,headers,service_name)
            except Exception as e:
                st.error(file_util.excep(e))
            
    else:
        try:
            videoLimit=0
            videoUsed=0
            wavUrl=None
            voiceId=None
            voice_text=None
            selected_speech_option=None
            uploaded_audio_file=None

            if not access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ ''
                } 

            if access_token_value:
                data={
                    "serviceName":'SHU_ZI_REN'
                }
                response = requests.get(host+"/video/get_video_quota",headers=headers,params=data)
                if response.status_code == 200:
                    json_data = response.json()
                    logger.info(json_data)
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        videoLimit=voice_quota["quotaLimit"] if voice_quota["quotaLimit"] else 0
                        videoUsed=voice_quota["quotaUsed"] if voice_quota["quotaUsed"] else 0
                        expireDate=voice_quota["expireDate"]
                        st.info(f'高级模型可用额度:{videoLimit} 帧,已用:{videoUsed} 帧，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
            else:
                from util import login_util
                login_util.account_tips()
            drive_mode=st.radio('驱动方式',['声音驱动','文本驱动'])
            col1, col2 = st.columns([6,4])
            list_avatars_kv={}
            list_speech_options={'使用视频中声音(仅支持资深专家模型)':''}

            response = requests.get(host+"/lip_sync/get_avatars",headers=headers,params={'share':-1,'limit':100})
            if response.status_code == 200:
                json_data = response.json()
                if json_data["code"]=="0":
                    list_avatars_kv={f'{avatar["avatar"]}({avatar["avatarId"]})':avatar for avatar in json_data["data"]}

            selected_figure_option = col2.selectbox(":green[选择数字形象]",list_avatars_kv.keys())
    
            if drive_mode=='文本驱动':
                response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"isDeleted": False,"isBuiltin": True,"venture": 'managed'},timeout=(120,120))
                if response.status_code == 200:
                    json_data = response.json()
                    #print(json_data)
                    if json_data["code"]=="0":
                        list_speech_options1={voice["voiceName"]:voice["voiceId"] for voice in json_data["data"]}
                        list_speech_options.update(list_speech_options1)
                
                # response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"isDeleted": False,"isBuiltin": True,"venture": 'elevenlab'},timeout=(120,120))
                # if response.status_code == 200:
                #     json_data = response.json()
                #     #print(json_data)
                #     if json_data["code"]=="0":
                #         list_speech_options2={voice["voiceName"]:voice["voiceId"] for voice in json_data["data"]}
                #         list_speech_options.update(list_speech_options2)

                selected_speech_option = col1.selectbox(":green[选择数字声音]", list(list_speech_options.keys()))
                voice_text = st.text_area(":green[输入转换文本]",max_chars=3000, placeholder="在这里输入文本,支持中、英",height=300,key="voice_text")

            else:
                uploaded_audio_file  =  col1.file_uploader(":green[上传单人说话,无噪音的音频，大小不超过200M，mp3,m4a,wav格式]",type=["mp3","m4a","wav"], accept_multiple_files=False)

            # col3, col4 = st.columns([5,5])
            model=st.radio('选择模型（专家模型当前仅支持声音驱动）',['高级模型','专家模型','资深专家模型'])
            col9, col10,col11 = st.columns([6,2,2])  
            col9.markdown('<span style="color:red;">提交生成后大约1-2分钟后再点击加载视频！</span>', unsafe_allow_html= True)
            submit_video = col10.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col11.button("🔁加载视频", type="primary")

            if submit_video: 
                if not access_token_value:
                    raise ValueError('请先登录')
                if not selected_figure_option:
                    raise ValueError('请先选择一个数字形象')
        
                
                if selected_speech_option:
                    voiceId=list_speech_options[selected_speech_option]
                    voice_text=TextInput(text_input=voice_text).text_input
                else:
                    if not uploaded_audio_file:
                        raise ValueError('请上传音频')
                    audiofilename=video_utils.normalize_file_name(access_token_value[-10:]+"_"+uploaded_audio_file.name)
                    
                    with tempfile.TemporaryDirectory() as tempdir:
                        wav_file_path = os.path.join(tempdir, audiofilename)
                        logger.info(uploaded_audio_file.name)
                        with open(wav_file_path, 'wb') as f:
                            f.write(uploaded_audio_file.getbuffer())

                        audio_duration=video_utils.get_duration(wav_file_path)
                        logger.info(f'duration：{audiofilename} {audio_duration}')
                        if audio_duration>180:
                           raise ValueError('音频不能超过180秒')
                        # if videoLimit>=0 and (videoLimit-videoUsed)<25*audio_duration:
                        #     raise ValueError('您的额度不足，请充值续费以继续使用当前服务')
                        st.info('音频上传中...')
                        wavUrl=storage_util.upload(wav_file_path)
                        logger.info(f"{audiofilename} uploaded")
                        st.info("已上传音频："+audiofilename)

                st.info(':green[正在提交，请稍等...]')
                data = {
                    "voiceId": voiceId,
                    "avatarId": list_avatars_kv[selected_figure_option]["avatarId"],
                    "text": voice_text,
                    "type":"tts",
                    "venture":"managed",
                    "audioUrl": wavUrl,
                    "enhance": False
                }          
                if model.startswith('专家模型'):
                    srcUrl=list_avatars_kv[selected_figure_option]['srcUrl']
                    if not srcUrl or srcUrl=="":
                        raise ValueError('没有数字形象')
                    if not wavUrl or wavUrl=="":
                        raise ValueError('当前模型暂不支持文本驱动，请选择音频驱动')
                    data = {
                        "videoUrl": storage_util.get_url(srcUrl),
                        "audioUrl": storage_util.get_url(wavUrl),
                        "model": model
                    }
                    logger.info(data)
                    response = requests.post(host+"/lip_sync/submit_lip_sync",headers=headers,data=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        logger.info(json_data)
                        if json_data["code"]=="0":
                            logger.info(f"已成功提交视频{json_data['data']}")
                            st.info(f'已提交后台处理，页面不会自动刷新，请稍后时不时点击加载视频按钮查看处理状态')
                        else:
                            logger.error(json_data)
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')
                        
                elif model.startswith('资深专家模型'):
                    avatarId=list_avatars_kv[selected_figure_option]['avatarId']
                    if not avatarId or avatarId=="":
                        raise ValueError('没有选择数字形象')
                    data = {
                        "avatarId": avatarId,
                        "audioUrl": storage_util.get_url(wavUrl) if wavUrl else "",
                        "text": voice_text if voice_text else "",
                    }
                    logger.info(data)
                    response = requests.post(host+"/lip_sync/video_create",headers=headers,data=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        logger.info(json_data)
                        if json_data["code"]=="0":
                            logger.info(f"已成功提交视频{json_data['data']}")
                            st.info(f'已提交后台处理，页面不会自动刷新，请稍后点击加载视频按钮查看处理状态')
                        else:
                            logger.error(json_data)
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')
                else:
                    logger.info(data)
                    response = requests.post(host+"/lip_sync/shuziren",headers=headers,json=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        logger.info(json_data)
                        if json_data["code"]=="0":
                            logger.info(f"已成功提交视频{json_data['data']}")
                            st.info(f'已提交后台处理，页面不会自动刷新，请稍后时不时点击加载视频按钮查看状态')
                        else:
                            logger.error(json_data)
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')

            if load_vdieo:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }    
                if model.startswith('专家模型'):   
                    video_utils.get_lip_sync(host,headers,'LIP_SYNC')
                elif model.startswith('资深专家模型'):   
                    video_utils.get_lip_sync(host,headers,'SENIOR_LIP_SYNC')
                else:
                    video_utils.load_video(host,headers,'SHU_ZI_REN')
                            
        except Exception as e:
            st.error(file_util.excep(e))

