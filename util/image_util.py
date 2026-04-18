from PIL import Image
from io import BytesIO
import requests
import os
from util import file_util
from urllib.parse import urlparse
import tempfile
from util import storage_util
import streamlit as st
import logging
import subprocess
logger = logging.getLogger(__name__)

def crop_center(image_path, width=1024, height=1024):
    # 打开图像文件
    image = Image.open(image_path)

    # 获取图像的宽度和高度
    original_width, original_height = image.size

    # 计算裁剪区域的坐标
    left = (original_width - width) // 2 if original_width - width > 0 else 0
    top = 0
    right = left + width
    bottom = top + height

    # 裁剪图像的中心区域
    cropped_image = image.crop((left, top, right, bottom))

    # 保存裁剪后的图像
    cropped_image.save(image_path)

def resize_image(image_path, max_size=1024):
    # 打开图像文件
    image = Image.open(image_path)

    # 获取图像的宽度和高度
    original_width, original_height = image.size

    # 计算缩放比例
    scale_factor = min(max_size / original_width, max_size / original_height)

    # 计算缩放后的宽度和高度
    new_width = int(original_width * scale_factor)
    new_height = int(original_height * scale_factor)

    # 缩放图像
    resized_image = image.resize((new_width, new_height))

    # 保存缩放后的图像
    resized_image.save(image_path)

def load_image(host,headers,data):
    response = requests.post(host+"/image/load_image",headers=headers,params=data)
    if response.status_code == 200:
        json_data = response.json()
        print(json_data)
        if json_data["code"]=="0":
            data=json_data['data']
            result_image_url=data["resultUrl"]
            if result_image_url:
                result_image_url=file_util.get_file_name(result_image_url)
                result_image_url=storage_util.get_url(result_image_url)
            st.info('图像URL：'+str(result_image_url))
        else:
            raise  ValueError(json_data["msg"])
    else:
        logger.info(f'image generations fail:{response.text}')
        raise  ValueError(f'{response.status_code},{response.text}')

# import boto3

# client = boto3.client('s3')
# s3 = boto3.resource('s3')
# bucket_name='mindtech4lipsync'
# bucket = s3.Bucket(bucket_name)

# #https://mindtech4lipsync.s3.amazonaws.com/57B29032B3_fandeng10s_mp4

# obj_key='57B29032B3_fandeng10s_mp4'

# #response = client.get_object(Bucket=bucket_name, Key=obj_key)
# response = s3.Object(bucket_name=bucket_name,key=obj_key).get()
# video_data = response['Body'].read()