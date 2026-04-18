import oss2
import os 
import requests
import time
from urllib.parse import quote, unquote
from urllib.parse import urlparse
import logging
logger = logging.getLogger(__name__)

import os

access_key = os.environ.get('OSS_ACCESS_KEY', '')
secret_key = os.environ.get('OSS_SECRET_KEY', '')
bucket_name = os.environ.get('OSS_BUCKET_NAME', 'your-bucket-name')

region = os.environ.get('OSS_REGION', 'oss-cn-beijing')
endpoint = f"https://{region}.aliyuncs.com"

auth = oss2.Auth(access_key, secret_key)
bucket = oss2.Bucket(auth, endpoint, bucket_name)

def upload(file_path, key=None,expire=24*3600):
    if not key:
        # 上传后保存的文件名
        key = os.path.basename(file_path)
    
    try:
        # 上传文件到 OSS，并将 expire 作为元数据存储
        bucket.put_object_from_file(key, file_path, headers={'x-oss-meta-expire': str(expire)})
        print(f'文件 {file_path} 已成功上传到 OSS，存储路径为 {key}，过期时间为 {expire} 秒')
        return key
    except oss2.exceptions.OssError as e:
        logger.error(f'上传文件时出错: {e}')
        raise

def get_url(key):
    if not key:
        return ""
    if key.startswith('http'):
        return key
    key = os.path.basename(key)
    # 构建完整的 OSS URL
    oss_url = f"https://{bucket_name}.{region}.aliyuncs.com/{quote(key)}"
    return oss_url

def download(key, local_file_path=None):
    try:
        # 下载文件到本地
        if not local_file_path:
            local_file_path = "/tmp/" + key
        bucket.get_object_to_file(key, local_file_path)
        print(f'文件 {key} 已成功下载到 {local_file_path}')
        return local_file_path
    except oss2.exceptions.OssError as e:
        logger.error(f'下载文件时出错: {e}')
        raise

def download_url(url,prefix='',dir='/tmp'):
    print(f"download_url: {url}")
    parsed_url = urlparse(url)
    file_name = parsed_url.path.split('/')[-1]

    # 本地文件路径来保存视频
    local_file_path =  os.path.join(dir,prefix+file_name)

    retries=0
    while retries<5:
        try:
            response = requests.get(url,timeout=(10, 120))

            if response.status_code == 200:
                with open(local_file_path, 'wb') as f:
                    f.write(response.content)
                print(f'已成功保存到本地文件：{local_file_path}')
                return local_file_path
            else:
                print("response.status_code:"+response.status_code)
                break
        except Exception as e:
            time.sleep(2)
            retries+=1
            print(e)
            print("retries:"+str(retries))

    raise EOFError('下载出现错误，无法保存到本地文件。')

def delete(key):
    try:
        key = os.path.basename(key)
        bucket.delete_object(key)
        print(f'文件 {key} 已成功从 OSS 删除')
        return True
    except oss2.exceptions.OssError as e:
        logger.error(f'删除文件{key}时出错: {e}')
        return False