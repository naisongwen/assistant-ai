import streamlit as st
import authenticator as stauth
st.set_page_config(page_title="AI助理(全网性价比最高的服务都在这！",page_icon='📈', layout='wide',
    initial_sidebar_state='expanded')

# 隐藏右边的菜单以及页脚, 去掉Deploy按钮
hide_st_style = """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        #root > div:nth-child(1) > div > div > div > div > section > div {padding-top: 0rem;}
        </style>
        """
st.markdown(hide_st_style, unsafe_allow_html=True)

# Sidebar顶格设置
st.markdown(f'''
    <style>
    .stApp .main .block-container{{
        padding:0px 10px;
        
    }}
    .stApp [data-testid='stSidebar']>div:nth-child(1)>div:nth-child(2){{
        padding-top:10px
    }}
    iframe{{
        display:block;
    }}
    .stRadio div[role='radiogroup']>label{{
        margin-right:5px
    }}
    </style>
    ''', unsafe_allow_html=True)

import logging
logging.basicConfig(
    level=logging.INFO, format="| %(name)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__).setLevel(logging.INFO)

host=st.secrets["host"]

authenticator = stauth.Authenticate('login_info_cookie_name','login_info_cookie_key')
authenticator.login(True,3)
query_params = st.query_params.to_dict()

if 'invitor' in query_params:
    st.session_state['invitor'] = query_params['invitor']
    authenticator.set_invitor()

# col13, col14,col15= st.columns((1, 1,1))

# col10, col11,col12= st.columns((1, 1,1))
# with col10:
#    col10.image("assets/images/人声分离.png", caption='人声分离')
#    col10.markdown('<div class="center-align"><a href="/人声分离">点击这里查看详情</a></div>', unsafe_allow_html=True)
# with col11:
#     col11.image("assets/images/视频去背景.png", caption='视频去背景')
#     col11.markdown('<div class="center-align"><a href="/视频去背景">点击这里查看详情</a></div>', unsafe_allow_html=True)

# with col12:
#    col12.image("assets/images/图片数字人.png", caption='图片数字人')
#    col12.markdown('<div class="center-align"><a href="/图片数字人">点击这里查看详情</a></div>', unsafe_allow_html=True)


with st.sidebar.container():
    import streamlit_antd_components as sac

    # https://icons.getbootstrap.com/
    menu=sac.menu([
        sac.MenuItem('主页', icon='house-fill'),
        sac.MenuItem('智能互动', icon='database-fill', children=[
            sac.MenuItem('文案创作', icon='chat'),
        ]),
        sac.MenuItem('数字分身', icon='person-fill', children=[
            # sac.MenuItem('口型同步', icon='file-person-fill'),
            sac.MenuItem('声音复刻', icon='music-note'),
            sac.MenuItem('形象复刻', icon='person-standing'),
            sac.MenuItem('视频创作', icon='youtube'),
            sac.MenuItem('唱歌数字人', icon='file-person-fill')
        ]),
        sac.MenuItem('语音合成', icon='volume-up-fill', children=[
            # sac.MenuItem('ChatTTS', icon='volume-down'),
            sac.MenuItem('小语种TTS', icon='volume-up'),
            sac.MenuItem('多语种TTS', icon='volume-up-fill'),
            sac.MenuItem('复刻声音TTS', icon='music-note'),
        ]),
        sac.MenuItem('视频处理', icon='file-play', children=[
            sac.MenuItem('视频换脸', icon='person-fill'),
            # sac.MenuItem('视频增强', icon='person-video2'),
            # sac.MenuItem('视频去背景', icon='person-video'),
            sac.MenuItem('视频翻译', icon='file-break')
        ]),
        sac.MenuItem('音频处理', icon='file-music', children=[
            sac.MenuItem('音色转换', icon='file-music-fill'),
            #sac.MenuItem('音频转录', icon='music-note-list'),
            sac.MenuItem('人声分离', icon='music-note-list'),
        ]),
        # sac.MenuItem('图像处理', icon='image-fill', children=[
        #     sac.MenuItem('AI绘画', icon='image'),
        #     sac.MenuItem('图像特效', icon='image'),
        #     sac.MenuItem('图像抠图', icon='image'),
        # ]),
        # sac.MenuItem('disabled', disabled=True),
        sac.MenuItem(type='divider'),
        sac.MenuItem('我的信息', type='group', icon='envelope', children=[
            sac.MenuItem('注册登录', icon='person'),
            sac.MenuItem('账户管理', icon='currency-yen'),
            sac.MenuItem('关于网站', icon='bootstrap-fill'),
        ]),
    ], 
     index=2,# 默认第一个Item
     indent=20,
    open_all=True)

if menu == '主页':
    from services import welcome
    welcome.main( )
elif menu == '视频创作':
    from services import video_create
    video_create.main( )
elif menu == '唱歌数字人':
    from services import music_lipsync
    music_lipsync.main( )
elif menu == '形象复刻':
    from services import avatar_clone
    avatar_clone.main( )
elif menu == '小语种TTS':
    from services import minlanng_tts
    minlanng_tts.main( )
elif menu == '音频转录':
    from services import transcribe
    transcribe.main( )
elif menu == '声音复刻':
    from services import voice_clone
    voice_clone.main( )
elif menu == '复刻声音TTS':
    from services import voice_clone_tts
    voice_clone_tts.main( )
elif menu == '音色转换':
    from services import voice_change
    voice_change.main( )
elif menu == '人声分离':
    from services import vocal_remove
    vocal_remove.main( )
elif menu == '多语种TTS':
    from services import multilang_tts
    multilang_tts.main( )
elif menu == '视频换脸':
    from services import face_swap
    face_swap.main( )
elif menu == '视频翻译':
    from services import video_translate
    video_translate.main( )
elif menu == '视频去背景':
    from services import video_rmbg
    video_rmbg.main( )
elif menu == '文案创作':
    from services import llm_chat
    llm_chat.main( )
elif menu == '实时互动':
    from services import realtime_chat
    realtime_chat.main( )
elif menu == '注册登录':
    from services import my_account
    my_account.main(authenticator )
elif menu == '账户管理':
    from services import checkout
    checkout.main( )
elif menu == '关于网站':
    from services import about
    about.main( )
