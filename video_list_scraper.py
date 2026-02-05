import yt_dlp

def get_video_links(channel_url):
    """
    yt-dlp를 사용하여 채널의 모든 영상 링크를 가져옵니다.
    """
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,  # 영상 자체를 다운로드하지 않고 목록만 가져옴
        'force_generic_extractor': False,
    }
    
    video_links = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            # 채널의 /videos 페이지를 명시적으로 요청
            target_url = channel_url if channel_url.endswith('/videos') else f"{channel_url.rstrip('/')}/videos"
            print(f"분석 중: {target_url}")
            
            info = ydl.extract_info(target_url, download=False)
            
            if 'entries' in info:
                for entry in info['entries']:
                    if entry.get('url'):
                        # 유튜브 영상의 경우 보통 'https://www.youtube.com/watch?v=...' 형태임
                        # extract_flat: True일 경우 URL이 상대 경로이거나 ID만 있을 수 있음
                        url = entry['url']
                        if not url.startswith('http'):
                            url = f"https://www.youtube.com/watch?v={url}"
                        video_links.append(url)
            
            return video_links
        except Exception as e:
            print(f"오류 발생: {e}")
            return []

if __name__ == "__main__":
    # 테스트용 코드
    channel_url = input("채널 URL을 입력하세요: ")
    links = get_video_links(channel_url)
    print(f"\n총 {len(links)}개의 영상을 찾았습니다.")
    for link in links[:10]: # 상위 10개만 출력
        print(link)
