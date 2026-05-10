import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.header import Header
from flask import Flask, request
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

def send_email2(subject, content, receiver):
    """发送邮件通知"""
    try:
        smtp_host = 'smtp.163.com'
        smtp_port = 465
        sender = os.getenv('EMAIL_SENDER')
        password = os.getenv('EMAIL_PASSWORD')
        
        receivers = []
        receivers.append(receiver)
        
        message = MIMEText(content, 'plain', 'utf-8')
        message['From'] = Header(sender)
        message['To'] = Header(','.join(receivers))
        message['Subject'] = Header(subject)
        
        with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
            server.login(sender, password)
            server.sendmail(sender, receivers, message.as_string())
            
        logger.info(f"邮件发送成功，收件人: {','.join(receivers)}")
        return True
    except Exception as e:
        logger.error(f"邮件发送失败: {str(e)}")
        return False

@app.route('/', methods=['GET', 'POST'])
def index():
    method = request.method
    headers = dict(request.headers)
    params = {}
    
    if method == 'GET':
        params = dict(request.args)
    elif method == 'POST':
        if request.is_json:
            params = request.get_json() or {}
        else:
            params = dict(request.form)
    
    content = f"请求方法: {method}\n\n"
    content += "请求头:\n"
    for key, value in headers.items():
        content += f"  {key}: {value}\n"
    content += "\n请求参数:\n"
    if params:
        for key, value in params.items():
            content += f"  {key}: {value}\n"
    else:
        content += "  无参数\n"
    
    receiver = os.getenv('EMAIL_RECEIVERS', 'archerfrank@163.com')
    subject = f"Flask请求记录 - {method}"
    
    if receiver:
        success = send_email2(subject, content, receiver)
        if success:
            return f"请求信息已发送到 {receiver}\n\n{content}"
        else:
            return f"邮件发送失败\n\n{content}"
    else:
        return f"未配置收件人邮箱\n\n{content}"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
