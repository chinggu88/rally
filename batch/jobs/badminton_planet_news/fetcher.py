from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 2026-11 부터 HTML 목록/피드/사이트맵은 Cloudflare 챌린지(403, cf-mitigated: challenge)로
# 막혀 있어, 챌린지가 걸리지 않는 WordPress REST API 로 수집한다.
POSTS_API = "https://www.badmintonplanet.com/wp-json/wp/v2/posts"
NEWS_CATEGORY_ID = 2  # "Badminton News" (/badminton-news.html)
PER_PAGE = 20
FIELDS = "link,title,date_gmt,yoast_head_json"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# 서버 캐시에 없으면 첫 응답까지 오래 걸릴 수 있다. 타임아웃을 넉넉히 주고,
# 읽기 타임아웃/5xx 는 1s/2s/4s 백오프로 재시도.
READ_TIMEOUT_SEC = 90
RETRY_TOTAL = 3
RETRY_BACKOFF_FACTOR = 1.0
RETRY_STATUS_FORCELIST = (429, 500, 502, 503, 504)


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
    retry = Retry(
        total=RETRY_TOTAL,
        backoff_factor=RETRY_BACKOFF_FACTOR,
        status_forcelist=RETRY_STATUS_FORCELIST,
        allowed_methods=frozenset(["GET"]),
        raise_on_status=False,
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


def fetch_page_posts(page: int, timeout: int = READ_TIMEOUT_SEC) -> list[dict[str, Any]]:
    """뉴스 카테고리의 page 번째 글 목록(최신순)을 REST API JSON 으로 반환한다."""
    r = _session().get(
        POSTS_API,
        params={
            "categories": NEWS_CATEGORY_ID,
            "per_page": PER_PAGE,
            "page": page,
            "_fields": FIELDS,
        },
        timeout=timeout,
    )
    # 마지막 페이지를 넘기면 WordPress 는 400 rest_post_invalid_page_number 를 준다.
    if r.status_code == 400 and page > 1:
        return []
    r.raise_for_status()
    return r.json()
