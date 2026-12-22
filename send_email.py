import os
import requests
from email.mime.text import MIMEText
from email.header import Header
import smtplib

# Anthropic 官方 GitHub 组织名
ORG_NAME = "anthropics"

def get_latest_commits():
    # 调用 GitHub API 获取该组织下最新的公开提交记录
    url = f"https://api.github.com/orgs/{ORG_NAME}/events"
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        events = response.json()
        
        commits_info = []
        for event in events:
            if event['type'] == 'PushEvent':
                repo_name = event['repo']['name']
                for commit in event['payload']['commits']:
                    msg = commit['message']
                    sha = commit['sha'][:7]
                    link = f"https://github.com/{repo_name}/commit/{sha}"
                    # 把仓库名和提交信息拼起来
                    commits_info.append(f"【{repo_name}】\n提交说明: {msg}\n链接: {link}")
                    
        # 只取最新的 5 条，避免邮件太长
        return commits_info[:5]
    except Exception as e:
        print(f"获取 GitHub 动态失败: {e}")
        return []

def send_email(content):
    email_user = os.environ.get('EMAIL_USER')
    email_pass = os.environ.get('EMAIL_PASS')
    
    msg = MIMEText(content, 'plain', 'utf-8')
    msg['From'] = Header(email_user, 'utf-8')
    msg['To'] = Header('符瑶', 'utf-8')
    msg['Subject'] = Header('【GitHub 警报】Anthropic 最新代码/论文提交', 'utf-8')

    try:
        server = smtplib.SMTP_SSL('smtp.qq.com', 465)
        server.login(email_user, email_pass)
        server.sendmail(email_user, email_user, msg.as_string())
        server.quit()
        print("警报邮件发送成功！")
    except Exception as e:
        print(f"邮件发送失败: {e}")

if __name__ == "__main__":
    commits = get_latest_commits()
    if commits:
        final_content = "Anthropic 官方 GitHub 刚刚有了新的代码提交：\n\n" + "\n\n---\n\n".join(commits)
        send_email(final_content)
    else:
        print("Anthropic 暂无新的代码提交。")
