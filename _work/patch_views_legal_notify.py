"""Legal text from the dashboard + inquiry notifications to a real mailbox."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8", newline="").read()
    crlf = "\r\n" in src
    if crlf:
        src = src.replace("\r\n", "\n")
    for old, new in pairs:
        assert src.count(old) == 1, (path, src.count(old), old[:70])
        src = src.replace(old, new)
    if crlf:
        src = src.replace("\n", "\r\n")
    io.open(full, "w", encoding="utf-8", newline="").write(src)
    print("patched", path)


V = "core/views_frontend.py"

# ── 1. legal sections come from the dashboard when they exist ────────────
patch(V, [
    ('''    legal = get_copy(f"legal.{slug}", lang) if is_legal else None''',
     '''    legal = get_copy(f"legal.{slug}", lang) if is_legal else None
    if legal:
        # Blocks edited under "Legal Pages" in the dashboard win over the
        # approved draft that ships in code (review page 7: final wording is
        # approved by AM Business).
        rows = list(LegalSection.objects.filter(page=slug, is_active=True).order_by("order", "id"))
        if rows:
            legal = dict(legal)
            legal["sections"] = [
                {"heading": row.get_heading(lang), "body": row.get_body(lang)}
                for row in rows
            ]'''),
])

# ── 2. notifications go to the mailbox configured in the dashboard ───────
patch(V, [
    ('''def _notify_new_inquiry(instance):
    """Best-effort notification.  Deliberately silent when no verified
    company mailbox has been configured by the site owner — the handoff
    forbids inventing contact details, and the retrievable CRM record is
    the primary store in either case.
    """
    if not getattr(settings, "ADMINS", None):
        return
    try:
        mail_admins(
            f"New website inquiry {instance.submission_id} — {instance.get_form_type_display()}",
            f"Form: {instance.get_form_type_display()}\\n"
            f"Name: {instance.name}\\nEmail: {instance.email}\\n"
            f"Phone: {instance.country_code} {instance.phone}\\n"
            f"Company: {instance.company}\\nCountry: {instance.country}\\n\\n"
            f"Request:\\n{instance.goal or instance.services or instance.message}\\n\\n"
            f"Open the admin panel to review and assign this inquiry.",
            fail_silently=True,
        )
    except Exception:
        # Never let a mail outage break a submission that is already stored.
        pass''',
     '''def _notify_new_inquiry(instance):
    """Best-effort e-mail notification for a stored inquiry.

    Recipients come from the "Inquiry Notification Email" field in Site
    Settings plus ``settings.ADMINS``.  With no mailbox configured the
    function is silent: the dashboard inbox is the primary store either way,
    and the handoff forbids inventing contact details.
    """
    from django.core.mail import send_mail

    recipients = []
    site = SiteSettings.objects.first()
    if site is not None and (site.notify_email or "").strip():
        recipients.append(site.notify_email.strip())
    for _name, address in getattr(settings, "ADMINS", None) or []:
        if address:
            recipients.append(address)
    if not recipients:
        return

    subject = f"New website inquiry {instance.submission_id} — {instance.get_form_type_display()}"
    body = (
        f"Form: {instance.get_form_type_display()}\\n"
        f"Name: {instance.name}\\nEmail: {instance.email}\\n"
        f"Phone: {instance.country_code} {instance.phone}\\n"
        f"Company: {instance.company}\\nCountry: {instance.country}\\n\\n"
        f"Request:\\n{instance.goal or instance.services or instance.message}\\n\\n"
        f"Open the admin panel to review and assign this inquiry."
    )
    try:
        send_mail(
            subject,
            body,
            getattr(settings, "DEFAULT_FROM_EMAIL", None),
            recipients,
            fail_silently=True,
        )
    except Exception:
        # Never let a mail outage break a submission that is already stored.
        pass'''),
])

# ── 3. the success banner follows the dashboard copy ────────────────────
patch("templates/frontend/contact.html", [
    ('''            <p class="am-success__title">{% txt "contact.success_title" %}</p>
            <p class="am-success__text">{% txt "contact.success_text" %}</p>''',
     '''            {% site_field "form_success_title" as success_title %}
            {% site_field "form_success_text" as success_text %}
            <p class="am-success__title">{% if success_title %}{{ success_title }}{% else %}{% txt "contact.success_title" %}{% endif %}</p>
            <p class="am-success__text">{% if success_text %}{{ success_text }}{% else %}{% txt "contact.success_text" %}{% endif %}</p>'''),
])
