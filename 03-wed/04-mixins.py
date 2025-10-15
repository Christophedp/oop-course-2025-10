"""
A re-implementation of some of the collections.abc infrastructure,
to showcase multiple inheritance in Python.
I will try to implement interfaces as Protocols, rather than ABCs,
since that would be the more modern Python approach, and I don't wish to
reproduce the subclass registration mechanics of collections.abc.

Protocols implement structural typing, as opposed to nominal typing:
- Nominal typing: Explicit subclassing/explicit interface implementation
- Structural typing: Implicit interface implementation
                     (interface shape/types match, no need to mention parent)
- Duck typing: At runtime, things work out.

Mixins:

A mixin is a class containing code meant to be used by other classes,
but it plays no role in the construction of instances and its logic does not
depend on any object data.

If any implementation-dependent logic is involved in the mixin logic,
this is done via abstract methods defined by the mixing and implemented
by classes which inherit from the mixin.

A mixin is like an interface, but with some logic implemented for some methods.
Mixins are the sensible way to use multiple inheritance.

Typical examples of mixins: the collections from collections.abc.

There are 3 key ingredients to OOP:

- data: stored in attributes by constructor body
- shape: provided by attribute/method declarations
- logic: implemented by method bodies

Various degrees of implementation of the ingredients are summarised below:

                 │  attribute  │  constructor   │     method     │   method    │
                 │ declaration │ implementation │ implementation │ declaration │
                 ├─────────────┼────────────────┼────────────────┼─────────────┤
object literals¹ │     yes     │       no       │      no        │     no      │
dataclass¹       │     yes     │      (yes)     │      no        │     no      │
interfaces²      │    (yes)    │       no       │      no        │     yes     │
mixins           │     no      │       no       │     (yes)³     │     yes     │
abstract classes │     yes     │      (yes)³    │     (yes)³     │     yes     │
concrete classes │     yes     │      (yes)³⁴   │      yes       │     yes     │

¹ Object literals in TypeScript, dataclasses with no methods in Python, or typed dicts.
² Interfaces in TypeScript, fully abstract classes/mixins in Python.
³ Implementations marked (yes) mean methods can, but need not, be implemented.
⁴ Concrete classes may have the default constructor, e.g. with builder pattern.

Note: Interfaces implemented by Protocol in Python are structural, like those of
      TypeScript, i.e. it's enough for the static typechecker that you match shapes.
      This is unlike the interfaces of Java, which are nominal,
      i.e. they require you to explicitly implement them.

In this script, I implement simplified versions of the mixins above Sequence,
mimicking the ones from collections.abc, to exemplify the concepts.

"""
from __future__ import annotations
import _collections_abc
from abc import ABC, abstractmethod
from typing import Any, Protocol, Self, overload # the real name of collections.abc

# == 1. Interfaces ==

class Sized(Protocol):
    """Interface for sized objects."""

    def __len__(self) -> int:
        """The size of the object, e.g. the length of a sequence."""

class Iterable[T](Protocol):
    #             ^^^^^^^^^^^ It's a parametrically polymorphic protocol
    #         ^^^ type parameter (aka generic type variable)
    """Interface for iterable objects."""

    def __iter__(self) -> Iterator[T]:
        """An iterator over this object."""

class Iterator[T](Iterable[T], Protocol):
    #                          ^^^^^^^^
    # To enable structural typing, you have to explicitly specify Protocol as a base.
    # This is because you can also define classes which extend Protocols,
    # but are not themselves Protocols (i.e. they are not "interfaces").
    """Interface for iterators."""

    def __next__(self) -> T:
        """
        Returns the next item in the iterator.
        :raises StopIteration: if the iterator has been exhausted.
        """

class Container[T](Protocol):
    """Interface for container objects."""

    def __contains__(self, item: T) -> bool:
        """Whether the item is contained in the object."""

class Collection[T](Sized, Iterable[T], Container[T], Protocol):
    """Interface for collections: size iterable containers"""
    # Does nothing more than merge multiple interfaces together.

class Reversible[T](Iterable[T], Protocol):
    """Interface for reversible iterable objects."""

    def __reversed__(self) -> Iterator[T]:
        """Iterator over the object in reverse."""

class SupportsIndex(Protocol):
    """Interface for objects which can be used as sequence indices."""

    def __index__(self) -> int:
        """Converts this object to an integer index."""

class Sequence[T](Reversible[T], Collection[T], Protocol):
    """Interface for a sequence: a reversible collection with indexed access."""

    # Function overloading: the same function can be called with multiple signatures.
    # Non-trivial examples of function overloading:
    # - Return type depends on parameter signature (the case here).
    # - There are incompatible constraints between parameter types in a each signature.
    
    # At runtime, the implementation is defined last and overwrites the signatures.
    # Python requires a single implementation for overloaded functions
    # (i.e. there is no dynamic dispatch mechanism for overloaded functions)
    # => implementation must accept all possible combinations of arguments,
    #    and it must have a return type compatible with all return types.
    # Signatures are looked at in order, and the first one which matches
    # the given argument types is used. Implementation is not used for type checks. 

    @overload # decorator defining an overloaded signature
    def __getitem__(self, idx: SupportsIndex) -> T: ...
    @overload
    def __getitem__(self, idx: slice) -> Sequence[T]: ...
    def __getitem__(self, idx: SupportsIndex | slice) -> T | Sequence[T]:
        """
        Returns the item at the given index.
        :raises IndexError: if the index is invalid.
        """


