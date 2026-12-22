"""Mark the About-preview media panel as empty when no image is set."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib2 import sub  # noqa: E402

sub("templates/frontend/index.html",
    r'            <div class="am-split__media">\r?\n                \{% if home_about and home_about\.image %\}',
    '''            <div class="am-split__media{% if not home_about or not home_about.image %} am-split__media--empty{% endif %}">
                {% if home_about and home_about.image %}''')
