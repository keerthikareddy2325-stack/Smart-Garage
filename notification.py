from flask_mail import Mail, Message

def send_email(app, to, subject, body):
    mail = Mail(app)
    msg = Message(subject, recipients=[to])
    msg.body = body
    mail.send(msg)