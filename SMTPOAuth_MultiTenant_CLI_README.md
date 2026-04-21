# SMTP OAuth2 Email Sender

A simple Python CLI tool for sending emails via SMTP using OAuth2 authentication with Microsoft 365 (operated by 21Vianet).

## Features

- **Multi-tenant Azure AD app** - Works with any Microsoft 365 account in China
- **Delegated permissions only** - No app-only permissions or RBAC configuration needed
- **Interactive login** - Opens browser for authentication, just like Foxmail
- **China 21Vianet support** - Configured for Azure China operated by 21Vianet

## Prerequisites

- Python 3.8+
- `msal` library

```bash
pip install msal
```

## Azure AD Configuration

> **Note**: This script uses a pre-registered multi-tenant Azure AD application. End users only need to sign in with their Microsoft 365 / Outlook.com account and consent to the permissions.

If you want to register your own application:

1. Go to [Azure Portal](https://portal.azure.cn) (China) or [Azure Portal](https://portal.azure.com) (Global)
2. Register a new application
3. Add **Redirect URI**: `http://localhost`
4. Enable **Allow public client flows**: Yes
5. Add **API permissions**:
   - `offline_access` (Delegated)
   - `https://partner.outlook.cn/SMTP.Send` (Delegated) - for China
   - or `https://outlook.office.com/SMTP.Send` (Delegated) - for global

## Configuration

Edit the configuration section at the top of the script:

```python
CLIENT_ID = 'your-app-client-id'
AUTHORITY_URL = 'https://login.partner.microsoftonline.cn/common'  # China
# or 'https://login.microsoftonline.com/common'  # Global
SCOPES = ['https://partner.outlook.cn/SMTP.Send']
SMTP_SERVER = 'smtp.partner.outlook.cn'  # China
# or 'smtp.office365.com'  # Global
```

## Usage

```bash
python SMTPOAuth_MultiTenant_CLI.py
```

Follow the prompts:
1. Enter recipient email address
2. Enter subject
3. Enter body text (Ctrl+Z + Enter to finish)
4. Browser will open for login - sign in and consent to permissions
5. Mail is sent automatically

## Example

```
============================================================
   Microsoft 365 SMTP OAuth2 Email Sender
============================================================

请输入邮件信息:

收件人邮箱: test@example.com
邮件主题: Test Email

邮件正文 (输入完成后按 Ctrl+Z 回车结束):
Hello, this is a test email!

^Z
正在获取访问令牌...
将打开浏览器进行登录...
============================================================
按 Ctrl+C 取消
============================================================
✓ 登录成功! 用户: user@yourdomain.com

正在发送邮件到 test@example.com...
✓ 邮件发送成功!
```

## License

MIT
