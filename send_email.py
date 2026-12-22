import os
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# 从 GitHub 密钥中读取邮箱和授权码
email_user = os.environ.get('EMAIL_USER')
email_pass = os.environ.get('EMAIL_PASS')

# 邮件内容
msg = MIMEText('这是一封通过 GitHub Actions 自动发送的测试邮件。', 'plain', 'utf-8')
msg['From'] = Header(email_user, 'utf-8')
msg['To'] = Header('符瑶', 'utf-8')  # 收件人显示名称
msg['Subject'] = Header('GitHub Actions 测试邮件', 'utf-8')

# 连接 QQ 邮箱服务器并发送
try:
    server = smtplib.SMTP_SSL('smtp.qq.com', 465)
    server.login(email_user, email_pass)
    server.sendmail(email_user, email_user, msg.as_string())
    server.quit()
    print("邮件发送成功！")
except Exception as e:
    print(f"邮件发送失败: {e}")
