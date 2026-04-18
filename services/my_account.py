import streamlit as st
import authenticator as stauth
import sys
import streamlit_antd_components as sac

st.subheader('我的账号 :sunglasses:')
st.write(':red[点击下方一排功能按钮，切换不同功能窗口]')

import extra_streamlit_components as stx

import traceback

def excep(e):
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    st.error(f"{exc_value}")

def main(authenticator):
    chosen_id = sac.tabs([
    sac.TabsItem (label="✍️ 手机号注册"),
    sac.TabsItem (label="😷 密钥登录"),
    sac.TabsItem (label="😊 手机号登录"),
    sac.TabsItem (label="😴 忘记密码"),
    sac.TabsItem (label="💔 退出")], return_index=True)
    try:
        if chosen_id == 0:
            authenticator.register_user()
        
        elif chosen_id == 1:
            authenticator.login_secret(3)
            access_token_value=st.session_state['access_token']
            if access_token_value:
                st.info(f'已登录密钥：{access_token_value}')
                
        elif chosen_id == 2:
            authenticator.login(False,3)
            access_token_value=st.session_state['access_token']
            if access_token_value:
                st.info(f'已登录！您的密钥是：{access_token_value}')

        elif chosen_id == 3:
            authenticator.forgot_password()

        elif chosen_id == 4:
            info_form = st.form('Information')
            col1, col2 = info_form.columns([8,2])
            logout = col2.form_submit_button('退出登录', type="primary")
            if logout:
                authenticator.logout()
                st.info('已退出')

    except Exception as e:
        excep(e)