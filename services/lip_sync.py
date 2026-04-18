import streamlit as st
from pydantic import BaseModel, constr
import requests
import os
import tempfile
import extra_streamlit_components as stx
import pandas as pd
from util import video_utils
from util import file_util
from util import storage_util
from util import requests_util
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
    
    st.subheader('口型同步：让任何人说任何语言的话 :sunglasses:')
    
    col1,col2 = st.columns(2)

    with col1:
        # 显示视频文件
        col1.markdown("<h3 style='font-size: 16px;'>效果展示</h3>", unsafe_allow_html=True)
        col1.video("assets/videos/3E71F28176_imageinput_2024-08-14_18_57_47_output_1723633744.mp4", format='video/mp4')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    class TextInput(BaseModel):
        text_input: constr(min_length=1)
        
    class EnglishInput(BaseModel):
        text_input: constr(max_length=16)

    chosen_id = sac.tabs([
    sac.TabsItem(label="✍️ 口型同步"),
    sac.TabsItem(label="🔎 历史记录"),
    sac.TabsItem(label="💰 服务与价格")],return_index=True)

    # https://boto3.amazonaws.com/v1/documentation/api/latest/guide/quickstart.html

    if chosen_id == 2:
        st.write('免责声明：本站提供语音驱动口型服务，由使用者保证合法用途，本站不承担任何法律责任，购买即表同意')
        st.divider()  
        st.write('网站提供基本服务，但不代表所有，如需更多服务加微信详聊，价格见下表：')

        data = {
            '口型同步': ['订阅费(元/月)','时长（累计分钟）','超出部分合成（元/分钟）','备注'],
            '试用套餐': ['9.9','6','-','尝鲜'],
            '标准套餐': ['49','30','1.5','越多越实惠，其他方案单聊'],
            '其他套餐': ['-','-','-','Lets talk'],
        }

        st.write(':red[下载本地运行包，订阅即可享受无限量使用：https://pan.quark.cn/s/f150b95185d2]')

        df = pd.DataFrame(data)

        st.table(df)

        st.divider() 
        from streamlit_pills import pills
        selected = pills("选择套餐", ["试用", "标准"], ["🍀", "🎈"])
        col1, col2 = st.columns([7,3])
        col1.markdown('<span style="color:red;">下单后请用微信扫描下方付款二维码</span>', unsafe_allow_html= True)
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            pay_utils.prepay(access_token_value,'LIP_SYNC_EXPR' if selected == '标准' else 'LIP_SYNC_TRIAL')

    elif chosen_id == 1:
        form_data = st.form("history")
        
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
                video_utils.get_history_records(host,headers,'LIP_SYNC_EXPR')
            except Exception as e:
                st.error(file_util.excep(e))
            
    else:
        st.markdown(':red[为保证服务质量，建议提供只包含单人动作和表情的人脸视频，人物形象跟背景区分明显。音频不能有其它声音，背景音等]。<div style="color:red;text-align:left;"><a href="https://mp.weixin.qq.com/s?__biz=MzI3ODU3MzQ2Ng==&mid=2247487396&idx=1&sn=a3f67861e2301d2294126ebd82048971">使用教程</a></div>', unsafe_allow_html=True)
        #st.divider() 
        try:
            videoLimit=0
            videoUsed=0
            if access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }   
                data={
                    "serviceName":'LIP_SYNC_EXPR'
                }
                response = requests.get(host+"/video/get_video_quota",headers=headers,params=data)
                if response.status_code == 200:
                    json_data = response.json()
                    logger.info(json_data)
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        videoLimit=voice_quota["quotaLimit"] if voice_quota["quotaLimit"] else 0
                        videoUsed=voice_quota["quotaUsed"] if voice_quota["quotaUsed"] else 0
                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{videoLimit} 帧,已用:{videoUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
            else:
                from util import login_util
                login_util.account_tips()

            uploaded_wav_file  =  st.file_uploader(":green[上传单人说话,无噪音的音频，大小不超过100M，时长3分钟内，mp3,wav格式]",type=["mp3","wav"], accept_multiple_files=False)
            uploaded_video_file  = st.file_uploader(":green[上传只有单人脸的视频(最好是不说话视频)，大小<=100M,分辨率<=1080P，帧率<=30，mp4格式]",type=["mp4"])
            model=None
            enhance=None
            mouthOpenness=0
            with st.expander("视频设置"):
                model=st.radio('模式选择(hd:高清模型，效果最好，其他模型为对比测试版本)', ['hd-2', 'diffusion'])
                if model == 'diffusion':  
                    mouthOpenness = st.slider('嘴部开合度', -9, 9, 0)
                enhance = st.checkbox('开启视频增强')

            col9, col10,col11 = st.columns([6,2,2])  
            col9.markdown('<span style="color:red;">生成的视频会展示在按钮下方</span>', unsafe_allow_html=True)
            submit_video = col10.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col11.button("🔁加载视频", type="primary")
            access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

            if submit_video: 
                if not access_token_value:
                    raise ValueError('请先登录')
                
                if uploaded_wav_file is not None and uploaded_video_file is not None:
                    wavfilename=video_utils.normalize_file_name(access_token_value[-10:]+"_"+uploaded_wav_file.name)
                    videofilename=video_utils.normalize_file_name(access_token_value[-10:]+"_"+uploaded_video_file.name)
                    
                    with tempfile.TemporaryDirectory() as tempdir:
                        wav_file_path = os.path.join(tempdir, wavfilename)
                        mp4_file_path = os.path.join(tempdir, videofilename)
                        print(uploaded_wav_file.name)
                        with open(wav_file_path, 'wb') as f:
                            f.write(uploaded_wav_file.getbuffer())

                        audio_duration=video_utils.get_duration(wav_file_path)
                        logger.info(f'duration：{wavfilename} {audio_duration}')
                        if audio_duration>180:
                            raise ValueError('音频不能超过180秒')
                        
                        st.info('视频上传中...')
                        storage_util.upload(wav_file_path)
                        logger.info(f"/tmp/{wavfilename} uploaded")
                        st.info("已上传音频："+wavfilename)
                        
                        with open(mp4_file_path, 'wb') as f:
                            f.write(uploaded_video_file.getbuffer())

                        width,height,frame_rate,video_duration,_=video_utils.get_meta_info(mp4_file_path)
                        
                        total_frames=int(frame_rate*audio_duration)
                        logger.info(f'duration：{mp4_file_path} {video_duration}')

                        # if frame_rate >30:
                        #     raise ValueError('视频帧率不能超过30')
                        if (int(width)>1920 and int(height) >1080) or int(width)>1080 and int(height) >1920:
                            raise ValueError('视频分辨率不能超过1080P(1920*1080)')
                        if total_frames>(videoLimit-videoUsed):
                            raise ValueError(f'可用额度：{videoLimit-videoUsed},当前视频需要：{total_frames}')
                        
                        #ssh_connection.upload_file(f'{mp4_file_path}',f"/tmp/{videofilename}")
                        storage_util.upload(mp4_file_path)
                        logger.info(f"/tmp/{videofilename} uploaded")  
                        st.info(f"已上传视频：{videofilename}")

                        # command=f"source activate fastvits && cd /data/workspace/Easy-Wav2Lip/ && python video_lip_sync.py /tmp/{wavfilename} /tmp/{videofilename}"
                        # ssh_connection.ssh_command(command)
                
                        data = {
                            "wavUrl": wavfilename,
                            "videoUrl": videofilename,
                            "model":model,
                            "frames":total_frames,
                            "mouthOpenness":mouthOpenness,
                            "superResolution":enhance
                        }          
                        response = requests.post(host+"/lip_sync/lip_sync_expr",headers=headers,data=data)
                        if response.status_code == 200:
                            # 解析响应的JSON数据为Python对象
                            json_data = response.json()

                            logger.info(json_data)
                            if json_data["code"]=="0":
                                logger.info(f"已成功提交视频{json_data['data']}")
                                predict_duration=audio_duration
                                if model=='classic':
                                    predict_duration=2*audio_duration
                                elif model=='diffusion':
                                    predict_duration=5*audio_duration
                                st.info(f'已成功提交，预计需要等待{predict_duration}秒，页面不会自动刷新，请稍后时不时点击 加载视频按钮查看')
                            else:
                                logger.error(json_data)
                                raise  ValueError(json_data["msg"])
                        else:
                            logger.error(f'{response.status_code},{response.text}')
                            raise  ValueError(f'{response.status_code},{response.text}')
                else:
                    raise ValueError('请上传音频文件和视频文件')
            if load_vdieo:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                video_utils.load_video(host,headers,'LIP_SYNC_EXPR')
                            
        except Exception as e:
            st.error(file_util.excep(e))

