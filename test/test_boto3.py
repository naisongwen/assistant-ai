import boto3

client = boto3.client('s3')
s3 = boto3.resource('s3')
bucket_name='mindtech4lipsync'
bucket = s3.Bucket(bucket_name)
for obj in bucket.objects.all():
        print(obj.key)

with open('assistant-ai/assets/images/fenshen.png', 'rb') as data:
    s3.Bucket(bucket_name).put_object(Key='test.jpg', Body=data)


#https://mindtechassist.s3.ap-northeast-3.amazonaws.com/test.jpg
