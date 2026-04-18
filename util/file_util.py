import os
import datetime
import subprocess
import platform
import re

def normalize_file_name(file_name):
    # 去掉特殊符号
    cleaned_file_name = re.sub(r'[!@#$%^&*()+={}\s[\];:"<>?【】：,，。（）]', '', file_name)
    return cleaned_file_name

def get_file_name(file_path):
    return os.path.basename(file_path) if file_path else None

def file_extension(file_path):
    file_name=os.path.basename(file_path)
    file_name_no_ext = os.path.splitext(file_name)[0]
    file_name_ext = os.path.splitext(file_name)[1]
    #file_name, file_extension = os.path.splitext(file_path)
    return file_name_no_ext, file_name_ext

def clean_not_latest_file(folder_path):

    # 获取文件夹中所有文件的路径和修改时间
    files = [(os.path.join(folder_path, f), os.path.getmtime(os.path.join(folder_path, f))) for f in os.listdir(folder_path)]

    # 根据修改时间从大到小排序
    files.sort(key=lambda x: x[1], reverse=True)

    # 获取最新文件路径
    if len(files)<1:
        print(f'no checkpoints in {folder_path}')
        import sys
        sys.exit()

    # 删除不是最新的文件
    if len(files) > 2:
        for file_path, file_time in files[2:]:
            os.remove(file_path)
            print('已删除文件：', file_path)

    first=1 if len(files) > 1 else 0
    newest_file_path = files[first][0]
    # 获取最新文件的修改时间
    newest_file_time = datetime.datetime.fromtimestamp(files[first][1])

    print('最新文件路径：', newest_file_path)
    print('最新文件修改时间：', newest_file_time)

    return newest_file_path

def delete_directory(directory):
    if os.path.exists(directory):
      for filename in os.listdir(directory):
          file_path = os.path.join(directory, filename)
          if os.path.isfile(file_path):
              os.remove(file_path)
          elif os.path.isdir(file_path):
              delete_directory(file_path)
      os.rmdir(directory)

def execute_command(command,desc=None,work_dir="."):
    if desc:
        print(f" execute cmd: {command},desc={desc}")
    return_code = subprocess.call(command, shell=platform.system() != 'Windows',cwd=work_dir)
    if return_code != 0:
        raise Exception(f"错误code：{return_code}")
    
def excep(e):
    import traceback,sys
    exc_type, exc_value, exc_traceback = sys.exc_info()
    error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value)).split(':', 1)[1].strip()
    return error_msg
