"""Implementation of a bag data structure."""
from __future__ import annotations
from collections.abc import Hashable, Iterable
#    ^^^^^^^^^^^^^^^ the standard library with all collection interfaces
from typing import Any, Self
#    ^^^^^^ the standard library with all other type stuff in it

# Polymorphism = same value seen under different types

# Examples:
# - inheritance (subclasses)
# - function overloading (multiple signatures)
# - parametric polymorphism (generic type parameters)

# As far as the assignment will be concerned,
# a generic reusable data structure is:
# - data structure: something which stores data with logic
# - generic: the contents of the data structure are not program-specific
# - reusable: the logic of the data structure is not program-specific

class Bag[Item: Hashable]:
    #         ^^^^^^^^^^ generic type bound (Item must be subtype of Hashable)
    #     ^^^^ generic type parameter (parametric polymorphism)
    # Note: static typechecking of Hashable is currently a little sketchy.
    """
    A generic reusable collection of items,
    without order (like a set) but with repetition.
    """

    # Data:

    _counts: dict[Item, int] # item-count dictionary
    #             ^^^^ Item is a subtype of Hashable, so legit to use as key type.

    # Constructor:

    def __new__(cls, items: Iterable[Item] = ()) -> Self:
        #                   ^^^^^^^^^^^^^^ minimum interface required by constr'r logic
        #       ^^^ concrete class of the instance being constructed
        #           which could be Bag, but could be a subclass of Bag.
        # Constructor return type should always be Self:
        # using Self signals to typecheckers that return type is instance of cls.
        
        # 1. create a blank instance of class cls
        self = object.__new__(cls) 
        
        # 2. initialise the instance according to Bag logic
        self._counts = {}
        for item in items:
            # SRP: it is the responsibility of the constructor to
            # initialise internal data structures, but not to perform other ops.
            # Responsibility for addition is delegated to the method actually
            # responsible for it, i.e. the Bag.add method.
            self.add(item)

        # 3. return the instance just created and initialised
        # (Any subclass constructor will then initialise further.)
        return self

    # Logic:

    def add(self, item: Item) -> None:
        """Method responsible for adding items to the bag."""
        counts = self._counts
        if item in counts:
            counts[item] += 1
        else:
            counts[item] = 1


class SortedBag[Item](Bag[Item]):
    """
    A subclass of bag where items are kept sorted.
    """

    def __new__(cls) -> Self: # Self means return type is instance of cls.
        # 1. create an instance of class cls
        #    and I initialise it according to by the Bag class logic.
        self = Bag.__new__(cls)
        # The typechecker knows that cls passed to Bag.__new__
        # is a subclass of SortedBag (because it was passed to SortedBag.__new__)
        # => From the Self return type of Bag.__new__ it infers that
        #    the returned object (and hence, self) is an instance of SortedBag.

        # 2. further initialise the instance according to SortedBag logic
        ... # whatever it is that I would do here
        
        # 3. return the instance just created and initialised
        # (Any subclass constructor will then initialise further.)
        return self
        # Had I annotated Bag.__new__ as returning Bag[Item],
        # I would have gotten the following error here:
        # Incompatible return value type (got "Bag[Item]", expected "SortedBag[Item]")
        # This is because the type-checker would have lost information about the
        # connection between the cls argument to Bag.__new__ and its return type.

# By default, custom classes are hashable (because equality is identity).
# If you override __eq__ without defining __hash__, the result is unhashable.
# Most common example: mutable collections (such as Bag).

bag = Bag(["apple", "orange", "apple"])
# Typechecker knows a list[str] was passed to items arg of Bag.__new__
# => typechecker infers that bag is Bag[str]
