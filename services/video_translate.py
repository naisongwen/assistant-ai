import streamlit as st
import tempfile
from util import video_utils
from util import file_util
import pandas as pd
import sys
import requests
import tempfile
import os
import streamlit_antd_components as sac
import logging

logger = logging.getLogger(__name__)

host=st.secrets["host"]

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    st.subheader("视频翻译 :sunglasses:")
    st.divider()

    
    chosen_id = sac.tabs([
        sac.TabsItem (label="📹 视频翻译"), 
        sac.TabsItem (label="🔎 历史记录")
    ], return_index=True)


    if chosen_id == 1:
        form_data = st.form("history")
        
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
                video_utils.get_history_records(host,headers,'VIDEO_TRANSLATE')
            except Exception as e:
                st.error(file_util.excep(e))
            
    else:
        st.markdown(":red[为保证服务质量，建议提供只包含单人声音和脸部的视频。音频不能有其它噪音，背景音等。]") 
        try:
            videoLimit=0
            videoUsed=0
            if access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }   
                data={
                    "serviceName":'VIDEO_TRANSLATE'
                }
                list_source_lang_options={"中文":"zh-CN"}
                list_target_lang_options={"英文":"en"}
                        
                col1, col2 = st.columns([4,6])
                selected_source_option = col1.selectbox("选择原语言", list(list_source_lang_options.keys()),key='source_lang')
                selected_target_option = col2.selectbox("选择目标语言", list(list_target_lang_options.keys()),key='target_lang')
                response = requests.get(host+"/video/get_video_quota",headers=headers,params=data)
                if response.status_code == 200:
                    json_data = response.json()
                    logger.info(json_data)
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        videoLimit=voice_quota["quotaLimit"] if voice_quota["quotaLimit"] else 0
                        videoUsed=voice_quota["quotaUsed"] if voice_quota["quotaUsed"] else 0
                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{videoLimit} 帧,已用:{videoUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
            else:
                from util import login_util
                login_util.account_tips()

            uploaded_video_file  = st.file_uploader(":green[上传只有单人脸的视频，大小200M以内，mp4格式]",type=["mp4"])
            model=None
            enhance=None
            lipSync=True
            mouthOpenness=0
            with st.expander("视频设置"):
                lipSync = st.checkbox('开启口型同步', value=True)

            col9, col10,col11 = st.columns([6,2,2])  
            col9.markdown('<span style="color:red;">生成的视频会展示在下面。请耐心等待，不要重复点击！</span>', unsafe_allow_html= True)
            submit_video = col10.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col11.button("🔁加载视频", type="primary")

            if submit_video: 
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if uploaded_video_file is not None:
                    videofilename=video_utils.normalize_file_name(access_token_value[-10:]+".mp4")
                    
                    with tempfile.TemporaryDirectory() as tempdir:
                        mp4_file_path = os.path.join(tempdir, videofilename)
                        
                        with open(mp4_file_path, 'wb') as f:
                            f.write(uploaded_video_file.getbuffer())

                        width,height,frame_rate,video_duration,_=video_utils.get_meta_info(mp4_file_path)
                        logger.info(f'duration：{mp4_file_path} {video_duration}')

                        # if frame_rate >30:
                        #     raise ValueError('视频帧率不能超过30')
                        
                        # if int(width)>1920 and int(height) >1080:
                        #     raise ValueError('视频分辨率不能超过1080P(1920*1080)')
                        total_frames=int(frame_rate*video_duration)

                        if total_frames>(videoLimit-videoUsed):
                            raise ValueError(f'可用额度：{videoLimit-videoUsed},当前视频需要：{total_frames}')
                        
                        logger.info(f"/tmp/{videofilename} uploaded")  
                        st.info(f"已上传视频：{videofilename}")
                
                        data = {
                            "videoUrl": f"/tmp/{videofilename}",
                            "lipSync":lipSync,
                            "model":'hd-2',
                            "frames":total_frames,
                        }          
                        response = requests.post(host+"/lip_sync/video_translate",headers=headers,json=data)
                        if response.status_code == 200:
                            json_data = response.json()
                            logger.info(json_data)
                            if json_data["code"]=="0":
                                logger.info(f"已成功提交视频{json_data['data']}")
                                st.info(f'已成功提交，预计需要等待{5*video_duration}秒，页面不会自动刷新，请稍后时不时点击 加载视频按钮查看')
                            else:
                                logger.error(json_data)
                                raise  ValueError(json_data["msg"])
                        else:
                            logger.error(f'{response.status_code},{response.text}')
                            raise  ValueError(f'{response.status_code},{response.text}')
                else:
                    raise ValueError('请上传视频文件')
                
            if load_vdieo:   
                if not access_token_value:
                    raise ValueError('请先登录')
                
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                video_utils.load_video(host,headers,'VIDEO_TRANSLATE')
                            
        except Exception as e:
            st.error(file_util.excep(e))