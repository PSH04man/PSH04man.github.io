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
# 자동 작성 안내는 글 맨 아래(원문 링크 다음)에 작게
assert "> " + a.NOTICE not in post and post.index("원문:") < post.index(a.NOTICE), post
assert f'<p class="post-notice">{a.NOTICE}</p>' in post

# 윤문 검사: 숫자·영문 이름이 빠지거나 길이가 크게 변하면 버린다
draft = "AWS가 Glue 5.0을 내놨다. 처리 속도는 3.2배 빨라졌다고 밝혔다. " * 3
assert a.keeps_facts(draft, draft.replace("내놨다", "공개했다")) == ""
assert "3.2" in a.keeps_facts(draft, draft.replace("3.2배", "세 배"))
assert "Glue" in a.keeps_facts(draft, draft.replace("Glue", "글루"))
assert "길이" in a.keeps_facts(draft, draft[: len(draft) // 2] + " AWS Glue 5.0 3.2")
assert "humanize-korean" in a.humanize_prompt("제목", "본문") and "A-1" in a.humanize_prompt("제목", "본문")

# 영문 이름: 음차하기 쉬운 제품명만 뽑아 윤문에 '되돌릴 이름'으로 넘긴다
src = "SoftwareOK ships Q-Dir and DesktopOK. Microsoft found a RAT using 7-Zip over 30d. SoftwareOK"
got = a.names(src)
assert {"SoftwareOK", "Q-Dir", "DesktopOK", "7-Zip"} <= set(got) and got[0] == "SoftwareOK", got
assert not {"Microsoft", "RAT", "30d"} & set(got), got
assert "SoftwareOK" in a.humanize_prompt("t", "b", got) and "되돌린다" in a.humanize_prompt("t", "b", got)
assert "되돌린다" not in a.humanize_prompt("t", "b")
assert "음차하지 않는다" in a.write_prompt(items[0])

# 목록 요약: 초안이 준 summary 를 description 으로 싣는다(없으면 줄을 안 쓴다 → 목록은 첫 문단으로)
assert '"summary"' in a.write_prompt(items[0])
post = a.render("보안", items[0], "제목", "## 본문", "2026-11-30", '요약 {{ x }} <b>  두 줄\n끝')
assert 'description: "요약 x b 두 줄 끝"' in post, post
assert "description:" not in a.render("보안", items[0], "제목", "## 본문", "2026-11-30")
real_ask = a.ask_gemini
a.ask_gemini = lambda p: {"title": "제목", "body": "가" * 700, "summary": "한 줄 요약"}
assert a.write_with_gemini(items[0])[2] == "한 줄 요약"
a.ask_gemini = real_ask

# 응답 없음(시간 초과)도 503처럼 잠깐 뒤 다시 묻는다 — 12-07 예비 모델이 180초 무응답으로 멈춘 일
import io, json, urllib.error
getattr(a.os, "environ").setdefault("GEMINI_API_KEY", "test")
calls, a.time.sleep = [], lambda s: None
def fake_urlopen(req, timeout):
    calls.append(req.full_url)
    if len(calls) == 1:
        raise TimeoutError("The read operation timed out")
    if len(calls) == 2:
        raise urllib.error.URLError(TimeoutError("timed out"))
    body = {"candidates": [{"content": {"parts": [{"text": json.dumps({"title": "t"})}]}}]}
    return io.BytesIO(json.dumps(body).encode())
a.urllib.request.urlopen = fake_urlopen
assert a.ask_gemini("p") == {"title": "t"} and len(calls) == 3, calls

# 같은 날 두 번째 실행: 오늘(KST) 글이 이미 있으면 피드도 안 보고 끝낸다 — 글이 두 개 올라가지 않게
import pathlib, tempfile
tmp = pathlib.Path(tempfile.mkdtemp())
today = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
(tmp / f"{today}-x.md").write_text("---\nsource_url: \"https://x.test/old\"\n---\n", encoding="utf-8")
a.POSTS = tmp
def no_fetch(url):
    raise AssertionError("오늘 글이 있는데 피드를 읽음")
a.fetch = no_fetch
assert a.main(False) is None
print("ok")
