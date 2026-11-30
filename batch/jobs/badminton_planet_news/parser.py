import html
from typing import Any

# REST API 를 categories=2 로 조회하므로 전부 이 카테고리. 고정값 사용.
CATEGORY = "Badminton News"


def parse_articles(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """WordPress REST API posts 응답을 기사 dict 로 변환한다.

    author/published_at 은 Yoast 메타(yoast_head_json)에서 가져온다.
    (/wp-json/wp/v2/users 는 비공개라 _embed=author 가 동작하지 않음)
    반환 dict: url, title, author, category, published_at, raw.
    """
    articles: list[dict[str, Any]] = []
    seen: set[str] = set()

    for post in posts:
        url = (post.get("link") or "").strip()
        if not url or url in seen:
            continue
        seen.add(url)

        title = html.unescape((post.get("title") or {}).get("rendered") or "").strip()
        if not title:
            continue

        yoast = post.get("yoast_head_json") or {}
        author = yoast.get("author") or None
        published_at = yoast.get("article_published_time")
        if not published_at and post.get("date_gmt"):
            published_at = post["date_gmt"] + "+00:00"

        articles.append(
            {
                "url": url,
                "title": title,
                "author": author,
                "category": CATEGORY,
                "published_at": published_at,
                "raw": {
                    "author": author,
                    "category": CATEGORY,
                    "published_at": published_at,
                },
            }
        )

    return articles
