import sys, json, tempfile, threading, pathlib, os
sys.path.insert(0,str(pathlib.Path.cwd()/"src"))
from tilkit.studio import Server,Handler
from playwright.sync_api import sync_playwright
server=Server(("127.0.0.1",0),Handler)
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
url=f"http://127.0.0.1:{server.server_address[1]}"
try:
 with sync_playwright() as p:
  # CI uses the requested Chrome channel; local developer may select an installed Chromium binary.
  executable=os.environ.get("TILKIT_BROWSER_EXECUTABLE")
  browser=p.chromium.launch(**({"executable_path":executable} if executable else {"channel":"chrome"}),headless=True,args=["--no-sandbox"])
  page=browser.new_page(viewport={"width":1440,"height":1060},accept_downloads=True)
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url)
  page.locator("#result").wait_for(state="visible")
  page.locator("#example").click()
  page.locator("#drop-duplicates").check()
  page.locator("#process").click()
  page.locator("#result").wait_for(state="visible")
  page.locator("#export-mode").select_option("annotated")
  assert len(page.locator("#preview tr").all())==6
  assert page.locator("#metrics .metric").nth(3).inner_text().endswith("1")
  page.screenshot(path=os.path.join(tempfile.gettempdir(),"tilkit-desktop.png"),full_page=True)
  with page.expect_download() as event: page.locator("#download").click()
  lines=pathlib.Path(event.value.path()).read_text().splitlines()
  assert len(lines)==5
  assert json.loads(lines[0])["_tilkit"]["normalized"]=="Мен кыргыз тилин үйрөнөм."
  with page.expect_download() as event: page.locator("#report-download").click()
  assert json.loads(pathlib.Path(event.value.path()).read_text())["removed_rows"]==1
  page.locator("#export-mode").select_option("clean")
  with page.expect_download() as event: page.locator("#download").click()
  assert "_tilkit" not in json.loads(pathlib.Path(event.value.path()).read_text().splitlines()[0])
  page.locator("#export-mode").select_option("annotated")
  page.locator("details.advanced summary").click()
  page.locator("#fix-homoglyphs").check()
  page.locator("#near-duplicates").check()
  page.locator("#input-text").fill("кѳл\nСалам\nсалам.")
  page.locator("#process").click()
  page.locator("#result").wait_for(state="visible")
  assert "көл" in page.locator("#preview").inner_text()
  assert "2, 3" in page.locator("#near-groups").inner_text()
  page.locator("#mask-pii").check()
  page.locator("#input-text").fill("Салам +996 555 123 456 test@example.com")
  page.locator("#process").click()
  page.locator("#result").wait_for(state="visible")
  assert page.locator("#export-mode").input_value()=="clean"
  with page.expect_download() as event: page.locator("#download").click()
  masked=pathlib.Path(event.value.path()).read_text()
  assert "+996" not in masked and "test@example.com" not in masked and "<PHONE>" in masked
  with page.expect_download() as event: page.locator("#split-download").click()
  import zipfile
  with zipfile.ZipFile(event.value.path()) as z:
   assert set(z.namelist())=={"train.jsonl","val.jsonl","test.jsonl","split-report.json"}
  page.locator("#mask-pii").uncheck()
  page.locator('[data-mode="file"]').click()
  page.locator("#input-file").set_input_files({"name":"sample.csv","mimeType":"text/csv","buffer":b"id,body\n1, hi \n2,hi"})
  page.locator("#text-column option[value=body]").wait_for(state="attached")
  page.locator("#text-column").select_option("body")
  page.locator("#process").click()
  page.locator("#result").wait_for(state="visible")
  assert len(page.locator("#preview tr").all())==2
  page.locator("#locale").select_option("en")
  assert page.locator("h1").first.inner_text()=="Clean your text"
  page.locator('[data-page="dictionary"]').click()
  page.locator("#query").fill("Kyrgyzstan")
  page.locator("#dict-form button").click()
  page.locator("#dictionary-results").get_by_text("Кыргызстан",exact=True).first.wait_for()
  assert "Кыргызстан" in page.locator("#dictionary-results").inner_text()
  page.screenshot(path=os.path.join(tempfile.gettempdir(),"tilkit-dictionary.png"),full_page=True)
  custom="id,ky,ru,en,source,license\n1,китеп,книга,book,own,CC0-1.0".encode()
  page.locator("#dict-file").set_input_files({"name":"custom.csv","mimeType":"text/csv","buffer":custom})
  page.locator("#reset-dict").wait_for(state="visible")
  page.locator("#query").fill("book");page.locator("#dict-form button").click()
  page.get_by_text("китеп",exact=True).wait_for()
  page.locator("#reset-dict").click()
  page.locator("#locale").select_option("ky")
  page.locator('[data-page="clean"]').click();page.locator("#example").click();page.locator("#process").click()
  page.locator("#result").wait_for(state="visible")
  page.set_viewport_size({"width":390,"height":844})
  page.screenshot(path=os.path.join(tempfile.gettempdir(),"tilkit-mobile.png"),full_page=True)
  assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
  assert not errors,errors
  print("Browser passed: paste, duplicate removal, both downloads, CSV upload, language switching, dictionary search/import/reset, mobile layout; no JS errors")
  browser.close()
finally:
 server.shutdown();server.server_close();thread.join()
