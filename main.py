import sys
from video_list_scraper import get_video_links
from auto_disliker import run_auto_disliker, LoginRequiredError

def main():
    while True:
        print("\n" + "="*50)
        print(" YouTube 자동 싫어요 프로그램 ")
        print("="*50)
        
        # 1. 채널 URL 입력 받기
        while True:
            channel_url = input("대상 YouTube 채널 URL을 입력하세요 (종료하려면 'q' 입력): ").strip()
            if channel_url.lower() == 'q':
                print("프로그램을 종료합니다.")
                return
            if channel_url:
                break
            print("URL이 입력되지 않았습니다. 다시 입력해주세요.")
        
        # 2. 영상 링크 스크래핑
        print(f"\n[1단계] '{channel_url}' 채널에서 영상 링크를 추출하는 중...")
        video_links = get_video_links(channel_url)
        
        if not video_links:
            print("영상 링크를 가져오지 못했습니다. 다시 시도해 주세요.")
            continue
            
        print(f"결과: {len(video_links)}개의 영상을 찾았습니다.")
        
        # 3. 자동 싫어요 실행
        print(f"\n[2단계] 자동 싫어요 작업을 시작합니다.")
        try:
            run_auto_disliker(video_links)
        except LoginRequiredError as e:
            print(f"\n로그인이 확인되지 않았습니다. 작업을 종료합니다. ({e})")
            continue
        except KeyboardInterrupt:
            print("\n사용자에 의해 프로그램이 중단되었습니다.")
            break
        except Exception as e:
            print(f"\n실행 중 예상치 못한 오류가 발생했습니다: {e}")
            continue
        
        print("\n모든 작업이 완료되었습니다. 초기 화면으로 돌아갑니다.")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
