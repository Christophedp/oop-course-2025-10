from __future__ import annotations
from datetime import datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Optional
from enum import Enum
if TYPE_CHECKING:
    from .users import Buyer, Seller
    from .bids import BidStack
    from .marketplaces import Marketplace


class State(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    SOLD = "sold"
    CANCELLED = "cancelled"


# Use inheritance or composition to present different states?
class Listing:

    __title__: Optional[str] = None
    __start_price: Optional[Decimal] = None
    __description: Optional[str] = None
    __min_bidding_time: Optional[timedelta] = None

    __state: State = State.DRAFT

    def __new__(
            cls, 
            marketplace: Marketplace,
            seller: Seller,
            uid: str
    ) -> Listing:
        self = super().__new__(cls)
        return self
    
    # def __init__(
    #         self, 
    #         title: str, 
    #         start_price: Decimal, 
    #         description: str, 
    #         min_bidding_time: timedelta
    #         ) -> None:
    #     # Validation
    #     self._check_string_length(title, 50)
    #     self._check_string_length(description, 500)

    #     # Setting
    #     self.__title__ = title
    #     self.__start_price = start_price
    #     self.__description = description
    #     self.__min_bidding_time = min_bidding_time


    @staticmethod
    def _check_string_length(string: str, max_length: int) -> None:
        if len(string) > max_length:
            raise ValueError(f"String too long: {len(string)} > {max_length}")

    def clone(self) -> None: #Listing:
        ...
    
    @property
    def state(self) -> State:
        return self.__state
    
    @property
    def snapshot(self) -> Listing:
        return self
    
    def restore(self, snapshot: Listing) -> None:
        ...

    @property
    def _active(self) -> bool:
        return self.__state == State.ACTIVE

    def activate(self) -> None:
        if self.__state != State.DRAFT:
            raise ValueError("Can only activate draft listings")
        if not self.__description:
            raise ValueError("Cannot activate listing without description")
        if not self.__title__:
            raise ValueError("Cannot activate listing without title")
        if not self.__start_price:
            raise ValueError("Cannot activate listing without start price")
        if not self.__min_bidding_time:
            raise ValueError("Cannot activate listing without min bidding time")    
        self.__state = State.ACTIVE

    def cancel(self) -> None:
        if not self._active:
            raise ValueError("Can only cancel active listings")
        self.__state = State.CANCELLED

    def sell(self) -> None:
        if not self._active:
            raise ValueError("Can only sell active listings")
        self.__state = State.SOLD

    @property
    def listing_time(self) -> datetime | None:
        ...

    @property
    def title(self) -> str | None:
        return self.__title__
    
    @title.setter
    def title(self, new_title: str) -> None:
        self._check_string_length(new_title, 50)
        self.__title__ = new_title
    
    @property
    def start_price(self) -> Decimal | None:
        return self.__start_price
    
    @start_price.setter
    def start_price(self, new_start_price: Decimal) -> None:
        if new_start_price < Decimal('0.00'):
            raise ValueError("Start price cannot be negative")
        self.__start_price = new_start_price
    
    @property
    def description(self) -> str | None:
        return self.__description

    @description.setter
    def description(self, new_description: str) -> None:
        self._check_string_length(new_description, 500)
        self.__description = new_description
    
    @property
    def min_bidding_time(self) -> timedelta | None:
        return self.__min_bidding_time
    
    @min_bidding_time.setter
    def min_bidding_time(self, new_min_bidding_time: timedelta) -> None:
        if new_min_bidding_time < timedelta(minutes=1):
            raise ValueError("Min bidding time must be at least 1 minute")
        self.__min_bidding_time = new_min_bidding_time

    # @property
    # def bids(self) -> list[BidStack]:
    #     ...

    # # ==== FOR SOLD LISTINGS ONLY ====
    # @property
    # def selling_price(self) -> Decimal:
    #     ...

    # @property
    # def selling_time(self) -> datetime:
    #     ... 

    # @property
    # def buyer(self) -> Buyer:
    #     ...

    # # ==== FOR CANCELLED LISTINGS ONLY ====
    # @property
    # def cancelling_time(self) -> datetime:
    #     ...



if __name__ == "__main__":
    listing = Listing('', '', '')
    print(listing)
    print(listing.state)
    listing.description = 'A test description'
    listing.title = 'A test title'
    listing.start_price = Decimal('10.00')
    listing.min_bidding_time = timedelta(days=1)
    listing.activate()
    print(listing.state)
    listing.title = 'Test'
    print(listing.title)
    listing.cancel()
    print(listing.state )