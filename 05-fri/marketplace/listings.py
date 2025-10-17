
from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING, Any, Concatenate, Literal, ParamSpec, Protocol, Self, TypeAlias, TypeVar, TypedDict, cast, reveal_type
from .utils.meta import MarketplaceMeta
from .bids import BidStack
if TYPE_CHECKING:
    from .marketplace import Marketplace
    from .users import Buyer, Seller

type State = Literal["draft", "active", "sold", "cancelled"]
"""A type alias for state: I like string literal types, but enums are fine by me."""


class DraftListingData(TypedDict, total=False):
    #       all keys are optional ^^^^^^^^^^^
    #       same as annotating all keys as NotRequired
    #       (you can annotate required keys by Required instead)

    title: str
    start_price: Decimal
    description: str
    min_bidding_time: timedelta

P = ParamSpec("P")
R = TypeVar("R")

# An advanced version of the state pattern exposes the same object
# through different interfaces when it is in different states.
# (The runtime state checks are still performed, but API is clearer.)

class BaseListing(Protocol):
    @property
    def marketplace(self) -> Marketplace: ...
    @property
    def seller(self) -> Seller: ...
    @property
    def uid(self) -> int: ...
    def snapshot(self) -> DraftListingData: ...
    def clone(
        self,
        marketplace: Marketplace,
        seller: Seller,
        uid: int
    ) -> DraftListing: ...

class DraftListing(BaseListing, Protocol):
    @property
    def state(self) -> Literal["draft"]: ...
    def activate(self) -> ActiveListing: ...
    def cancel(self) -> CancelledListing: ...

class ActiveListing(BaseListing, Protocol):
    @property
    def state(self) -> Literal["active"]: ...
    def sell(self) -> SoldListing: ...
    def cancel(self) -> CancelledListing: ...

class SoldListing(BaseListing, Protocol):
    @property
    def state(self) -> Literal["sold"]: ...

class CancelledListing(BaseListing, Protocol):
    @property
    def state(self) -> Literal["cancelled"]: ...

type Listing = DraftListing | ActiveListing | SoldListing | CancelledListing
"""
A type alias for a listing in a generic state.

It's a tagged union type, where members are uniquely identified (i.e. tagged)
by the value of one (or more) properties (here, the 'state' property).

Type narrowing is supported for tagged unions: testing the value of the state property
allows the typechecker to refine the type to one of the concrete ones.
This does not work if you use inheritance (because subclassing is not exhaustive).
"""

