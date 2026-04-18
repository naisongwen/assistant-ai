import streamlit as st
import pandas as pd

st.write("""本站依托于最新的人工智能技术，致力于让有创意的和有价值的AI作品或工具更容易的触达千家万户。本站提供的服务可以在线使用，也可以独立部署。:red[站内几乎所有服务都支持独立部署，有需要的欢迎联系。]如果对站内的服务感兴趣，也可以加入我的知识星球，力所能及解答您的任何疑问，包括这些服务的实现方式。如有任何异议，本着友好协商的原则，本站拥有最终解释权""")

def main():

    container = st.container()
    col1, col2 = container.columns(2)

    with col1:
        col1.image("assets/images/login.png")

    st.divider()
    st.write('本地运行软件为Windows版本（v10，v11），仅支持英伟达显卡，Linux操作系统为定制版。体验请联系客服。')

    data = {
        '软件名称': ['数字人视频合成系统-专业版','数字人实时互动系统'], 
        '功能描述': ["<a href='https://df58aaahqa.feishu.cn/docx/N65Jd2QwNodsmvxDvWQcvLJQnLM'>高质量形象克隆和声音克隆</a>","<a href='https://df58aaahqa.feishu.cn/docx/OWZ3dSAZ0oiOahxBVgScDaLQngf'>支持形象克隆和声音克隆，话术管理的数字人互动系统</a>"],
        '特色': ['无限克隆形象和声音，支持文本驱动和批量合成','支持形象克隆和声音克隆等的实时互动系统'],
        '夸克网盘': ["<a href='https://pan.quark.cn/s/db2cc308dca9'>最新版本4.7</a>","<a href=''>最新版本4.8.0"],
        '百度网盘': ["<a href='https://pan.baidu.com/s/1aDrWNIHHv9zjRyCDDQQBIA?pwd=ee4s'>最新版本4.7</a>","<a href=''>最新版本4.8.0</a>"],
    }

    df = pd.DataFrame(data)
    st.write(df.to_html(escape=False), unsafe_allow_html=True)

    st.divider()
    st.markdown("""网站服务API接口文档：https://df58aaahqa.feishu.cn/docx/JQhjdoRkvoswxDx6RGNcf6lGnIc""",unsafe_allow_html=True)
    st.write('浙ICP备2023052115号')

    st.divider()
    container = st.container()
    col1, col2,col3 = st.columns((1, 1,1))

    with col1:
        # 显示声音文件
        # col1.header("微信公众号")
        col1.image("assets/images/公众号.jpg",caption="公众号:智能复现")

    with col2:
        # 显示声音文件
        # col2.header("私人微信")
        col2.image("assets/images/wechat.jpg",caption="微信：私人助理从这开启")

    with col3:
        # col2.header("私人微信")
        col3.image("assets/images/知识星球.png",caption="知识星球：带你了解AI发展前沿")
