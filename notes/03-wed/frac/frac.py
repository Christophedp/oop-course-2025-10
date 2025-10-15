"""A module for frac stuff"""
from __future__ import annotations
from typing import Self

# Old TypeAlias does not allow recursive types, e.g for JSON
# New style does allow this
type JSON = bool | int | str | list[JSON] | dict[str, JSON]

# Good to be flexible with inputs, but more restrictive/consistent with outputs.

# ABC: Utility parent class
# ABC actually just sets metaclass to ABCMeta

# If something makes the API easier to use/better, it is ok to take a bit of
# performance hit.

# dis module: disassemble Python bytecode, i.e. gives assembly code
# Stack operation: loads the variables and then applies operator
# LOOK INTO THIS, interesting

# Mapping instead of dict to enforce invariants, i.e. make sure we cannot
# alter dictionary.

# Protocol = API specification, i.e. the interface. (Structural typing)

# Nominal vs Structural subtyping
# Structural typing is the modern way of doing things. i.e. implicitly implementing interface
# without explicitly inheriting from it.

# No logic --> DO NOT USE A CLASS!! Use a typed dict instead.

# Immutable data is the standard! Especially if data gets passed around.

# Interface is just a SHAPE. No logic and no data.

# Mixins are why multiple inheritance is great.
# They purely provide useful logic you might like to incorporate into your class.
# E.g. logging mixin
# The mixin methods might depend on methods you have to specify in your class.

# _collections_abc made by Google. Good examples of pre-protocol interfaces.
# Logic in abstract methods does NOTHING. But can show expected behaviour.
# Sequence: uses two Mixins.
# Comes with convenience methods, but this basically adds to the API.
# Adds baggage, perhaps not ideal. For example, Sequences must have index and counter.

# LOOK INTO static type checker

# Function Overloading:
# Discrete set of multiple signagtures for a function.
# Only overloaded functions are used for static type checking.
# The actual implementation is used for the logic.

class Expr:
    """Base class for expressions."""

    # Operator overloading happens at Expr class level
    # because operations are applicable across different subclasses of expressions.

class Var(Expr):
    """Class for named variables."""

    class NotFoundError(Exception):
        """Raised when a variable is not found."""


    _name: str

    def __new__(cls, name: str) -> Self:
        self = Expr.__new__(cls)
        self._name = name
        return self
    
    def __call__(self, **context: int) -> int:
        ... # Evaluate the expression with given variable values
    
    def __repr__(self) -> str:
        return self._name

