"""
Discussion of class objects:

- class methods (e.g. utility constructors)
- static methods (e.g. scoped utility functions)
- class variables (e.g. as used by the flyweight pattern)
- metaclasses (not discussed in class, see extra/metaclasses folder for examples)

"""
from __future__ import annotations
import gc
from math import gcd
from multiprocessing import Value
from typing import Any, ClassVar, Self, final, overload
from weakref import WeakValueDictionary

@final # Frac cannot be subclassed.
class Frac:
    """
    Immutable fractions.

    Implement the flyweight pattern (aka hashconsing):
    immutable objects are reused / cached for memory efficiency.
    More generally, objects share parts of their state.
    Note: you cannot implement the flyweight pattern using __init__!
    
    """

    type __InstanceKey = tuple[int, int]
    """Type alias for normalised (num, den) pairs used to identify Frac instances."""

    # __instances: ClassVar[dict[__InstanceKey, Frac]] = {}
    # #            ^^^^^^^^ an attribute stored in the __dict__ of class object Frac.
    # """Global (i.e. class-level) dictionary of live instances of Frac."""

    # Using a dictionary is a memory leak:
    # Values of a dictionary have strong references to them
    # => no garbage collection for any Frac instance ever.
    # Solution: use a WeakValueDictionary, holding weak references to values
    # Weak reference: can be used as long as object is live,
    #                 but doesn't prevent garbage collection. 

    __instances: ClassVar[WeakValueDictionary[__InstanceKey, Frac]] = WeakValueDictionary()
    #            ^^^^^^^^ an attribute stored in the __dict__ of class object Frac.
    """Global (i.e. class-level) weak value dictionary of live instances of Frac."""

    # Static methods = functions scoped into class objects.
    # They can be used to implement alternative constructors.
    # If the alternative constructors are meant to work for subclasses,
    # then (1) class methods can be used, but (2) constructors for subclasses
    # must be designed to have compatible signatures (see Liskov substitution principle)

    @staticmethod
    def from_float(x: float, /, ndigits: int = 4) -> Frac:
        """Utility constructor from floats with fixed number of decimal digits."""
        # I made 'x' positional only because the name doesn't have much significance
        # and I might wish to change it in the future without breaking codebases. 
        if ndigits < 0:
            raise ValueError("Number of digits must be non-negative")
        den = 10**ndigits
        return Frac(round(x*den), den) # not great: not compatible with Frac subclass
    
    @staticmethod
    def from_str(s: str, /) -> Frac:
        """Utility constructor from string representations of fractions."""
        num_division_syms = s.count("/")
        if num_division_syms == 0:
            return Frac(int(s))
        if num_division_syms > 1:
            raise ValueError(f"String is not a fraction repr: {s!r}")
        # num_s, den_s = s.split("/")
        # return Frac(int(num_s), int(den_s))
        num, den = map(int, s.split("/")) # a more functional way to write it
        return Frac(num, den)
        # return Frac(*map(int, s.split("/"))) # Pushing it a bit too far
        
    # The other common use of static methods (and not class methods) is
    # class-specific utility functions (incl protected/private ones).
    
    @staticmethod
    def normalise(num: int, den: int) -> tuple[int, int]:
        """Returns normalised/validated numerator and denominator for a fraction."""
        if den == 0:
            raise ValueError("Denominator cannot be zero")
        if den < 0:
            num, den = -num, -den # in 3.13+ the swap instruction works for 2-3 swaps
        g = gcd(num, den)
        return num // g,  den // g

    __num: int
    __den: int

    __slots__ = ("__weakref__", "__num", "__den")
    # When using slots, no __dict__ and no weak references supported by default.
    # If you want weak references, include __weakref__ in the slots.

    # Frac size is 32B + size of the num and den (~88B for small fractions).

    # # A horror you don't want to approach...
    # @overload
    # def __new__(cls, num: int, den: int, /) -> Self: ...
    # @overload
    # def __new__(cls, x: float, /, *, ndigits: int = 1) -> Self: ...

    def __new__(cls, num: int, den: int = 1) -> Self:
        """Create a new Frac instance and reduce it."""
        # Typical implementation of the flyweight pattern.
        # 1. Create a key uniquely identifying instances:
        num, den = Frac.normalise(num, den)
        # 2. Check if an instance by that key already exists:
        self = Frac.__instances.get((num, den))
        if self is None:
            # 3. If not instance exists yet, create it and store it:
            self = super().__new__(cls)
            self.__num = num
            self.__den = den
            Frac.__instances[(num, den)] = self
        return self
        # Before marking Frac as final, I got the following error:
        # Incompatible return value type (got "Frac", expected "Self")
        # Self means that the returned instance is an instance of 'cls'
        # But caching means that it's an instance of whatever subclass created it first.
        # => It is hard to reconcile the flyweight pattern with subclasses
        # => The simplest way to handle this is to mark Frac as final (no subclasses).
        # Typecheckers know that Self is Frac when Frac is market as final.

    @property
    def num(self) -> int:
        """The numerator."""
        return self.__num
    
    @property
    def den(self) -> int:
        """The denominator."""
        return self.__den
    
    def __str__(self) -> str:
        """Implements conversion to str by the builtin str constructor."""
        return f"{self.num}/{self.den}"
    
    def __repr__(self) -> str:
        """Implements conversion to repr by the builtin repr constructor."""
        return f"Frac({self.num}, {self.den})"
    
    def __float__(self) -> float:
        """Implements conversion to float by the builtin float constructor."""
        return self.num/self.den
    
    # ... implement the obvious operations ...

# Before creating a utility constructor in Frac, this was my first stab at a solution:
# def frac_from_float(x: float, ndigits: int = 4) -> Frac:
#     if ndigits < 0:
#         raise ValueError("Number of digits must be non-negative")
#     den = 10**ndigits
#     return Frac(round(x*den), den)

i = Frac(10)    # i = 10/1
y = Frac(4, -6) # y = -2/3  

x_float = 1/7
x_frac = Frac.from_float(x_float)
print(f"{x_float = !s}") # 0.14285714285714285
print(f"{x_frac = !s}")  # 1429/10000
print(f"{Frac.from_str("1/7") = !s}") # 1/7
print(f"{Frac.from_str("4/-6") = !s}") # -2/3

f = Frac.from_float(1/7) # static method = function scoped into Frac
# For flyweight, f is x_frac, both 1/7.

print(f"{(Frac.from_str("2/3") == Frac(2, 3)) = }") # True
print(f"{(Frac.from_str("2/3") is Frac(2, 3)) = }") # True
# Fun part about the flyweight pattern: equal objects are actually identical
# => no need to implement __eq__ or re-implement __hash__ (default ones work)!

# print(f"{Frac.__dict__ = }") # {..., "_Frac__instances": {}, ...}
assert "_Frac__instances" in Frac.__dict__ # proof that __instances is a class attr.

print(f"{gc.collect() = }") # force garbage collection, for demonstration purposes.
# At this point, 3 live Frac instances: i, y, x_frac (same as f)
print(f"Before deleting y: {len(Frac._Frac__instances) = }") # type: ignore[attr-defined]
del y # remove y from namespace, removing the only strong reference to the object

print(f"{gc.collect() = }") # force garbage collection, for demonstration purposes.
# At this point, 2 live Frac instances
print(f"AFter deleting y: {len(Frac._Frac__instances) = }") # type: ignore[attr-defined]
