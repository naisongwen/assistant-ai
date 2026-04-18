import streamlit as st
import requests
import openai
import tempfile
from util import file_util
from util import image_util
import os
st.subheader('AI绘画:尽情释放您的创造力:sunglasses:')
 
import traceback
from PIL import Image

host=st.secrets["host"]
import logging
logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)
import streamlit_antd_components as sac
logger = logging.getLogger(__name__)

def main():

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    chosen_id = sac.tabs([
    sac.TabsItem (label="✍️ Stable Diffusion"),
       sac.TabsItem (label="💔 服务与价格")], return_index=True)

    if chosen_id== 0:
        if access_token_value:
            response = requests.get(host+"/image/get_image_quota",headers=headers,params={'serviceName':'MANAGED_IMAGE_GENERATE'})
            if response.status_code == 200:
                # 解析响应的JSON数据为Python对象
                json_data = response.json()
                # Show response message
                if json_data["code"]=="0":
                    voice_quota=json_data["data"]
                    quotaLimit=voice_quota["quotaLimit"]
                    quotaUsed=voice_quota["quotaUsed"]

                    expireDate=voice_quota["expireDate"]
                    st.info(f'当前服务可用额度:{quotaLimit} 张,已用:{quotaUsed}，有效期至：{expireDate}')
                else:
                    st.error(json_data['msg'])

        prompt = st.text_input(":red[请输入English Prompt]",placeholder='a beautiful girl')
        col1,col2,col3 = st.columns([7,1.5,1.5])
        col1.markdown('<span style="color:red;">生成的的图像会展示在输入框下面，没有出来之前不要重复点击！</span>', unsafe_allow_html=True)
        gen=col2.button("生成",type='primary')
        load=col3.button("重新加载",type='primary')
        if gen:
            try:
                if not access_token_value:
                    raise ValueError("请先登录")  
                data = {
                    "model": "dreamsharper",
                    "prompt": prompt,
                    "n": 1
                }  
                st.info('正在生成图像...')
                response = requests.post(host+"/image/generate",headers=headers,json=data)
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        logger.info(f"已提交{json_data['data']}")
                        st.info(f'已提交后台处理，预计需要等待10秒，页面不会自动刷新，请稍后时不时点击 加载按钮查看')
                    else:
                        logger.error(json_data)
                        raise  ValueError(json_data["msg"])
                else:
                    logger.info(f'image generations fail:{response.text}')
            except Exception as e:
                st.error(file_util.excep(e))
                
        if load:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }  
                image_util.load_image(host,headers,{'serviceName':"MANAGED_IMAGE_GENERATE"})
            except Exception as e:
                st.error(file_util.excep(e))

    elif chosen_id==1:
        st.write(':green[Stable Diffusion（dreamsharper XL），参考价格见下表：]')

        data = {
            'AI绘画套餐权益': ['订阅费(元/月)','SDXL额度（张）'],
            '标准版': ['19.9','200'],
            '其他 ': ['Lets talk','-']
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
            pay_utils.prepay(access_token_value,'IMAGE_GENERATION')
