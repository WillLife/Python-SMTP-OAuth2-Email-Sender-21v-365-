# -*- coding: utf-8 -*-
"""
Microsoft 365 / Outlook.com SMTP OAuth2 邮件发送工具 (命令行版)
多租户应用，仅使用委派权限
"""

import msal
import smtplib
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header

# ============ 配置区域 ============
CLIENT_ID = '1e0119c2-0160-4c57-bacf-221c4e9f4549'  # 你的多租户应用

# 中国区 21Vianet 版本
AUTHORITY_URL = 'https://login.partner.microsoftonline.cn/common'
SCOPES = ['https://partner.outlook.cn/SMTP.Send']

# SMTP 服务器 (中国区)
SMTP_SERVER = 'smtp.partner.outlook.cn'
SMTP_PORT = 587


def login():
    """交互式登录 - 参考 PythonSMTPOauth.py 简单流程"""
    app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY_URL)
    
    # 先检查缓存
    accounts = app.get_accounts()
    if accounts:
        print(f"找到已登录账户: {[a['username'] for a in accounts]}")
        print(f"使用账户: {accounts[0]['username']}")
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result:
            print("使用缓存的 token 登录成功!")
            return result, accounts[0]['username']
    
    # 需要交互式登录 - 直接调用，MSAL 会自动打开浏览器
    print("=" * 60)
    print("将打开浏览器进行登录...")
    print("按 Ctrl+C 取消")
    print("=" * 60)
    result = app.acquire_token_interactive(scopes=SCOPES)
    
    if 'access_token' in result:
        user_email = result.get('id_token_claims', {}).get('preferred_username', '')
        print(f"\n✓ 登录成功! 用户: {user_email}")
        return result, user_email
    else:
        print(f"登录失败: {result.get('error_description', result.get('error'))}")
        return None, None


def generate_xoauth2(user_email, token):
    """生成 XOAUTH2 字符串"""
    auth_string = f"user={user_email}\x01auth=Bearer {token}\x01\x01"
    return base64.b64encode(auth_string.encode('ascii')).decode('ascii')


def send_email(from_email, to_email, subject, body, is_html=False):
    """发送邮件"""
    # 先登录获取 token
    print("\n正在获取访问令牌...")
    result, user_email = login()
    
    if not result or 'access_token' not in result:
        print("无法获取访问令牌")
        return False
    
    token = result['access_token']
    xoauth2 = generate_xoauth2(user_email, token)
    
    # 创建邮件
    msg = MIMEMultipart()
    msg['From'] = user_email
    msg['To'] = to_email
    msg['Subject'] = Header(subject, 'utf-8')
    
    if is_html:
        msg.attach(MIMEText(body, 'html', 'utf-8'))
    else:
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    # 发送
    print(f"\n正在发送邮件到 {to_email}...")
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.set_debuglevel(False)
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.docmd('AUTH', f'XOAUTH2 {xoauth2}')
            server.sendmail(user_email, [to_email], msg.as_string())
        print(f"✓ 邮件发送成功!")
        return True
    except Exception as e:
        print(f"✗ 发送失败: {e}")
        return False


def main():
    print("=" * 60)
    print("   Microsoft 365 SMTP OAuth2 邮件发送工具")
    print("   (中国区 21Vianet · 多租户版)")
    print("=" * 60)
    
    # 获取邮件信息
    print("\n请输入邮件信息:\n")
    
    to_email = input("收件人邮箱: ").strip()
    subject = input("邮件主题: ").strip()
    
    print("\n邮件正文 (输入完成后按 Ctrl+Z 回车结束):")
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    body = '\n'.join(lines)
    
    # 发送
    send_email(None, to_email, subject, body)


if __name__ == '__main__':
    main()
