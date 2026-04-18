import streamlit as st
import openai 
import requests
import sys 
import traceback
import logging
import pandas as pd
import streamlit_antd_components as sac
import logging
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

st.subheader("实时互动 :sunglasses: 可直播带货，儿童教育，大厅展示等")

import extra_streamlit_components as stx

def excep(e):
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    logger.error(f"{error_msg}")


def main( ):
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    openai.api_base  =  st.secrets["host"]+'/openai/v1'
    openai.api_key =   access_token_value

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    logger = logging.getLogger(__name__)

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 实时互动")], return_index=True)

    host=st.secrets["host"]

    if chosen_id == 2:
        data = {
            '智能问答': ['订阅费(元/月)','权益','备注'],
            '标准套餐1': ['39','100条世界顶级大语言模型问答次数和不限次数的基础模型','包括chatgpt3.5，Chatgpt4，Claude，gemini,deepseek-chat'],
            '其他套餐 ': ['-','-','Lets talk']
        }

        df = pd.DataFrame(data)
        st.table(df)
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'ADVANCED_LLM_CHAT')

    else:
        st.write(':red[当前服务目前仅支持本地算力运行。支持私有化部署和本地订阅使用,案例展示参见视频号：《智能复现》，有任何问题请微信：373055922]')