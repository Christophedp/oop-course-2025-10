"""
A script with several basic examples of classes and objects.
"""
# Module docstring (describes the whole file).

# Python strings are single/double quoted, no difference
from collections.abc import Iterable
from math import gcd


a_string = "Hello"
another_string = 'Hello'
print(a_string == another_string) # True

# f-strings can be used to interpolate values:
x = 10
val_of_x = f"x = {x}"
print(val_of_x) # x = 10
# There are some useful shortcuts for debugging:
again_val_of_x = f"{x = }"
print(again_val_of_x) # x = 10

# Classes = data + logic
class Counter:
    """
    A simple counter, with non-increasing, non-negative value.
    """ # docstring (triple-quoted)

    # 1. Data (attributes)
    __value: int # private attribute + type annotation
    """The internal value of the counter.""" # attribute docstring

    # == Visibility modifiers in Python ==
    # 
    # - private attributes start by double underscore
    # - protected attributes start by single underscore
    # - public attributes don't start by underscore 

    # Private attributes/methods are for internal use only.
    # They are private to the class, and if you modify them,
    # you're not guaranteed that things will work.
    # They are name-mangled: name is changed (deterministically)
    # to avoid conflicts with attributes in subclasses.
    # __value (inside Counter) --> _Counter__value (outside Counter)

    # Protected attributes/methods are for internal use.
    # They are visible to subclasses, but if you modify them,
    # you're not guaranteed that things will work.
    # Not part of the public facing interface (API),
    # and you should only touch them if you are a developer.

    # Public attributes/method are for general use. 
    # There is a contract between the developers and the users:
    # It must be possible to use public attributes/methods
    # without breaking the logic of a class. 

    # 2. Construction Logic

    def __init__(self, init_value: int) -> None:
        #                                  ^^^^ nothing is returned
        #        ^^^^ Python passes a blank instance of Counter as 'self'
        """Initialiser for the Counter class (not a constructor, see later)."""
        # Validating initialiser arguments:
        if init_value < 0:
            raise ValueError(
                f"Init counter value cannot be negative, found {init_value = }."
            )
        # Setting attribute values:
        self.__value = init_value # assigns init_value to the attribute __value

    # 2. Other Logic

    @property 
    # property decorator: makes it possible to
    # access the value as an attribute instead of a method. 
    # i.e. counter.value instead of counter.value()
    #             ^^^^^^ property call     ^^^^^^^^ method call
    # You an put any logic you want inside the body of the property method.
    # Technically, this is the property getter (and you have setters/deleters).
    def value(self) -> int:
        """A property, giving read-only access to the counter value."""
        return self.__value

    def decrement(self) -> None:
        #                  ^^^^ does not
        """A method, implementing some logic (mutating example)."""
        # Validation (always validate before any mutation):
        if self.__value == 0:
            raise ValueError("Cannot decrement counter any further.")
        
        # Mutation:
        self.__value -= 1

    def is_at_least(self, min_value: int = 0) -> bool:
        #                                ^^^ default value for argument 'min+value'
        """A method, implementing some logic (non-mutating example). """
        return self.__value >= min_value

counter = Counter(5)
# 1. Python creates a blank instance of Counter (call it 'instance')
# 2. Python calls instance.__init__(5)
#                 ^^^^^^^^^^^^^^^^^^^^ same as Counter.__init__(instance, 5)
# 3. Python assigns instance to the name 'counter' in scope

counter.decrement() # method call, no arguments
#^^^^^^ 'self' in decrement is set to the counter object

print(f"{counter.value = }") # property access, prints counter.value = 4
#            ^^^^^^ called as if 'value' was an attribute

print(f"{counter._Counter__value = }") # type: ignore[attr-defined]
#                ^^^^^^^^^^^^^^^ public-facing name of Counter.__value
# (The process is called "name-mangling".)
# Prints counter._Counter__value = 4
# Mypy complains because it's a private attribute access

# Note: I will occasionally use the Ellipsis ... when writing code.
# It is common to use it to fill the body of a function with a no-op
# before writing the actual code. It is the same as pass in that case.
# It has almost no other use (it is used in variadic tuple types and callable types).

