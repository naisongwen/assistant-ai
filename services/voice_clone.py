import streamlit as st
import streamlit_antd_components as sac
from pydantic import BaseModel, constr
import tempfile
import pandas as pd
import requests
import re,os
from util import requests_util
from util import file_util
from util import video_utils

from util import storage_util

import logging
logging.getLogger("numba").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)
host = requests_util.get_api_host()

def show_api_unavailable_warning():
    st.warning("⚠️ API服务暂不可用，请联系管理员")
    st.markdown("**可能的原因：**")
    st.markdown("- 后端服务未启动")
    st.markdown("- API配置未正确设置")
    st.markdown("- 网络连接问题")

def main():
    if not host:
        show_api_unavailable_warning()
        return
    
    st.subheader("声音复刻：订制个人专属声音")
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value if access_token_value else ""
    }   

    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 常规声音复刻"),
        sac.TabsItem (label="💰 高保真声音复刻"),
        sac.TabsItem (label="🔎 声音复刻历史记录"),
    ],return_index=True )

    class TextInput(BaseModel):
        text_input: constr(min_length=1,max_length=6000)
        @property
        def min_length(self):
            return self._min_length
        @property
        def max_length(self):
            return self._max_length
        class Config:
            error_msg_templates = {
                'value_error.any_str.min_length': '输入的字符数不能少于{limit_value}',
                'value_error.any_str.max_length': '输入的字符数不能超过{limit_value}'
            }
        
    class EnglishInput(BaseModel):
        text_input: constr(regex=r'^[a-zA-Z0-9]+$',min_length=1,max_length=16)
        @property
        def min_length(self):
            return self._min_length
        @property
        def max_length(self):
            return self._max_length
        class Config:
            error_messages  = {
                'text_input': {
                    'min_length': '输入的字符数不能少于{limit_value}',
                    'max_length': '输入的字符数不能超过{limit_value}'
                }
            }

    if chosen_id == 0:
        try:
            quotaLimit=0
            quotaUsed=0
            if access_token_value:
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'DOMESTIC_VOICE_CLONE'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                    else:
                        st.error(json_data['msg'])

            voice_name = st.text_input(":green[声音名字10个字符以内]",key="voice_name")
            voice_name=file_util.normalize_file_name(voice_name)
            # 设置最大请求体大小为 10 MB
            uploaded_file = st.file_uploader(":green[极速声音复刻。支持mp3、wav、mp4、m4a格式。音频最低采样率16k]",type=["wav","mp3","mp4","m4a"], accept_multiple_files=False)
            #asr_model=st.radio('选择语言处理模型（支持中日英韩）',['中文','多语种'])
            col1,col2,col3=st.columns([4,2,4])
            submit_button = col2.button("提交复刻", type="primary")

            if submit_button:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if quotaLimit==0:
                    raise ValueError('您的额度不足，请订阅以继续使用 当前服务')
                
                #if not re.match(r'^[a-zA-Z0-9]{1,10}$', voice_name):
                if voice_name=='' or len(voice_name)>10:
                    raise ValueError('声音名字长度在10个字符以内，请重新输入')
                
                if uploaded_file:
                    st.info(':green[正在上传，请稍等...]')
                    audio_data=uploaded_file.read()
                    if len(audio_data)>20*1024*1024:
                        raise ValueError('音频大小超过20M，请重新上传')
                    #files = [('files', (uploaded_files.name, audio_data))]
                    with tempfile.TemporaryDirectory() as tempdir:
                        uploaded_video_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_file.name)
                        uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                        with open(uploaded_video_file_path, 'wb') as f:
                            f.write(uploaded_file.getbuffer())
                        from util import storage_util
                        storage_util.upload(uploaded_video_file_path)
                        st.info('音频已上传，正在提交后台处理')
                        
                    try:
                        data = {
                            'audioUrl':uploaded_video_name,
                            "name": voice_name,
                            "type":'tts'
                        }     
                        response = requests.post(host+"/voice_clone/add_managed_voice", data=data,headers=headers,timeout=(300,300))
                        if response.status_code == 200:
                            json_data = response.json()
                            if json_data["code"]=="0":
                                st.success("音频已提交，现在就可以去试听啦。有问题请及时联系客服！")
                            else:
                                raise ValueError(json_data["msg"])
                        else:
                            raise ValueError("未知服务异常，请稍后再试！")
                            
                    except Exception as e:
                        st.error(file_util.excep(e))                    
                else:
                    raise ValueError("请上传音频文件素材")

        except Exception as e:
            st.error(file_util.excep(e))
        st.divider()  
        st.markdown('<div style="text-align: left;"><h2 style="font-size: 22px;">声音试听</h2></div>', unsafe_allow_html=True)

        if access_token_value:
            try:
                list_voices={}
                response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"venture": 'managed'},timeout=(120,120))
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        list_voices={voice["voiceName"] : voice for voice in json_data["data"]}
                    else:
                        raise ValueError(json_data['msg'])
                                    
                selected_option = st.selectbox(":green[选择试听声音]", list(list_voices.keys()))
                text_title=':green[输入待转换的文本]'
                placeholder="在这里输入文本，超过输入字符数限制无法粘贴"
                if selected_option:
                    voice=list_voices[selected_option]
                    text_title=":green[输入转换文本（支持中日英韩，注意加标点符号）]"
                    placeholder="输入中日英韩文案"
                            
                    voice_text = st.text_input(text_title, placeholder=placeholder,max_chars=300,key="input_text")
                    col1, col2 = st.columns([4,6])
                    from util import storage_util
                    refAudio=storage_util.get_url(str(voice['refAudio']))
                    col1.markdown("<h3 style='font-size: 14px;'>参考音频</h3>", unsafe_allow_html=True)
                    col1.audio(refAudio,format='audio/mp3')
                    ref_text = col2.text_input(label="输入左边听到的音频文本内容(建议加标点符号)",placeholder="输入左边音频的内容", value=voice['refText'],max_chars=500,key="ref_text")
                    from streamlit_pills import pills
                    lang = pills("选择语言", ["中英日韩","天津话", "四川话", "粤语","上海话","武汉话"], ["🍀","🎈", "🎈", "🎈", "🎈", "🎈"])
                    col1, col2,col3 = st.columns([6,2,2])
                    col1.markdown('<span style="color:red;">试听后稍等片刻点击加载音频按钮，不要重复点击试听！</span>', unsafe_allow_html= True)
                    listen = col2.button("试听一下", type="primary")
                    load = col3.button("加载音频", type="primary")
                    if listen:
                        # if not selected_gpt_option or not  selected_sovits_option:
                        #     raise ValueError("请选择模型")
                        if not voice_text or len(voice_text.strip())==0:
                            raise ValueError("请输入待转换音频的文本")
                        voice_text=TextInput(text_input=voice_text).text_input   
                        headers = {
                            "Accept": "application/json",
                            'Content-Type': 'application/json',
                            "Authorization": "Bearer "+ access_token_value
                        }
                        if lang=="天津话":
                            lang='tianjin'
                        elif lang=="四川话":
                            lang='sichuan'
                        elif lang=="粤语":
                            lang ='yue'
                        elif lang=="上海话":
                            lang ='shanghai'
                        elif lang=="武汉话":
                            lang='wuhan'
                        else:
                            lang='auto'
                            
                        data = {
                            "voiceId": voice['voiceId'],
                            "text": voice_text,
                            'venture':'managed',
                            'type':'tts',
                            "trial": True,
                            "ref_audio_text":ref_text,
                            "target_language":lang
                            
                        }
                        st.info(':green[正在生成，请稍等...]')

                        from util import audio_util
                        audio_util.tts(host,headers,data)
        
                    if load:
                        if not access_token_value:
                            raise ValueError('请先登录')
                        from util import audio_util
                        audio_util.fetch_latest_audio(host,headers,'DOMESTIC_VOICE_CLONE_LISTEN')

            except Exception as e:
                st.error(file_util.excep(e))
        
    elif chosen_id == 2:
        form_data = st.form("record")
        col1, col2,col3 = form_data.columns([4,2,4])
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
                from util import audio_util
                audio_util.get_voice_clone_records(host,headers,'DOMESTIC_VOICE_CLONE')
            except Exception as e:
                st.error(file_util.excep(e))

    else:
        st.write('当前只支持人工订制，如需要，请联系微信： 373055922')
