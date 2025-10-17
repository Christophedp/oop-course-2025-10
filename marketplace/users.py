from __future__ import annotations

from typing import TYPE_CHECKING, Self
from decimal import Decimal
from .bids import Bid
from .listings import Listing
from .listings import State
if TYPE_CHECKING:
    from .marketplaces import Marketplace


class User:
    _marketplace: Marketplace
    _username: str

    def __new__(cls, marketplace: Marketplace, username: str) -> Self:
        self = object.__new__(cls)
        self._marketplace = marketplace
        self._username = username
        return self
    
    @property
    def username(self) -> str:
        return self._username
    
    @property
    def marketplace(self) -> Marketplace:
        return self._marketplace



class Buyer(User):
    
    @property
    def current_bids(self) -> list[Bid]:
        """List current bids of the buyer."""
        raise NotImplementedError
    
    @property
    def bought_listings(self) -> list[Listing]:
        """List of listings bought by the buyer."""
        raise NotImplementedError
    
    @property
    def highest_bids_amount(self) -> Decimal:
        """Total amount of money on highest bids by the buyer."""
        raise NotImplementedError
    
    @property
    def spent_amount(self) -> Decimal:
        """Total amount of money spent by the buyer on bought listings."""
        raise NotImplementedError
    
    def place_bid(self, listing: Listing, amount: Decimal) -> None:
        """Place a bid on a listing."""
        raise NotImplementedError
    
    def withdraw_bid(self, listing: Listing) -> None:
        """Withdraw a bid on a listing."""
        raise NotImplementedError


class Seller(User):

    class ListingsManager:
        _listings: list[Listing]

        def __new__(cls) -> Seller.ListingsManager:
            self = super().__new__(cls)
            self._listings = []
            return self
        
        @property
        def listings(self) -> dict[State, list[Listing]]:
            """Return listings grouped by state."""
            states = set(listing.state for listing in self._listings)
            grouped: dict[State, list[Listing]] = {state: [] for state in states}
            for listing in self._listings:
                grouped[listing.state].append(listing)
            return grouped
    
    @property
    def listings(self) -> list[Listing]:
        """
        List of listings created by the seller.
        Grouped by state.
        """
        raise NotImplementedError
    
    @property
    def earnings(self) -> Decimal:
        """Total amount of money earned by the seller on sold listings."""
        raise NotImplementedError
    
    def draft_listing(self) -> Listing:
        """Should overlay Marketplace.draft_listing method"""
        raise NotImplementedError
    
    def clone_listing(self) -> Listing:
        """Should overlay Listing.clone method"""
        raise NotImplementedError


buyer = Buyer(marketplace='marketplace', username='John')
print(buyer.username)