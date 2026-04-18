"""
Script description: This module executes the logic for the login, logout, register user,
reset password, forgot password, forgot username, and modify user details widgets. 

Libraries imported:
- streamlit: Framework used to build pure Python web applications.
- typing: Module implementing standard typing notations for Python functions.
"""
import requests
from typing import Optional
import streamlit as st
from util import requests_util

from ...utilities.hasher import Hasher
from util.validator import Validator
from ...utilities.exceptions import (CredentialsError,
                                  ForgotError,
                                  LoginError,
                                  RegisterError,
                                  ResetError,
                                  UpdateError)
host=st.secrets["host"]

class AuthenticationHandler:
    """
    This class will execute the logic for the login, logout, register user, reset password, 
    forgot password, forgot username, and modify user details widgets.
    """
    def __init__(self, pre_authorized: Optional[list]=None,
                 validator: Optional[Validator]=None):
        """
        Create a new instance of "AuthenticationHandler".

        Parameters
        ----------
        credentials: dict
            Dictionary of usernames, names, passwords, emails, and other user data.
        pre-authorized: list
            List of emails of unregistered users who are authorized to register.        
        validator: Validator
            Validator object that checks the validity of the username, name, and email fields.
        """
        self.pre_authorized             =   pre_authorized
        self.validator                  =   validator if validator is not None else Validator()
        self.random_password            =   None

        if 'access_token' not in st.session_state:
            st.session_state['access_token']=None
        if 'invitor' not in st.session_state:
            st.session_state['invitor']=None
        if 'invitation_code' not in st.session_state:
            st.session_state['invitation_code']=None
        
        if 'authentication_status' not in st.session_state:
            st.session_state['authentication_status'] = None
        if 'mobile' not in st.session_state:
            st.session_state['mobile'] = None
        if 'failed_login_attempts' not in st.session_state:
            st.session_state['failed_login_attempts'] = 0
        if 'logout' not in st.session_state:
            st.session_state['logout'] = None

    def check_secret(self, secret: str,max_login_attempts: Optional[int]=None) -> bool:
        if not self.validator.validate_length(secret, 32,32):
            raise LoginError('密钥是长度为32的字符串')
        try:
            login_data=requests_util.post_url_as_json(host+"/user/login",None,{'md5':secret})
            st.info(f'成功登录密钥 {secret}')
            st.session_state['authentication_status'] = True
            st.session_state['user_info'] = login_data
            return True
        except Exception as e:
            st.error(e)
            st.session_state['authentication_status'] = False
            self._record_failed_login_attempts()
            if st.session_state['failed_login_attempts'] >= max_login_attempts:
                raise LoginError('登录失败次数过多')

    def check_credentials(self, mobile: str, password: str,max_login_attempts: Optional[int]=None) -> bool:

        if not self.validator.validate_mobile(mobile):
            raise LoginError('手机号格式不对') 
        if not self.validator.validate_length(password, 1):
            raise LoginError('密码不能为空') 
        try:
            login_data=requests_util.post_url_as_json(host+"/user/login",None,{'mobile':mobile,'password':password})
            st.session_state['authentication_status'] = True
            st.session_state['user_info'] = login_data
            self._record_failed_login_attempts(True)
            return True
        except Exception as e:
            import traceback
            import sys
            exc_type, exc_value, exc_traceback = sys.exc_info()
            error_msg = ''.join(traceback.format_exception_only(exc_type, exc_value))
            st.error(f"{error_msg}")
            st.session_state['authentication_status'] = False
            # self._record_failed_login_attempts()
            # if st.session_state['failed_login_attempts'] >= max_login_attempts:
            #     raise LoginError('登录失败次数过多')
            # if Hasher.check_pw(password, self.credentials['usernames'][username]['password']):
            #     return True
            return False
    
    def _count_concurrent_users(self) -> int:
        """
        Counts the number of users logged in concurrently.

        Returns
        -------
        int
            Number of users logged in concurrently.
        """
        concurrent_users = 0
        for email, _ in self.credentials['email'].items():
            if self.credentials['emails'][email]['logged_in']:
                concurrent_users += 1
        return concurrent_users
    
    def _credentials_contains_value(self, value: str) -> bool:
        """
        Checks to see if a value is present in the credentials dictionary.

        Parameters
        ----------
        value: str
            Value being checked.

        Returns
        -------
        bool
            Presence/absence of the value, True: value present, False value absent.
        """
        return any(value in d.values() for d in self.credentials['emails'].values())
    
    def execute_login(self, mobile: Optional[str]=None, token: Optional[dict]=None):
        if mobile:
            st.session_state['mobile'] = st.session_state['user_info']['mobile']
            st.session_state['access_token'] = st.session_state['user_info']['md5']
            st.session_state['invitation_code'] = st.session_state['user_info']['invitationCode']
            st.session_state['authentication_status'] = True
            self._record_failed_login_attempts(reset=True)
        elif token:
            st.session_state['mobile'] = token['mobile']
            st.session_state['access_token'] = token['access_token']
            st.session_state['invitation_code'] = token['invitation_code'] if 'invitation_code' in token else None
            st.session_state['authentication_status'] = True

    def execute_logout(self):
        """
        Clears cookie and session state variables associated with the logged in user.
        """
        st.session_state['logout'] = True
        st.session_state['mobile'] = None
        st.session_state['invitation_code'] = None
        st.session_state['access_token'] = None
        st.session_state['authentication_status'] = None
        
    def forgot_password(self, mobile: str) -> tuple:

        if not self.validator.validate_length(mobile, 1):
            raise ForgotError('手机号未提供')
        if not self.validator.validate_mobile(mobile):
            raise ForgotError('手机号格式不对')
        
        data=requests_util.post_url_as_json(host+'/user/forget_password',None,None,{'mobile':mobile})
        mobile=data['mobile']
        st.info(f'已发送新密码到手机号：{mobile}')
        return False, None, None
    
    def send_verify_code(self, mobile: str) -> tuple:
        if not self.validator.validate_mobile(mobile):
            raise ForgotError('手机号格式不对')
        requests_util.post_url_as_json(host+'/user/send_verify_code',None,None,{'mobile':mobile})
        st.info(f'已发送验证码到手机号：{mobile}')
    
    def _record_failed_login_attempts(self,reset: bool=False):
        """
        Records the number of failed login attempts for a given username.
        
        Parameters
        ----------
        reset: bool            
            Reset failed login attempts option, True: number of failed login attempts
            for the user will be reset to 0, 
            False: number of failed login attempts for the user will be incremented.
        """
        if reset:
            st.session_state['failed_login_attempts'] = 0
        else:
            st.session_state['failed_login_attempts'] += 1

    def _register_credentials(self, username: str, password: str, mobile: str,verify_code, domains: list):
        """
        Adds the new user's information to the credentials dictionary.

        Parameters
        ----------
        username: str
            Username of the new user.
        password: str
            Password of the new user.
        email: str
            Email of the new user.
        domains: list
            Required list of domains a new email must belong to i.e. ['gmail.com', 'yahoo.com'], 
            list: the required list of domains, None: any domain is allowed.
        """
        if not self.validator.validate_mobile(mobile):
            raise RegisterError('无效的手机号')
        if not self.validator.validate_code(verify_code):
            raise RegisterError('请提供验证码')

        headers = {
            "Accept": "application/json",
        }  
        data={
            # 'account':username,
            'mobile':mobile,
            'password':password,
            'verifyCode':verify_code,
            'invitationCode':st.session_state['invitor'] if 'invitor' in st.session_state else None,
        }
        requests_util.post_url_as_json(host+"/user/register",headers,data)
        st.info('注册成功！感谢您的关注与支持，同时我们给与了部分服务的试用额度，欢迎多提宝贵意见，有问题随时通过 《关于网站》 栏目中的联系方式 寻求支持！')

    def register_user(self, new_password: str, new_password_repeat: str, 
                      new_username: str, new_email: str,verify_code :str,
                      domains: Optional[list]=None) -> tuple:
        """
        Validates a new user's username, password, and email. Subsequently adds the validated user 
        details to the credentials dictionary.

        Parameters
        ----------
        new_password: str
            Password of the new user.
        new_password_repeat: str
            Repeated password of the new user.
        new_username: str
            Username of the new user.
        new_email: str
            Email of the new user.
        domains: list
            Required list of domains a new email must belong to i.e. ['gmail.com', 'yahoo.com'], 
            list: the required list of domains, None: any domain is allowed.

        # """
        # if not self.validator.validate_length(new_username, 1):
        #     raise RegisterError('没有提供用户名')
        if not self.validator.validate_length(new_password, 1) \
            or not self.validator.validate_length(new_password_repeat, 1):
            raise RegisterError('密码和重复密码不能为空')
        if new_password != new_password_repeat:
            raise RegisterError('密码和重复密码不匹配')
        if not self.validator.validate_length(new_email, 1):
            raise RegisterError('手机号未提供')
        if not self.validator.validate_length(verify_code, 1):
            raise RegisterError('验证码未提供')

        self._register_credentials(new_username, new_password, new_email,verify_code, domains)
        return new_email, new_username

    def update_user_details(self, new_value: str, email: str, field: str) -> bool:
        """
        Validates the user's updated name or email and subsequently modifies it in the
        credentials dictionary.

        Parameters
        ----------
        new_value: str
            New value for the name or email.
        username: str
            Username of the user.
        field: str
            Field to update i.e. name or email.

        Returns
        -------
        bool
            State of updating the user's detail, True: details updated successfully.
        """
        # if field == 'name':
        #     if not self.validator.validate_name(new_value):
        #         raise UpdateError('Name is not valid')
        if field == 'email':
            if not self.validator.validate_email(new_value):
                raise UpdateError('Email is not valid')
            if self._credentials_contains_value(new_value):
                raise UpdateError('Email already taken')
        if new_value != self.credentials['emails'][email][field]:
            self._update_entry(email, field, new_value)
            return True
        else:
            raise UpdateError('New and current values are the same')