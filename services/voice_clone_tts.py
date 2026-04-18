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
    
    st.subheader("复刻TTS：生成专属声音 :sunglasses:")
        
    col1,col2 = st.columns(2)

    with col1:
        col1.markdown("<h3 style='font-size: 16px;'>声音效果1</h3>", unsafe_allow_html=True)
        col1.audio("assets/audios/yanbinxiang-copy.wav",format='audio/wav')

    with col2:
        col2.markdown("<h3 style='font-size: 16px;'>声音效果2</h3>", unsafe_allow_html=True)
        col2.audio("assets/audios/henry-copy.wav",format='audio/wav')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value if access_token_value else ""
    }   

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 生成语音"),
        sac.TabsItem (label="🔎 语音生成纪录")],return_index=True )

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

    if chosen_id == 1:
        from util import pagination
        form_data = st.form("voice clone Form")
        access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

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
                from util import audio_util
                audio_util.get_voice_clone_history_records(host,headers,'DOMESTIC_VOICE_CLONE_CHARACTER')
            except Exception as e:
                st.error(file_util.excep(e))
        
    elif chosen_id == 2:
        data = {
            '服务套餐': ['常规声音复刻(单位：个)','字符配额(单位：个)','原价月订阅费(元)','限时促销价月订阅费(元)'],
            '标准套餐': ['50','50,000','149','119'],
            '字符加油包': ['0','100,000','99','69'],
        }
        import pandas as pd
        df = pd.DataFrame(data)
        st.table(df)
        st.write(":red[如需高等级的声音复刻效果，请联系客服人工订制]") 
        col1, col2 = st.columns([7,3])
        from streamlit_pills import pills
        selected = pills("选择套餐", ["标准套餐","字符数加油包"], ["🍀", "🎈"])
        st.write('您选择了'+selected)
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                if selected=='标准套餐':
                    packageName='DOMESTIC_VOICE_CLONE_1'
                else:
                    packageName='DOMESTIC_VOICE_CLONE_3'
                from util import pay_utils
                pay_utils.prepay(access_token_value,packageName)
            except Exception as e:
                st.error(file_util.excep(e))

    else:
        col1, col2 = st.columns([7,3])
        try:
            access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
            list_voices={}  
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token_value if access_token_value else ""
            }  
            response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"isBuiltin": True,"isDeleted": False,"venture": 'managed'})
            if response.status_code == 200:
                # 解析响应的JSON数据为Python对象
                json_data = response.json()
                if json_data["code"]=="0":
                    list_voices={voice["voiceName"]:voice for voice in json_data["data"]}
                
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'DOMESTIC_VOICE_CLONE_CHARACTER'})
                characterUsed=0
                characterLimit=0
                if response.status_code == 200:
                    json_data = response.json()
                    # print(json_data)
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        characterLimit=voice_quota["quotaLimit"]
                        characterUsed=voice_quota["quotaUsed"]
                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用字符:{characterLimit} ,已用:{characterUsed} （1汉字占1字符），有效期至：{expireDate}')
                else:
                    raise ValueError('查询套餐余额出错')
            ref_audio_text=None
            if not access_token_value:
                from util import login_util
                login_util.account_tips()
                
            selected_option = st.selectbox(":green[选择现有声音或者到数字分身>声音复刻创建新的声音]：", list(list_voices.keys()))
            text_title='输入待转换的中（英）文本'
            placeholder="在这里输入中（英）文本，超过输入字符数限制无法粘贴"
            if not selected_option:
                raise ValueError("请先选择声音.")
            voice=list_voices[selected_option]
            voice_id=voice['voiceId']
            if voice_id.startswith('senior_voice_'):
                input_char_limit= 6000
                placeholder="""在这里输入文本，注意事项：\n
                目前主要支持中英文 \n
                如果某些词语或者数字发音不对，可以改为近似发音的汉字代替，比如2024改为二零二四，请他情况类似 \n
                每个段落字符数限制在约300字以内，如果超过，可使用竖线|来断句,否则会生成音频出错\n
                自定义停顿使用方法举例：<p>测试段落1</p><break time="1"/><p>测试段落2</p>，break time设置段落间的停顿时长，单位：秒\n
                超过输入字符数限制无法粘贴，如果有更长的文本，请咨询客服"""

                with st.expander("生成声音设置"):
                    sdp = st.slider('SDP/DP混合比(值越大，方差越大)', 0.1, 1.0, 0.5)
                    noise = st.slider('感情变化程度(值越大，变化越大)', 0.1, 1.0, 0.6)
                    noisew = st.slider('音节发音长度变化程度(值越大，变化越大)', 0.1, 1.0, 0.9)
                    length = st.slider('语速(值越大，语速越慢)', 0.1, 2.0, 1.0)
            else:
                input_char_limit= 3000
                audio_option={}
                placeholder="""在这里输入文本，注意事项：\n
                目前主要支持中、英、日、韩语言 \n
                每个段落长度保持在200-300字符以内 \n
                如果某些词语或者数字发音不对，可以改为近似发音的字代替，比如2024改为二零二四，请他情况类似 \n
                超过输入字符数限制无法粘贴，如果有更长的文本，请咨询客服"""
                with st.expander("生成声音设置"):
                    lang = st.radio('选择语言种类',["中英日韩","天津话", "四川话", "粤语","上海话","武汉话"])

            voice_text = st.text_area(":green[在这里输入文本]", placeholder=placeholder,height=300,max_chars=input_char_limit,key="voice_text")

            col9, col10,col11 = st.columns([6,2,2])
            col9.markdown('<span style="color:red;">提交生成后大约20秒后再点击加载音频</span>', unsafe_allow_html=True)

            gen = col10.button("🚴‍♂️开始生成", type="primary")
            load = col11.button("🔁重新加载", type="primary")
            if gen:
                if not selected_option:
                    raise ValueError("请先选择声音.")
                voice=list_voices[selected_option]
                voice_id=voice['voiceId']
                voice_text=TextInput(text_input=voice_text).text_input  
                if characterLimit> 0 and characterUsed+len(voice_text)>characterLimit:
                    raise ValueError("字符额度不足，您可以选择充值以继续使用当前服务")
                st.info(':green[正在生成，请稍等...]')
                if voice_id.startswith('senior_voice_'):
                    # import shlex
                    # pattern = '|'.join(['-', '_', '+'])
                    # ssml_list=[]
                    # ss=voice_text.split('|')
                    # for s in ss:
                    #     ssml_list.append('<p>'+s+'</p>')
                    # ssml_string='<break time="0.01"/>'.join(ssml_list)
                    # voice_text='<speaker>'+ssml_string +'</speaker>'

                    data = {
                            "voiceId": voice_id,
                            "modelVersion": 0,
                            "text": voice_text,
                            "sdp": sdp,
                            "noise": noise,
                            "noisew": noisew,
                            "speed": length
                    }
                    from util import audio_util
                    audio_util.tts(host,headers,data)

                #elif voice_id.startswith('instant_voice_'):
                else:                    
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
                            "voiceId": voice_id,
                            "text": voice_text,
                            'venture':'managed',
                            'type':'tts',
                            "trial": False,
                            "ref_audio_text":voice['refText'],
                            "target_language":lang
                    }
                    from util import audio_util
                    audio_util.tts(host,headers,data)

            if load:
                if not access_token_value:
                    raise ValueError('请先登录')
                from util import audio_util
                audio_util.fetch_latest_audio(host,headers,'DOMESTIC_VOICE_CLONE_CHARACTER')
        except Exception as e:
            st.error(file_util.excep(e))
