#sender_email = "sruthi9951@gmail.com"
#app_password = "rzjvsugtcjiuznfy"

import smtplib
from email.message import EmailMessage
import random

sender = "sruthi9951@gmail.com"
password = "rzjvsugtcjiuznfy"

def send_delivery_email(to_email, vehicle, issues, total, delivery_date):

    sender_email = sender
    app_password = password

    subject = "Vehicle Service Completed"

    # Create issue table rows
    issue_rows = ""
    for issue, price in issues:
        issue_rows += f"""
        <tr>
            <td style="padding:8px;border:1px solid #ccc;">{issue}</td>
            <td style="padding:8px;border:1px solid #ccc;">₹{price}</td>
        </tr>
        """

    html_content = f"""
    <html>
    <body style="font-family:Arial;">

    <h2 style="color:#2c3e50;">Vehicle Service Completed</h2>

    <p>Your vehicle service has been successfully completed.</p>

    <p><b>Vehicle Number:</b> {vehicle}</p>
    
    <p><b>Delivery Date:</b> {delivery_date}</p>

    <h3>Service Details</h3>

    <table style="border-collapse:collapse;width:60%;">
        <tr style="background:#3498db;color:white;">
            <th style="padding:8px;border:1px solid #ccc;">Issue</th>
            <th style="padding:8px;border:1px solid #ccc;">Price</th>
        </tr>

        {issue_rows}

        <tr style="background:#ecf0f1;font-weight:bold;">
            <td style="padding:8px;border:1px solid #ccc;">Total</td>
            <td style="padding:8px;border:1px solid #ccc;">₹{total}</td>
        </tr>
    </table>

    <br>

    <p>Please visit the service center to collect your vehicle.</p>

    <p>Thank you,<br>
    <b>Vehicle Service Center</b></p>

    </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.add_alternative(html_content, subtype="html")

    try:

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()

        server.login(sender_email, app_password)

        server.send_message(msg)

        server.quit()

        print("Email sent successfully")

    except Exception as e:
        print("Email sending failed:", e)
        
def send_delivery_code(to_email, vehicle):

    sender_email = sender
    app_password = password

    code = str(random.randint(100000,999999))

    subject = "Vehicle Delivery Code"

    body = f"""
    Vehicle Delivery Code

    Vehicle Number: {vehicle}

    Your delivery verification code is:

    {code}

    Please provide this code at the delivery gate.
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.set_content(body)

    try:

        server = smtplib.SMTP("smtp.gmail.com",587)
        server.starttls()

        server.login(sender_email,app_password)

        server.send_message(msg)

        server.quit()

        return code

    except Exception as e:

        print("Email error:",e)
        return None