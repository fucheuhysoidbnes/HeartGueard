# -*- coding: utf-8 -*-
"""
Gửi email OTP qua Gmail SMTP
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings


def send_otp_email(to_email: str, otp_code: str, otp_type: str = "REGISTER") -> None:
    """
    Gửi email chứa mã OTP đến người dùng.
    otp_type: "REGISTER" hoặc "RESET_PASSWORD"
    """
    subject_map = {
        "REGISTER":       "🔐 Xác thực tài khoản HeartGuard",
        "RESET_PASSWORD": "🔑 Đặt lại mật khẩu HeartGuard",
    }
    subject = subject_map.get(otp_type, "Mã xác thực HeartGuard")

    body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 480px; margin: auto; 
                border: 1px solid #e0e0e0; border-radius: 8px; padding: 32px;">
        <h2 style="color: #005A9C; text-align: center;">💙 HeartGuard</h2>
        <p>Xin chào,</p>
        <p>Mã xác thực OTP của bạn là:</p>
        <div style="font-size: 36px; font-weight: bold; letter-spacing: 8px; 
                    text-align: center; color: #005A9C; padding: 16px; 
                    background: #f0f7ff; border-radius: 8px; margin: 16px 0;">
            {otp_code}
        </div>
        <p style="color: #666;">Mã có hiệu lực trong <strong>10 phút</strong>. 
           Vui lòng không chia sẻ mã này với ai.</p>
        <hr style="border: none; border-top: 1px solid #eee; margin: 24px 0;">
        <p style="color: #999; font-size: 12px; text-align: center;">
            HeartGuard — Bảo vệ tim mạch của bạn
        </p>
    </div>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = settings.SMTP_USER
    msg["To"]      = to_email
    msg.attach(MIMEText(body, "html", "utf-8"))

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, to_email, msg.as_string())
