import streamlit as st
from pydantic import BaseModel, constr
import requests
import os,sys
import tempfile
import streamlit_antd_components as sac
import pandas as pd
from util import audio_util
from util import storage_util
from util import video_utils
from util import file_util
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
    col1,col2,col3 = st.columns(3)
    with col1:
        col1.markdown("<h3 style='font-size: 16px;'>原声1</h3>", unsafe_allow_html=True)
        col1.audio("assets/audios/nova.mp3",format='audio/mp3')

    with col2:
        col2.markdown("<h3 style='font-size: 16px;'>变声1</h3>", unsafe_allow_html=True)
        col2.audio("assets/audios/bufeiyan-nova.mp3",format='audio/mp3')

    with col3:
        col3.markdown("<h3 style='font-size: 16px;'>变声2</h3>", unsafe_allow_html=True)
        col3.audio("assets/audios/jok-nova.mp3",format='audio/mp3') 
        
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value if access_token_value else ""
    }   

    host=st.secrets["host"]

    chosen_id = sac.tabs([
        sac.TabsItem (label="✍️ 音色转换"),
        sac.TabsItem (label="✍️ 上传参考音频"),
        sac.TabsItem (label="🔎 转换记录")], return_index=True)

    # https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html

    if chosen_id == 1:
        try:
            quotaLimit=0
            quotaUsed=0
            if access_token_value:
                response = requests.get(host+"/audio/get_audio_quota",headers=headers,params={'serviceName':'VOICE_CHANGE_ADD'})
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                    else:
                        st.error(json_data['msg'])

            voice_name = st.text_input(":green[声音名字10个字符以内]",key="voice_name")
            # 设置最大请求体大小为 10 MB
            uploaded_file = st.file_uploader(":green[上传说话或者歌声音频。mp3、wav、mp4、m4a格式，无噪音,3分钟以内。]",type=["wav","mp3","mp4","m4a"], accept_multiple_files=False)
            col1,col2,col3=st.columns([4,2,4])
            submit_button = col2.button("提交", type="primary")

            if submit_button:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if quotaLimit>0 and quotaUsed>=quotaLimit:
                    raise ValueError('您的额度不足，请订阅以继续使用当前服务')
                
                #if not re.match(r'^[a-zA-Z0-9]{1,10}$', voice_name):
                if voice_name=='' or len(voice_name)>10:
                    raise ValueError('声音名字由字母和数字组成，10个字符以内')
                voice_name=file_util.normalize_file_name(voice_name)
                if uploaded_file:
                    st.info(':green[正在上传，请稍等...]')
                    audio_data=uploaded_file.read()
                    if len(audio_data)>20*1024*1024:
                        raise ValueError('音频大小超过20M，请重新上传')
                    with tempfile.TemporaryDirectory() as tempdir:
                        uploaded_video_name=access_token_value[0:10]+ "_"+file_util.normalize_file_name(uploaded_file.name)
                        uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                        with open(uploaded_video_file_path, 'wb') as f:
                            f.write(uploaded_file.getbuffer())
                        
                        src_audio_duration=video_utils.get_duration(uploaded_video_file_path)
                        logger.info(f'source audio duration:{uploaded_file.name} {src_audio_duration}')
                        if src_audio_duration>180:
                            raise ValueError('音频不能超过180秒,请重新上传')
                        from util import storage_util
                        storage_util.upload(uploaded_video_file_path)
                        st.info('音频已上传，正在提交后台处理')
                        
                    try:
                        data = {
                            'audioUrl':uploaded_video_name,
                            "name": voice_name,
                            "type":'vc'
                        }     
                        response = requests.post(host+"/voice_clone/add_managed_voice", data=data,headers=headers,timeout=(300,300))
                        if response.status_code == 200:
                            json_data = response.json()
                            if json_data["code"]=="0":
                                st.success("音频已提交，有问题请及时联系客服！")
                            else:
                                raise ValueError(json_data["msg"])
                        else:
                            raise ValueError("未知服务异常，请稍后再试！")
                            
                    except Exception as e:
                        st.error(file_util.excep(e))                    
                else:
                    raise ValueError("请上传音频文件素材")
            st.divider()
            st.markdown('<div style="text-align: left;"><h3 style="font-size: 22px;">已上传目标音频</h3></div>', unsafe_allow_html=True)
            if access_token_value:
                audio_util.get_voice_clone_records(host,headers,'VOICE_CHANGE_ADD')
        except Exception as e:
            st.error(file_util.excep(e))

    elif chosen_id == 2:
        form_data = st.form("history")

        col1, col2,col3 = form_data.columns([4,2,4])
        btn_history = col2.form_submit_button("查历史记录",type='primary')
    
        if btn_history:
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                } 
                audio_util.get_history_records(host,headers,'VOICE_CHANGE')
            except Exception as e:
                st.error(file_util.excep(e))
        
    else:
        if not access_token_value:
            from util import login_util
            login_util.account_tips()
        else:
            quotaUsed,quotaLimit=audio_util.get_quota(host,headers,{'serviceName':'VOICE_CHANGE'})
        
        list_options={}  
    
        response = requests.post(host+"/voice_clone/get_voices",headers=headers,json = {"type": 'vc','venture':'managed','isDeleted':False})
        if response.status_code == 200:
            json_data = response.json()
            logger.info(json_data)
            if json_data["code"]=="0":
                for voice in json_data["data"]:
                    list_options[voice["voiceName"]]=voice["voiceId"] 

        try:                   
            selected_option = st.selectbox(':green[选择一个音色（没有的话请先上传）]', list(list_options.keys()))
    
            # if voice_id is not None:
            #     dist_wav_file = st.file_uploader(':green[没有声音可选？还可以上传参考音频，音频时长10秒以内，wav,m4a，mp3格式，单人声音，清晰无噪音。]',type=["wav","m4a", "mp3"], accept_multiple_files=False)
            
            src_wav_file  =  st.file_uploader(":green[上传将被替换音色的音频，大小不超过50M，时长3分钟内，wav,m4a,mp3格式]",type=["wav","m4a", "mp3"], accept_multiple_files=False)
            voiceType=None
            with st.expander("音频设置"):
                voiceType=st.radio('声音类型选择', ['说话声', '唱歌声'])
            col9, col10 ,col11= st.columns([7,1.5,1.5])
            col9.markdown('<span style="color:red;">生成的音频会展示在按钮下方，没有出来之前不要重复点击！</span>', unsafe_allow_html= True)

            gen = col10.button("🏃‍♂️开始转换", type="primary")
            fetch = col11.button("🔁重新加载", type="primary") 

            if gen: 
                if not access_token_value:
                    raise ValueError('请先登录')

                if not src_wav_file:
                    raise ValueError('被转换的音频没有上传')
                                
                # file_size = len(src_wav_file.getvalue())
                # if file_size>20*1024*1024:
                #     raise ValueError('音频大小不能超过20M')
                
                src_wav_file_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(src_wav_file.name)
                with tempfile.TemporaryDirectory() as tempdir:
                    src_wav_file_path = os.path.join(tempdir, src_wav_file_name)

                    with open(src_wav_file_path, 'wb') as f:
                        bufffer=src_wav_file.getbuffer()
                        f.write(bufffer)
                    if src_wav_file.name.endswith('.m4a'):
                        wav_file_path=os.path.join(tempdir, src_wav_file_name.replace('.m4a','.wav'))
                        file_util.execute_command(f'ffmpeg -i {src_wav_file_path}  {wav_file_path} ')
                        src_wav_file_path=wav_file_path

                    src_audio_duration=video_utils.get_duration(src_wav_file_path)
                    logger.info(f'source audio duration:{src_wav_file.name} {src_audio_duration}')
                    if src_audio_duration>240:
                        raise ValueError('音频不能超过240秒,请重新上传')
                
                    if quotaLimit>0 and quotaUsed+src_audio_duration>=quotaLimit:
                        raise ValueError("您的额度不足，请重新购买套餐以继续使用当前服务")
                    
                    st.info('音频上传中...')
                    from util import storage_util
                    storage_util.upload(src_wav_file_path)
                    logger.info(f"{src_wav_file_path} uploaded")
                    st.info(f"源音频{src_wav_file_name} 已上传")

                voice_id=list_options[selected_option]
                if not voice_id:
                    raise ValueError('没有可用声音，请联系管客服订制')
                    
                data = {
                    "driveAudioUrl": src_wav_file_name,
                    "voiceId": voice_id,
                    "voiceType": voiceType,
                    "duration":int(src_audio_duration)
                }
                logger.info("request voice_change...")      
                response = requests.post(host+"/audio/voice_change",headers=headers,data=data,timeout=(60,60))
                if response.status_code == 200:
                    json_data = response.json()
                    if json_data["code"]=="0":
                        remote_url=json_data["data"]["resultUrl"]
                        from util import storage_util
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
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                } 
                audio_util.load_audio(host,headers,'VOICE_CHANGE')
        except Exception as e:
            print(e)
            st.error(file_util.excep(e))

