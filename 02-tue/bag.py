"""Implementation of a bag data structure."""
from __future__ import annotations
from collections.abc import Hashable, Iterable, Iterator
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

    # Invariant on _counts: values must be positive (at count 0, remove from dict)

    _counts: dict[Item, int] # item-count dictionary
    #             ^^^^ Item is a subtype of Hashable, so legit to use as key type.

    # Defining __slots__ (any Iterable[str] works) instructs the runtime to
    # 1. Not create an instance __dict__ for instances of this class
    # 2. Provide access only to the attributes named in __slots__

    __slots__ = ("_counts", ) # tuple with 1 element
    #             ^^^^^^^ only 1 attribute, named '_counts'.

    # Constructor:

    def __new__(cls, items: Iterable[Item] = ()) -> Self:
        #                   ^^^^^^^^^^^^^^ min interface required by constructor logic
        #       ^^^ concrete class of the instance being constructed
        #           which could be Bag, but could be a subclass of Bag.
        # Constructor return type should always be Self:
        # using Self signals to typecheckers that return type is instance of cls.
        
        # 1. create a blank instance of class cls
        self = object.__new__(cls) 
        
        # 2. initialise the instance according to Bag logic
        self._counts = {}
        self.update(items)

        # 3. return the instance just created and initialised
        # (Any subclass constructor will then initialise further.)
        return self

    # Data Structure Logic:

    def add(self, item: Item, count: int = 1) -> None:
        #                   ^^^^^^^^^^^^^^^^
        # Default value selected to make this change backward compatible.
        """Adds an items to the bag."""
        # Validate before any mutation:
        if count < 0:
            raise ValueError("Item count cannot be negative.")
        # Delegate counting responsibility to the count method:
        new_count = self.count(item) + count
        if new_count > 0:
            self._counts[item] = new_count
        # Original code, for reference:
        # counts = self._counts
        # if item in counts:
        #     counts[item] += 1
        # else:
        #     counts[item] = 1

    def update(self, items: Iterable[Item]) -> None:
        """Adds multiple items to the bag."""
        if isinstance(items, Bag):
            # Special case, bag copy constructor
            for item, count in items._counts.items():
                self.add(item, count)
        else:
            # General case, arbitrary iterable
            for item in items:
                # SRP: it is the responsibility of the constructor to
                # initialise internal data structures, but not to perform other ops.
                # Responsibility for addition is delegated to the method actually
                # responsible for it, i.e. the Bag.add method.
                self.add(item)

    def count(self, item: Item) -> int:
        """Counts the number of copies of an item in the bag."""
        return self._counts.get(item, 0)
        #    default value if missing ^

    def remove(self, item: Item) -> None:
        """Removes an item from the bag."""
        item_count = self.count(item)
        if item_count == 0:
            raise KeyError("Item not in bag.")
        if item_count == 1:
            del self._counts[item] # deletes the item-count pair from dictionary
        else:
            self._counts[item] = item_count-1

    def __iter__(self) -> Iterator[Item]:
        """Dunder method implementing support for iteration."""
        # This is implemented as a generator function,
        # the standard way to implement iterators in Python (and modern OOP langs).
        # It's an ordinary function, with additional structure which allows
        # control flow to be stopped at certain "yielding" points,
        # where control is returned to the caller, and the function can be resumed
        # later starting from the next instruction.
        # In Python, automatically defined by using the keyword 'yield' somewhere.
        for item, count in self._counts.items():
            #                          ^^^^^^^^ view on key-value pairs in dictionary
            for _ in range(count): # do the body count times
                #    ^^^^^ creates an iterable over an integer range
                # _ is the conventional name for unused variables.
                #   (not a special keyword, but typecheckers treat it specially.)
                yield item # -> control flow is returned to the caller (with the value)
                # <- control flow resumes from here once returned from the caller

    def __contains__(self, item: Item) -> bool:
        """Dunder method implementing support for the 'in' operator."""
        # Thanks to the invariant I enforce, containment check is easy:
        return item in self._counts
    
    def __len__(self) -> int:
        """Dunder method implementing support for the 'len' builtin function."""
        return sum(self._counts.values())
        #                      ^^^^^^^^^ view on the values in a dictionary (no keys)
        #      ^^^ builtin function accumulating the + operator to an iterable,
        #          starting with the value 0 by default.

    def __eq__(self, other: Any) -> bool:
        """Dunder method implement support for the == equality comparison operator."""
        if not isinstance(other, Bag):
            return NotImplemented # flag value for unknown comparisons
        # 1. If unique items differ, bags are different:
        items = set(self._counts)
        if items != set(other._counts): # set: unordered, without repetition
            return False
        # 2. Check that individual counts match:
        for item in items:
            if self.count(item) != other.count(item):
                return False
        return True

class SortedBag[Item](Bag[Item]):
    """
    A subclass of bag where items are kept sorted.
    """

    __slots__ = ()
    # No new slots, but prevents creation of __dict__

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

bag.add("banana")
print(f"{bag.count('apple') = }") # bag.count('apple') = 2
bag.remove("orange")
print(f"{'orange' in bag}") # False
#                 ^^ binary operator for containment
print(f"{len(bag) = }") # 3
#        ^^^ builtin function for collection size

for fruit in bag:
    print(fruit)
# apple
# apple
# banana

for idx, fruit in enumerate(bag):
    #             ^^^^^^^^^ takes an iterable, returns an iterable of (idx,item) pairs.
    print(f"Fruit #{idx}: {fruit}")
# Fruit #0: apple
# Fruit #1: apple
# Fruit #2: banana

print(f"{list(bag) = }") # list(bag) = ['apple', 'apple', 'banana']
#        ^^^^ list constructor accepts an interable

def my_enumerate[T](iterable: Iterable[T]) -> Iterable[tuple[int, T]]:
    # Implementation of 'enumerate' as a generator function for educational purposes.
    idx = 0
    for item in iterable:
        yield idx, item
        idx += 1

bag_copy = Bag(bag) # copy construction
assert bag_copy == bag, "Bag copy should be equal to original."
# Assert statement: raises AssertionError if condition evaluates to False
# Assertions are used in debug code to enforce invariants or conditions during dev
# Running code with python -O removes the statements from compiled bytecode,
# so they have zero cost in production/release code.
# See https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement

try:
    print(bag_copy.__dict__)
except AttributeError as e:
    # Using __slots__ prevented creation of __dict__ on Bag instances 👍
    print(f"As expected, AttributeError: {e}")
    # As expected, AttributeError:
    # 'Bag' object has no attribute '__dict__'

try:
    bag_copy.description = "A bag fruit." # type: ignore[attr-defined]
except AttributeError as e:
    # Using __slots__ prevents setting attributes other than _counts on Bag instances 👍
    print(f"As expected, AttributeError: {e}")
    # As expected, AttributeError:
    # 'Bag' object has no attribute 'description' and no __dict__ for setting new attributes
