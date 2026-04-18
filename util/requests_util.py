import streamlit as st
import requests
import logging

logger = logging.getLogger(__name__)

_cached_host = None

def get_api_host():
    """安全获取API host，如果未配置则返回默认空值，避免前端报错"""
    global _cached_host
    if _cached_host is not None:
        return _cached_host
    
    try:
        _cached_host = st.secrets.get("host", "")
    except Exception as e:
        logger.warning(f"Failed to get API host from secrets: {e}")
        _cached_host = ""
    
    return _cached_host

def check_api_available(host):
    """检查API是否可用"""
    if not host:
        return False
    try:
        response = requests.get(host + "/health", timeout=5)
        return response.status_code == 200
    except Exception:
        return False

def post_url_as_json(url,headers=None,data=None,params=None):
    response = requests.post(url,headers=headers,json=data,params=params)
    if response.status_code == 200:
        # 解析响应的JSON数据为Python对象
        json_data = response.json()
        if json_data["code"]=="0":
            return json_data['data']
        else:
            raise ValueError(json_data["msg"])
    else:
        raise ValueError(response.text)
    
def get_url_as_json(url,headers=None,data=None,params=None):
    response = requests.get(url,headers=headers,json=data,params=params,timeout=(3,60))
    if response.status_code == 200:
        # 解析响应的JSON数据为Python对象
        json_data = response.json()
        # Show response message
        if json_data["code"]=="0":
            return json_data['data']
        else:
            raise ValueError(json_data["msg"])
    else:
        raise ValueError(response.text)

def safe_api_call(func, *args, default=None, **kwargs):
    """安全调用API函数，如果出错返回默认值并记录日志"""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.warning(f"API call failed: {e}")
        return default

def safe_get(host, endpoint, headers=None, params=None):
    """安全的GET请求，返回None而不是抛出异常"""
    if not host:
        logger.warning("API host is not configured")
        return None
    try:
        url = host + endpoint
        response = requests.get(url, headers=headers, params=params, timeout=(3, 30))
        if response.status_code == 200:
            json_data = response.json()
            if json_data.get("code") == "0":
                return json_data.get("data")
            else:
                logger.warning(f"API returned error: {json_data.get('msg')}")
                return None
        else:
            logger.warning(f"API request failed with status: {response.status_code}")
            return None
    except Exception as e:
        logger.warning(f"API request failed: {e}")
        return None

def safe_post(host, endpoint, headers=None, json=None, data=None, params=None):
    """安全的POST请求，返回None而不是抛出异常"""
    if not host:
        logger.warning("API host is not configured")
        return None
    try:
        url = host + endpoint
        response = requests.post(url, headers=headers, json=json, data=data, params=params, timeout=(3, 60))
        if response.status_code == 200:
            json_data = response.json()
            if json_data.get("code") == "0":
                return json_data.get("data")
            else:
                logger.warning(f"API returned error: {json_data.get('msg')}")
                return None
        else:
            logger.warning(f"API request failed with status: {response.status_code}")
            return None
    except Exception as e:
        logger.warning(f"API request failed: {e}")
        return None