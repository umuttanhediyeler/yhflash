import os
import pytest
from playwright.sync_api import sync_playwright

@pytest.fixture(scope="module")
def browser_page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        pwd = os.getcwd()
        page.goto(f"file://{pwd}/index.html")
        page.wait_for_selector('h1:has-text("Yabancılar Hukuku")')
        yield page
        browser.close()

def test_initial_load(browser_page):
    assert browser_page.locator('h1').inner_text() == "Yabancılar Hukuku"

    question = browser_page.locator('h2').first.inner_text()
    assert "Yabancılar Hukuku'na göre 'yabancı' kimdir?" in question

def test_flip_card(browser_page):
    # Click the main card element
    browser_page.locator('.cursor-pointer.perspective-1000').click()
    browser_page.wait_for_timeout(600)

    # After flip, answer text might be the one we expect
    # Verify answer is shown
    answer_text = browser_page.locator('.rotate-y-180 p').inner_text()
    assert "Türkiye Cumhuriyeti devleti ile vatandaşlık bağı bulunmayan kişidir." in answer_text

def test_next_and_prev_card(browser_page):
    # Go to next card
    browser_page.locator('button[aria-label="Sonraki Kart"]').click()
    browser_page.wait_for_timeout(200)

    question2 = browser_page.locator('h2').first.inner_text()
    assert "Hiçbir devletle vatandaşlık bağı olmayan kişiye ne denir" in question2

    # Go back to prev card
    browser_page.locator('button[aria-label="Önceki Kart"]').click()
    browser_page.wait_for_timeout(200)

    question1 = browser_page.locator('h2').first.inner_text()
    assert "Yabancılar Hukuku'na göre 'yabancı' kimdir?" in question1

def test_keyboard_navigation(browser_page):
    # Press right arrow
    browser_page.keyboard.press("ArrowRight")
    browser_page.wait_for_timeout(200)

    question2 = browser_page.locator('h2').first.inner_text()
    assert "Hiçbir devletle vatandaşlık bağı olmayan kişiye ne denir" in question2

    # Press left arrow
    browser_page.keyboard.press("ArrowLeft")
    browser_page.wait_for_timeout(200)

    question1 = browser_page.locator('h2').first.inner_text()
    assert "Yabancılar Hukuku'na göre 'yabancı' kimdir?" in question1

    # Press ArrowUp to flip
    browser_page.keyboard.press("ArrowUp")
    browser_page.wait_for_timeout(600)

    answer_text = browser_page.locator('.rotate-y-180 p').inner_text()
    assert "Türkiye Cumhuriyeti devleti ile vatandaşlık bağı bulunmayan kişidir." in answer_text

def test_shuffle(browser_page):
    # Keep track of original first question
    # Go to start
    browser_page.locator('button[title="Başa Dön"]').click()
    browser_page.wait_for_timeout(300)

    orig_q = browser_page.locator('h2').first.inner_text()

    changed = False
    for _ in range(5):
        browser_page.locator('button[title="Karıştır"]').click()
        browser_page.wait_for_timeout(300)
        new_q = browser_page.locator('h2').first.inner_text()
        if new_q != orig_q:
            changed = True
            break

    assert changed, "Shuffle did not change the first card after 5 attempts."

def test_reset(browser_page):
    # After shuffle, click reset
    browser_page.locator('button[title="Başa Dön"]').click()
    browser_page.wait_for_timeout(300)

    # Check if we are back at the first question
    question1 = browser_page.locator('h2').first.inner_text()
    assert "Yabancılar Hukuku'na göre 'yabancı' kimdir?" in question1
