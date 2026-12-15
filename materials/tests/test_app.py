"""Exercise the standalone UI without connecting to any remote host."""

import os
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
app = (root / "output/07-408-lab.html").read_text()
qa = root / "tmp" / "app"
qa.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(root / "materials/src"))
from content import LONG, MC


def check_width(page, which):
    width = page.evaluate("document.documentElement.scrollWidth-window.innerWidth")
    assert width <= 1, (which, width)


def run():
    errors = []
    requests = []
    with sync_playwright() as pw:
        opts = {"args": ["--no-sandbox"], "headless": True}
        exe = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("google-chrome")
        if exe:
            opts.update(executable_path=exe)
        b = pw.chromium.launch(**opts)
        c = b.new_context(viewport={"width": 1360, "height": 900}, accept_downloads=True)
        p = c.new_page()
        p.set_default_timeout(3500)

        def init(p):
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.on("request", lambda rq: requests.append(rq.url))
            p.route(
                "**/*",
                lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=app)
                if r.request.url == "https://mock.test/"
                else r.abort(),
            )
            # Test a secure origin without sending any network request.
            p.goto("https://mock.test/")
            p.wait_for_selector("h1")

        init(p)
        p.screenshot(path=qa / "home.png", full_page=True)
        p.locator("#free").click()
        p.keyboard.press("b")
        p.locator("#flag").click()
        p.locator("#next").click()
        assert p.locator('[data-n="1"]').get_attribute("class").strip() == "filled flg"
        p.reload()
        assert p.locator(".qhead h2").inner_text() == "第 2 题"
        p.locator('[data-n="6"]').click()
        p.screenshot(path=qa / "q6.png")
        for q in MC:
            p.locator(f'[data-n="{q["n"]}"]').click()
            if q["n"] == 1:
                continue
            z = "D" if q["n"] == 2 else q["ans"]
            p.locator(".choice").nth("ABCD".index(z)).click()
        p.locator('[data-n="41"]').click()
        p.locator("textarea").nth(0).fill("A[i]≤B[j]；<del>保持纯文本</del>\n第二行")
        p.locator('[data-n="44"]').click()
        p.locator("summary").first.click()
        assert p.locator(".circuit").is_visible()
        p.locator("#submit").click()
        assert "40/40" in p.locator("#confirmText").inner_text()
        p.locator("#cancel").click()
        assert p.locator("textarea").count() == 4
        p.locator("#submit").click()
        p.locator("#ok").click()
        assert "78 / 80" in p.locator("#report").inner_text()
        assert "总分" not in p.locator("#report h2").inner_text()
        p.locator('[data-n="41"]').click()
        assert "<del>" in p.locator(".response").first.inner_text() and p.locator("del").count() == 0
        for q in LONG:
            p.locator(f'[data-n="{q["n"]}"]').click()
            for i, (v, _) in enumerate(q["parts"]):
                p.locator(".part select").nth(i).select_option(
                    str(v if q["n"] != 41 or i != 0 else 3.5)
                )
        assert "147.5 / 150" in p.locator("#report").inner_text(), p.locator("#report").inner_text()
        p.reload()
        assert "147.5 / 150" in p.locator("#report").inner_text()
        p.screenshot(path=qa / "review.png")
        with p.expect_download() as dw:
            p.get_by_text("导出复盘", exact=True).first.click()
        record = dw.value.path().read_text(encoding="utf-8-sig")
        assert "总分 147.5/150" in record and "第 47 题" in record
        p.get_by_text("按错题查真题").click()
        assert "道匹配" in p.locator("#nmatch").inner_text()
        p.get_by_text("清除筛选").click()
        assert p.locator("#nmatch").inner_text() == "846 道匹配"
        p.get_by_text("下一页", exact=True).first.click()
        assert p.locator(".pager span").first.inner_text() == "2 / 47"
        p.locator("#term").fill("2023-43")
        assert p.locator("#nmatch").inner_text() == "1 道匹配"
        p.locator(".entry summary").click()
        assert p.locator(".entry li").count() > 0
        p.locator(".ref").first.click()
        p.get_by_text("只看收藏").click()
        assert p.locator(".ref").inner_text() == "取消收藏"
        p.get_by_text("清除筛选").click()
        p.locator("#subject").select_option("C")
        p.locator("#form").select_option("L")
        assert p.locator("#nmatch").inner_text() == "36 道匹配"
        p.locator("#year").select_option("2014")
        assert p.locator("#nmatch").inner_text() == "2 道匹配"
        p.locator("#choosepdf").set_input_files(
            {"name": "test.pdf", "mimeType": "application/pdf", "buffer": b"%PDF-1.7\n%%EOF"}
        )
        assert "#page=80" in p.locator('a[href^="blob:"]').first.get_attribute("href")
        p.screenshot(path=qa / "index.png", full_page=True)
        p.get_by_text("断开", exact=True).click()
        p.locator('[data-nav="stats"]').click()
        p.locator("#metric").select_option("L")
        assert "26.2%" in p.locator(".gridTbl").inner_text()
        p.screenshot(path=qa / "stats.png")
        p.locator('[data-nav="test"]').click()
        p.get_by_text("重新练习", exact=True).click()
        p.locator("#ok").click()
        assert p.locator("#timed").is_visible()
        p.locator("#timed").click()
        assert p.locator("#clock").inner_text().startswith(("03:00", "02:59"))
        p.evaluate("s.stop=Date.now()-1;tick()")
        assert (
            "限时结束自动交卷" in p.locator("#report").inner_text()
            and "0 / 80" in p.locator("#report").inner_text()
        )
        for w in (390, 320, 768):
            p.set_viewport_size({"width": w, "height": 844})
            for k in range(1, 48):
                p.evaluate("(k)=>next(k)", k)
                check_width(p, (w, k))
                if w == 390 and k == 44:
                    p.screenshot(path=qa / "small-review.png")
            for tab in ["bank", "stats"]:
                p.locator('[data-nav="' + tab + '"]').click()
                check_width(p, (w, tab))
            p.locator('[data-nav="test"]').click()
        p.set_viewport_size({"width": 390, "height": 844})
        p.get_by_text("重新练习", exact=True).click()
        p.locator("#ok").click()
        p.screenshot(path=qa / "small-home.png", full_page=True)
        p.locator("#timed").click()
        p.evaluate("next(43)")
        p.screenshot(path=qa / "small-q43.png")
        # Browsers without local storage must still display and score the paper.
        p2 = b.new_page()
        p2.on("pageerror", lambda e: errors.append(str(e)))
        p2.set_content(app)
        p2.locator("#timed").click()
        p2.evaluate("finish(false)")
        assert "0 / 80" in p2.locator("#report").inner_text()
        assert not errors, errors
        assert not [r for r in requests if r != "https://mock.test/" and not r.startswith("blob:")], (
            set(requests)
        )
        b.close()
        print(
            "PASS offline quiz, reload, timer, review, export, 846-row filtering, local PDF and width checks"
        )


if __name__ == "__main__":
    run()
