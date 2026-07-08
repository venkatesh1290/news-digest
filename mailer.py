"""
mailer.py
Sends the digest to your email via Gmail. Free.
"""
 
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
 
GMAIL_ADDRESS  = "mvsazure123@gmail.com"
GMAIL_APP_PASS = "tcvbkjmatjsztazl"
TO_EMAIL       = "mvsazure123@gmail.com"
 
 
def send_email(html: str, digest_path: str) -> None:
    today = datetime.now().strftime("%d %B %Y")
 
    msg            = MIMEMultipart("mixed")
    msg["Subject"] = f"Your Daily News Digest — {today}"
    msg["From"]    = GMAIL_ADDRESS
    msg["To"]      = TO_EMAIL
 
    msg.attach(MIMEText(html, "html"))
 
    with open(digest_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename(digest_path)}"
        )
        msg.attach(part)
 
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
        server.sendmail(GMAIL_ADDRESS, TO_EMAIL, msg.as_string())
        print(f"   Email sent to {TO_EMAIL}")