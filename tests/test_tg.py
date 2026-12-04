from tg_lookup import parse_posts, parse_profile

USER = '''<div class="tgme_page_photo"><img class="tgme_page_photo_image" src="https://cdn.example/a.jpg"></div>
<div class="tgme_page_title"><span dir="auto">Jane &amp; Co</span></div>
<div class="tgme_page_extra">@jane</div>
<div class="tgme_page_description">building things<br/>amsterdam</div>'''

CHANNEL = '''<div class="tgme_page_title"><span dir="auto">News</span><i class="verified-icon"></i></div>
<div class="tgme_page_extra">12 345 subscribers</div>
<div class="tgme_page_description">daily news</div>'''

GROUP = '''<div class="tgme_page_title"><span dir="auto">Chat</span></div>
<div class="tgme_page_extra">1 024 members, 37 online</div>'''

EMPTY = '''<div class="tgme_page_description">If you have <strong>Telegram</strong>, you can contact <a>@x</a> right away.</div>'''

POSTS = '''<div class="tgme_widget_message_wrap"><div class="tgme_widget_message" data-post="news/10">
<div class="tgme_widget_message_text js-message_text">read <a href="https://example.org/a">this</a> via @SourceBot</div>
<span class="tgme_widget_message_views">1.2K</span><time datetime="2024-05-01T10:00:00+00:00"></time></div></div>
<div class="tgme_widget_message_wrap"><div class="tgme_widget_message" data-post="news/11">
<div class="tgme_widget_message_text js-message_text">join <a href="https://t.me/other">here</a></div>
<span class="tgme_widget_message_views">980</span><time datetime="2024-05-02T10:00:00+00:00"></time></div></div>'''


def test_user():
    r = parse_profile(USER, "jane")
    assert r["exists"] and r["type"] == "user" and r["name"] == "Jane & Co"
    assert r["bio"] == "building things\namsterdam" and r["photo"] == "https://cdn.example/a.jpg"


def test_channel():
    r = parse_profile(CHANNEL, "news")
    assert r["type"] == "channel" and r["members"] == 12345 and r["verified"]


def test_group():
    r = parse_profile(GROUP, "chat")
    assert r["type"] == "group" and r["members"] == 1024 and r["online"] == 37


def test_missing():
    assert parse_profile(EMPTY, "x") == {"username": "x", "exists": False}


def test_posts():
    ps = parse_posts(POSTS)
    assert [p["post"] for p in ps] == ["https://t.me/news/10", "https://t.me/news/11"]
    assert ps[0]["links"] == ["https://example.org/a"] and ps[0]["mentions"] == ["sourcebot"]
    assert ps[1]["links"] == [] and ps[0]["views"] == "1.2K"