class MutableFrac:
    """
    A class for a mutable fraction.
    I want the fraction to be in normal form:
    
    - denominator must be positive
    - numerator and denominator must be coprime

    """

    # Data:
    __num: int
    __den: int

    # Initializer:
    def __init__(self, num: int, den: int = 1) -> None:
        #           default value for den ^^^
        """Initialiser for the MutableFrac class."""
        # 1. Validation:
        if den == 0:
            raise ValueError("Denominator cannot be zero.")
        # ...Now replaced by private methods...
        # # 2. Process init arguments:
        # if den < 0:
        #     num = -num
        #     den = -den
        # k = gcd(num, den)
        # num //= k # The integer division operator is //
        # den //= k
        # 3. Set attribute values:
        self.__num = num
        self.__den = den
        # Delegate normalisation responsibility to private methods:
        self.__normalise_sign()
        self.__normalise_gcd()

    # Access logic:
    @property # decorator creating the property getter
    def num(self) -> int:
        """Property, giving read-only access to the numerator."""
        return self.__num
    
    @num.setter # Decorator creating the property setter. 
    def num(self, new_num: int) -> None:
        """Property setter, allowing to set a new numerator."""
        # In this example, the setter has complicate logic,
        # and it needs to modify more than just the num attribute.
        self.__num = new_num
        self.__normalise_gcd()
    
    @property
    def den(self) -> int:
        """Property, giving read-only access to the denominator."""
        return self.__den

    @den.setter
    def den(self, new_den: int) -> None:
        """Property setter, allowing to set a new denominator."""
        if new_den == 0:
            raise ValueError("Denominator cannot be zero.")
        self.__den = new_den
        self.__normalise_sign()
        self.__normalise_gcd()

    def __normalise_sign(self) -> None:
        """Private method implementing the sign normalisation logic."""
        if self.__den < 0:
            self.__num = -self.__num
            self.__den = -self.__den

    def __normalise_gcd(self) -> None:
        """Private method implementing the gcd normalisation logic."""
        k = gcd(self.__num, self.__den)
        self.__num //= k
        self.__den //= k

    # Names in Python:
    # public: name
    # protected: _name
    # private: __name
    # special: __name__
    # Python language developers reserve the right to
    # use special names => if you use them for your custom code,
    # at some point in the future they might break your library.

    # Dunder (aka Magic) Methods
    # Used to customise built-in functionality.

    def __str__(self) -> str:
        """
        Implements the str builtin function (pretty print). 
        Implicitly used by the print builtin function.
        """
        if self.__den == 1:
            return str(self.__num)
        return f"{self.__num}/{self.__den}"

    def __repr__(self) -> str:
        """
        Implements the repr builtin function (debug print).
        Implicitly used by the print builtin function.

        If you only implement __repr__, str will use __repr__.
        """
        return f"MutableFrac({self.__num}, {self.__den})"
        
    def __eq__(self, other: object) -> bool:
        """
        Implements the == operator.
        Its negation automatically implements the != operator.
        """
        if isinstance(other, int):
            # This works for MutableFrac == int
            return self.num == other and self.den == 1
        if not isinstance(other, MutableFrac):
            #  ^^^^^^^^^^ builtin runtime typecheck
            return NotImplemented
            #      ^^^^^^^^^^^^^^ flag value
            # Tells runtime to check equality the other direction
            # before giving up and returning false.
            # Allows for other classes to implement equality to this class. 
            # It is used for equality/inequality binary operators,
            # to provide implementations against builtin classes (usually numbers).
        return self.num == other.num and self.den == other.den
        #       boolean and operator ^^^ (short-circuited)

    # Tomorrow I'll do more...

frac = MutableFrac(6, 4)
print(f"frac = {frac}") # frac = 3/2
print(f"frac = {str(frac)}") # frac = 3/2
#               ^^^ builtin function
print(f"frac = {repr(frac)}") # frac = MutableFrac(3, 2)
#               ^^^ builtin function
# I mentioned earlier that this shorthand is for debug => uses repr
print(f"{frac = }") # frac = MutableFrac(3, 2)

print(f"{frac == MutableFrac(3, 2) = }") # True
#             ^^ operator __eq__
# frac == MutableFrac(3, 2)
# is the same as
# frac.__eq__(MutableFrac(3, 2))
# which is the same as
# MutableFrac.__eq__(frac, MutableFrac(3, 2))
# You can check:
print(MutableFrac.__eq__(frac, MutableFrac(3, 2))) # True

