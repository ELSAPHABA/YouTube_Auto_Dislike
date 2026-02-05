import time
import os
from playwright.sync_api import sync_playwright
from video_list_scraper import get_video_links

# 세션 정보를 저장할 폴더
USER_DATA_DIR = os.path.join(os.getcwd(), "user_data")

DISLIKE_SELECTOR = '#top-level-buttons-computed > segmented-like-dislike-button-view-model > yt-smartimation > div > div > dislike-button-view-model > toggle-button-view-model > button-view-model > button'

def run_auto_disliker(video_links):
    with sync_playwright() as p:
        # 1. 먼저 Headless 모드로 실행하여 로그인 상태 확인
        browser_context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = browser_context.pages[0]
        
        print("로그인 상태 확인 중...")
        page.goto("https://www.youtube.com", wait_until="networkidle")
        
        # 로그인 버튼이 있는지 확인 (로그인이 안 된 상태)
        login_button = page.query_selector('a[aria-label="로그인"]')
        
        if login_button:
            print("로그인이 필요합니다. 창을 띄웁니다...")
            browser_context.close()
            
            # 2. Headful 모드로 다시 실행하여 사용자 로그인 대기
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir=USER_DATA_DIR,
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = browser_context.pages[0]
            page.goto("https://accounts.google.com/ServiceLogin?service=youtube")
            
            print("브라우저 창에서 로그인을 완료해 주세요. 완료될 때까지 대기합니다...")
            # 로그인 완료 후 유튜브 메인으로 이동할 때까지 대기
            while True:
                if "youtube.com" in page.url and not page.query_selector('a[aria-label="로그인"]'):
                    print("로그인 확인되었습니다.")
                    break
                time.sleep(2)
        else:
            print("이미 로그인되어 있습니다.")

        # 3. 싫어요 작업 시작
        for idx, link in enumerate(video_links):
            try:
                print(f"[{idx+1}/{len(video_links)}] 접속 중: {link}")
                page.goto(link, wait_until="domcontentloaded")
                
                # 싫어요 버튼 대기 (최대 10초)
                page.wait_for_selector(DISLIKE_SELECTOR, timeout=10000)
                
                dislike_btn = page.query_selector(DISLIKE_SELECTOR)
                if dislike_btn:
                    # 버튼의 상태 확인 (이미 눌려있는지 확인)
                    is_pressed = dislike_btn.get_attribute("aria-pressed")
                    if is_pressed == "true":
                        print("이미 싫어요가 눌려있습니다. 건너뜁니다.")
                    else:
                        dislike_btn.click()
                        print("싫어요를 눌렀습니다.")
                        # 너무 빠른 요청 방지를 위해 약간의 대기
                        time.sleep(1)
                else:
                    print("싫어요 버튼을 찾을 수 없습니다.")
            except Exception as e:
                print(f"영상 처리 중 오류 발생 ({link}): {e}")
        
        print("모든 작업이 완료되었습니다.")
        browser_context.close()

if __name__ == "__main__":
    channel_url = input("채널 URL을 입력하세요 (예: https://www.youtube.com/@kiatigerstv): ")
    if not channel_url:
        channel_url = "https://www.youtube.com/@kiatigerstv"
        
    print(f"{channel_url} 채널의 영상을 가져오는 중...")
    links = get_video_links(channel_url)
    
    if links:
        print(f"총 {len(links)}개의 영상을 찾았습니다. 작업을 시작합니다.")
        run_auto_disliker(links)
    else:
        print("영상 링크를 가져오지 못했습니다.")
