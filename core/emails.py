import logging
import threading
from django.conf import settings
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
logger = logging.getLogger(__name__)

REGISTRATION_SUBJECT = 'Welcome to Irisoul'

REGISTRATION_BODY = (
    'Hello,\n'
    '\n'
    'Thank you for registering at Irisoul. Your account has been created successfully.\n'
    '\n'
    'Regards,\n'
    'The Irisoul Team\n'
    'https://irisoul.com'
)

NEWSLETTER_SUBJECT = 'Thank you for subscribing'
NEWSLETTER_BODY = (
    'Hello,\n'
    '\n'
    'Thank you for subscribing to the Irisoul newsletter. You will now receive our latest news and updates.\n'
    '\n'
    'Regards,\n'
    'The Irisoul Team\n'
    'https://irisoul.com'
)

CONTACT_SUBJECT = 'Thank you for contacting us'
CONTACT_BODY = (
    'Hello,\n'
    '\n'
    'Thank you for contacting us. We will review your message and reply within the next 5 working days.\n'
    '\n'
    'Regards,\n'
    'Irisoul Support\n'
    'https://irisoul.com'
)

CONTACT_COPY_SUBJECT = 'New contact message'
CONTACT_COPY_BODY = (
    'Name: {name}\n'
    'Email: {email}\n'
    '\n'
    'Message:\n'
    '{message}'
)


def _send(message):
    try:
        message.send()
    except Exception:
        logger.exception('Email "%s" to %s could not be sent.', message.subject, ', '.join(message.to))


def _send_in_background(message):
    threading.Thread(target=_send, args=(message,)).start()


def _queue(message):
    transaction.on_commit(lambda: _send_in_background(message))


def send_from_info(to, subject, body, reply_to=None):
    connection = get_connection(
        username=settings.EMAIL_INFO_ADDRESS,
        password=settings.EMAIL_INFO_PASSWORD,
    )
    message = EmailMessage(
        subject=subject,
        body=body,
        from_email=f'Irisoul <{settings.EMAIL_INFO_ADDRESS}>',
        to=[to],
        reply_to=reply_to,
        connection=connection,
    )
    _queue(message)


def send_from_support(to, subject, body, reply_to=None):
    connection = get_connection(
        username=settings.EMAIL_SUPPORT_ADDRESS,
        password=settings.EMAIL_SUPPORT_PASSWORD,
    )

    message = EmailMessage(
        subject=subject,
        body=body,
        from_email=f'Irisoul Support <{settings.EMAIL_SUPPORT_ADDRESS}>',
        to=[to],
        reply_to=reply_to,
        connection=connection,
    )

    _queue(message)


def send_registration_email(email):
    send_from_info(email, REGISTRATION_SUBJECT, REGISTRATION_BODY)


def send_newsletter_email(email):
    send_from_info(email, NEWSLETTER_SUBJECT, NEWSLETTER_BODY)



def send_contact_emails(contact_message):
    send_from_support(
        contact_message.email,
        CONTACT_SUBJECT,
        CONTACT_BODY
    )
    send_from_support(
        settings.EMAIL_SUPPORT_ADDRESS,
        CONTACT_COPY_SUBJECT,
        CONTACT_COPY_BODY.format(
            name=contact_message.full_name,
            email=contact_message.email,
            message=contact_message.message,
        ),
        reply_to=[contact_message.email],
    )