my_int_seq: Sequence[int] = [0, 1, 2]
#                           ^^^^^^^^^ a builtin list[int]
#           ^^^^^^^^^^^^^ I defined this, the builtin list[int] doesn't inherit from it
# Structural typing: list[int] matches the interface of Sequence[int]
#                    => assignment is deemed legal by the typechecker.


# Example of overloading with constraints:
# The return type does not depend on the signature chosen,
# but there are constraints between the parameter types in each signature.
# Note: most algebraic operations have this property.
@overload
def compare(lhs: int, rhs: int) -> bool: ...
@overload
def compare(lhs: str, rhs: str) -> bool: ...
def compare(lhs: int | str, rhs: int | str) -> bool:
    raise NotImplementedError()

# An example mixing both features of overloading:
@overload
def add(lhs: int, rhs: int) -> int: ...
@overload
def add(lhs: str, rhs: str) -> str: ...
def add(lhs: int | str, rhs: int | str) -> int | str:
    raise NotImplementedError()


# == 2. Mixins ==

# The Protocol class is an instance of the ABCMeta metaclass,
# so there is no need to specify ABC in the bases of this mixin.
# I have done so for clarity: in general, it might not have ABCMeta already.

class IteratorMixin[T](Iterator[T], ABC):
    # Note: no Protocol here, not structurally typed.
    """Mixin for iterators, providing standard implementation for :meth:`__iter__`."""

    def __iter__(self) -> Iterator[T]:
        return self

    # Even when inheriting from Protocol,
    # @abstractmethod is necessary for runtime checks of method implementation.
    # Static typechecking errors even without @abstractmethod.

    @abstractmethod
    def __next__(self) -> T:
        ...

# IteratorMixin is not a Protocol => no structural typing.
# The iterator of list[int] does not extend IteratorMixin[int]
# => the assignment below raises a Mypy(assignment) error at typechecking
# my_bad_iterator: IteratorMixin[int] = iter([0, 1, 2])

class SequenceMixin[T](Sequence[T]):
    """
    Mixin for sequence, providing default implementations for:
    - :meth:`__iter__`
    - :meth:`__contains__`
    - :meth:`__reversed__`

    It has fewer methods than the real collections.abc.Sequence,
    which also provides :meth:`index` and :meth:`count`.

    """

    def __iter__(self) -> Iterator[T]:
        # I will use a generator function to implement this,
        # and because of structural typing, the resulting Python builtin iterator
        # will be compatible with my user-defined Iterator[T] protocol.
        for idx in range(len(self)):
            yield self[idx]

    def __contains__(self, item: T) -> bool:
        for it in self:
            if it == item:
                return True
        return False
    
    def __reversed__(self) -> Iterator[T]:
        for idx in reversed(range(len(self))):
            yield self[idx]

    @abstractmethod
    def __len__(self) -> int:
        ...

    @overload # decorator defining an overloaded signature
    def __getitem__(self, idx: SupportsIndex) -> T: ...
    @overload
    def __getitem__(self, idx: slice) -> Sequence[T]: ...
    @abstractmethod # the abstractmethod decorator goes on the implementation
    def __getitem__(self, idx: SupportsIndex | slice) -> T | Sequence[T]:
        ...

# == 3. Example of a Concrete Sequence ==

class ContiguousRange(SequenceMixin[int]):
    """An integer range with step 1."""

    _start: int
    _end: int

    def __new__(cls, start: int, end: int) -> Self:
        if end < start:
            raise IndexError("Range must be increasing.")
        # No need to call SequenceMixin.__new__, mixins don't define constructor logic.
        self = object.__new__(cls) 
        self._start = start
        self._end = end
        return self

    @property
    def start(self) -> int:
        """Start of the range, inclusive."""
        return self._start
    
    @property
    def end(self) -> int:
        """End of the range, exclusive."""
        return self._end
    
    # Implement the abstract methods __len__ and __getitem__
    # => get the other Sequence methods for free from mixin.
    # (In this example, they're inefficient, but not the point.)
 
    def __len__(self) -> int:
        return self.end-self.start

    @overload
    def __getitem__(self, idx: SupportsIndex) -> int: ...
    @overload
    def __getitem__(self, idx: slice) -> Sequence[int]: ...
    # Design point: if you're not sure what you want to return,
    # it's always good to use a more general return type.
    # You can always make it more specific in future releases.
    def __getitem__(self, idx: SupportsIndex | slice) -> int | Sequence[int]:
        # 1. Discriminate between the call signatures:
        if isinstance(idx, slice):
            # Signature 2: (slice) -> Sequence[int]
            start = self.start            
            return [start+i for i in idx.indices(len(self))]
        else:
            # Signature 1: (SupportsIdx) -> int
            idx = int(idx)
            value = self.start + idx
            if not self.start <= value < self.end:
                raise IndexError(f"Invalid index {idx} in range.")
            return value
