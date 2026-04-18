import streamlit as st
from util import requests_util

def get_host():
    return requests_util.get_api_host()

def prepay(access_token_value,packageName):
    host = get_host()
    if not host:
        st.warning("⚠️ API服务暂不可用，请检查配置")
        return None
        try:
            if not access_token_value:
                raise ValueError('请先登录')
            
            headers = {
                "Accept": "application/json",
                "Authorization": "Bearer "+ access_token_value
            }
            codeUrl = requests_util.post_url_as_json(host+"/order/prepay",headers=headers,params={'packageName':packageName})
            import qrcode
            from PIL import Image
            from io import BytesIO
            qr_image  = qrcode.make(codeUrl)
            img_byte_arr = BytesIO()
            qr_image.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()
            #img.save('qrcode.png')
            st.image(img_byte_arr, caption='请用微信扫码支付')#, use_column_width=True)
        except Exception as e:
            excep(e)

def excep(e):
    import traceback,sys
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
    st.error(f"{error_msg}")