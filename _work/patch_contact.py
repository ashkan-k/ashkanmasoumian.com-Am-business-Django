"""contact.html: section 02 repeated its own title as the eyebrow (§05-07)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

sub("templates/frontend/contact.html",
    r'            <span class="am-eyebrow">\{% txt "contact\.paths_title" %\}</span>\r?\n            <h2 class="am-section-title am-section-title--wide">\{% txt "contact\.paths_title" %\}</h2>',
    '''            <span class="am-eyebrow">{% tr "Three Routes" "سه مسیر" "ثلاثة مسارات" %}</span>
            <h2 class="am-section-title am-section-title--wide">{% txt "contact.paths_title" %}</h2>''')
