import streamlit as st
import openai 
import requests
import sys 
import traceback
import logging
import pandas as pd
import streamlit_antd_components as sac
import logging
from util import text_utils
from util import file_util
from util import requests_util

logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# pip install streamlit openai streamlit-pills

# https://github.com/openai/openai-cookbook/blob/main/examples/How_to_stream_completions.ipynb
from streamlit_pills import pills
from streamlit_chat import message

st.subheader("文案创作 :sunglasses: 做您身边的智能文案助手")

import extra_streamlit_components as stx

def excep(e):
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    logger.error(f"{error_msg}")


def show_api_unavailable_warning():
    st.warning("⚠️ API服务暂不可用，请联系管理员")
    st.markdown("**可能的原因：**")
    st.markdown("- 后端服务未启动")
    st.markdown("- API配置未正确设置")
    st.markdown("- 网络连接问题")

def main():
    host = requests_util.get_api_host()
    if not host:
        show_api_unavailable_warning()
        return
    
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    openai.api_base  =  host + '/openai/v1'
    openai.api_key =   access_token_value

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    logger = logging.getLogger(__name__)

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 文案创作"),
        sac.TabsItem (label="👨‍💼 对标账号"),
        sac.TabsItem(label="🔎 创作记录")
        ], return_index=True)

    if chosen_id == 2:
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
                text_utils.get_history_records(host,headers,'ADVANCED_LLM_CHAT')
            except Exception as e:
                st.error(file_util.excep(e))

    elif chosen_id == 1:
        st.write('工程师正在开发，敬请期待')

    else:
        try:
            params={'serviceName':('ADVANCED_LLM_CHAT')}
            if access_token_value:
                response = requests.get(st.secrets["host"]+"/copywriting/get_quota",headers=headers,params=params)
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        quota=json_data["data"]
                        quotaLimit=quota["quotaLimit"]
                        quotaUsed=quota["quotaUsed"]
                        expireDate=quota["expireDate"]

                        st.info(f'当前模型可用额度:{quotaLimit} 条 ,已用:{quotaUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])

                else:
                    logger.error(f'{response.status_code},{response.text}')
                    raise  ValueError(f'{response.status_code},{response.text}')
            else:
                from util import login_util
                login_util.account_tips()

            subject=st.text_area(":green[请输入您的问题关键字，让AI帮你写文案]",key='question',value="幼儿英语学习")
            col1, col2,col3 = st.columns([6,2,2])  
            col1.markdown('<span style="color:red;">生成的文案会展示在按钮下方</span>', unsafe_allow_html=True)
            submit = col2.button("🚶‍♂️提交生成", type="primary")
            load = col3.button("🔁加载文案", type="primary")

            if submit: 
                if not access_token_value:
                    raise ValueError('请先登录')
                if subject=='':
                    raise ValueError('请输入主题关键字')
                data = {
                    "subject": subject
                }          
                response = requests.post(host+"/copywriting/submit",headers=headers,data=data)
                if response.status_code == 200:
                    json_data = response.json()
                    logger.info(json_data)
                    if json_data["code"]=="0":
                        st.info(f"已成功提交,请稍后点击加载文案按钮查看进度")
            if load:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                text_utils.load_copywriting(host,headers,'ADVANCED_LLM_CHAT')
        except Exception as e:
            excep(e)
