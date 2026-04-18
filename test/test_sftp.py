import os
import paramiko

remote_host = os.environ.get('SSH_HOST', '')
username = os.environ.get('SSH_USERNAME', 'root')
password = os.environ.get('SSH_PASSWORD', '')
remote_port = int(os.environ.get('SSH_PORT', '22'))

def ssh_client(remote_host=remote_host, remote_port=remote_port, username=username, password=password):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(remote_host, remote_port, username, password)
    return ssh

ssh = ssh_client(remote_host, remote_port, username, password)
sftp = ssh.open_sftp()

remote_path = '/tmp/25FF5DF819/'
import tempfile
with tempfile.TemporaryDirectory() as temp_dir:
    for item in sftp.listdir(remote_path):
        remote_item_path = os.path.join(remote_path, item)
        local_item_path = os.path.join(temp_dir, item)
        print(f'downloading {remote_item_path} to {local_item_path}')
        if remote_item_path.endswith('.wav'):
            sftp.get(remote_item_path, local_item_path)
        
        files = os.listdir(temp_dir)

        for file in files:
            print(file)