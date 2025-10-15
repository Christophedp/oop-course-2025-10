from __future__ import annotations

from typing import Tuple, TYPE_CHECKING
from decimal import Decimal

from .utils.stacks import WithdrawableStack

if TYPE_CHECKING:
    from .users import Buyer

# Bid is a tuple of (Buyer, price)
Bid = Tuple["Buyer", Decimal]


class BidStack:

    _stack: WithdrawableStack[Bid]

    def __new__(cls) -> BidStack:
        self = super().__new__(cls)
        self._stack = WithdrawableStack()
        return self

    ...

