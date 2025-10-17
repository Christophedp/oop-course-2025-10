from __future__ import annotations

from typing import TYPE_CHECKING
from decimal import Decimal

from .utils.stacks import WithdrawableStack

if TYPE_CHECKING:
    from .users import Buyer

# Bid is a tuple of (Buyer, price)
Bid = tuple["Buyer", Decimal]   # TODO: Ask Stefano!


class BidStack:
    """
    Keeps track of current bids.
    Onlythe current highest bid is visible to buyers.
    Bids must be higher than current highest bid.
    A buyer can only have one active bid at a time.
    A buyer can withdraw their bid.
    """

    _stack: WithdrawableStack[Bid]
    _user_bids: dict[Buyer, Bid]

    def __new__(cls) -> BidStack:
        self = super().__new__(cls)
        self._stack = WithdrawableStack()
        self._user_bids = {}
        return self

    def place(self, bid: Bid) -> None:
        """Place a new bid."""
        # Validate
        # We want to be able to check if the current user has a bid.
        # If yes, we want to remove it first.
        buyer, price = bid

        # Remove the existing bid if needed
        self.withdraw(buyer)
        # Validate price
        top = self.top()
        if top and price <= top[1]:
            raise ValueError(f"Bid too low: {price} <= {top[1]}")

        # Push to stack
        self._stack.push(bid)
        self._user_bids[buyer] = bid

    def withdraw(self, buyer: Buyer) -> None:
        """Withdraw a bid."""
        bid = self._user_bids.get(buyer)
        if not bid:
            return
        
        self._stack.remove(bid)
        del self._user_bids[buyer]

    def top(self) -> Bid | None:
        """Get the current highest bid."""
        if not self._stack:
            return None
        return self._stack.peek()

    def __bool__(self) -> bool:
        """Check if there are any bids."""
        return bool(self._stack)
    
    def __len__(self) -> int:
        """Get the number of bids."""
        return len(self._stack)

    

if __name__ == "__main__":
    bid_stack = BidStack()
    print(f'{bool(bid_stack) = }')
    bid_stack.place(("Alice", Decimal("10.00")))
    bid_stack.place(("Bob", Decimal("15.00")))
    print(f"{bid_stack.top() = }")
    print(f'{len(bid_stack) = }')
    print(f'{bool(bid_stack) = }')
    print(f'{bid_stack._stack = }')
    bid_stack.place(("Alice", Decimal("16.00")))
    print(f"{bid_stack.top() = }")
    print(f'{bid_stack._stack = }')
    bid_stack.withdraw("Alice")
    print(f"{bid_stack.top() = }")
    print(f'{bid_stack._stack = }')




