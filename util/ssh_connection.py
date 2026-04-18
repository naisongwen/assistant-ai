import paramiko
import os

remote_host = os.environ.get('SSH_HOST', '')
username = os.environ.get('SSH_USERNAME', 'root')
password = os.environ.get('SSH_PASSWORD', '')
remote_port = int(os.environ.get('SSH_PORT', '22'))

def ssh_client(remote_host =remote_host,remote_port = remote_port,username=username, password=password):
    # 建立SSH连接
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(remote_host,remote_port, username, password)
    return ssh

def ssh_command(cmd,remote_host =remote_host,remote_port = remote_port,username=username, password=password):
    ssh=ssh_client(remote_host,remote_port,username,password)
    # 执行远程命令
    stdin, stdout, stderr = ssh.exec_command(cmd)
    # 检查命令执行结果
    if stderr.channel.recv_exit_status() == 0:
        print("命令执行成功")
        # 在这里可以处理命令执行成功后的逻辑
    else:
        print("命令执行失败:"+ stderr.read().decode('utf-8'))
        raise paramiko.SSHException("命令执行失败")
        # 在这里可以处理命令执行失败后的逻辑

    # 关闭SSH连接
    ssh.close()


def fetch_file(remote_file,local_file,remote_host =remote_host,remote_port = remote_port,username=username, password=password):
    ssh=ssh_client(remote_host,remote_port,username,password)
    # 建立SFTP客户端
    sftp = ssh.open_sftp()
    try:
        sftp.get(remote_file, local_file)
    except Exception as e:
        print(f"failed to fetch file {remote_file}")
    sftp.close()
    ssh.close()

import os
def download_directory(sftp_client,remote_path, local_path):
    # 尝试列出远程目录内容,如果成功则为目录
    for item in sftp_client.listdir(remote_path):
        remote_item_path = os.path.join(remote_path,item)
        local_item_path = os.path.join(local_path, item)
        print(f'downloading {remote_item_path} to {local_item_path}')
        if remote_item_path.endswith('.wav'):
            sftp_client.get(remote_item_path, local_item_path)
        #download_directory(sftp_client,remote_item_path, local_item_path)



def fetch_dir(remote_dir,local_dir,remote_host =remote_host,remote_port = remote_port,username=username, password=password):
    ssh=ssh_client(remote_host,remote_port,username,password)
    # 建立SFTP客户端
    sftp = ssh.open_sftp()
    download_directory(sftp,remote_dir,local_dir)
    sftp.close()
    ssh.close()


def upload_file(local_file,remote_file,remote_host =remote_host,remote_port = remote_port,username=username, password=password):
    ssh=ssh_client(remote_host,remote_port,username,password)
    # 建立SFTP客户端
    sftp = ssh.open_sftp()
    # 下载远程文件到本地文件
    sftp.put(local_file,remote_file)

    # 关闭SFTP客户端和SSH连接
    sftp.close()
    ssh.close()
