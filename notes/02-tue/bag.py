"""Bag DS"""
from __future__ import annotations
from typing import Self
from collections.abc import Hashable, Iterable # Do not import from typing module, will be deprecated.


# Mutable collections must have different hashes!! 
# Even when they "are equal".
# For lists, equality have been re-implented to be value based, not "id based".
# Hash was not re-implemented, therefore lists are unhashable.

# Python does not copy. We just pass references around.
# Remember, there are no values - just objects on the heap and references to them.

# Generator is a function that keeps state.
# This is the standard way to implement iterators in Python.

# Throw-away variable name: _. This will prevent type checking.

# Assert statements can be ignored by compiler in production.
# This is done in -O mode, i.e python -O file.py.
# They can be put anywhere! Super useful for debugging.
# Not to validate user data.

# __slots__ are the right choice for most classes.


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
        # Delegate counting responsibility to count method.
        self._counts[item] = self.count(item) + 1
        # if item in counts:
            # counts[item] += 1
        # else:
            # counts[item] = 1

    def count(self, item: Item) -> int:
        """
        Count occurrences of item in bag.
        """
        return self._counts.get(item, 0)
    
    def remove(self, item: Item) -> None:
        """
        Remove one occurrence of item from bag.
        Raise ValueError if item not in bag.
        """
        item_count = self.count(item)
        if item_count == 0:
            raise ValueError(f"Item not in bag: {item}")
        
        if item_count == 1:
            del self._counts[item]
        else:
            self._counts[item] = item_count - 1


class SortedBag[Item](Bag[Item]):
    """
    Bag that maintains element order.
    """

    def __new__(cls) -> SortedBag[Item]:
        self = Bag.__new__(cls)

        return self


bag = Bag(["a", "b", "a"])

bag_copy = Bag(bag) # This can be done for collections.
                    # Can be a nice way to ensure efficient copying.
                    # But include this info in the docstring
                    # MOST LIKELY NOT FOR ASSIGNMENT

