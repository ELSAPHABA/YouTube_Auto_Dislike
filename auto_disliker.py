import time
import os
from playwright.sync_api import sync_playwright

# 세션 정보를 저장할 폴더
USER_DATA_DIR = os.path.join(os.getcwd(), "user_data")

# 싫어요 버튼 셀렉터
DISLIKE_SELECTOR = '#top-level-buttons-computed > segmented-like-dislike-button-view-model > yt-smartimation > div > div > dislike-button-view-model > toggle-button-view-model > button-view-model > button'

class LoginRequiredError(Exception):
    """로그인이 완료되지 않았을 때 발생하는 예외"""
    pass

def run_auto_disliker(video_links):
    """
    제공된 비디오 링크 리스트를 순회하며 싫어요를 누릅니다.
    """
    if not video_links:
        print("처리할 영상 링크가 없습니다.")
        return

    with sync_playwright() as p:
        # 1. 로그인 상태 확인 (Headless)
        browser_context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = browser_context.pages[0]
        
                print("로그인 상태 확인 중...")
        
                try:
        
                    page.goto("https://www.youtube.com", wait_until="networkidle", timeout=30000)
        
                    login_button = page.query_selector('a[aria-label="로그인"]')
        
                    
        
                    if login_button:
        
                        print("로그인이 필요합니다. 브라우저 창을 엽니다...")
        
                        browser_context.close()
        
                        
        
                        # 2. 로그인 수행 (Headful)
        
                        browser_context = p.chromium.launch_persistent_context(
        
                            user_data_dir=USER_DATA_DIR,
        
                            headless=False,
        
                            args=["--disable-blink-features=AutomationControlled"]
        
                        )
        
                        page = browser_context.pages[0]
        
                        
        
                        # 브라우저가 닫히는 것을 감지
        
                        is_browser_closed = [False]
        
                        def on_close(p): is_browser_closed[0] = True
        
                        page.on("close", on_close)
        
        
        
                        page.goto("https://accounts.google.com/ServiceLogin?service=youtube")
        
                        
        
                        print("로그인을 완료해 주세요. 완료될 때까지 대기합니다...")
        
                        while True:
        
                            if is_browser_closed[0]:
        
                                raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
        
                            
        
                            try:
        
                                if "youtube.com" in page.url and not page.query_selector('a[aria-label="로그인"]'):
        
                                    print("로그인 성공!")
        
                                    break
        
                            except Exception:
        
                                # 페이지가 닫히는 중이거나 접근 불가일 때
        
                                raise LoginRequiredError("로그인 확인 중 창이 닫혔습니다.")
        
                            time.sleep(2)
        
                    else:
        
                        print("로그인 상태가 확인되었습니다.")
        
        
        
                    # 3. 싫어요 작업 수행
        
                    print(f"총 {len(video_links)}개의 영상에 대해 작업을 시작합니다.")
        
                    for idx, link in enumerate(video_links):
        
                        if is_browser_closed[0]:
        
                            raise LoginRequiredError("작업 중 브라우저가 닫혔습니다.")
        
                            
        
                        try:
        
                            print(f"[{idx+1}/{len(video_links)}] 처리 중: {link}")
        
                            page.goto(link, wait_until="domcontentloaded", timeout=30000)
        
                            
        
                            page.wait_for_selector(DISLIKE_SELECTOR, timeout=10000)
        
                            dislike_btn = page.query_selector(DISLIKE_SELECTOR)
        
                            
        
                            if dislike_btn:
        
                                is_pressed = dislike_btn.get_attribute("aria-pressed")
        
                                if is_pressed == "true":
        
                                    print(">> 이미 싫어요가 눌려있습니다.")
        
                                else:
        
                                    dislike_btn.click()
        
                                    video_id = link.split('v=')[-1].split('&')[0] if 'v=' in link else link
        
                                    print(f">> 'v={video_id}' 싫어요를 눌렀습니다.")
        
                                    time.sleep(1.5)
        
                            else:
        
                                print(">> 싫어요 버튼을 찾을 수 없습니다.")
        
                        except Exception as e:
        
                            # 브라우저 자체가 닫힌 경우면 루프 탈출
        
                            if is_browser_closed[0] or "Target closed" in str(e):
        
                                raise LoginRequiredError("브라우저가 닫혀 작업을 중단합니다.")
        
                            print(f">> 영상 처리 중 오류 발생: {e}")
        
        
        
                    print("\n모든 영상 처리가 완료되었습니다.")
        
        
        
                finally:
        
                    browser_context.close()
        
        