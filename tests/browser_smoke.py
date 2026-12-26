"""Optional actual-browser smoke test; requires playwright and Chromium.
Run python -m pip install playwright, then python -m playwright install chromium.
Set CHROMIUM_PATH for an existing browser binary. Set SAVE_DASHBOARD_PREVIEW=1
to save the desktop screenshot in docs/dashboard-preview.png.
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as tmp, sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None,headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
    page=browser.new_page(viewport={"width":1440,"height":1200},device_scale_factor=1,accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((root/"dashboard.html").as_uri())
    page.wait_for_selector("#results tr")
    assert page.locator("#results tr").count()==12
    assert page.locator("#k-quality").inner_text()=="12 / 12"
    assert page.locator("#k-score").inner_text()!="—"
    if os.getenv("SAVE_DASHBOARD_PREVIEW")=="1":
        page.screenshot(path=str(root/"docs"/"dashboard-preview.png"),full_page=True)
    page.select_option("#reporter","DEU");assert page.locator("#results tr").count()==3
    page.select_option("#product","8542");assert page.locator("#results tr").count()==1
    old=page.locator("#k-stress").inner_text()
    page.locator("#shock").fill("60")
    assert page.locator("#k-stress").inner_text()!=old
    assert page.locator("#shock-pct").inner_text()=="60%"
    with page.expect_download() as di: page.click("#export")
    d=di.value; path=Path(tmp)/"filtered.csv";d.save_as(str(path))
    assert len(path.read_text().splitlines())==2
    page.select_option("#year","2020")
    assert page.locator("#k-score").inner_text()=="—"
    page.click("#reset");assert page.locator("#results tr").count()==12
    page.locator("#results tr button").nth(1).click()
    assert page.locator("#results tr.selected").count()==1
    assert page.locator("#detail-title").inner_text()
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert not errors,errors
    print("PASS: default dashboard, reporter+product filters, scenario slider, CSV download, baseline score suppression, reset, drilldown, responsive viewport, no JS errors")
    browser.close()