class ConcreteListing(metaclass=MarketplaceMeta):

    class InStateDecorator(Protocol):

        def __call__(
            self,
            method: Callable[Concatenate[ConcreteListing, P], R]
        ) -> Callable[Concatenate[ConcreteListing, P], R]:
            ...

    Method: TypeAlias = Callable[Concatenate["ConcreteListing", P], R]
    # Note: this doesn't work with 'type', so I would keep a close look at Mypy...

    @staticmethod
    def in_state(*states: State) -> InStateDecorator:
        """Decorator factory function for state checking."""
        def decorator(
            method: ConcreteListing.Method[P, R]
        ) -> ConcreteListing.Method[P, R]:
            """Concrete state checking decorator."""
            def checked_method(self: ConcreteListing, /, *args: P.args, **kwargs: P.kwargs) -> R:
                """State-checked method"""
                if self.state not in states:
                    raise ValueError(
                        f"Expected listing to be in one of states: {', '.join(states)}"
                    )
                return method(self, *args, **kwargs)
            return checked_method
        return decorator

    __marketplace: Marketplace
    __seller: Seller
    __uid: int
    __state: State
    __draft_data: DraftListingData

    __bid_stack: BidStack # only set in Active state (hence private)

    def __new__(
        cls,
        marketplace: Marketplace,
        seller: Seller,
        uid: int
    ) -> Self:
        # TODO: make sure that this cannot be instantiated directly.
        self = super().__new__(cls)
        self.__marketplace = marketplace
        self.__seller = seller
        self.__uid = uid
        self.__state = "draft"
        self.__draft_data = {}
        return self
    
    @property
    def marketplace(self) -> Marketplace:
        return self.__marketplace
    
    @property
    def seller(self) -> Seller:
        return self.__seller
    
    @property
    def uid(self) -> int:
        return self.__uid

    @property
    def state(self) -> State:
        return self.__state
    
    @property
    def title(self) -> str:
        if "title" not in self.__draft_data:
            raise AttributeError("Title is not set on this listing.")
        
        return self.__draft_data["title"]
    
    @property
    def start_price(self) -> Decimal:
        if "start_price" not in self.__draft_data:
            raise AttributeError("Start price is not set on this listing.")
        return self.__draft_data["start_price"]
    
    @property
    def description(self) -> str:
        if "description" not in self.__draft_data:
            raise AttributeError("Description is not set on this listing.")
        return self.__draft_data["description"]
    
    @property
    def min_bidding_time(self) -> timedelta:
        if "min_bidding_time" not in self.__draft_data:
            raise AttributeError("Minimum bidding time is not set on this listing.")
        return self.__draft_data["min_bidding_time"]
        
    # == Memento Pattern ==

    def snapshot(self) -> DraftListingData:
        return self.__draft_data.copy() # don't expose mutable data publicly.
    
    @in_state("draft")
    def restore(self, data: DraftListingData) -> DraftListingData:
        self._validate_draft_data(data)
        prev_data = self.__draft_data.copy()
        self.__draft_data.update(data)
        return prev_data

    def _validate_draft_data(self, data: DraftListingData) -> None:
        if "title" in data and len(data["title"]) > 50:
            raise ValueError()
        if "start_price" in data and data["start_price"] < 0:
            raise ValueError()
        if "description" in data and len(data["description"]) > 500:
            raise ValueError()
        if "min_bidding_time" in data and data["min_bidding_time"] <= timedelta(0):
            raise ValueError() 

    # == Prototype Pattern ==

    # TODO: make this DraftListing
    def clone(
        self,
        marketplace: Marketplace,
        seller: Seller,
        uid: int
    ) -> DraftListing:
        listing = ConcreteListing(marketplace, seller, uid) # in draft state
        listing.restore(self.snapshot())
        # With a read-only state attribute, assert listing.state == "draft" would
        # probably convince the typechecker, but this is not supported yet in 3.13. 
        return cast(DraftListing, listing)
        #      ^^^^ a no-op at runtime, just an order to the typechecker.
    
    # == Builder Pattern + Fluent API Pattern ==
    # Builder pattern: attributes can be set in any order at any time
    # Fluent API pattern: methods can be chained (like in a query language)

    # A typical implementation of the builder pattern is to have a separate
    # builder class which keeps track of the building instructions and then
    # produces the final object. Here, in a sense, the draft state listings
    # are the builders for the active state listings: the important ingredient
    # is that there is an irreversible transition from draft to built.

    @in_state("draft")
    def titled(self, title: str) -> Self:
        #       for method chaining ^^^^
        # Self serves two purposes:
        # - on constructors/class methods, means an instance of 'cls' is returned
        # - on instance methods, means this instance itself is returned (not checked)
        self.restore({"title": title})
        return self
    
    @in_state("draft")
    def described_as(self, description: str) -> Self:
        self.restore({"description": description})
        return self
    
    @in_state("draft")
    def priced_at(self, start_price: Decimal) -> Self:
        self.restore({"start_price": start_price})
        return self
    
    @in_state("draft")
    def with_min_bidding_time(self, min_bidding_time: timedelta) -> Self:
        self.restore({"min_bidding_time": min_bidding_time})
        return self
    
    # == State Pattern ==

    # Note: The in_state decorator factory function is part of the state pattern impl.

    @in_state("draft")
    def activate(self) -> ActiveListing:
        # TODO: implement the activation logic
        self.__bid_stack = BidStack()
        self.__state = "active"
        return cast(ActiveListing, self)
    
    @in_state("active")
    def sell(self) -> SoldListing:
        # TODO: implement the selling logic
        self.__state = "sold"
        return cast(SoldListing, self)
    
    @in_state("draft", "active")
    def cancel(self) -> CancelledListing:
        # TODO: implement the cancelling logic
        self.__state = "cancelled"
        return cast(CancelledListing, self)
