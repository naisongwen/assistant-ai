import streamlit as st
from util import requests_util
import sys
import pandas as pd
import streamlit_antd_components as sac

import extra_streamlit_components as stx

import traceback

def excep(e):
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    st.error(f"{exc_value}")

host=st.secrets["host"]

def main():
    access_token_value= st.session_state['access_token'] if 'access_token' in st.session_state else None

    if access_token_value:
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer "+ access_token_value
        }

    chosen_id = sac.tabs([
        sac.TabsItem (label="💰 服务结算"),
        sac.TabsItem (label="🔎 订阅的服务"),
        sac.TabsItem (label="🔎 订单记录")], return_index=True)

    if chosen_id==1:
        if access_token_value:
            from util import requests_util
            services=requests_util.post_url_as_json(host+"/order/subscribed_services",headers=headers)
            serviceName=[service["serviceName"] for service in services]
            serviceLimit=[service["serviceLimit"] for service in services]
            serviceUsed=[service["serviceUsed"] for service in services]
            expireDate=[service["expireDate"] for service in services]
            data = {
                '服务名称': serviceName,
                '额度': serviceLimit,
                '已用': serviceUsed,
                '过期时间': expireDate
            }
            df = pd.DataFrame(data)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
        else:
            st.error('请先登录')

    elif chosen_id==2:
        if access_token_value:
            from util import requests_util
            orders=requests_util.post_url_as_json(host+"/order/orders",headers=headers)
            title=[order["title"] for order in orders]
            amount=[order["amount"] for order in orders]
            tradeState=[order["tradeState"] for order in orders]
            createDate=[order["createDate"] for order in orders]
            data = {
                '服务名称': title,
                '金额（分）': amount,
                '交易状态':  tradeState,
                '下单时间': createDate
            }
            df = pd.DataFrame(data)
            st.write(df.to_html(escape=False), unsafe_allow_html=True)
        else:
            st.error('请先登录')

    else:
        st.write(':green[会员可享用以下所列服务项目和专业技术支持，-1表示无限制。额度不够可以继续下单，无需等待会员到期]')
        data = {
            '服务项目': ['高级形象复刻(个)','高级声音复刻(个)','高级形象视频创作时长（分钟）','专家形象视频创作时长（分钟）','资深专家形象视频创作时长（分钟）','声音复刻语音合成(字数)','智能文案创作(次)','服务有效期', '粉丝价'],
            '免费用户': [       '1',          '1',               '1',                       '0',                          '0',                      '1000',              '0',         '3天',     '0'],
            '月度会员': [      '-1',          '5',               '10',                      '10',                         '5',                      '50,000',            '10',       '一个月',   '69'],
            '季度会员': [      '-1',          '10',              '20',                      '20',                         '10',                       '-1',              '20',       '三个月',   '159'],
            '年度会员': [      '-1',          '20',              '50',                      '50',                         '30',                       '-1',              '50',        '一年',    '499'],
        }

        df = pd.DataFrame(data)
        st.table(df)
        st.write(':red[如果不想受会员时间约束也可以单买积分，积分跟服务的兑换比例如下：]')
        
        #1元250积分
        credits = {
            '服务项目': ['高级形象视频创作时长（秒）','专家形象视频创作时长（秒）','资深专家形象视频创作时长（秒）','唱歌数字人（秒）','语音合成(千字数)','视频换脸(秒)','人声分离(秒)','音色转换(秒)','文案创作(次)'],
            '需要积分': [        '6',                    '10',                     '15',                   '20',           '125',         '6',            '2',        '4',        '125'],
        }

        df_credits = pd.DataFrame(credits)
        st.table(df_credits)

        st.write(':green[建议使用Google Chrome、微软Edge、火狐 或者Safiri 浏览器]')
        st.write(':red[质量保证：在技术服务能力范围内，凡质量问题，平台无条件解决并恢复扣除的额度]')
        from streamlit_pills import pills
        selected = pills("选择会员套餐（其中单买积分199元6万积分）", ["月度会员", "季度会员", "年度会员","单买积分"], ["🍀", "🎈", "🎈", "🎈"])
        col1, col2 = st.columns([7,3])
        order = col2.button("立即下单",type='primary')
        if order:
            from util import pay_utils
            if selected=='周会员':
                packageName='SERVICE_WEEKLY'
            elif selected=='月度会员':
                packageName='SERVICE_MONTHLY'
            elif selected=='季度会员':
                packageName='SERVICE_QUARTERLY'
            elif selected=='年度会员':
                packageName='SERVICE_ANNUAL'
            else:
                packageName='QUOTA_ONLY'
            pay_utils.prepay(access_token_value,packageName)
