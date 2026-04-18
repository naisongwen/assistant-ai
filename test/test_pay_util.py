import os
import logging
from random import sample
from string import ascii_letters, digits
import json
import qrcode

try:
    from wechatpayv3 import WeChatPay, WeChatPayType
    
    MCHID = os.environ.get('WECHAT_MCHID', '')

    private_key_path = os.environ.get('WECHAT_PRIVATE_KEY_PATH', '.streamlit/apiclient_key.pem')
    with open(private_key_path) as f:
        PRIVATE_KEY = f.read()

    CERT_SERIAL_NO = os.environ.get('WECHAT_CERT_SERIAL_NO', '')
    APIV3_KEY = os.environ.get('WECHAT_APIV3_KEY', '')
    APPID = os.environ.get('WECHAT_APP_ID', '')

    NOTIFY_URL = os.environ.get('WECHAT_NOTIFY_URL', 'https://your-domain.com/order/pay_success_callback')

    CERT_DIR = None

    logging.basicConfig(filename=os.path.join(os.getcwd(), 'demo.log'), level=logging.DEBUG, filemode='a', format='%(asctime)s - %(process)s - %(levelname)s: %(message)s')
    LOGGER = logging.getLogger("demo")

    PARTNER_MODE = False

    PROXY = None

    TIMEOUT = (10, 30)

    wxpay = WeChatPay(
        wechatpay_type=WeChatPayType.NATIVE,
        mchid=MCHID,
        private_key=PRIVATE_KEY,
        cert_serial_no=CERT_SERIAL_NO,
        apiv3_key=APIV3_KEY,
        appid=APPID,
        notify_url=NOTIFY_URL,
        cert_dir=CERT_DIR,
        logger=LOGGER,
        partner_mode=PARTNER_MODE,
        proxy=PROXY,
        timeout=TIMEOUT)

    out_trade_no = ''.join(sample(ascii_letters + digits, 8))
    print(f'out_trade_no: {out_trade_no}')
    description = 'demo-description'
    amount = 1
    code, message = wxpay.pay(
        description=description,
        out_trade_no=out_trade_no,
        amount={'total': amount},
        pay_type=WeChatPayType.NATIVE
    )
    print(f'code: {code}, message: {message}')
    message = json.loads(message)
    img = qrcode.make(message['code_url'])
    img.save('qrcode.png')
except ImportError:
    print("wechatpayv3 not installed. Skipping payment test.")