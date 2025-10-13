# Classes = data + logic
# Class is keyword, def is keyword
# Scope: scope of file, scope of function, scope of class (Three scopes)
class Counter:
    """A simple counter.""" # docstring (Triple qouoted)

    # 1. Data (attributes)
    # Attributes define a place on the stack in other languages
    # In Python, everything is a Struct/object!!
    # Always pointers
    __value: int # private attribute + type annotation

    # VISIBILITY MODIFIERS
    # Private: double underscore
    #   Still accessible!! But name-mangled
    #   DO NOT rely on this as security measurements
    #   Just to prevent conflicts with attributes in subclasses
    #   Just cultural conventions
    #   Internal use only
    #   
    # Protected: single underscore
    #   Usually for auxiliary stuff (internal use by class)
    # Public: no underscore
    # Special: Dunder
    #   Used to customise built-in functionality

    # Contract dev - user: must be possible to use public attr/methods 
    # without breaking logic.

    # 2. Logic

    # 2.a Constructor
    # __init__ is not a constructor!! An initialiser
    # Constructor only constructs the instance
    # __init__ already takes an instance (so it's already been constructed)
    # and it returns None, not an instance

    def __init__(self, init_value: int):
        # Validating initialiser data
        if init_value < 0:
            raise ValueError(f'"Initial value cannot be negative: {init_value}')
            # Will bubble up and no instance will get created, nice
        # Setting atr values
        self.__value = init_value

    # 2.b Other logic

    @property   # Decorator
    # Makes it possible to call counter.value (property) instead of counter.value() (method call)
    def value(self) -> int:
        """Read only view of internals of class"""
        return self.__value

    def decrement(self) -> None:        
        """Method implementing logic - mutating"""
        # Returning something would be more useful if e.g. deleting something (key of dict or similar), or an expensive operation
        # Here we could, but do not need to return the value. We can just access using the above property.

        # Validation, always do this before mutation!
        if self.__value == 0:
            raise ValueError('AAH')
            # This will bubble up and no instance will get modified, nice. This is important to not half break the class!!
        # Mutation
        self.__value -= 1

    def is_zero(self) -> bool:
        return self.__value == 0



counter = Counter(5)
# 1. Python creates new/blank instance of Counter e.g. 'instance'
# 2. Python calls instance.__init__(5)
#       ^ same as Counter.__init__(instance, 5)
# 3. Assigns instance to name cojnter in scope

print(counter._Counter__value) # type: ignore[attr-defined]
# Public facing name of Counter.__value
# MyPy will complain

# Ellipsis just used for body of function with no-op. Same as pass in that case.


class MutableFrac:
    """A class for a mutable fraction."""

    # data
    __num: int
    __den: int

    def __init__(self, num: int, den: int = 1) -> None:
        # 1. Validation
        if den == 0:
            raise ValueError("Den cannot be 0")
        # 2. Process init args
        if den < 0:
            num = -num
            den = -den
            # num, den = -num, -den : THIS IS EXPENSIVE: tupple creation, tupple access, double assignment, garbage collection...
        k = gcd(num, den)
        num //= k
        den //= k
        # Setting
        self.__den = den
        self.__num = num

    # Access logic
    @property   # Decorator creating Property getter
    def num(self) -> int:
        return self.__num
    
    @num.setter
    def num(self, new_num: int) -> None:
        ...


    # Split normalise methods so we can call partial normalisation
    def __normalise_gcd(self) -> None:
        ...

    def __normalise_sign(self) -> None:
        ...
        
    def __str__(self) -> str:
        ...
        return ''
    # __str__: pretty print
    # Not affected by __repr__ implementation

    def __repr__(self) -> str:
        ...
        return ''
    # __repr__: debugging print
    # Will be used for __str__ if only this is implemented

    # HERE IT IS FINE TO USE object, CAUSE NEEDS TO BE ABLE TO COMPARE TO ANY OTHER OBJECT
    def __eq__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.num == other and self.den == 1
        # Builtin runtime typecheck
        if not isinstance(other, MutableFrac):
            return NotImplemented # Flag value, tells runtime to check equality the other direction before giving up and returning False
            # This allows for other classes to implement equality to this class
        return self.num == other.num and self.den == other.den
        # Short-circuited and operator or "eager" implementation (will return False as soon as a statement is false)

        # Builtin types will return NotImplemented when compared to this type! Therefore equality will be symmetric (obj == int same as int == obj)

# Equality '==': logic implemented by __eq__
# Identity 'is': builtin logic (same object at the same address)
# Address: use builtin function id, e.g. id(frac)
#   This only works if the object is alive! I.e. not garbage collected. Otherwise the address might have been overwritten

# 1000 is 10 ** (a+a+a) where a = 3, not always True!!! Only if Python simplifies these to the same object at compilation. 

print(f'{(0).__sizeof__() = }')
# Python object cannot be smaller than 16 bytes! Garbage collection + class pointer
# instance size is irrelevant of N attributes. It only stores (16B):
#   - pointer (a 64 bit index in memory, i.e. heap) to class
#   - pointer to attribute dictionary
# Real size: MUCH bigger, mostly because of instance __dict__ (see tomorrow for __dict__ and __slots__)

# 64 bit system: 2**64 addresses in memory. LOOK INTO
