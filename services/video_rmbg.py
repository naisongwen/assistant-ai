import streamlit as st
from pydantic import BaseModel, constr
import tempfile
from util import video_utils
from util import file_util
from util import storage_util
from util import ssh_connection
from util import requests_util
import pandas as pd
import sys
import traceback
import tempfile
import os
import extra_streamlit_components as stx

import logging

import streamlit_antd_components as sac

logger = logging.getLogger(__name__)

def show_api_unavailable_warning():
    st.warning("⚠️ API服务暂不可用，请联系管理员")
    st.markdown("**可能的原因：**")
    st.markdown("- 后端服务未启动")
    st.markdown("- API配置未正确设置")
    st.markdown("- 网络连接问题")

import requests

def main():
    host = requests_util.get_api_host()
    if not host:
        show_api_unavailable_warning()
        return
    
    st.subheader('视频换背景：创意换背景，让您的视频独具魅力:sunglasses:')
    
    col1, col2 = st.columns(2)

    with col1:
        col1.markdown("<h3 style='font-size: 16px;'>原视频</h3>", unsafe_allow_html=True)
        col1.video("assets/videos/src_rmbg.mp4", format='video/mp4')
    with col2:
        col2.markdown("<h3 style='font-size: 16px;'>去背景视频</h3>", unsafe_allow_html=True)
        col2.video("assets/videos/dist_rmbg.mp4", format='video/mp4')
        
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None


    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 视频换背景"),
        sac.TabsItem (label="✍️ 历史记录")],return_index=True)

    if chosen_id == 1:
        form_data = st.form("record")
        col1, col2 = form_data.columns([8,3])
        gen = col2.form_submit_button("查历史记录",type='primary')
        if gen:
            try:
                avaliable_video_quota=0
                
                if not access_token_value:
                    raise ValueError('请先登录')
                
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }   
                video_utils.get_history_records(host,headers,'VIDEO_RMBG')
            except Exception as e:
                st.error(file_util.excep(e))
    else:
        try:
            if access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }  
                response = requests.get(host+"/video/get_video_quota",headers=headers,params={'serviceName':'VIDEO_RMBG'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                        avaliable_video_quota=quotaLimit-quotaUsed

                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{quotaLimit} 帧,已用:{quotaUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
            else:
                from util import login_util
                login_util.account_tips()
            
            uploaded_video  = st.file_uploader(":green[上传带背景的视频，大小不超过100M，mp4格式，3分钟以内]",type=["mp4"])

            uploaded_dist_image=None
            # with st.expander("高级设置"):
            #     uploaded_dist_image  =  st.file_uploader(":green[上传新的背景图像，如果不上传背景，视频背景为绿幕，大小不超过100M，jpeg,jpg，png格式]",type=["jpeg","jpg","png"], accept_multiple_files=False)

            col1, col2,col3 = st.columns([7,1.5,1.5])
            col1.markdown('<span style="color:red;">生成的视频会展示在按钮下方，没有出来之前不要重复点击！</span>', unsafe_allow_html=True)
            submmit = col2.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col3.button("🔁加载视频", type="primary")
            if submmit:
                if not access_token_value:
                    raise ValueError('请先登录')
                if not uploaded_video:
                    raise ValueError('请上传带背景的视频')
                                
                #files = [('files', (uploaded_image.name,uploaded_image))]
                with tempfile.TemporaryDirectory() as tempdir:
                    upload_dir='/tmp/'+access_token_value[0:10]

                    uploaded_video_name=access_token_value[0:10]+ "_"+file_util.normalize_file_name(uploaded_video.name)
                    uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                    with open(uploaded_video_file_path, 'wb') as f:
                        f.write(uploaded_video.getbuffer())
                    
                    total_frames=1
                    if uploaded_video.name.endswith(".mp4"):
                        width,height,frame_rate,video_duration,_=video_utils.get_meta_info(uploaded_video_file_path)
                        if video_duration>60:
                            raise ValueError('视频时长限定在1分钟以内,请重新上传')
                        total_frames=int(frame_rate*video_duration)
                        
                    if total_frames>avaliable_video_quota:
                        raise ValueError(f'可用额度：{avaliable_video_quota},当前视频(图像)需要：{total_frames}')
                    st.info('视频上传中...')
                    storage_util.upload(uploaded_video_file_path)
                    logger.info(f"{uploaded_video_name} uploaded")
                    st.info(f"视频 {uploaded_video_name} 已上传")

                    data={
                        'videoUrl':uploaded_video_name,
                    }

                    if uploaded_dist_image:
                        uploaded_dist_bg_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_dist_image.name)
                        uploaded_dist_bg_path = os.path.join(tempdir, uploaded_dist_bg_name)
                        with open(uploaded_dist_bg_path, 'wb') as f:
                            f.write(uploaded_dist_image.getbuffer())
                        #ssh_connection.upload_file(f'{uploaded_dist_bg_path}',f"{upload_dir}/{uploaded_dist_bg_name}")
                        storage_util.upload(uploaded_dist_bg_path)
                        logger.info(f"{uploaded_dist_bg_name} uploaded")
                        st.info(f"新的背景图像 {uploaded_dist_bg_name} 已上传")
                        data['bgImg']=f"{upload_dir}/{uploaded_dist_bg_name}"

                    response = requests.post(host+"/video/rmbg",headers=headers,data=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        if json_data["code"]=="0":
                            st.info(f'已提交服务器处理，请稍等再加载视频，预计等待{2*total_frames}秒，页面不会自动刷新，请稍后时不时点击 加载视频按钮查看')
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
                video_utils.load_video(host,headers,'VIDEO_RMBG')  
        except Exception as e:
           st.error(file_util.excep(e))

