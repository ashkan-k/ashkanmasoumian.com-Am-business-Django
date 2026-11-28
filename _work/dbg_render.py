import os, re, sys
sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "am_business.settings")
import django
django.setup()
from django.test import Client

c = Client()
html = c.get("/about/").content.decode()
i = html.find('id="leadership"')
print("=== ABOUT LEADERSHIP ===")
print(html[i:i+1400])

html2 = c.get("/contact/").content.decode()
j = html2.find("Step 2 — Divisions")
print("\n=== CONTACT STEP 2 ===")
print(html2[j:j+900])

print("\n=== FOOTER COPY ===")
k = html.find("am-footer-copy")
print(html[k-100:k+400])
