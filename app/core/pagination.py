
from typing import Literal

from fastapi import Query


class PaginationParams:
    def __init__(
        self,
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        sort_order: Literal["asc", "desc"] = Query("desc"),
    ):
        self.page = page
        self.page_size = page_size
        self.sort_order = sort_order

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size
