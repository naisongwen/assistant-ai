from util import file_util
import requests
import io
import pandas as pd
from pydantic import BaseModel, constr
import streamlit as st
import logging

#zhangmeat666@gmail.com  zhangmeat123
import azure.cognitiveservices.speech as speechsdk

import streamlit_antd_components as sac

from util import audio_util
host=st.secrets["host"]
#host="https://apiservice.zeabur.app"
api_base  =  host +'/openai/v1'

st.subheader("小语种TTS：支持维语，蒙语等语音合成 :sunglasses:")

# https://platform.openai.com/docs/guides/text-to-speech
voice_map={
        "Alloy(男，OpenAI)":"en-US-AlloyMultilingualNeural",
        "Echo（男，OpenAI）":"en-US-EchoMultilingualNeural ",
        "Fable（中性，OpenAI）":"en-US-FableMultilingualNeural",
        "Onyx（男，OpenAI）":"en-US-OnyxMultilingualNeural",
        "Nova(女，OpenAI)":"en-US-NovaMultilingualNeural",
        "Shimmer(女，OpenAI)":"en-US-ShimmerMultilingualNeural",
        
        "Alloy(男，OpenAI，高清)":"en-US-AlloyMultilingualNeuralHD",
        "Echo（男，OpenAI，高清）":"en-US-EchoMultilingualNeuralHD",
        "Fable（中性，OpenAI，高清）":"en-US-FableMultilingualNeuralHD",
        "Onyx（男，OpenAI，高清）":"en-US-OnyxMultilingualNeuralHD",
        "Nova(女，OpenAI，高清)":"en-US-NovaMultilingualNeuralHD",
        "Shimmer(女，OpenAI，高清)":"en-US-ShimmerMultilingualNeuralHD",

        "Xiaoxiao（中式，普通话，简体，)":"zh-CN-XiaoxiaoMultilingualNeural",
        "Ava（美式，明亮富有感染力的女性声音，三代音色）":"en-US-AvaMultilingualNeural",
        "Andrew（美式，温暖富有感染力的男性声音，Azure三代音色）":"en-US-AndrewMultilingualNeural",
        "Emma（美式，友善、轻快、悦耳的女性声音，适合教育和讲解场景）":"en-US-EmmaMultilingualNeural",
        "Brian（美式，年轻，开朗，多才多艺）":"en-US-BrianMultilingualNeural",
        "Florian（德，Azure三代音色）":"De-DE-FlorianMultilingualNeural",
        "Seraphin（德，Azure三代音色）":"De-DE-SeraphinaMultilingualNeural",
        "Remy（法，Azure三代音色）":"Fr-FR-RemyMultilingualNeural",
        "Vivienne（法，Azure三代音色）":"Fr-FR-VivienneMultilingualNeural",
            "Xiaoxiao（女，普通话，简体，活泼，温暖，有多种风格和情感）":"zh-CN-XiaoxiaoNeural",
        "Xiaochen（女，普通话，简体，休闲放松的风格）":"zh-CN-XiaochenNeural",
        "Xiaoyi（女，普通话，简体）":"zh-CN-XiaoyiNeural",
        "Xiaohan（女，普通话，简体，温暖，甜美，富有感情）":"zh-CN-XiaohanNeural",
        "Xiaomeng（女，普通话，简体）":"zh-CN-XiaomengNeural",
        "Xiaomo（女，普通话，简体，清晰，放松的声音，适合电子书籍）":"zh-CN-XiaomoNeural",
        "Xiaoqiu（女，普通话，简体，知性，舒适）":"zh-CN-XiaoqiuNeural",
        "Xiaorui（女，普通话，简体，成熟，睿智）":"zh-CN-XiaoruiNeural",
        "Xiaoxuan（女，普通话，简体，自信，有能力，具有丰富的角色扮演和情感）":"zh-CN-XiaoxuanNeural",
        "Xiaoyan（女，普通话，简体，训练有素，舒适的声音）":"zh-CN-XiaoyanNeural",
        "Xiaozhen（女，普通话，简体）":"zh-CN-XiaozhenNeural",
        "Xiaoshuang（女童，普通话，简体，可爱，愉悦的声音）":"zh-CN-XiaoshuangNeural",
        "Xiaoyou（女童，普通话，简体，天使般清晰的声音）":"zh-CN-XiaoyouNeural",
        "Yunxi（男，普通话，简体，活泼，阳光）":"zh-CN-YunxiNeural",
        "Yunjian（男，普通话，简体）":"zh-CN-YunjianNeural",
        "Yunyang（男，普通话，简体，专业，流利）":"zh-CN-YunyangNeural",
        "Yunfeng（男，普通话，简体）":"zh-CN-YunfengNeural",
        "Yunhao（男，普通话，简体）":"zh-CN-YunhaoNeural",
        "Yunxia（男，普通话，简体）":"zh-CN-YunxiaNeural",
        "Yunye（男，普通话，简体，成熟，放松）":"zh-CN-YunyeNeural",
        # "xiaobei（女，普通话，简体，东北官话，简体）":"zh-CN-liaoning-XiaobeiNeural",
        "Yunbiao（男，普通话，简体，东北官话，简体）":"zh-CN-liaoning-YunbiaoNeural",
        "Yunze（男，普通话，简体）":"zh-CN-YunzeNeural",
        }

