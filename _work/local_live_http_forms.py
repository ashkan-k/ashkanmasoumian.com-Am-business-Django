"""POST the three forms against the running local server."""
import http.cookiejar
import re
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8000"
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def get(path, referer=None):
    headers = {"User-Agent": "AM-local-forms/1.2"}
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(BASE + path, headers=headers)
    with opener.open(req, timeout=20) as resp:
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")


def csrf():
    for c in cj:
        if c.name == "csrftoken":
            return c.value
    return ""


def post(path, data, referer):
    payload = urllib.parse.urlencode(data, doseq=True).encode()
    req = urllib.request.Request(
        BASE + path, data=payload,
        headers={
            "User-Agent": "AM-local-forms/1.2",
            "Referer": referer,
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with opener.open(req, timeout=20) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, path, exc.read().decode("utf-8", "replace")


def main():
    get("/solutions/?utm_source=google&utm_medium=cpc&utm_campaign=am_boost")
    status, url, html = get(
        "/contact/?cta=solutions-boost&solution=boost",
        referer=BASE + "/solutions/",
    )
    print("landing", status, "cta", 'value="solutions-boost"' in html,
          "solution", 'value="boost"' in html,
          "source", 'value="/solutions/"' in html)

    token = csrf()
    status, url, html = post("/contact/submit/project-discussion/", {
        "csrfmiddlewaretoken": token,
        "project-name": "Boost Lead",
        "project-company": "Boost Co",
        "project-email": "boost.live@example.com",
        "project-country_code": "+968",
        "project-phone": "94111000",
        "project-country": "Oman",
        "project-goal": "Need a growth plan.",
        "project-needs": "growth_sales",
        "project-consent": "on",
        "project-website_url": "",
        "project-cta_id": "solutions-boost",
        "project-selected_solution": "boost",
        "project-source_page": "/solutions/",
    }, referer=BASE + "/contact/?cta=solutions-boost&solution=boost")
    print("project", status, url)

    token = csrf()
    status, url, html = post("/contact/submit/build-request/", {
        "csrfmiddlewaretoken": token,
        "build-engagement": "one_time",
        "build-divisions": ["creative"],
        "build-services": ["ai_video"],
        "build-scope": "AI video x1",
        "build-name": "Build Live",
        "build-company": "Build Live Co",
        "build-email": "build.live@example.com",
        "build-country_code": "+968",
        "build-phone": "94222000",
        "build-country": "Oman",
        "build-consent": "on",
        "build-website_url": "",
    }, referer=BASE + "/contact/")
    print("build", status, url)

    token = csrf()
    status, url, html = post("/contact/submit/general-contact/", {
        "csrfmiddlewaretoken": token,
        "general-name": "",
        "general-email": "bad",
        "general-message": "",
        "general-consent": "",
        "general-website_url": "",
    }, referer=BASE + "/contact/")
    print("invalid general", status)

    token = csrf()
    status, url, html = post("/contact/submit/project-discussion/", {
        "csrfmiddlewaretoken": token,
        "project-name": "Boost Lead",
        "project-company": "Boost Co",
        "project-email": "boost.live@example.com",
        "project-country_code": "+968",
        "project-phone": "94111000",
        "project-country": "Oman",
        "project-goal": "Need a growth plan.",
        "project-needs": "growth_sales",
        "project-consent": "on",
        "project-website_url": "",
    }, referer=BASE + "/contact/")
    print("duplicate project", status, url)


if __name__ == "__main__":
    main()
