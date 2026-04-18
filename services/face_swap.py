import streamlit as st
from pydantic import BaseModel, constr
import tempfile
from util import video_utils
from util import file_util
from util import storage_util
import pandas as pd
import tempfile
import os
import streamlit_antd_components as sac
import logging

logger = logging.getLogger(__name__)

host=st.secrets["host"]

def main():
    st.subheader('视频换脸：给您的视频带来趣味与创新:sunglasses:')

    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    import requests
    chosen_id = sac.tabs([
    sac.TabsItem (label="📣 视频换脸"),
        sac.TabsItem (label="🔎 历史记录")],return_index=True)

    if chosen_id ==1:
        form_data = st.form("record")
        col1, col2,col3 = form_data.columns([4,2,4])
        gen = col2.form_submit_button("查历史记录",type='primary')
        if gen:
            avaliable_video_quota=0
            try:
                if not access_token_value:
                    raise ValueError('请先登录')
                
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }   
                video_utils.get_history_records(host,headers,'FACE_SWAP')
            except Exception as e:
                st.error(file_util.excep(e))

    elif chosen_id ==2:
    
        st.write('视频换脸服务标准套餐如下,其他计费方案欢迎微信咨询，试用套餐有效期3天（一张照片按一分钟算）')

        data = {
            '视频换背景产品': ['订阅费(元/月)','每月免费转换视频时长（分钟）','超出部分合成（元/分钟）'],
            '试用套餐': ['9.9','5','-'],
            '标准版套餐': ['49','25','2.0']
        }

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
            pay_utils.prepay(access_token_value,'FACE_SWAP' if selected == '标准' else 'FACE_SWAP_TRIAL')

    else:
        try:
            if access_token_value:
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }  
                avaliable_video_quota=0
                response = requests.get(host+"/video/get_video_quota",headers=headers,params={'serviceName':'FACE_SWAP'})
                if response.status_code == 200:
                    # 解析响应的JSON数据为Python对象
                    json_data = response.json()
                    # Show response message
                    if json_data["code"]=="0":
                        voice_quota=json_data["data"]
                        quotaLimit=voice_quota["quotaLimit"]
                        quotaUsed=voice_quota["quotaUsed"]
                        avaliable_video_quota=quotaLimit-quotaUsed

                        expireDate=voice_quota["expireDate"]
                        st.info(f'当前服务可用额度:{quotaLimit} 帧,已用:{quotaUsed}，有效期至：{expireDate}')
                    else:
                        st.error(json_data['msg'])
            else:
                from util import login_util
                login_util.account_tips()
            
            uploaded_image  =  st.file_uploader(":green[上传人脸图像，大小不超过100M，jpeg,jpg，png格式]",type=["jpeg","jpg","png"], accept_multiple_files=False)
            uploaded_video  = st.file_uploader(":green[上传原视频（照片），大小不超过100M，mp4，png，jpg，jpeg格式，1分钟以内]",type=["mp4","png","jpg","jpeg"])   

            col1, col2,col3 = st.columns([6,2,2])
            col1.markdown('<span style="color:red;">生成的视频会展示在按钮下方</span>', unsafe_allow_html=True)
            submmit = col2.button("🚶‍♂️提交生成", type="primary")
            load_vdieo = col3.button("🔁加载视频", type="primary")
            if submmit:
                if not access_token_value:
                    raise ValueError('请先登录')
                if not uploaded_image:
                    raise ValueError('请上传人脸图像')
                if not uploaded_video:
                    raise ValueError('请上传原视频')
                if avaliable_video_quota==0:
                    raise ValueError('可用额度为0，请先订阅视频换脸服务')
                                
                #files = [('files', (uploaded_image.name,uploaded_image))]
                with tempfile.TemporaryDirectory() as tempdir:
                    uploaded_face_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_image.name)
                    uploaded_face_path = os.path.join(tempdir, uploaded_face_name)
                    with open(uploaded_face_path, 'wb') as f:
                        f.write(uploaded_image.getbuffer())
                    storage_util.upload(uploaded_face_path)
                    logger.info(f"{uploaded_face_name} uploaded")
                    st.info(f"人脸图像 {uploaded_face_name} 已上传")

                    uploaded_video_name=access_token_value[0:10]+ "_"+video_utils.normalize_file_name(uploaded_video.name)
                    uploaded_video_file_path = os.path.join(tempdir, uploaded_video_name)
                    with open(uploaded_video_file_path, 'wb') as f:
                        f.write(uploaded_video.getbuffer())
                    
                    total_frames=60*25
                    if uploaded_video.name.endswith(".mp4"):
                        width,height,frame_rate,video_duration,_=video_utils.get_meta_info(uploaded_video_file_path)
                        if video_duration>120:
                            raise ValueError('为保证用户体验，目前视频时长限定在2分钟以内，如果有特殊需要，请联系客服')
                        if (int(width)>1920 and int(height) >1080) or int(width)>1080 and int(height) >1920:
                            raise ValueError('视频分辨率不能超过1080P(1920*1080),请重新上传')                        
                        if frame_rate >30:
                            frame_rate=25
                            import time
                            uploaded_video_name=access_token_value[0:10]+ "_"+str(int(time.time()))+video_utils.normalize_file_name(uploaded_video.name)
                            uploaded_video_file_path2 = os.path.join(tempdir, uploaded_video_name)
                            video_utils.rest_video_fps(uploaded_video_file_path,uploaded_video_file_path2)
                            uploaded_video_file_path=uploaded_video_file_path2

                        total_frames=int(frame_rate*video_duration)
                    else:
                        from PIL import Image
                        image = Image.open(uploaded_video_file_path)
                        width, height = image.size
                        video_duration=1
                        
                    if total_frames>avaliable_video_quota:
                        raise ValueError(f'可用额度：{avaliable_video_quota},当前换脸需要：{total_frames}')
                    
                    storage_util.upload(uploaded_video_file_path)
                    logger.info(f"{uploaded_video_name} uploaded")
                    st.info(f"视频 {uploaded_video_name} 已上传")

                    data={
                        'videoFileUrl':uploaded_video_name,
                        'faceFileUrl':uploaded_face_name,
                        "frames":total_frames,
                        "enhance":not(int(width)>=1080 or int(height) >=1080)
                    }
                    response = requests.post(host+"/video/face_swap",headers=headers,data=data)
                    if response.status_code == 200:
                        json_data = response.json()
                        if json_data["code"]=="0":
                            st.info(f'已提交服务器处理，请稍等再加载视频，预计等待{video_duration*3}秒，页面不会自动刷新，请稍后时不时点击 加载视频按钮查看')
                        else:
                            logger.error(json_data)
                            raise  ValueError(json_data["msg"])
                    else:
                        logger.error(f'{response.status_code},{response.text}')
                        raise  ValueError(f'{response.status_code},{response.text}')
    
            if load_vdieo:   
                if not access_token_value:
                    raise ValueError('请先登录')
                headers = {
                    "Accept": "application/json",
                    "Authorization": "Bearer "+ access_token_value
                }        
                video_utils.load_video(host,headers,'FACE_SWAP')
    
        except Exception as e:
            st.error(file_util.excep(e)) 

