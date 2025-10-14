"""Bag DS"""
from __future__ import annotations
from typing import Self
from collections.abc import Hashable, Iterable # Do not import from typing module, will be deprecated.


# Mutable collections must have different hashes!! 
# Even when they "are equal".
# For lists, equality have been re-implented to be value based, not "id based".
# Hash was not re-implemented, therefore lists are unhashable.


class Bag[Item: Hashable]:
    # Generic type Item, i.e. parametric polymorphism.
    # We can call this with multiple types.

    # Once we added Hashable: Item must be subtype of Hashable, so not fully generic anymore.
    """
    Unordered collection of elements that may contain duplicates.
    = Contract
    """

    _counts: dict[Item, int]
    # Item works, because we forced Item to be Hashable.

    # Constructor
    # def __new__(cls) -> Bag[Item]: # Better return type is Self! Because of inheritance
        # "cls" is the concrete class of the instance being constructed.
        # Can also be subclass.
    # USE THE LEAST INTERFACE YOU NEED
    # This is Iterable: minimum requirement
    def __new__(cls, items: Iterable[Item] = ()) -> Self:
        self = object.__new__(cls)  # Call superclass constructor
        
        # This is fine, constructor can initialise DS.
        self._counts = {}
        for item in items:
            # SRP! Use the add method, do not add in a different way/duplicate.
            self.add(item)

        return self
    
    def add(self, item: Item) -> None:
        """
        Add item to bag.
        """
        counts = self._counts
        if item in counts:
            counts[item] += 1
        else:
            counts[item] = 1
    

class SortedBag[Item](Bag[Item]):
    """
    Bag that maintains element order.
    """

    def __new__(cls) -> SortedBag[Item]:
        self = Bag.__new__(cls)

        return self


bag = Bag(["a", "b", "a"])