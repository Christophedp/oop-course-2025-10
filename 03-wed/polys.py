"""
A module for integer polynomial expressions.
An example of single inheritance (class tree) and abstract classes.
"""

from __future__ import annotations
from abc import ABC, abstractmethod # std library for abstract base classes
from collections.abc import Mapping
from typing import Self, TypeAlias

# Old style of type aliases:
# Vec2: TypeAlias = tuple[int, int]
# def add_vec2(u: Vec2, v: Vec2) -> Vec2:
#     return (u[0]+v[0], u[1]+v[1])
# JSON: TypeAlias = bool | int | str | list["JSON"] | dict[str, "JSON"]

# New style allows recursive types:
# type JSON = bool | int | str | list[JSON] | dict[str, JSON]

class Loggable:
    """An example JS-style logging functionality, implemented as a mixin."""

    def log(self) -> str:
        return f"{type(self).__name__} {self.__dict__}"

class Expr(Loggable, ABC):
    #      ^^^^^^^^ include the mixin within base classes
    #               => this endows all expressions with JS-style logging functionality
    """Abstract base class for all expressions."""
    # Extending ABC does nothing more than specify a metaclass
    # In reality, what happens is class Expr(metaclass=ABCMeta)
    # ABCMeta changes the way the class objects behave (Expr and subclasses)
    # to implement the bookkeeping mechanism which keeps track of which methods
    # have been market abstract, and when they are implemented.
    # You want to know more, you go read ABCMeta.
    # Purpose of the ABCMeta bookkeeping mechanism is to raise TypeError at runtime
    # when you try to instantiate classes which didn't implement all abstract methods.

    # Because this error is specific to Expr and its subclasses,
    # it makes sense to define it within the scope of the Expr class.
    class Error(Exception):
        """Base class for all exceptions involving expressions."""

    class EvalError(Error):
        """Base class for evaluation errors in expressions."""

    # Operator overload happens at Expr class level,
    # because operations are applicable across different subclasses of expressions.

    def __call__(self, **context: int) -> int:
        """Evaluates the expression on the given variable-value mapping."""
        # __call__ implements function calls
        # **context: variable keyword arguments, a dict[str, int]
        #            collects all the argument values passed by name
        #            which have not been captured by other arguments.
        #            The keys in the dictionary are the names used in the call.
        return self._eval(context) # no spread, no copy, just ref passing.
        # A dict[K, V] is a Mapping[K, V], so I can pass context to _eval,
        # but internally _eval implementations will not be able to mutate it.

    def __add__(self, rhs: Expr | int) -> Expr:
        """Implement the operation Expr + (Expr | int)."""
        if isinstance(rhs, int):
            # Wrap non-expressions into constants before building the AST.
            rhs = Const(rhs)
        elif not isinstance(rhs, Expr):
            # Returning not implemented allows classes create by others
            # to define binary operations with our expressions.
            return NotImplemented
        return AddExpr(self, rhs)
        # TODO: can make it more complicated to implement associativity

    def __radd__(self, lhs: int) -> Expr:
        """Implement the operation int + Expr."""
        return AddExpr(Const(lhs), self)

    def __sub__(self, other: Expr | int) -> Expr:
        """Implement the operation Expr - (Expr | int)."""
        if isinstance(other, int):
            other = Const(other)
        return SubExpr(self, other)
    
    def __rsub__(self, lhs: int) -> Expr:
        """Implement the operation int - Expr."""
        return SubExpr(Const(lhs), self)
    
    def __mul__(self, other: Expr | int) -> Expr:
        """Implement the operation Expr * (Expr | int)."""
        if isinstance(other, int):
            other = Const(other)
        return MulExpr(self, other)
        # TODO: can make it more complicated to implement associativity
    
    def __rmul__(self, lhs: int) -> Expr:
        """Implement the operation int * Expr."""
        return MulExpr(Const(lhs), self)

    # Delegate the internals of expr evaluation to a protected _eval method.
    # It doesn't unnecessarily copy dictionaries, and skips any validation.

    @abstractmethod # decorator for methods to be implemented by subclasses
    def _eval(self, context: Mapping[str, int]) -> int:
        #                    ^^^^^^^ interface for immutable mappings 
        """Protected method responsible for evaluation internally to library."""

