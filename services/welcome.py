import streamlit as st

def main():
    container = st.container() 
    col1, col2,col3= container.columns((1, 1,1))


    with col1:
        col1.image("assets/images/fenshen.png", caption='数字分身')
        #    col1.markdown('<div class="center-align"><a href="/数字分身">点击这里查看详情</a></div>', unsafe_allow_html=True)

    with col2:
        # Display the image
        col2.image("assets/images/中文声音克隆.png", caption='中文声音复刻')
        # st.markdown('<div class="center-align"><a href="/中文声音复刻">点击这里查看详情</a></div>', unsafe_allow_html=True)

    with col3:
        # Display the image
        col3.image("assets/images/语音合成.png", caption='语音合成')
        # st.markdown('<div class="center-align"><a href="/语音合成">点击这里查看详情</a></div>', unsafe_allow_html=True)

    col4, col5,col6= container.columns((1, 1,1))
    with col4:
        col4.image("assets/images/多语种声音复刻.png", caption='多语种声音复刻')
        #    col4.markdown('<div class="center-align"><a href="/多语种声音复刻">点击这里查看详情</a></div>', unsafe_allow_html=True)
    with col5:
        col5.image("assets/images/智能互动.png", caption='智能互动')
        #    col5.markdown('<div class="center-align"><a href="/智能互动">点击这里查看详情</a></div>', unsafe_allow_html=True)
    with col6:
        col6.image("assets/images/视频去字幕.png", caption='视频去字幕')
        # col6.markdown('<div class="center-align"><a href="/视频去字幕">点击这里查看详情</a></div>', unsafe_allow_html=True)
