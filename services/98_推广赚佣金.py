import streamlit as st
import authenticator as stauth
import sys
import pandas as pd
from util import requests_util

st.set_page_config(page_title="推广赚佣金", layout="centered")
st.subheader('推广赚佣金 :sunglasses:好玩又赚钱')

import extra_streamlit_components as stx

import traceback

def excep(e):
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    st.error(f"{exc_value}")

host=st.secrets["host"]

import authenticator as stauth
authenticator = stauth.Authenticate('login_info_cookie_name','login_info_cookie_key')
authenticator.login(True,3)
access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

if access_token_value:
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer "+ access_token_value
    }

chosen_id = stx.tab_bar(data=[
    stx.TabBarItemData(id="tab1", title="💔 我的客户", description=""),
    stx.TabBarItemData(id="tab2", title="📣 我的佣金", description="")], default="tab1")

if chosen_id=='tab2':
    st.divider()  
 
    if access_token_value:
        pass
    else:
        st.error('请先登录')

else:
    try:
        invitation_code = st.session_state['invitation_code'] if 'invitation_code' in st.session_state else None

        st.write(':red[一站式AI服务平台，客户的每笔交易都会给您带来10%的收益]')

        if not invitation_code and access_token_value:
            user_info = requests_util.get_url_as_json(host+"/user/get_invitation_code",headers=headers)
            invitation_code=user_info['invitationCode']
            if not invitation_code:
                col1, col2 = st.columns([7,3])
                order = col2.button("生成专属邀请链接",type='primary')
                if order:
                    if not access_token_value:
                        raise ValueError('请先登录')
                    
                    invitation_code = requests_util.post_url_as_json(host+"/user/gen_invitation_code")
                    st.session_state['invitation_code']=invitation_code
        
        if invitation_code:
            st.write(f':green[您的专属邀请链接为:https://www.mindtechassist.com?invitor={invitation_code}]')        
        invitation_code = requests_util.post_url_as_json(host+"/user/invited_users")
        st.markdown('<div style="text-align: left;"><h2 style="font-size: 22px;">邀请记录</h2></div>', unsafe_allow_html=True)

    except Exception as e:
        excep(e)