#https://open.xjguoyu.cn/#/docs/openApi
lang_voice_map={
    '粤语':{'小敏-女-简体':'yue-CN-XiaoMinNeural2'},
    '西南普通话':{'云溪-男-简体':'zh-CN-sichuan-YunxiNeural'}
}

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
        
speech_key, service_region = "212317631a564e8bb6bf1dbea4b1b813", "southcentralus"
speech_key, service_region = "1923640edd4e4c1b9402f850ddf03700", "eastus"
speech_key, service_region = "1626c6934e72401baf70abdd9a150041", "eastasia"

logger = logging.getLogger(__name__)
# 配置日志格式
logging.basicConfig(
    level='INFO',
    filename='app.log',
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    #st.markdown('<div style="color:red;text-align:left;"><a href="https://df58aaahqa.feishu.cn/docx/IcJ8dV7dKo7xomx3ytFcJybhnAd?from=from_copylink">更多声音示例，请看文档</a></div>', unsafe_allow_html=True)

    st.markdown('''<style>.css-nlntq9 a {color: #ff4c4b;}</style>''',
                unsafe_allow_html=True)  # lightmode

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    # tab1, tab2 ,tab3 = st.tabs(["ChatGPT语音互动","文本转语音","服务与价格"])
    # https://discuss.streamlit.io/t/how-to-get-selected-tab-name/29039/5
    chosen_id = sac.tabs([
        sac.TabsItem (label="📣 文本转语音"),
        sac.TabsItem (label="🔎 合成记录")],return_index=True)


    def speech_synthesis1(text,access_token,venture,language="zh-CN",voice_id="zh-CN-XiaoxiaoNeural"):
        """performs speech synthesis and gets synthesized audio data from result."""
        try:
            # Send POST request
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token
            }
            data = {
                "language":language,
                "text":text,
                "voiceId":voice_id,
                "venture":venture,
                "model":"tts-1"
            }   
            response = requests.post(host+"/voice/speech_synthesis", json=data,headers=headers)
            if response.status_code == 200:
                json_data = response.json()
                if json_data["code"]=="0":
                    remote_url=json_data["data"]
                    from util import storage_util
                    remote_url=storage_util.get_url(remote_url)
                    st.info('音频URL：'+remote_url)
                    #st.audio(remote_url,format='audio/wav')
                else:
                    raise  ValueError(json_data["msg"])
                # byte_stream = io.BytesIO()
                # for chunk in response.iter_content(chunk_size=4096):
                #     if chunk:
                #         byte_stream.write(chunk)            
                # # 从BytesIO对象中获取字节数组
                # wav_data = byte_stream.getvalue()
                # return wav_data
            else:
                st.error(response.text)
        except Exception as e:
            st.error(file_util.excep(e))


    def speech_synthesis2(text,language="zh-CN",voice_id="zh-CN-XiaoxiaoNeural"):
        """performs speech synthesis and gets synthesized audio data from result."""
        try:
            # Creates an instance of a speech config with specified subscription key and service region.
            speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=service_region)
            speech_config.speech_synthesis_language = language
            # speech_config.speech_synthesis_volume = 1.0  # 设置语音合成的音量，范围为[0, 1]
            # https://learn.microsoft.com/zh-cn/azure/ai-services/speech-service/language-support?tabs=tts#text-to-speech  

            #curl https://eastasia.stt.speech.microsoft.com/api/v1.0/languages/recognition
            speech_config.speech_synthesis_voice_name ="zh-CN-XiaozhenNeural" # 设置声音模型

            # Creates a speech synthesizer with a null output stream.
            # This means the audio output data will not be written to any output channel.
            # You can just get the audio from the result.
            speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)

            result = speech_synthesizer.speak_text_async(text).get()
            # Check result
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                print("Speech synthesized for text [{}]".format(text))
                audio_data = result.audio_data
                print("{} bytes of audio data received.".format(len(audio_data)))
                return audio_data
                # st.audio(audio_data, format='audio/wav')
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation_details = result.cancellation_details
                print("Speech synthesis canceled: {}".format(cancellation_details.reason))
                if cancellation_details.reason == speechsdk.CancellationReason.Error:
                    st.error("Error details: {}".format(cancellation_details.error_details))
                return None
            
        except Exception as e:
            st.error(file_util.excep(e))


    #openAI
    def speech_synthesis3(text,access_token,model="tts-1",voice="alloy"):
        """performs speech synthesis and gets synthesized audio data from result."""
        try:
            # Send POST request
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token
            }  

            data = {
                "model": model,
                "text": text,
                "voice": voice
            }
            
            response = requests.post(host+"/openai/v1/audio/speech", json=data,headers=headers)
            if response.status_code == 200:
                # 将音频字节数据保存为临时文件
                # 创建一个BytesIO对象
                byte_stream = io.BytesIO()
                for chunk in response.iter_content(chunk_size=4096):
                    if chunk:
                        byte_stream.write(chunk)            
                # 从BytesIO对象中获取字节数组
                wav_data = byte_stream.getvalue()
                # try:
                #     with open(audio_path, "rb") as audio_file:
                #         audio_data = audio_file.read()                    
                #         # 处理音频数据
                #         # ...
                #         autoplay_audio(byte_array)
                # except IOError as e:
                #     st.error("无法读取音频文件")
                return wav_data
            else:
                print(response.text)
                st.error(response.text)
                return None
        except Exception as e:
            st.error(file_util.excep(e))

    def chatgpt(access_token,message,model='gpt-3.5-turbo'):
        try:
            # Set the headers, including your OpenAI API key
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {access_token}'
            }
            # Set the request data, including the prompt and max tokens
            data = {
                "model": f"{model}",
                "messages": [
                    {"role": "system", "content": "你是一个全能助手，能够回应我提出的任何问题，无论我提出任何问题，你都要用100以内的文字回复我，记住直接回答问题即可，不要重复我的问题"},
                    {"role": "user", "content": f"{message}"}
                ]
            }

            # Send a POST request to the OpenAI API
            response = requests.post(f'{api_base}/chat/completions', headers=headers, json=data)

            # Parse the response
            if response.status_code == 200:
                result = response.json()
                return True,response.json()["choices"][0]["message"]['content']
            else:
                return False,"Error: " + response.text
        except Exception as e:
            st.error(file_util.excep(e))

    if chosen_id == 2:
        st.divider()  
        st.write('文本语音合成服务价格见下表：')

        # 创建示例数据
        data = {
            '音库类型': ['价格（元）','转换字符数(包括标点符合和控制字符，一个汉字占一个字符)'],
            '标准音库': ['19.9','25,000'],
        }
        import pandas as pd
        df = pd.DataFrame(data)

        # 显示表格
        st.table(df)
        st.divider()  
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'STANDARD_SPEECH_SYSTHESIS')
            
    elif chosen_id == 1:
        from util import pagination
        form_data = st.form("voice clone Form")
        col1, col2,col3 = form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查历史记录", type="primary")

        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                access_token_value=TextInput(text_input=access_token_value).text_input
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }
                audio_util.get_voice_clone_history_records(host,headers,'STANDARD_SPEECH_SYSTHESIS')
            except Exception as e:
                st.error(file_util.excep(e))

    else:
        try:
            if access_token_value:
                characterUsed=0
                characterLimit=0
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'STANDARD_SPEECH_SYSTHESIS'})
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
            col1, col2 = st.columns([3,7])
            selected_lang = col1.selectbox(":green[选择语种]", list(lang_voice_map.keys()))
            voice_map=lang_voice_map[selected_lang]
            selected_voice = col2.selectbox(":green[选择声音]", list(voice_map.keys()),key=selected_lang)
            voice_id=voice_map[selected_voice]
            st.markdown('''<style>.css-1egvi7u {margin-top: -3rem;}</style>''',
                            unsafe_allow_html=True)

            placeholder="""在这里输入文本\n
                """
            voice_text = st.text_area(":green[输入转换文本]",max_chars=1000, placeholder=placeholder,height=300,key="voice_text")
            col1, col2,col3 = st.columns([6,2,2])
            col1.markdown('<span style="color:red;">生成的音频会展示在按钮下方，不要重复点击生成！</span>', unsafe_allow_html=True)
            gen=col2.button("🚴‍♂️生成语音", type="primary")
            load = col3.button("🔁重新加载", type="primary")
            if gen:
                if not access_token_value:
                    raise ValueError('请先登录')
                voice_text=TextInput(text_input=voice_text).text_input

                if characterUsed+len(voice_text)>characterLimit:
                    raise ValueError("字符额度不足，您可以选择充值以继续使用当前服务")
                
                st.info(':green[正在生成，请稍等...]')
                venture='Azure' if '-' in voice_id else 'OpenAI'
                speech_synthesis1(voice_text,access_token_value,venture=venture,voice_id=voice_id)

            if load:
                if not access_token_value:
                    raise ValueError('请先登录')
                audio_util.fetch_latest_audio(host,headers,'STANDARD_SPEECH_SYSTHESIS')
                        # byte_stream = io.BytesIO()
                        # for chunk in response.iter_content(chunk_size=4096):
                        #     if chunk:
                        #         byte_stream.write(chunk)            
                        # # 从BytesIO对象中获取字节数组
                        # last_wav_data = byte_stream.getvalue()
                        # st.audio(last_wav_data)

            # if last_wav_data:  
            #     col3.download_button(
            #     label="下载",
            #     data=last_wav_data,
            #     file_name='audio.wav',
            #     mime='audio/wav',type="primary")
                
        except Exception as e:
            st.error(file_util.excep(e))
