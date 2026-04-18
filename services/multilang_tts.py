import streamlit as st
from pydantic import BaseModel, constr
import tempfile
import requests
from util import audio_util
from util import file_util
import streamlit_antd_components as sac

host=st.secrets["host"]

import logging
logging.getLogger("numba").setLevel(logging.WARNING)

logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

st.subheader("多语种TTS：克隆一种声音可讲高达20国语言 :sunglasses:")
logger = logging.getLogger(__name__)

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value if access_token_value else ""
    }

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 生成语音"),
        sac.TabsItem (label="📣 复刻声音"),
        sac.TabsItem (label="🔎 语音生成纪录")], return_index=True)

    class TextInput(BaseModel):
        text_input: constr(min_length=1)
        
    class EnglishInput(BaseModel):
        text_input: constr(min_length=1,max_length=32)

    if chosen_id == 1:
        st.markdown('<div style="color:red;text-align:left;"><a href="https://github.com/Azure-Samples/Cognitive-Speech-TTS/blob/master/CustomVoice/script/Chinese%20(Mandarin%2C%20Simplified)_zh-CN/0000000001_0200000100_General.txt">建议朗读这里的中文语料素材</a></div>', unsafe_allow_html=True)
        st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzI3ODU3MzQ2Ng==&mid=2247486830&idx=1&sn=f981db1ac2fd5c885dfa867ced3decf5&chksm=eb55b59bdc223c8d5d230c728c63919d028485fa0d64ccb1f93991e79a25eb617d5348d1a2e1&mpshare=1&scene=1&srcid=0409vsm8oBcuANZXnENrmsLW&sharer_shareinfo=68e7770e6da5bf7f4066ec521ec504df&sharer_shareinfo_first=68e7770e6da5bf7f4066ec521ec504df#rd">不会用？参考下使用文档</a></div>', unsafe_allow_html=True)
        st.divider()
        quotaLimit=0
        quotaUsed=0
        response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'GLOBAL_VOICE_CLONE_ADD'})
        if response.status_code == 200:
            json_data = response.json()
            if json_data["code"]=="0":
                voice_quota=json_data["data"]
                quotaLimit=voice_quota["quotaLimit"]
                quotaUsed=voice_quota["quotaUsed"]
            else:
                st.error(json_data['msg'])
        voice_name = st.text_input(":green[取个声音名字(16个字符以内（由字母、数字、下划线组成)]",key="voice_name")

        # 设置最大请求体大小为 10 MB
        uploaded_files  = st.file_uploader(":green[上传10个以内的音频，每个音频大小不超过10M。(单个音频1~5分钟，并非越长越好，mp3、wav、mp4格式，无噪音。）]",type=["wav", "mp3", "mp4"], accept_multiple_files=True)
        col1,col2,col3=st.columns([4,2,4])
        submit_button = col2.button("上传", type="primary")

        if submit_button:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if quotaLimit==0:
                    raise ValueError('未订阅当前服务')
                
                import re
                if not re.match(r'^[a-zA-Z0-9_]+$', voice_name):
                    raise ValueError('声音名字由字母、数字或者下划线组成，16个字符以内')
                
                if uploaded_files:
                    # Perform custom validation for file size
                    if len(uploaded_files) > 10:
                        st.error("上传10个以内的音频文件")
                    else:                
                        st.info(':green[正在上传，请稍等...]')
                        files = [('files', (uploaded_file.name, uploaded_file.read())) for uploaded_file in uploaded_files]
                        try:
                            voice_name=EnglishInput(text_input=voice_name).text_input
    
                            data = {
                                'venture':'elevenlab',
                                "name": voice_name,
                            }     
                            # Send POST request
                            response = requests.post(host+"/voice_clone/add_eleven_voice", data=data, files=files, headers=headers,timeout=(180,180))
                            if response.status_code == 200:
                                json_data = response.json()
                                # Show response message
                                if json_data["code"]=="0":
                                # output_message=response.text
                                    st.success("声音素材已经提交，去生成自己的语音吧！")
                                    # create a sample dataframe
                                else:
                                    st.error(json_data["msg"])
                            else:
                                st.error("未知服务异常，请稍后再试！")
                                
                        except Exception as e:
                            st.error(file_util.excep(e))
                        
                else:
                    raise ValueError("请上传音频文件素材")

            except Exception as e:
                st.error(file_util.excep(e))
                    
    # https://console.cloud.tencent.com/vrs
    elif chosen_id == 2:
        from util import pagination
        form_data = st.form("voice clone Form")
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
                audio_util.get_voice_clone_history_records(host,headers,'GLOBAL_VOICE_CLONE_CHARACTER')
            except Exception as e:
                st.error(file_util.excep(e))
        
    elif chosen_id == 3:
        st.write('声音复刻旨在提供低成本、高效、高还原度和支持多国语言的声音复刻服务，可以满足日常大多数场景，比如产品介绍，直播，短视频等。:red[本站提供声音克隆服务，由使用者保证合法用途，平台不承担任何法律责任且有权对存在风险的用途停止服务。购买即表同意。]')
        st.divider()  
        st.write('声音复刻定制服务保证质量,套餐服务范围内保证满意，价格由一次性订制费和订阅费组成，欢迎微信咨询，参考价格见下表：')

        data = {
            '声音复刻产品': ['订阅费(元/月)','每月免费转换字符数','超出部分合成（元/千字符）','备注'],
            '标准套餐1': ['29.9','10000','3.0','实时复刻声音，建议提供30秒-3分钟左右声音素材。适用于多语言等场景,有2次额外试错上传重建的机会'],
            '标准套餐2': ['49.9','30000','3.0','实时复刻声音，建议提供30秒-3分钟左右声音素材。适用于多语言等场景,有2次额外试错重建的机会'],
            '标准套餐3': ['29.9','15000','3.0','使用系统内置的声音'],
            '其他套餐 ': ['-','-','-','Lets talk']
        }

        import pandas as pd
        df = pd.DataFrame(data)
        st.table(df)
        st.divider()  

        from streamlit_pills import pills
        selected = pills("选择套餐", ["标准套餐1", "标准套餐2", "标准套餐3"], ["🍀", "🎈", "🌈"])
        st.write(selected)
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
           if not access_token_value:
                raise ValueError('请先登录')
           packageName=selected.replace('标准套餐','GLOBAL_VOICE_CLONE_')
           from util import pay_utils
           pay_utils.prepay(access_token_value,packageName)

    else:
        try:
            list_options={}
            voice_quota=None
            characterLimit=0
            characterUsed=0

            input_char_limit=1000
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token_value if access_token_value else ""
            }

            response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'tts',"isDeleted": False,"isBuiltin": True,"venture": 'elevenlab'},timeout=(120,120))
            if response.status_code == 200:
                json_data = response.json()
                #print(json_data)
                if json_data["code"]=="0":
                    list_options={voice["voiceName"]:voice["voiceId"] for voice in json_data["data"]}
            
            if access_token_value:
                response = requests.get(host+"/voice/get_voice_quota",headers=headers,params={'serviceName':'GLOBAL_VOICE_CLONE_CHARACTER'},timeout=(120,120))

                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        characterLimit=voice_quota["quotaLimit"]
                        characterUsed=voice_quota["quotaUsed"]
                        expireDate=voice_quota["expireDate"]
                        st.info(f':green[当前服务可用额度:{characterLimit},已使用:{characterUsed}，有效期至：{expireDate}]')
                    else:
                        st.error(json_data["msg"])

            if not access_token_value:
                from util import login_util
                login_util.account_tips()
            
            st.markdown('<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s/kvNrXXu-tDdlQTNL1uG4Tg">几种内置的音色试听效果，如果需要更多的声音，请联系我添加</a></div>', unsafe_allow_html=True)
            st.divider()
            
            selected_option = st.selectbox(":green[选择声音（没有的话先去复刻声音）]", list(list_options.keys()))

            text_title=':green[输入文本,支持中英德法俄意越韩日菲马印尼葡萄牙西班牙等]'
            placeholder="在这里输入文本，超过输入字符数限制无法粘贴"
            voice_id=None
            if selected_option:
                voice_id=list_options[selected_option]
                text_title=":green[输入转换文本（除了常用语言比如中，英，德，法，日，韩等，也支持更多的小语种如越南语，菲律宾语，马来语等）]"

                # https://docs.streamlit.io/library/api-reference/layout/st.expander
                with st.expander("生成声音设置"):
                    stability = st.slider('降低该值以提高变现力和可变性，但也会导致不稳定，提高该值保持前后一致性，尤其是长文本', 0.0, 1.0, 0.5)
                    similarity = st.slider('提高该值以获得同上传音频一样更高的清晰度和相似度', 0.0, 1.0, 0.75)
                    style = st.slider('提高该值来获得夸张的效果，但也会导致不稳定', 0.0, 1.0, 0.0)

                placeholder="""
                    尝试输入下面的示例，可能有惊喜：\n
                    "That is funny!" \n
                    "You think so?" \n
                    "Are you sure about that?" he said, confused. \n
                    "Don’t test me!" he shouted angrily. \n
                    "It - is - getting late." \n
                    "Give me one second to think about it." <break time="1.0s" /> "Yes, that would work." \n

                """
            voice_text = st.text_area(text_title, placeholder=placeholder,height=300,max_chars=input_char_limit,key="voice_text")
            
            st.markdown('''<style>.css-1egvi7u {margin-top: -3rem;}</style>''',
                    unsafe_allow_html=True)
            st.markdown('''<style>.css-1egvi7u {margin-top: -3rem;}</style>''',
                    unsafe_allow_html=True)
            col1, col2,col3 = st.columns([6,2,2])
            col1.markdown('<span style="color:red;">生成的音频会展示在按钮下方，没有出来之前不要重复点击生成！</span>', unsafe_allow_html=True)
            gen = col2.button("🚴‍♂️生成语音", type="primary")
            load = col3.button("🔁加载音频", type="primary")

            if gen:
                if selected_option is None:
                    raise ValueError("请先选择声音.")
            
                voice_text=TextInput(text_input=voice_text).text_input   
                if characterUsed+len(voice_text)>characterLimit:
                    raise ValueError("字符额度不足，您可以选择充值以继续使用当前服务")
                
                headers = {
                    "Accept": "application/json",
                    'Content-Type': 'application/json',
                    "Authorization": "Bearer "+ access_token_value
                }
                data = {
                    "voiceId": list_options[selected_option],
                    "text": voice_text,
                    "stability": stability,
                    "similarity": similarity,
                    "style": style
                }
                st.info(':green[正在生成，请稍等...]')

                response = requests.post(host+"/voice/text_to_voice", json=data,headers=headers,stream=True,timeout=(120,120))
                if response.status_code == 200: 
                    json_data = response.json()
                    if json_data["code"]=="0":
                        remote_url=json_data["data"]
                        from util import storage_util
                        remote_url=storage_util.get_url(remote_url)
                        from util import audio_util
                        audio_util.display(remote_url)
                        st.info('音频URL：'+remote_url)
                else:
                    logger.info(response.text)
                    st.error(response.text)

            if  load:
                if not access_token_value:
                    raise ValueError('请先登录')

                from util import audio_util
                audio_util.fetch_latest_audio(host,headers,'GLOBAL_VOICE_CLONE_CHARACTER')
           
        except Exception as e:
            st.error(file_util.excep(e))
