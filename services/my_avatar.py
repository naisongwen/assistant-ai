import streamlit as st
from pydantic import BaseModel, constr
import tempfile
import pandas as pd
import requests
import re
from util import requests_util
from util import file_util

import streamlit_antd_components as sac
from util import storage_util

import logging
logging.getLogger("numba").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)
host=st.secrets["host"]

st.subheader("声音复刻：订制个人专属声音")

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value if access_token_value else ""
    }   

    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 我的形象"),
        sac.TabsItem (label="💰 公共形象")],return_index=True )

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
            
        st.markdown('<div style="color:red;text-align:left;"><a href="https://github.com/Azure-Samples/Cognitive-Speech-TTS/blob/master/CustomVoice/script/Chinese%20(Mandarin%2C%20Simplified)_zh-CN/0000000001_0200000100_General.txt">建议朗读这里的中文语料素材</a></div>', unsafe_allow_html=True)
        st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzkxMTYyNDE2Mw==&mid=2247484158&idx=1&sn=871fe8842209067d0be283062f49f291">不会用？参考下使用文档</a></div>', unsafe_allow_html=True)
        st.divider()
        
        try:
            quotaLimit=0
            quotaUsed=0
            if access_token_value:
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'DOMESTIC_VOICE_CLONE_DELETE'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                    else:
                        st.error(json_data['msg'])

            voice_name = st.text_input(":green[声音名字由字母和数字组成，10个字符以内]",key="voice_name")
            # 设置最大请求体大小为 10 MB
            uploaded_files = st.file_uploader(":green[上传单个音频，每个音频大小不超过20M。mp3、wav、m4a格式，无噪音。）]",type=["wav","mp3","m4a"], accept_multiple_files=False)
            col1,col2,col3=st.columns([4,2,4])
            submit_button = col2.button("提交复刻", type="primary")

            if submit_button:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if quotaLimit==0:
                    raise ValueError('您的额度不足，请订阅以继续使用 当前服务')
                
                if not re.match(r'^[a-zA-Z0-9]{1,10}$', voice_name):
                    raise ValueError('声音名字由字母和数字组成，10个字符以内')
                
                if uploaded_files:
                    st.info(':green[正在上传，请稍等...]')
                    audio_data=uploaded_files.read()
                    if len(audio_data)>20*1024*1024:
                        raise ValueError('音频大小超过20M')
                    files = [('files', (uploaded_files.name, audio_data))]
                    try:
                        data = {
                            'venture':'gpt_sovits',
                            "name": voice_name,
                        }     
                        response = requests.post(host+"/voice_clone/add_voice", data=data, files=files, headers=headers,timeout=(180,180))
                        if response.status_code == 200:
                            json_data = response.json()
                            if json_data["code"]=="0":
                                st.success("声音已经提交训练，预计耗时小几分钟，你可以离开当前页面，完成之后可以在页面下方看到记录（:red[记得要刷新页面]），有问题请及时联系客服！")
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
        st.write(':red[注：声音试听后点击确认提交才可以正式使用，请上传质量合格的音频。]')

        if access_token_value:
            try:
                list_options={}
                list_voices={}
                response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"venture": 'managed'},timeout=(120,120))
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        list_options={voice["voiceName"]:voice["voiceId"] for voice in json_data["data"]}
                        list_voices={voice["voiceId"] : voice for voice in json_data["data"]}
                    else:
                        raise ValueError(json_data['msg'])
                                    
                selected_option = st.selectbox(":green[选择试听声音]", list(list_options.keys()))
                text_title=':green[输入待转换的中文文本]'
                placeholder="在这里输入中文文本，超过输入字符数限制无法粘贴"
                voice_id=None
                gpt_option={}
                sovits_option={}
                audio_option={}
                if selected_option:
                    voice_id=list_options[selected_option]
                    voice=list_voices[voice_id]
                    if voice['trainState']=='QUEUED':
                        st.info('正在排队中，2-5分钟以内完成，如果没有请重新提交或者联系客服(:red[记得要刷新页面])...')
                    elif voice['trainState']=='TRAINING':
                        st.info('正在训练中，2-5分钟以内完成，如果没有请重新提交或者联系客服(:red[记得要刷新页面])...')
                    else:
                        text_title=":green[输入转换文本（支持中，英）]"
                        placeholder="输入中英文测试文案"
                        response = requests.post(host+"/voice_clone/get_voice_models",headers=headers,params={"voiceId":voice_id})
                        if response.status_code == 200:
                            json_data = response.json()
                            if json_data["code"]=="0":
                                for model in json_data["data"]:
                                    if model["model"].endswith('.ckpt'):
                                        gpt_option[model["model"]]=model["model"]
                                    else:
                                        sovits_option[model["model"]]=model["model"]
                            else:
                                raise ValueError(json_data['msg'])
                            
                        audios=requests_util.post_url_as_json(host+"/voice_clone/get_ref_audios",headers=headers,params={"voiceId":voice_id})
                        for audio in audios:
                            audio_option[audio["refAudioText"]]=audio["refAudioPath"]

                        col3,col4=st.columns(2)
                                
                        # selected_gpt_option = col3.selectbox(":green[选择GPT模型]", list(gpt_option.keys()))
                        # selected_sovits_option = col4.selectbox(":green[选择SoVITS模型]", list(sovits_option.keys()))
                        # selected_audio_option=st.selectbox(":green[选择参考音频]", list(audio_option.keys()))
                        voice_text = st.text_input(text_title, placeholder=placeholder,max_chars=300,key="voice_text")
                        language=st.radio('选择文本语言',['中文','英文','中英混合'])
                    
                        col1, col2,col3,col4 = st.columns([5,1.5,2,1.5])
                        col1.write(":red[确认提交后，当前声音才可以正式使用]")
                        listen = col2.button("试听", type="primary")
                        load = col3.button("加载音频", type="primary")
                        submit = col4.button("确认", type="primary")
                        if listen:
                            # if not selected_gpt_option or not  selected_sovits_option:
                            #     raise ValueError("请选择模型")
                            voice_text=TextInput(text_input=voice_text).text_input   
                            headers = {
                                "Accept": "application/json",
                                'Content-Type': 'application/json',
                                "Authorization": "Bearer "+ access_token_value
                            }
                            data = {
                                "voiceId": list_options[selected_option],
                                "text": voice_text,
                                # "gptModel": selected_gpt_option,
                                # "sovitsModel": selected_sovits_option,
                                # "ref_audio_path":audio_option[selected_audio_option] if selected_audio_option else None,
                                # "ref_audio_text":'',
                                'language':language
                            }
                            st.info(':green[正在生成，请稍等...]')

                            from util import audio_util
                            audio_util.tts(host,headers,data)
            
                        if load:
                            if not access_token_value:
                                raise ValueError('请先登录')
                            from util import audio_util
                            audio_util.fetch_latest_audio(host,headers,'DOMESTIC_VOICE_CLONE_CHARACTER')
                            
                        if submit:
                            # if not selected_gpt_option or not  selected_sovits_option:
                            #     raise ValueError("请选择模型")
                            data = {
                                "voiceId": list_options[selected_option],
                                # "gptModel": selected_gpt_option,
                                # "sovitsModel": selected_sovits_option,
                            }
                            # if not selected_gpt_option or not selected_sovits_option:
                            #     raise ValueError('选择要保留的模型')
                            response = requests.post(host+"/voice_clone/confirm_voice", json=data,headers=headers,timeout=(120,120))
                            if response.status_code == 200:
                                st.info('已提交')
                            else:
                                logger.info(response.text)
                                st.error(response.text)

            except Exception as e:
                st.error(file_util.excep(e))
        
    

    else:
        st.write('当前只支持人工订制，如需要，请联系微信： 373055922')
