import datetime as dt
import auto_post as a

now = dt.datetime(2026, 11, 30, tzinfo=dt.timezone.utc)
rss = ('<rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item><title>T</title>'
       '<link>https://x.test/a</link><pubDate>Thu, 26 Nov 2026 00:00:00 GMT</pubDate>'
       '<content:encoded>&lt;p&gt;' + "본문 " * 600 + '&lt;/p&gt;</content:encoded></item></channel></rss>')
items = list(a.parse(rss))
assert "<p>" not in items[0]["text"]
assert a.pick(items, set(), now)["url"] == "https://x.test/a"
assert a.pick(items, {"https://x.test/a"}, now) is None
assert a.pick(items, set(), now + dt.timedelta(days=30)) is None

bad = a.safe('<script>x</script> [a](javascript:1) {% include x %} {{ site }} {:onclick="1"} http://evil.test')
assert "<" not in bad and "{%" not in bad and "{{" not in bad and "{:" not in bad and "evil" not in bad
assert "[a]" not in bad.replace("\\[", "")

post = a.render("보안", items[0], '따옴표 " 제목', "## 본문", "2026-11-30")
assert 'source_url: "https://x.test/a"' in post and a.NOTICE in post
print("ok")
