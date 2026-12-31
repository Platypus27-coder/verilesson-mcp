"""Optional Windows browser acceptance test. See competition/phase5/README.md."""
from contextlib import contextmanager
from pathlib import Path
import os
import re
import socket
import subprocess
import sys
from time import sleep
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def launcher(folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    log = folder / "launcher.log"
    with log.open("wb") as out:
        result = subprocess.run([ROOT / "competition/phase5/run_judge_demo.bat", "-NoBrowser", "-Port", str(port)],
                                cwd=ROOT, env={**os.environ, "VERILESSON_PYTHON": sys.executable},
                                stdout=out, stderr=subprocess.STDOUT, timeout=90)
    output = log.read_text(errors="replace")
    match = re.search(r"Streamlit process ID: (\d+)", output)
    if not match or result.returncode:
        raise RuntimeError(output)
    try:
        yield f"http://127.0.0.1:{port}/?judge=1"
    finally:
        # Stop only the Streamlit instance launched by this test.
        os.kill(int(match[1]), 15)
        for _ in range(50):
            try:
                log.unlink()
                break
            except PermissionError:
                sleep(0.1)


def exercise(page, url, folder):
    def click(action):
        page.locator(f'[data-do="{action}"]:visible').first.click()

    def run(action, target):
        click(action)
        expect(page.locator(".live-run")).to_be_visible(timeout=15000)
        expect(page.locator(".live-step.running").first).to_be_visible(timeout=20000)
        expect(page.locator(target)).to_be_visible(timeout=100000)
        print(action, "live workflow and result passed", flush=True)

    def check_width():
        assert page.locator("#workspace").evaluate("el => el.scrollWidth <= el.clientWidth + 1")

    def snapshot(name):
        if os.environ.get("VERILESSON_QA_SCREENSHOTS") == "1":
            page.screenshot(path=ROOT / "eval/results" / f"judge-{name}.png", full_page=True)

    page.goto(url.split("?")[0])
    expect(page.locator(".challenge-intro")).to_be_visible(timeout=30000)
    click("go-plus")
    expect(page.locator('[data-do="mode-LIVE_FREE"],[data-do="mode-REPLAY"]')).to_have_count(0)
    page.goto(url)
    expect(page.locator(".challenge-intro")).to_be_visible(timeout=30000)
    snapshot("home")
    page.set_viewport_size({"width": 390, "height": 844})
    check_width()
    run("judge-challenge", ".repair-proof")
    snapshot("mobile")
    check_width()
    expect(page.locator(".proof-grid strong")).to_have_text(["-7", "25", "25"])
    expect(page.locator(".repair-proof")).to_contain_text("Repaired & verified")
    expect(page.locator(".flow details")).to_have_count(6)
    expect(page.locator(".page-heading")).to_contain_text("4 MCP servers · 18 calls · 0 AI calls")
    expect(page.locator(".flow code", has_text="assessment / verify_stem_item")).to_have_count(8)
    click("go-quiz")
    expect(page.locator("#answer details strong")).to_have_text("25")
    click("go-download")
    expect(page.locator(".file").first).to_contain_text("Verification blockers prevent export")
    click("go-teacher")
    expect(page.locator(".body .error")).to_contain_text("Injected test case")
    expect(page.locator('[data-do="decision-approved"],[data-do="export"]')).to_have_count(0)
    page.set_viewport_size({"width": 1440, "height": 960})
    for topic, content_count, calls, key in (("quadratics", 17, 17, "25"), ("forces", 18, 15, "12")):
        if topic == "forces":
            click("go-judge")
        run("judge-" + topic, "#answer")
        click("go-workflow")
        expect(page.locator(".page-heading")).to_contain_text(f"4 MCP servers · {calls} calls · 0 AI calls")
        expect(page.locator(".flow code")).to_have_count(calls)
        snapshot(topic)
        click("go-quiz")
        expect(page.locator("#answer details strong")).to_have_text(key)
        options = page.locator("#answer label.option")
        correct = next(i for i, value in enumerate(options.all_text_contents()) if value.strip()[1:].strip() == key)
        for index, feedback in (((correct + 1) % options.count(), "Try again"), (correct, "Correct!")):
            options.nth(index).click()
            page.locator("#answer button[type=submit]").click()
            expect(page.locator("#answer .feedback b")).to_have_text(feedback)
        click("go-source")
        expect(page.locator(".panel details[open] blockquote").first).to_be_visible()
        page.locator('.judge-source [data-do="go-teacher"]').click()
        for tab, count in (("content", content_count), ("slides", 12)):
            click("reviewtab-" + tab)
            expect(page.locator("#review-target option")).to_have_count(count)
            for n in range(count):
                expect(page.locator('[data-do="export"]')).to_have_count(0)
                click("decision-approved")
                expect(page.locator('p[role="status"]')).to_contain_text(f"{n+1}/{count} approved", timeout=15000)
        click("go-download")
        expect(page.locator(".page-heading")).to_contain_text("Demo export unlocked")
        with page.expect_download(timeout=30000) as download:
            click("export")
        deck = folder / (topic + ".pptx")
        download.value.save_as(deck)
        slides = Presentation(deck).slides
        assert len(slides) == 12
        for slide in slides:
            assert any(s.name == "VeriLesson release status" and s.text.endswith("DEMO COPY    /    READY")
                       for s in slide.shapes)
        click("go-teacher")
        click("decision-changes")
        expect(page.locator('p[role="status"]')).to_contain_text("11/12 approved")
        expect(page.locator('[data-do="export"]')).to_have_count(0)
        click("decision-approved")
        expect(page.locator('[data-do="export"]').first).to_be_visible()
        print(topic, "quiz, sources, approvals, READY, re-lock and re-approval passed", flush=True)


def main():
    with TemporaryDirectory(ignore_cleanup_errors=True) as directory, sync_playwright() as pw:
        folder = Path(directory)
        with launcher(folder) as url:
            browser = pw.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 960})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            external = []

            def local_only(route):
                if route.request.url.startswith(url.split("/?")[0] + "/"):
                    return route.continue_()
                external.append(route.request.resource_type)
                route.abort()

            page.route("**/*", local_only)
            try:
                exercise(page, url, folder)
                assert not errors, errors
                assert not external, external
            except Exception:
                print(ascii((errors, external, page.locator("#workspace").first.text_content(timeout=3000)[-600:])))
                raise
            finally:
                browser.close()
    print("Judge browser checks passed.")


if __name__ == "__main__":
    main()
