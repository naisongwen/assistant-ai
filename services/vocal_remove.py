import streamlit as st
from pydantic import BaseModel, constr
import requests
import os
import tempfile
import pandas as pd
from util import video_utils
from util import file_util
from util import storage_util

import streamlit_antd_components as sac

st.subheader('人声分离：将音频（音乐）中的人声和其他声音分离:sunglasses:')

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
    col1, col2 = st.columns(2)

    with col1:
        col1.markdown("<h3 style='font-size: 16px;'>原音乐</h3>", unsafe_allow_html=True)
        col1.audio("assets/audios/500miles-sample.mp3",format='audio/mp3')

    with col2:
        col2.markdown("<h3 style='font-size: 16px;'>提取人声后的效果</h3>", unsafe_allow_html=True)
        col2.audio("assets/audios/500miles-sa.mvocal.mp3",format='audio/mp3')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    if access_token_value: 
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    chosen_id = sac.tabs([
    sac.TabsItem (label="✍️ 人声分离"),
    sac.TabsItem (label="✍️ 历史记录")],return_index=True)

    if chosen_id == 2:
        st.divider()  
        st.write('人声分离服务保证质量,欢迎微信咨询，参考价格见下表：')

        data = {
            '音色转换产品': ['订阅费(元/月)','每月免费转换时长（分钟）','超出部分合成（元/分钟）'],
            '标准版': ['29','30','1']
        }

        df = pd.DataFrame(data)

        st.table(df)

        st.divider()  
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'VOCAL_REMOVE')


    elif chosen_id == 1:
        form_data = st.form("history")
        
        col1, col2,col3 = form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查历史记录",type='primary')

        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                from util import audio_util
                audio_util.get_history_records(host,headers,'VOCAL_REMOVE')
            except Exception as e:
                st.error(file_util.excep(e))   
    else:
        st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzI3ODU3MzQ2Ng==&mid=2247487112&idx=1&sn=3070f311da36fbe5260c1e9e93309055">不会用？参考下使用文档</a></div>', unsafe_allow_html=True)
        st.divider()
        try:
            list_options={}  
            if access_token_value: 
                quotaLimit=0
                quotaUsed=0
                response = requests.get(host+"/audio/get_audio_quota",headers=headers,params={'serviceName':'VOCAL_REMOVE'})
                if response.status_code == 200:
                    json_data = response.json() 
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                        expireDate=voice_quota["expireDate"]
                        st.info(f'本月可用额度:{quotaLimit} 秒,已使用:{quotaUsed} 秒，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
                else:
                    st.error('查询服务余额出错')
            else:
                from util import login_util
                login_util.account_tips()
            
            uploaded_audio_file  =  st.file_uploader(":green[上传音频，大小不超过50M，时长5分钟内，wav,m4a,mp3格式]",type=["wav","m4a","mp3"], accept_multiple_files=False)

            col1, col2,col3 = st.columns([6.5,1.5,2])

            col1.markdown('<span style="color:red;">生成的音频会展示在输入框下面，请稍等，不要重复点击！</span>', unsafe_allow_html= True)
            
            split = col2.button("🚶‍♂️提交",type="primary")
            fetch = col3.button("🔁加载音频",type="primary")

            if split:
                if not access_token_value or not uploaded_audio_file:
                    raise ValueError('请登录并上传音频文件') 
                src_wav_file_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_audio_file.name)
                with tempfile.TemporaryDirectory() as tempdir:
                    src_wav_file_path = os.path.join(tempdir, src_wav_file_name)

                    with open(src_wav_file_path, 'wb') as f:
                        f.write(uploaded_audio_file.getbuffer())
                    src_audio_duration=video_utils.get_duration(src_wav_file_path)
                    logger.info(f'duration：{uploaded_audio_file.name} {src_audio_duration}')
                    if src_audio_duration>300:
                        raise ValueError('音频不能超过300秒,请重新上传')
                    file_size = len(uploaded_audio_file.getvalue())
                    # if file_size>50*1024*1024:
                    #     raise ValueError('音频大小不能超过50M,请重新上传')
                    
                    if quotaUsed+src_audio_duration>quotaLimit:
                            raise ValueError("额度不足，您可以选择充值以继续使用当前服务")
                    st.info('音频上传中...')
                    storage_util.upload(src_wav_file_path)
                    logger.info(f"{src_wav_file_path} uploaded")
                    st.info(f"源音频{src_wav_file_name} 已上传")
                    data = {
                        "audioUrl": src_wav_file_name,
                        "duration":int(src_audio_duration),
                        "vocalsOnly":False
                    }    
                    response = requests.post(host+"/audio/vocal_remove",headers=headers,data=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        if json_data["code"]=="0":
                            remote_url=json_data["data"]
                            with tempfile.TemporaryDirectory() as temp_dir:
                                st.info('正在加载音频...')
                                logger.info(f"从 {remote_url} 下载到临时目录 {temp_dir}")
                                video_name=file_util.get_file_name(remote_url)
                                remote_url=storage_util.get_url(remote_url)
                                st.info('音频URL：'+remote_url)
                        else:
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')
            if fetch:
                if not access_token_value:
                    raise ValueError('请先登录') 
                from util import audio_util
                audio_util.load_audio(host,headers,'VOCAL_REMOVE')
                                
        except Exception as e:
            st.error(file_util.excep(e))

