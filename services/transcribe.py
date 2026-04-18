import streamlit as st
from pydantic import BaseModel, constr
import requests
import os,sys
import tempfile
import extra_streamlit_components as stx
import pandas as pd
from util import video_utils
from util import file_util

import streamlit_antd_components as sac
st.subheader('字幕识别：将音频导出为文本 :sunglasses:')
host=st.secrets["host"]
import logging
logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("markdown_it").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else ""
    if access_token_value:
        headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                } 
    
    container = st.container()
    col1, col2, col3 = container.columns([3,4,3])
    
    chosen_id = sac.tabs([
        stx.TabBarItemData(id="tab1", title="✍️ 语音转文字", description="上传音频"),
        stx.TabBarItemData(id="tab2", title="✍️ 历史记录", description="历史记录查询"),
        stx.TabBarItemData(id="tab3", title="💔 服务与价格", description="物美价廉的计费方式")])
    
    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 语音转文字"),
        sac.TabsItem (label="🔎 转换记录")], return_index=True)
    
    if chosen_id == 1:
        form_data = st.form("history")
        
        col1,col2,col3=form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查询", type="primary")
     
        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                response = requests.get(host+"/vc/get_vc_records",headers=headers)
                if response.status_code == 200:
                    json_data=response.json()
                    print(json_data)
                    if json_data["code"]=="0":
                        voiceName=[video["voiceName"][-20:] for video in json_data["data"]]
                        driveVoiceName=[video["driveVoiceName"][-20:] for video in json_data["data"]]
                        duration=[video["duration"] for video in json_data["data"]]
                        createdDate=[video["createDate"] for video in json_data["data"]]
                        data = {
                            '音频': voiceName,
                            '时长(秒)': duration,
                            '上传时间': createdDate,
                        }
                        df = pd.DataFrame(data)
                        st.write(df.to_html(escape=False), unsafe_allow_html=True)
                    else:
                        st.error("查询记录出错:"+json_data["msg"])
                else:
                    st.error("查询记录失败")
            except Exception as e:
                st.error(file_util.excep(e)) 
            
    else:
        form_data = st.form("transcribe")
    
        try:
            list_options={}   
            src_wav_file  =  form_data.file_uploader("上传音频，大小不超过20M，时长5分钟内，wav,mp3,mp4,m4a格式",type=["wav",'mp3','mp4','m4a'], accept_multiple_files=False)
            col1, col2= form_data.columns([8,2])
            col1.markdown('<span style="color:red;">生成的文本会展示在输入框下面，不要重复点击！</span>', unsafe_allow_html= True)
    
            gen = col2.form_submit_button("开始转换", type="primary")
    
            if gen:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if not src_wav_file:
                    raise ValueError('被转换的音频没有上传')
                
                response = requests.get(host+"/vc/get_vc_quota",headers=headers)
    
                if response.status_code == 200:
                    # 解析响应的JSON数据为Python对象
                    json_data = response.json()
                    logger.info(json_data)
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        vcLimit=voice_quota["vcLimit"]
                        vcUsed=voice_quota["vcUsed"]
                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{vcLimit} 秒,已使用:{vcUsed} 秒，有效期至：{expireDate}')
                    else:
                        raise ValueError(json_data['msg'])
                else:
                    raise ValueError('查询服务余额出错') 
                
                src_wav_file_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(src_wav_file.name)
                with tempfile.TemporaryDirectory() as tempdir:
                    src_wav_file_path = os.path.join(tempdir, src_wav_file_name)
    
                    with open(src_wav_file_path, 'wb') as f:
                        f.write(src_wav_file.getbuffer())
                    
                    duration=video_utils.get_duration(src_wav_file_path)
                    logger.info(f'duration：{src_wav_file.name} {duration}')
                    if duration>300:
                        raise ValueError('音频不能超过300秒')
                
                    if vcUsed+duration>vcLimit:
                        raise ValueError("额度不足，您可以选择充值以继续使用当前服务")
                    
                    ssh_connection.upload_file(f'{src_wav_file_path}',f"/tmp/{src_wav_file_name}")
                    logger.info(f"{src_wav_file_path} uploaded")
                    st.info(f"{src_wav_file_name} 已上传")
                                
        except Exception as e:
            st.error(file_util.excep(e)) 

