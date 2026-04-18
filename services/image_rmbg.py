import streamlit as st
import tempfile
from util import video_utils
from util import file_util
from util import storage_util
from util import image_util
import pandas as pd
import tempfile
import os
import extra_streamlit_components as stx

import logging

import streamlit_antd_components as sac

logger = logging.getLogger(__name__)

host=st.secrets["host"]

st.subheader('图像去背景：让您的图像别具一格:sunglasses:')

import requests

def main():
    from streamlit_image_comparison import image_comparison

    # render image-comparison
    image_comparison(
        img1="assets/images/image_withbg.jpg",
        img2="assets/images/image_nobg.jpg",
    )
    st.divider() 

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 图像换背景"),
        sac.TabsItem (label="✍️ 历史记录"),
        sac.TabsItem (label="💔 服务与价格")],return_index=True)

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
                image_util.get_history_records(host,headers,'IMAGE_RMBG')
            except Exception as e:
                st.error(file_util.excep(e))

    elif chosen_id == 2:
    
        st.write('图像去背景服务基本计费方案如下，其他需求欢迎微信联系')

        data = {
            '视频换背景产品': ['订阅费(元/月)','处理张数','超出部分合成（元/张）'],
            '标准版': ['9.9','20','0.5']
        }

        df = pd.DataFrame(data)

        st.table(df)

        st.divider()
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'IMAGE_RMBG')

    else:
        try:
            avaliable_video_quota=0
            if access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }  
                response = requests.get(host+"/image/get_image_quota",headers=headers,params={'serviceName':'IMAGE_RMBG'})
                if response.status_code == 200:
                    json_data = response.json()
                    # Show response message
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
            
            uploaded_image  = st.file_uploader(":green[上传带背景的图像，大小不超过20M，png,jpg]",type=["png","jpg"])

            col1, col2,col3 = st.columns([7,1.5,1.5])
            col1.markdown('<span style="color:red;">结果图像会展示在按钮下方，没有出来之前不要重复点击！</span>', unsafe_allow_html=True)
            submmit = col2.button("🚶‍♂️提交生成", type="primary")
            load_image = col3.button("🔁加载图像", type="primary")
            if submmit:
                if not access_token_value:
                    raise ValueError('请先登录')
                if 1>avaliable_video_quota:
                    raise ValueError(f'额度不足，请充值')
                if not uploaded_image:
                    raise ValueError('请上传带背景的图像')
                                
                with tempfile.TemporaryDirectory() as tempdir:
                    uploaded_video_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_image.name)
                    uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                    with open(uploaded_video_file_path, 'wb') as f:
                        f.write(uploaded_image.getbuffer())
                    
                    storage_util.upload(uploaded_video_file_path)
                    logger.info(f"{uploaded_video_name} uploaded")
                    st.info(f"图像 {uploaded_video_name} 已上传")

                    files = {'file': uploaded_image}  
                    response = requests.post(host+"/image/rmbg",headers=headers,files=files)
                    if response.status_code == 200:
                        json_data = response.json()
                        logger.info(json_data)
                        if json_data["code"]=="0":
                            logger.info(f"图像已上传")
                            st.info(f'图像已上传，稍等片刻再加载结果图像')
                        else:
                            logger.error(json_data)
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')
    
            if load_image:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                image_util.load_image(host,headers,{'serviceName':'IMAGE_RMBG'})  
        except Exception as e:
           st.error(file_util.excep(e))

