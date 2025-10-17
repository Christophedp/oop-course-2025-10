
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Self
from .utils.stacks import WithdrawableStack
if TYPE_CHECKING:
    from .users import Buyer

# Bids are an example of immutable structured low-level data
# => can use frozen+slotted datastructs for them

@dataclass(frozen=True, slots=True)
class Bid:
    buyer: Buyer
    value: Decimal

# A BidStack can be implemented using a WithdrawableStack[Bid],
# but it is not a withdrawable stack of bids:
# the logic of its operations is different, e.g.
# - popping is not a legitimate operation
# - pushing has additional logic to it
# If we abide by the Liskov substitution principle,
# BidStack is not a subclass of WithdrawableStack[Bid]:

# == Composition over Inheritance ==
# This is an example of "composition over inheritance":
# the WithdrawableStack[Bid] class is "composed into" the BidStack class
# to provide functionality, but it is not "inherited from".

class BidStack:
    """The bid stack for a single active listing."""
    
    __bid_stack: WithdrawableStack[Bid]
    __buyer_bids: dict[Buyer, Bid]

    def __new__(cls) -> Self:
        self = object.__new__(cls)
        self.__bid_stack = WithdrawableStack()
        self.__buyer_bids = {}
        return self
    
    @property
    def top_bid(self) -> Bid:
        return self.__bid_stack.peek()

    def place(self, bid: Bid) -> bool:
        stack, buyer_bids = self.__bid_stack, self.__buyer_bids
        if not self:
            stack.push(bid)
            buyer_bids[bid.buyer] = bid
            return True
        top_bid = self.top_bid
        if bid.value <= top_bid.value:
            return False
        stack.push(bid)
        if bid.buyer in buyer_bids:
            # Remove previous bid if buyer already has one on this bid stack:
            stack.remove(buyer_bids[bid.buyer])
        buyer_bids[bid.buyer] = bid
        return True
    
    def withdraw(self, buyer: Buyer) -> Bid | None:
        buyer_bids = self.__buyer_bids
        if buyer not in buyer_bids:
            return None
        bid = self.__buyer_bids[buyer]
        del self.__buyer_bids[buyer]
        self.__bid_stack.remove(bid)
        return bid

    def __len__(self) -> int:
        return len(self.__bid_stack)
    

