# FastAPI Depends로 공통 필터 의존성을 재사용하는 예제 파일입니다.
from typing import Annotated

from fastapi import Depends, FastAPI


app = FastAPI()


BOOKS = [
    {"id": 1, "title": "Clean Code", "category": "programming"},
    {"id": 2, "title": "The Pragmatic Programmer", "category": "programming"},
    {"id": 3, "title": "Designing Data-Intensive Applications", "category": "database"},
]


async def common_filters(
    category: str | None = None,
    skip: int = 0,
    limit: int = 10,
) -> dict[str, str | int | None]:
    """공통 쿼리 파라미터를 필터 딕셔너리로 묶어 반환합니다."""
    # 여러 엔드포인트에서 공통으로 쓰는 쿼리 파라미터를 한곳에서 처리합니다.
    return {"category": category, "skip": skip, "limit": limit}


CommonFilters = Annotated[dict[str, str | int | None], Depends(common_filters)]


@app.get("/books")
async def read_books(filters: CommonFilters) -> dict[str, object]:
    """공통 필터를 적용한 책 목록 응답을 반환합니다."""
    category = filters["category"]
    skip = int(filters["skip"])
    limit = int(filters["limit"])

    filtered_books = [
        book for book in BOOKS if category is None or book["category"] == category
    ]

    return {
        "filters": filters,
        "books": filtered_books[skip : skip + limit],
    }


@app.get("/summary")
async def read_summary(filters: CommonFilters) -> dict[str, object]:
    """공통 필터와 전체 책 수를 포함한 요약 응답을 반환합니다."""
    return {
        "message": "Depends로 주입된 공통 필터입니다.",
        "filters": filters,
        "total_books": len(BOOKS),
    }
