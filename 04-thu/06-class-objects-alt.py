"""
Alternative Frac example, with subclass support in alternative constructors.
"""
from __future__ import annotations
from math import gcd
from multiprocessing import Value
from typing import Any, Self, overload

# A brief clarification on Python function calls:
# - position-only arguments
# - position/name arguments
# - variadic positional arguments
# - name-only arguments
# - variadic named arguments

# def foo(
#         pos_only_0: Any,
#         pos_only_1: Any,
#         /,
#         pos_or_name_0: Any,
#         pos_or_name_1: Any,
#         *, # explict separator if *args is not used
#         # *args: Any, # in this case the * separator is implicit.
#         name_only_0: Any,
#         name_only_1: Any,
#         **kwargs: Any
# ) -> Any:
#     ...

# foo(
#     1, # pos_only_0, cannot be passed by name
#     2, # pos_only_1, cannot be passed by name
#     3, # pos_or_name_0, could also be passed as pos_or_name_0=3
#     pos_or_name_1=4,
#     name_only_0 = "hello",
#     name_only_1 = "goodbye",
#     fruits_involved = "no fruits found" # kwargs = {"fruits_involved": "..."}  
# )


class Frac:
    """Immutable fractions."""

    # Class methods can be used to implement subclass-aware methods on the class object.
    # In particular, they can be used to implement subclass-aware utility constructors,
    # as long as the __new__ method for subclasses is designed to have a signature
    # compatible with that of the parent class (see Liskov substitution principle).

    # There is a lot of debate as to whether constructors should respect the
    # Liskov substitution principle, and it leads to all sorts of:
    # (1) flame wars
    # (2) typecheckers going wild on you
    #
    # Case in point: mypy/pylance presumes that because cls is a subclass of Frac,
    #                the cls constructor will be cls.__new__(int, int)
    #                but they won't raise error if a subclass changes the constructor
    #                signature (because too many people would get mad at them).

    @classmethod
    def from_float(cls, x: float, /, ndigits: int = 4) -> Self:
        """Utility constructor from floats with fixed number of decimal digits."""
        # I made 'x' positional only because the name doesn't have much significance
        # and I might wish to change it in the future without breaking codebases. 
        if ndigits < 0:
            raise ValueError("Number of digits must be non-negative")
        den = 10**ndigits
        return cls(round(x*den), den)
    
    @classmethod
    def from_str(cls, s: str, /) -> Self:
        """Utility constructor from string representations of fractions."""
        num_division_syms = s.count("/")
        if num_division_syms == 0:
            return cls(int(s))
        if num_division_syms > 1:
            raise ValueError(f"String is not a fraction repr: {s!r}")
        num, den = map(int, s.split("/"))
        return cls(num, den)
        
    __num: int
    __den: int

    def __new__(cls, num: int, den: int = 1) -> Self:
        """Create a new Frac instance and reduce it."""
        self = super().__new__(cls)
        if den == 0:
            raise ValueError("Denominator cannot be zero")
        if den < 0:
            num, den = -num, -den # in 3.13+ the swap instruction works for 2-3 swaps
        g = gcd(num, den)
        self.__num = num // g
        self.__den = den // g
        return self
    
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
        # Note: Representation is now subclass compatible,
        #       relying on the fact that subclass constructor has same signature.
        return f"{type(self).__name__}({self.num}, {self.den})"
    
    def __float__(self) -> float:
        """Implements conversion to float by the builtin float constructor."""
        return self.num/self.den
    
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Frac):
            return NotImplemented
        return self.num == other.num and self.den == other.den
    
    # I intentionally implement __hash__ wrong, to demonstrate how tricky it can be
    # to correctly use inheritance when hashable objects and non-trivial equality
    # checks are involved (extreme case: flyweight objects, see other version).

    def __hash__(self) -> int:
        return hash((self.num, self.den)) # this will have an interesting side effect.
    
    # ... implement the obvious operations ...

class Int(Frac):

    # The LSP-compatible way to make a subclass constructor:
    # have a compatible signature and handle the undesired cases in some documented way.
    # With this constructor, Frac.from_float could have been implemented as a
    # classmethod, with the result that Int.from_float(1.3) would be Int(1).
    def __new__(cls, num: int, den: int = 1) -> Self:
        """
        Creates an integral fraction.
        Note: If a denominator is specified, the fraction is rounded to an integer.
        """
        num = round(num/den)
        den = 1
        return super().__new__(cls, num)
    
    def __int__(self) -> int:
        return self.num

    def __floordiv__(self, other: Int) -> Int:
        return Int(int(self)//int(other))
    
    def __mod__(self, other: Int) -> Int:
        return Int(int(self)%int(other))

f = Frac.from_float(4/3) # f: Frac
i = Int.from_float(4/3) # i: Int, because return of from_float is Self, not Frac

print(f"{Frac.from_float(4/3) = }")
# Frac.from_float(4/3) = Frac(13333, 10000)

print(f"{Int.from_float(4/3) = }")
# Int.from_float(4/3) = Int(1, 1)

print(f"{(Int.from_float(4/3) == Frac(1)) = }")
# __eq__ is defined on Frac, but automatically works with subclass instances.
# (Int.from_float(4/3) == Frac(1)) = True

# Because we implemented custom equality, and custom hashing to go with it,
# there are some irritating side effect (although not incorrect, per se):

frac_set: dict[Frac, str] = {Int(3): "red"}
frac_set[Frac(3, 1)] = "blue"
print(f"{frac_set[Int(3)] = }") # frac_set[Int(3)] = 'blue' 😭