print(f"{MutableFrac(4, 2) == 2 = }") # True
# MutableFrac(4, 2) == 2
# is the same as
# MutableFrac.__eq__(MutableFrac(4, 2), 2)
# and this works because MutableFrac.__eq__ deals with the int case.

print(f"{2 == MutableFrac(4, 2) = }") # True?
# 2 == MutableFrac(4, 2)
# is the same as
# int.__eq__(2, MutableFrac(4, 2))
# Why on earth would the built-in int class know anything about
# my MutableFrac class???
# It works because int.__eq__ returns NotImplemented,
# and the runtime then goes and tries to run
# MutableFrac.__eq__(MutableFrac(4, 2), 2)
# which returns True, and everything works out.

# == Equality vs Identity ==
# Equality: logic implemented by __eq__
# Identity: builtin logic (same object, at the same address)
print(f"{frac == MutableFrac(3, 2) = }") # True
#             ^^ equality comparison
print(f"{frac is MutableFrac(3, 2) = }") # False
#             ^^ identity comparison
print(f"{frac is frac = }") # True
# same object on lhs and rhs
print(f"{id(frac) = }") # 1926274643824
#        ^^ builtin function returning the pointer address of frac

print(f"{1 is 1 = }") # True
print(f"{1000 is 1000 = }") # Probably true, not sure.
a = 1
b = 1
print(f"{a is b = }") # True
print(f"{id(a) = }, {id(b) = }")
a = 1
b = (a+a+a)//(a+a+a)
print(f"{a is b = }") # True
print(f"{id(a) = }, {id(b) = }")
c = 1000
d = 10**(a+a+a) # 10** = 1000
print(f"{c is d = }") # Probably not true, not sure.
print(f"{id(c) = }, {id(d) = }")

# For integers, it is a peculiarity of the CPython runtime
# that integers {-3, ..., 256} are reused.
# All other integers may be dynamically allocated multiple times.
# Conclusion: DO NOT USE is FOR INTEGER COMPARISON.

# Bonus question: How big is 0 in memory?
print(f"{(0).__sizeof__() = }")       # 28
print(f"{(1).__sizeof__() = }")       # 28
print(f"{(1000).__sizeof__() = }")    # 28
print(f"{(2**4096).__sizeof__() = }") # 572
print(f"{False.__sizeof__() = }")     # 28 (same as 0)
print(f"{True.__sizeof__() = }")      # 28 (same as 1)
print(f"{None.__sizeof__() = }")      # 16 (essentially the min you can have)

# Size of MutableFrac:
# Maybe your expectation:
# - some overhead for the class/garbage collection
# - at least two integers (28B+ each)
print(f"{frac.__sizeof__() = }") # 16
# This only stores two things:
# - pointer (a 64-bit index in memory) to the class object
# - pointer to the attribute dictionary (tomorrow)
# Total = 16B

# "Real" size of frac:
real_size_of_frac = (
    frac.__sizeof__()
    + frac.__dict__.__sizeof__()
    + frac.num.__sizeof__()
    + frac.den.__sizeof__()
)
print(f"{real_size_of_frac = }") # 304
# Most of the size is from frac.__dict__ (see tomorrow for __dict__ and __slots__).


# After the bell:

class TruncatableVector:
    """
    A terrible implementation of a terrible idea.
    But it makes the right point.
    """

    __data: tuple[int, ...]
    # A really wasteful way to store integers (but at least immutable...)

    def __init__(self, data: Iterable[int]) -> None:
        self.__data = tuple(data)

    @property
    def data(self) -> tuple[int, ...]:
        """Readonly access to the vector components."""
        return self.__data

    @property
    def dim(self) -> int:
        """Vector dimension, derived from data."""
        return len(self.__data)
        # Behaves like an attribute, but not stored anywhere.
    
    # At least, dim is readonly, so maybe you don't dislike it...
    # ... but is it.

    @dim.setter
    def dim(self, new_dim: int) -> None:
        """
        Sets the vector dimension by truncation/zero-padding.
        
        If you set the dimension to a value, and you then immediately
        read the dimension, you get the value you just set (as expected).
        """
        if new_dim < 0:
            raise ValueError("Dimension cannot be negative.")
        if new_dim < self.dim:
            self.__data = self.__data[:new_dim]
        elif new_dim > self.dim:
            self.__data = self.__data + (0,) * (new_dim - self.dim)
            #                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^ zero padding
