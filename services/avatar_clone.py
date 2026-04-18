import streamlit as st
from pydantic import BaseModel, constr
import requests
import tempfile
import os
import pandas as pd
from util import video_utils
from util import storage_util
from util import file_util
import logging
import requests
from PIL import Image
from io import BytesIO
import asyncio
import aiohttp

logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)
import streamlit_antd_components as sac
host=st.secrets["host"]

async def fetch_image(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            content = await response.read()
            img = Image.open(BytesIO(content))
            return img

def avatars(headers,flag):
    col1,col2,col3,col4,col5,col6 = st.columns(6)
    columns=[col1,col2,col3,col4,col5,col6]

    try:
        response = requests.get(host+"/lip_sync/get_avatars",headers=headers,params={'share':flag,'limit':6})
        if response.status_code == 200:
            json_data = response.json()
            logger.info(json_data)
            if json_data["code"]=="0":
                idx=0
                image_urls=[]
                for avatar in json_data["data"]:
                    column=columns[idx]
                    column.markdown(f"<h3 style='font-size: 16px;'>{avatar['avatar']}</h3>", unsafe_allow_html=True)
                    cover_img_url=avatar['coverImg']
                    if cover_img_url:
                        if not cover_img_url.startswith("http"):
                            cover_img_url=storage_util.get_url(cover_img_url)
                        
                        try:
                            response = requests.get(cover_img_url)
                            img = Image.open(BytesIO(response.content))
                            column.image(img, use_column_width=True)
                        except Exception as e:
                            pass
                    idx=idx+1
            else:
                raise ValueError(json_data['msg'])
        else: 
            raise ValueError("未知服务异常，请稍后再试！")
    
    except Exception as e:
        st.error(file_util.excep(e)) 

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    st.subheader('形象复刻：快速制作您或TA的数字形象')

    #https://streamlit-emoji-shortcodes-streamlit-app-gwckff.streamlit.app/

    chosen_id = sac.tabs([
        sac.TabsItem (label="📹 上传数字形象"), 
        sac.TabsItem (label="👸 公共形象"),
        sac.TabsItem (label="👨‍💼 高保真形象复刻")
    ], return_index=True)

    class TextInput(BaseModel):
        text_input: constr(min_length=1)
        
    class EnglishInput(BaseModel):
        text_input: constr(max_length=16)

    try:
        # https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html
        if chosen_id == 0:
            
            # st.markdown('<div style="color:red;text-align:left;"><a href="https://github.com/Azure-Samples/Cognitive-Speech-TTS/blob/master/CustomVoice/script/Chinese%20(Mandarin%2C%20Simplified)_zh-CN/0000000001_0200000100_General.txt">建议朗读这里的中文语料素材</a></div>', unsafe_allow_html=True)
            # st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzkxMTYyNDE2Mw==&mid=2247484158&idx=1&sn=871fe8842209067d0be283062f49f291">不会用？参考下使用文档</a></div>', unsafe_allow_html=True)
            
            quotaLimit=0
            quotaUsed=0
            if access_token_value:
                response = requests.get(host+"/video/get_video_quota",headers=headers,params={'serviceName':'SHU_ZI_REN_ADD'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                    else:
                        st.error(json_data['msg'])

            avatar_name = st.text_input(":green[形象名字:10个字符以内]",key="avatar_name")
            uploaded_video = st.file_uploader(":green[上传单人视频，时长3分钟以内，1080P或者2K分辨率，大小不超过200M。mp4，mov格式。注意每一帧都要有露脸，侧脸幅度不可过大）]",type=["mp4","mov"], accept_multiple_files=False)
            col1,col2,col3=st.columns([4,2,4])
            submit_button = col2.button("提交生成", type="primary")

            if submit_button:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if quotaLimit>=0 and quotaUsed>=quotaLimit:
                    raise ValueError('您的额度不足，请订阅购买更多额度')
                # import re
                # if not re.match(r'^[a-zA-Z0-9]{1,10}$', avatar_name):
                    
                avatar_name=file_util.normalize_file_name(avatar_name)
                if avatar_name=='' or len(avatar_name)>10:
                    raise ValueError('形象名字10个字符以内，请重新输入')
                
                if uploaded_video:
                    with tempfile.TemporaryDirectory() as tempdir:
                        uploaded_video_name=access_token_value[0:10]+ "_"+file_util.normalize_file_name(uploaded_video.name)
                        uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                        with open(uploaded_video_file_path, 'wb') as f:
                            f.write(uploaded_video.getbuffer())
                        st.info('视频上传中...')
                        from util import storage_util
                        key=storage_util.upload(uploaded_video_file_path)
       
                        data = {
                            "avatarName": avatar_name,
                            "saveAs":True,
                            "videoUrl":storage_util.get_url(key)
                        }     
                        response = requests.post(host+"/lip_sync/add_avatar", data=data, headers=headers,timeout=(180,180))
                        if response.status_code == 200:
                            json_data = response.json()
                            if json_data["code"]=="0":
                                st.success("已经提交后台生成，预计耗时几分钟，你可以离开当前页面，完成之后可以在“我的形象”页面看到记录，有问题请及时联系客服！")
                            else:
                                raise ValueError(json_data["msg"])
                        else:
                            raise ValueError("未知服务异常，请稍后再试！")
                  
                else:
                    raise ValueError("请上传视频文件素材或者等待上传完成")
 
            st.divider()
            st.markdown('<div style="text-align: left;"><h3 style="font-size: 22px;">已上传视频形象</h3></div>', unsafe_allow_html=True)
            if access_token_value:
                video_utils.get_avatars(host,headers,'SHU_ZI_REN_ADD')

        elif chosen_id == 1:
            avatars(None,1) 
        
        elif chosen_id == 2:
            st.write('高保真形象复刻需要一对一单独定制，如有需要请准备5分钟左右口播视频（注意要讲话），微信联系客服：373055922，订制完之后才可以在线视频创作')

    except Exception as e:
        st.error(file_util.excep(e))
