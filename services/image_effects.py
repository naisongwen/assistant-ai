import streamlit as st
import requests
import sys
import openai
import tempfile
from util import video_utils
from util import file_util
from util import image_util
from util import storage_util
from util import requests_util
import os
from util import ssh_connection
from streamlit_image_comparison import image_comparison
import logging
logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)
import extra_streamlit_components as stx

logger = logging.getLogger(__name__)

import streamlit_antd_components as sac

st.subheader('图像特效:展现不一样的风格:sunglasses:')
 
import traceback
from PIL import Image

def main():
    image_comparison(
        img1="assets/images/clay-src.jpg",
        img2="assets/images/clay-dist.jpg",
    )

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    openai.api_base  =  st.secrets["host"]+'/openai/v1'
    openai.api_key =   access_token_value
    host=st.secrets["host"]

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 风格变换"),
        sac.TabsItem (label="💰 服务与价格")], return_index=True)

    if chosen_id==1:
        st.write(':green[图像特效，目前只支持黏土风，其他风格陆续接入），参考价格见下表：]')

        data = {
            'AI绘画套餐权益': ['订阅费(元/月)','额度（张）'],
            '标准版': ['9.9','50'],
            '其他 ': ['Lets talk','']
        }
        import pandas as pd

        df = pd.DataFrame(data)
        st.table(df)
        st.divider()  
        
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'IMAGE_EFFECTS')

    else:
        if not access_token_value:
            from util import login_util
            login_util.account_tips()
        form_data = st.form("rmbg")               
        if access_token_value:
            response = requests.get(host+"/image/get_image_quota",headers=headers,params={'serviceName':'IMAGE_EFFECTS'})
            if response.status_code == 200:
                # 解析响应的JSON数据为Python对象
                json_data = response.json()
                # Show response message
                if json_data["code"]=="0":
                    voice_quota=json_data["data"]
                    quotaLimit=voice_quota["quotaLimit"]
                    quotaUsed=voice_quota["quotaUsed"]
                    avaliable_video_quota=quotaLimit-quotaUsed

                    expireDate=voice_quota["expireDate"]
                    form_data.info(f'当前服务可用额度:{quotaLimit} 张,已用:{quotaUsed}，有效期至：{expireDate}')
                else:
                    form_data.error(json_data['msg'])
        uploaded_image  =  form_data.file_uploader(":green[上传图像，大小不超过100M，jpeg,jpg，png格式]",type=["jpeg","jpg","png"], accept_multiple_files=False)

        # prompt = form_data.text_input(":red[请输入DALL-E3 Prompt]",placeholder='a beautiful girl')
        style = form_data.radio(":green[选择生成图像的风格：]",["黏土风"])
        col0,col1,col2 = form_data.columns([6,2,2])
        col0.markdown('<span style="color:red;">生成的的图像会展示在按钮下方，不要重复点击！</span>', unsafe_allow_html=True)
        submmit = col1.form_submit_button("🚴‍♂️提交生成", type="primary")
        load = col2.form_submit_button("🔁加载图像", type="primary")
        try:
            if submmit:
                if not access_token_value:
                    raise ValueError("请先登录") 
                if not uploaded_image:
                    raise ValueError("请上传图像") 

                with tempfile.TemporaryDirectory() as tempdir:
                    uploaded_image_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_image.name)
                    uploaded_image_path = os.path.join(tempdir, uploaded_image_name)
                    with open(uploaded_image_path, 'wb') as f:
                        f.write(uploaded_image.getbuffer())
                    image_util.resize_image(uploaded_image_path)
                    storage_util.upload(uploaded_image_path)
                    logger.info(f"{uploaded_image_name} uploaded")
                    st.info(f"图像 {uploaded_image_name} 已上传")
                    json = {
                        "imageFileUrl": uploaded_image_name,
                        "style": 'clay'
                    }  
                    result_image_url = requests_util.post_url_as_json(host+"/image/image_effects",headers=headers,data=None,params=json)
                    st.info('已提交图像到后台处理，稍后再加载图像...')
            if load:
                response = requests.post(host+"/image/load_image",headers=headers,params={'serviceName':"IMAGE_EFFECTS"})
                image_util.load_image(host,headers,{'serviceName':'IMAGE_EFFECTS'})  
        except Exception as e:
            st.error(file_util.excep(e))