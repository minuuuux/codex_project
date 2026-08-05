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
    # 여러 엔드포인트에서 공통으로 쓰는 쿼리 파라미터를 한곳에서 처리합니다.
    return {"category": category, "skip": skip, "limit": limit}


CommonFilters = Annotated[dict[str, str | int | None], Depends(common_filters)]


@app.get("/books")
async def read_books(filters: CommonFilters) -> dict[str, object]:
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
    return {
        "message": "Depends로 주입된 공통 필터입니다.",
        "filters": filters,
        "total_books": len(BOOKS),
    }
