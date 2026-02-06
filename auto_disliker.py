import time
import os
from playwright.sync_api import sync_playwright

# 세션 정보를 저장할 폴더
USER_DATA_DIR = os.path.join(os.getcwd(), "user_data")

# 싫어요 버튼 셀렉터
DISLIKE_SELECTOR = 'button[aria-label="동영상에 싫어요 표시"]'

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
            try:
                page.goto("https://www.youtube.com", wait_until="networkidle", timeout=15000)
                login_button = page.query_selector('a[aria-label="로그인"]')
            except Exception:
                login_button = True 

            if login_button:
                print("로그인이 필요합니다. 브라우저 창을 엽니다...")
                browser_context.close()
                
                # 2. 로그인 수행 (Headful)
                browser_context = p.chromium.launch_persistent_context(
                    user_data_dir=USER_DATA_DIR,
                    headless=False,
                    args=["--disable-blink-features=AutomationControlled"]
                )
                
                # 브라우저/페이지 닫힘 감지
                browser_closed = [False]
                def on_close(obj):
                    browser_closed[0] = True

                browser_context.on("close", on_close)
                
                try:
                    if not browser_context.pages:
                         raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
                    page = browser_context.pages[0]
                    page.on("close", on_close)
                    
                    page.goto("https://accounts.google.com/ServiceLogin?service=youtube", timeout=60000)
                except Exception as e:
                    if browser_closed[0] or "closed" in str(e).lower() or "target" in str(e).lower():
                        raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
                    # 다른 에러면 일단 계속 진행 시도 (로그인 대기 루프에서 걸러짐)
                
                print("로그인을 완료해 주세요. 완료될 때까지 대기합니다...")
                
                while True:
                    if browser_closed[0]:
                        raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
                    
                    try:
                        if not browser_context.pages:
                             raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
                        
                        current_page = browser_context.pages[0]
                        current_url = current_page.url
                        
                        if "youtube.com" in current_url:
                            # 숏츠 등 다른 페이지로 넘어갔을 때 로그인 버튼이 없는지 확인
                            login_btn = current_page.query_selector('a[aria-label="로그인"]')
                            if not login_btn:
                                print("로그인 성공! Headless 모드로 전환하기 위해 창을 닫습니다.")
                                break
                    except Exception as e:
                        if browser_closed[0] or "closed" in str(e).lower() or "target" in str(e).lower():
                            print("브라우저 종료 감지됨.")
                            raise LoginRequiredError("사용자가 로그인 창을 닫았습니다.")
                        # 일시적인 오류일 수 있으므로 잠시 대기
                    
                    try:
                        if not browser_closed[0]:
                            page.wait_for_timeout(1000)
                    except:
                        pass
                
                # 로그인 완료 후 브라우저를 닫고 Headless 모드로 재시작
                browser_context.close()
                print("Headless 모드로 작업을 재개합니다...")
                browser_context = p.chromium.launch_persistent_context(
                    user_data_dir=USER_DATA_DIR,
                    headless=True,
                    args=["--disable-blink-features=AutomationControlled"]
                )
            else:
                print("로그인 상태가 확인되었습니다.")

            # 3. 싫어요 작업 수행
            print(f"총 {len(video_links)}개의 영상에 대해 작업을 시작합니다.")
            for idx, link in enumerate(video_links):
                try:
                    if not browser_context.pages:
                        raise LoginRequiredError("작업 중 브라우저가 닫혔습니다.")
                    
                    page = browser_context.pages[0]
                    print(f"[{idx+1}/{len(video_links)}] 처리 중: {link}")
                    page.goto(link, wait_until="domcontentloaded", timeout=30000)
                    
                    # 버튼이 나타날 때까지 대기 및 로케이터 지정
                    dislike_btn = page.locator(DISLIKE_SELECTOR)
                    try:
                        dislike_btn.wait_for(timeout=10000)
                    except:
                        pass
                    
                    if dislike_btn.count() > 0:
                        # 가시성이 있는 버튼을 우선적으로 찾음
                        target_btn = None
                        for i in range(dislike_btn.count()):
                            candidate = dislike_btn.nth(i)
                            if candidate.is_visible():
                                target_btn = candidate
                                break
                        
                        if not target_btn:
                            target_btn = dislike_btn.first
                        
                        is_pressed = target_btn.get_attribute("aria-pressed")
                        if is_pressed == "true":
                            print(">> 이미 싫어요가 눌려있습니다.")
                        else:
                            try:
                                # force=True를 사용하여 가시성 체크를 우회하고 클릭 시도
                                target_btn.click(force=True, timeout=5000)
                            except Exception:
                                # 클릭 실패 시 JS 이벤트를 직접 발생시킴
                                target_btn.dispatch_event("click")
                            
                            video_id = link.split('v=')[-1].split('&')[0] if 'v=' in link else link
                            print(f">> 'v={video_id}' 싫어요를 눌렀습니다.")
                            time.sleep(1.5)
                    else:
                        print(">> 싫어요 버튼을 찾을 수 없습니다.")
                except Exception as e:
                    if "closed" in str(e).lower() or "target" in str(e).lower():
                        raise LoginRequiredError("브라우저가 닫혀 작업을 중단합니다.")
                    print(f">> 영상 처리 중 오류 발생: {e}")

            print("\n모든 영상 처리가 완료되었습니다.")

        finally:
            try:
                if browser_context:
                    browser_context.close()
            except:
                pass