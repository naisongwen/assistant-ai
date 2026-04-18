from util import file_util
from util import requests_util
import requests
import io
import pandas as pd
from pydantic import BaseModel, constr
import streamlit as st
import logging

import azure.cognitiveservices.speech as speechsdk
import streamlit_antd_components as sac

from util import audio_util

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
    
    st.subheader('为对话而生 :sunglasses:')
    # col41, col51 = st.columns(2)

# with col41:
#     # 显示声音文件
#     col41.markdown("<h3 style='font-size: 16px;'>声音示例（xiaoxiao）</h3>", unsafe_allow_html=True)
#     col41.audio("assets/audios/xiaoxiao.mp3", format='audio/mp3')

# with col51:
#     # 显示声音文件
#     col51.markdown("<h3 style='font-size: 16px;'>声音示例（alloy）</h3>", unsafe_allow_html=True)
#     col51.audio("assets/audios/alloy.mp3", format='audio/mp3')

    st.markdown('''<style>.css-nlntq9 a {color: #ff4c4b;}</style>''',
                unsafe_allow_html=True)  # lightmode

    logger = logging.getLogger(__name__)
    # 配置日志格式
    logging.basicConfig(
        level='INFO',
        filename='app.log',
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    def speech_synthesis(voice_text,voice_id,headers,venture='chat_tts'):
        data = {
                "text": voice_text,
                "voiceId": voice_id,
                "speakerType":"seed" if voice_id=='0' else 'pt',
                "venture":venture
        }
        from util import audio_util
        audio_util.tts(host,headers,data)

    col4, col5 = st.columns(2)

    with col4:
        # 显示声音文件
        col4.markdown("<h3 style='font-size: 16px;'>声音示例1</h3>", unsafe_allow_html=True)
        col4.audio("assets/audios/1089.mp3", format='audio/mp3')
    with col5:
        # 显示声音文件
        col5.markdown("<h3 style='font-size: 16px;'>声音示例2</h3>", unsafe_allow_html=True)
        col5.audio("assets/audios/1397.mp3", format='audio/mp3')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 文本转语音"),
        sac.TabsItem (label="🔎 合成记录")],return_index=True)

    if chosen_id == 2:
        st.divider()  
        st.write('当前服务为赠品，购买其他服务自动获得该权益')

        # data = {
        #     '音库类型': ['价格（元）','转换字符数(包括标点符合和控制字符，一个汉字占一个字符)'],
        #     '标准音库': ['99','100,000'],
        # }
        # import pandas as pd
        # df = pd.DataFrame(data)

        # # 显示表格
        # st.table(df)
        # st.divider()  
        # col1, col2 = st.columns([7,3])
        # col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        # order = col2.button("立即下单",type='primary')
        # if order:
        #     from util import pay_utils
        #     pay_utils.prepay(access_token_value,'CHAT_TTS')
            
    elif chosen_id == 1:
        form_data = st.form("voice clone Form")
        col3, col4 = form_data.columns([8,2])
        btn_history = col4.form_submit_button("查历史记录", type="primary")

        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }
                audio_util.get_voice_clone_history_records(host,headers,'CHAT_TTS')
            except Exception as e:
                st.error(file_util.excep(e))

    else:
        try:
            list_options={'使用随机声音':'0'}
            voice_quota=None
            characterLimit=0
            characterUsed=0

            input_char_limit=1000
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token_value if access_token_value else ""
            }

            response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"isDeleted": False,"isBuiltin": True,"venture": 'chat_tts'},timeout=(120,120))
            if response.status_code == 200:
                json_data = response.json()
                print(json_data)
                if json_data["code"]=="0":
                    tmp_list_options={voice["voiceName"]:voice["voiceId"] for voice in json_data["data"]}
                    list_options.update(tmp_list_options)

            st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzI3ODU3MzQ2Ng==&mid=2247487390&idx=1&sn=820ea7db71ea713870c12713b84e157c">几种内置的音色试听效果，如果需要更多的声音，请联系我添加</a></div>', unsafe_allow_html=True)
            st.divider()
            
            selected_option = st.selectbox(":green[选择现有声音]", list(list_options.keys()))

            if access_token_value:
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'CHAT_TTS'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        characterLimit=json_data["data"]["quotaLimit"]
                        characterUsed=json_data["data"]["quotaUsed"]
                        expireDate=json_data["data"]["expireDate"]
                        st.info(f'当前服务可用字符数量:{characterLimit},已使用:{characterUsed}（1汉字占1字符），有效期至：{expireDate}')
                    else:
                        st.error(json_data["msg"])
                else:
                    st.error("查询余额服务出现错误，请重试")

            st.markdown('''<style>.css-1egvi7u {margin-top: -3rem;}</style>''',
                            unsafe_allow_html=True)

            placeholder="""在这里输入文本，注意事项：\n
                支持中、英语音\n
    
                """
            voice_text = st.text_area(":green[输入转换文本]",max_chars=1000, placeholder=placeholder,height=300,key="voice_text")
            col1, col2,col3 = st.columns([6,2,2])
            col1.markdown('<span style="color:red;">生成的音频会展示在按钮下方，不要重复点击生成！</span>', unsafe_allow_html=True)
            gen=col2.button("🚴‍♂️生成语音", type="primary")
            load = col3.button("🔁重新加载", type="primary")
            if gen:
                if not access_token_value:
                    raise ValueError('请先登录')

                if characterUsed+len(voice_text)>characterLimit:
                    raise ValueError("字符额度不足，您可以选择充值以继续使用当前服务")
                
                voice_id=list_options[selected_option]
                
                st.info(':green[正在生成，请稍等...]')
                speech_synthesis(voice_text,voice_id,headers)

            if load:
                if not access_token_value:
                    raise ValueError('请先登录')
                audio_util.fetch_latest_audio(host,headers,'CHAT_TTS')
                
        except Exception as e:
            st.error(file_util.excep(e))