import time
from typing import Optional
import streamlit as st

from util.validator import Validator
from ..utilities.exceptions import DeprecationError

from .cookie import CookieHandler
from .authentication import AuthenticationHandler

class Authenticate:
    """
    This class will create login, logout, register user, reset password, forgot password, 
    forgot username, and modify user details widgets.
    """
    def __init__(self, cookie_name: str, cookie_key: str,
                 cookie_expiry_days: float=30.0, pre_authorized: Optional[list]=None,
                 validator: Optional[Validator]=None):
    
        self.authentication_handler     =   AuthenticationHandler(pre_authorized,validator)
        self.cookie_handler             =   CookieHandler(cookie_name,
                                                          cookie_key,
                                                          cookie_expiry_days)

    def forgot_password(self, location: str='main', clear_on_submit: bool=False) -> tuple:
        """
        Creates a forgot password widget.

        Parameters
        ----------
        location: str
            Location of the forgot password widget i.e. main or sidebar.
        fields: dict
            Rendered names of the fields/buttons.
        clear_on_submit: bool
            Clear on submit setting, True: clears inputs on submit, False: keeps inputs on submit.

        Returns
        -------
        str
            Username associated with the forgotten password.
        str
            Email associated with the forgotten password.
        str
            New plain text password that should be transferred to the user securely.
        """
        if location not in ['main', 'sidebar']:
            # Temporary deprecation error to be displayed until a future release
            raise DeprecationError("""Likely deprecation error, the 'form_name' parameter has been
                                   replaced with the 'fields' parameter. For further information 
                                   please refer to 
                                   https://github.com/mkhorasani/Streamlit-Authenticator/tree/main?tab=readme-ov-file#authenticateforgot_password""")
            # raise ValueError("Location must be one of 'main' or 'sidebar'")
        if location == 'main':
            forgot_password_form = st.form('Forgot password', clear_on_submit=clear_on_submit)
        elif location == 'sidebar':
            forgot_password_form = st.sidebar.form('Forgot password')

        username = forgot_password_form.text_input('重置当前账号的密码'.lower(),placeholder='输入手机号')
        col1, col2 = forgot_password_form.columns([8,2])
        if col2.form_submit_button('提交', type="primary"):
            return self.authentication_handler.forgot_password(username)
        return None, None, None
    
    def login(self, no_login:bool=True,max_login_attempts: Optional[int]=3,
              clear_on_submit: bool=False) -> tuple:
       
        if not st.session_state['authentication_status']:
            token = self.cookie_handler.get_cookie()
            if token:
                self.authentication_handler.execute_login(token=token)
            time.sleep(0.7)
            if not st.session_state['authentication_status'] and not no_login:
                login_form = st.form('Login', clear_on_submit=clear_on_submit)
                #login_form = st.sidebar.form('Login')
                mobile = login_form.text_input('手机号')
                password = login_form.text_input('密码')
                col1, col2 = login_form.columns([8,2])
                login = col2.form_submit_button('登录', type="primary")
                if login:
                    if self.authentication_handler.check_credentials(mobile,
                                                                     password,
                                                                     max_login_attempts):
                        self.authentication_handler.execute_login(mobile=mobile)
                        self.cookie_handler.set_cookie()
            
        return (st.session_state['access_token'], st.session_state['authentication_status'],
                st.session_state['mobile'])
    
    def login_secret(self, max_login_attempts: Optional[int]) -> tuple:

        secret = st.text_input('输入密钥',placeholder='输入32位长度字符串')
        col1, col2 = st.columns([8.5,1.5])
        login = col2.button('登录', type="primary")
        if login:
            if self.authentication_handler.check_secret(secret,max_login_attempts):
                self.authentication_handler.execute_login(mobile=secret)
                self.cookie_handler.set_cookie()

        return (st.session_state['authentication_status'],st.session_state['mobile'])
    
    def get_invitor(self):
        if 'invitor' in st.session_state['invitor']:
            return st.session_state['invitor']
        self.cookie_handler.get_invitor_cookie()

    def set_invitor(self):
        if 'invitor' in st.session_state:
            self.cookie_handler.set_invitor_cookie()

    def logout(self):
        """
        Creates a logout button.

        Parameters
        ----------
        key: str
            Unique key to be used in multi-page applications.
        """
        if st.session_state['authentication_status']:
            self.authentication_handler.execute_logout()
            self.cookie_handler.delete_cookie()

    def register_user(self,clear_on_submit: bool=False) -> tuple:
        """
        Creates a register new user widget.

        Parameters
        ----------
       
        clear_on_submit: bool
            Clear on submit setting, True: clears inputs on submit, False: keeps inputs on submit.

        Returns
        -------
        str
            Email associated with the new user.
        str
            Username associated with the new user.
        """
        new_email = st.text_input('手机号')
        new_password = st.text_input('密码', type='password')
        new_password_repeat = st.text_input('重复密码',type='password')
        
        col1, col2 = st.columns([8,2])
        verify_code = col1.text_input('验证码')
        send_verify_code = col2.button('发送验证码', type="secondary")
        col3, col4 = st.columns([8,2])
        register=col4.button('开始注册', type="primary")
        if send_verify_code:
            return self.authentication_handler.send_verify_code(new_email)
        if register:
            return self.authentication_handler.register_user(new_password, new_password_repeat,
                                                             None, new_email,verify_code)
        return None, None, None
    
    def reset_password(self, username: str, location: str='main', fields: dict=None,
                       clear_on_submit: bool=False) -> bool:
        """
        Creates a password reset widget.

        Parameters
        ----------
        username: str
            Username of the user to reset the password for.
        location: str
            Location of the password reset widget i.e. main or sidebar.
        fields: dict
            Rendered names of the fields/buttons.
        clear_on_submit: bool
            Clear on submit setting, True: clears inputs on submit, False: keeps inputs on submit.

        Returns
        -------
        bool
            Status of resetting the password.
        """
        if fields is None:
            fields = {'Form name':'Reset password', 'Current password':'Current password',
                      'New password':'New password','Repeat password':'Repeat password',
                      'Reset':'Reset'}
        if location not in ['main', 'sidebar']:
            # Temporary deprecation error to be displayed until a future release
            raise DeprecationError("""Likely deprecation error, the 'form_name' parameter has
                                   been replaced with the 'fields' parameter. For further
                                   information please refer to 
                                   https://github.com/mkhorasani/Streamlit-Authenticator/tree/main?tab=readme-ov-file#authenticatereset_password""")
            # raise ValueError("Location must be one of 'main' or 'sidebar'")
        if location == 'main':
            reset_password_form = st.form('Reset password', clear_on_submit=clear_on_submit)
        elif location == 'sidebar':
            reset_password_form = st.sidebar.form('Reset password')
        reset_password_form.subheader('Reset password' if 'Form name' not in fields
                                      else fields['Form name'])
        username = username.lower()
        password = reset_password_form.text_input('Current password'
                                                  if 'Current password' not in fields
                                                  else fields['Current password'],
                                                  type='password')
        new_password = reset_password_form.text_input('New password'
                                                      if 'New password' not in fields
                                                      else fields['New password'],
                                                      type='password')
        new_password_repeat = reset_password_form.text_input('Repeat password'
                                                             if 'Repeat password' not in fields
                                                             else fields['Repeat password'],
                                                             type='password')
        if reset_password_form.form_submit_button('Reset' if 'Reset' not in fields
                                                  else fields['Reset']):
            if self.authentication_handler.reset_password(username, password, new_password,
                                                          new_password_repeat):
                return True
        return None
    def update_user_details(self, username: str, location: str='main', fields: dict=None,
                            clear_on_submit: bool=False) -> bool:
        """
        Creates a update user details widget.

        Parameters
        ----------
        username: str
            Username of the user to update user details for.
        location: str
            Location of the update user details widget i.e. main or sidebar.
        fields: dict
            Rendered names of the fields/buttons.
        clear_on_submit: bool
            Clear on submit setting, True: clears inputs on submit, False: keeps inputs on submit.

        Returns
        -------
        bool
            Status of updating the user details.
        """
        if fields is None:
            fields = {'Form name':'Update user details', 'Field':'Field', 'Name':'Name',
                      'Email':'Email', 'New value':'New value', 'Update':'Update'} 
        if location not in ['main', 'sidebar']:
            # Temporary deprecation error to be displayed until a future release
            raise DeprecationError("""Likely deprecation error, the 'form_name' parameter
                                   has been replaced with the 'fields' parameter. For further
                                   information please refer to 
                                   https://github.com/mkhorasani/Streamlit-Authenticator/tree/main?tab=readme-ov-file#authenticateupdate_user_details""")
            # raise ValueError("Location must be one of 'main' or 'sidebar'")
        if location == 'main':
            update_user_details_form = st.form('Update user details',
                                               clear_on_submit=clear_on_submit)
        elif location == 'sidebar':
            update_user_details_form = st.sidebar.form('Update user details')
        update_user_details_form.subheader('Update user details' if 'Form name' not in fields
                                           else fields['Form name'])
        username = username.lower()
        update_user_details_form_fields = ['Name' if 'Name' not in fields else fields['Name'],
                                           'Email' if 'Email' not in fields else fields['Email']]
        field = update_user_details_form.selectbox('Field' if 'Field' not in fields
                                                   else fields['Field'],
                                                   update_user_details_form_fields)
        new_value = update_user_details_form.text_input('New value' if 'New value' not in fields
                                                        else fields['New value'])
        if update_user_details_form_fields.index(field) == 0:
            field = 'name'
        elif update_user_details_form_fields.index(field) == 1:
            field = 'email'
        if update_user_details_form.form_submit_button('Update' if 'Update' not in fields
                                                       else fields['Update']):
            if self.authentication_handler.update_user_details(new_value, username, field):
                self.cookie_handler.set_cookie()
                return True