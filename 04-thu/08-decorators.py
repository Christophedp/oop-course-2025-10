"""
Decorators provide a way to modify — or, more generally, act upon — class or function
objects between their declaration and their assignment to a name in the scope.

They are defined by functions (taking a class or a function as only argument)
and they are applied using the prefix @ operator, before the target scope.

You have already seen many examples

Function decorators:

- @property
- @classmethod
- @staticmethod
- @abstractmethod
- @final
- @overload

Class decorators:

- @final
- @dataclass

They all have the property that they take a function (resp. class) and they return
a (usually different) function (resp. class). But the return type can be anything,
and it will be assigned to the name.

I say that they are defined by functions, but really classes work as well, because
a class object is a function (the constructor function).

Examples:

- @property is implemented by a class (a descriptor)
- @cached_property is implemented by a class

Anything callable works.

"""

from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

# Example 1: A decorator which can be used to log function calls to console.

P = ParamSpec("P") # parameter specification variable (for function inputs)
R = TypeVar("R")   # return type variable (for function output)

def logged(func: Callable[P, R]) -> Callable[P, R]:
    """
    Decorator that logs the arguments passed to the function and the return value.
    """
    def logged_func(*args: P.args, **kwargs: P.kwargs) -> R:
        # 1. Log arguments:
        args_str = ", ".join(map(repr, args))
        kwargs_str = ", ".join(f"{k}={v!r}" for k, v in kwargs.items())
        call_str = ", ".join(s for s in [args_str, kwargs_str] if s)
        #         only keep the non-empty strings when joining ^^^^
        print(f"{func.__name__}({call_str})")
        # 2. Call the wrapped function:
        res = func(*args, **kwargs)
        # 3. Log return value:
        print(f"=> {res!r}")
        # 4. Return the value:
        return res
    return logged_func

type Vec3 = tuple[int, int, int]

@logged
def inner(u: Vec3, v: Vec3) -> int:
    return sum(a*b for a, b in zip(u, v))

# Because I correctly typed the logged decorator,
# the typechecker knows the signature of the decorated 'inner' function:
# (u: Vec3, v: Vec3) -> int

res = inner((1, 0, -1), (1, 1, 1))
# Logger will print the function call:
# inner((1, 0, -1), (1, 1, 1))
# => 0


# Example 2: fixed function call cache

def cached(func: Callable[P, R]) -> Callable[P, R]:
    """
    A simple implementation of a function call cache,
    with an unlimited number of cache entries.
    """
    cache: dict[Any, R] = {}
    def cached_func(*args: P.args, **kwargs: P.kwargs) -> R:
        key = (args, frozenset(kwargs.items()))
        if key in cache:
            return cache[key]
        res = func(*args, **kwargs)
        cache[key] = res
        return res
    return cached_func

@cached
def fibonacci(n: int) -> int:
    if n < 0:
        raise ValueError("Fibonacci numbers are only defined for non-negative index.")
    if n <= 1:
        return n
    return fibonacci(n-1)+fibonacci(n-2)

print(f"{fibonacci(100) = }")
# fibonacci(100) = 354224848179261915075


# Example 3: Object recipes.

# == Builder Pattern ==
# Some objects are difficult to construct all in one go,
# so a pattern people use in OOP is to allow objects to be
# created gradually, by defining a builder object with methods
# that progressively create the final object.

# Sometimes you want to be able to construct the object gradually,
# but without having to keep a builder object around.
# Instead, you make a "recipe" (a function) which uses the builder object internally,
# and then you wrap it in a decorator which creates the final object.

# TODO: I'll write a nice example an push it.