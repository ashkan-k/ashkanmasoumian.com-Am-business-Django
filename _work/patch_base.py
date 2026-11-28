"""base.html: canonical menu, localized footer location."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patchlib import patch  # noqa: E402

patch("templates/frontend/base.html", [
    (
        '''                    {% for item in nav_items %}
                        <li class="{% if item.children.all %}has-children{% endif %}">
                            <a href="{% if item.url != '#' %}{{ item.url }}{% else %}#{% endif %}">{% get_nav_title item %}</a>
                            {% if item.children.all %}
                            <ul class="dropdown">
                                {% for child in item.children.all %}
                                <li><a href="{% if child.url != '#' %}{{ child.url }}{% else %}#{% endif %}">{% get_nav_title child %}</a></li>
                                {% endfor %}
                            </ul>
                            {% endif %}
                        </li>''',
        '''                    {% for item in nav_tree %}
                        <li class="{% if item.menu_children %}has-children{% endif %}">
                            <a href="{% if item.url != '#' %}{{ item.url }}{% else %}#{% endif %}">{{ item.menu_label }}</a>
                            {% if item.menu_children %}
                            <ul class="dropdown">
                                {% for child in item.menu_children %}
                                <li><a href="{% if child.url != '#' %}{{ child.url }}{% else %}#{% endif %}">{{ child.menu_label }}</a></li>
                                {% endfor %}
                            </ul>
                            {% endif %}
                        </li>''',
    ),
    (
        '''                        {% for item in nav_items %}
                        <li><a href="{% if item.url != '#' %}{{ item.url }}{% else %}#{% endif %}">{% get_nav_title item %}</a></li>''',
        '''                        {% for item in nav_items %}
                        <li><a href="{% if item.url != '#' %}{{ item.url }}{% else %}#{% endif %}">{{ item.menu_label }}</a></li>''',
    ),
    (
        '''                        {% if site_settings.footer_location %}
                        <div class="am-footer-contact-item">
                            <span class="am-footer-contact-icon"><span class="icon-pin_drop"></span></span>
                            <span class="am-footer-contact-text">{{ site_settings.footer_location }}</span>
                        </div>
                        {% endif %}''',
        '''                        {% site_field "footer_location" as footer_location %}
                        {% if footer_location %}
                        <div class="am-footer-contact-item">
                            <span class="am-footer-contact-icon"><span class="icon-pin_drop"></span></span>
                            <span class="am-footer-contact-text">{{ footer_location }}</span>
                        </div>
                        {% endif %}''',
    ),
])