class Const(Expr):
    """Wrapper class for constant values."""

    _value: int

    def __new__(cls, value: int) -> Self:
        self = Expr.__new__(cls)
        self._value = value
        return self
    
    def _eval(self, context: Mapping[str, int]) -> int:
        value = self._value
        if isinstance(value, int):
            return value
        return int(value)

    def __repr__(self) -> str:
        return repr(self._value)

class Var(Expr):
    """Named variables."""

    # Because this error is specific to the Var class,
    # it makes sense to define it within the scope of the Var class.
    class NotFoundError(Expr.EvalError):
        """Custom exception class for errors arising when variables are not found."""
        # TODO: consider customising this exception to automate
        #       the error writing process (e.g. for multiple variables).

    _name: str

    def __new__(cls, name: str) -> Self:
        # Validate the name (because eval works using keyword arguments)
        # TODO: only admit names that are legit kwargs.
        self = Expr.__new__(cls)
        self._name = name
        return self
    
    @property
    def name(self) -> str:
        """The variable's name."""
        return self._name
 
    def _eval(self, context: Mapping[str, int]) -> int:
        value = context.get(self._name, None) # same as context.get(self._name)
        # None is conventionally used to indicate that something was not found.
        # It is the default return value of Mapping.get if key is not found.
        if value is None:
            raise Var.NotFoundError(f"Variable {self} not found in eval context.")
        return value

    def __repr__(self) -> str:
        return self._name

# TODO: implement prefix unary operators +Expr and -Expr

class BinOpExpr(Expr):
    """
    Abstract base class implementing the logic common to all binary operations.
    """

    _lhs: Expr
    _rhs: Expr
    _op_symbol: str

    def __new__(cls, lhs: Expr, rhs: Expr, op_symbol: str) -> Self:
        self = Expr.__new__(cls)
        self._lhs = lhs
        self._rhs = rhs
        self._op_symbol = op_symbol
        return self
    
    @property
    def lhs(self) -> Expr:
        """The left-hand side expression."""
        return self._lhs
    
    @property
    def rhs(self) -> Expr:
        """The right-hand side expression."""
        return self._rhs
    
    # Keeping for your reference on spreading, but replaced by _eval
    # def __call__(self, **context: FracLike) -> Frac:
    #     return self._op_eval(self.lhs(**context), self.rhs(**context))
    #     #  mapping spreading operator ^^ used to spread a mapping into kwargs
    
    def _eval(self, context: Mapping[str, int]) -> int:
        return self._op_eval(self.lhs._eval(context), self.rhs._eval(context))
        # same reference passed twice ^^^^^^^            ^^^^^^^

    def __repr__(self) -> str:
        return f"({self.lhs!r} {self._op_symbol} {self.rhs!r})"
        #                  ^^ this means use repr instead of str

    @abstractmethod
    def _op_eval(self, lhs_val: int, rhs_val: int) -> int:
        """Evaluation of the operation on fractions, to be implemented by subclasses."""

class AddExpr(BinOpExpr):

    def __new__(cls, lhs: Expr, rhs: Expr) -> Self:
        return BinOpExpr.__new__(cls, lhs, rhs, "+")

    def _op_eval(self, lhs_val: int, rhs_val: int) -> int:
        return lhs_val + rhs_val
    
class SubExpr(BinOpExpr):

    def __new__(cls, lhs: Expr, rhs: Expr) -> Self:
        return BinOpExpr.__new__(cls, lhs, rhs, "-")
    
    def _op_eval(self, lhs_val: int, rhs_val: int) -> int:
        return lhs_val - rhs_val
    
class MulExpr(BinOpExpr):

    def __new__(cls, lhs: Expr, rhs: Expr) -> Self:
        return BinOpExpr.__new__(cls, lhs, rhs, "*")
    
    def _op_eval(self, lhs_val: int, rhs_val: int) -> int:
        return lhs_val * rhs_val

# TODO: implement power operator Expr ** int
# TODO: implement substitution (similar to evaluation)
