"""Discussion of context managers."""

from abc import abstractmethod
from collections.abc import Iterator
from contextlib import contextmanager
from types import MappingProxyType, TracebackType
from typing import Any, Callable, Final, Generic, Literal, ParamSpec, Protocol, Self, TypeVar, TypedDict, Unpack

# Context managers are typically used to handle resource acquisition and release,
# as part of with (or with-as) statements.
 
# Example 1: Resource Acquisition
# The prototypical such example of context manager usage is file opening:

with open("./09-context-managers.py") as f: # opened as a read-only text file
    # Resource acquisition:
    # When entering the context, the file is opened and a file object is yielded as 'f'.
    lines = list(f)
    assert not f.closed # the file was still open here
# Resource release:
# When exiting the context, the file is automatically closed.

assert f.closed # the file is closed here

# A context is not a separate scope
# => data extracted from the file is still available:
print(len(lines))


class ContextManager[Value](Protocol):
    """
    An interface for context managers, defining two pieces of logic:

    - __enter__: logic executed to enter the context (e.g. acquire the resource)
    - __exit__: logic executed when exiting the context (e.g. releasing the resource)

    The exit logic usually includes cleanup steps in case of exceptions,
    e.g. guaranteeing that the resource is released before the exception is re-raised.
    """

    __slots__ = ()

    @abstractmethod
    def __enter__(self) -> Value:
        """
        Called when entering into the body of a with statement.
        Return value is assigned to the 'as' clause of a with-as statement,
        """

    @abstractmethod
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None
    ) -> bool | None:
        """
        Called when exiting the body of a with statement.
        - On normal exit, i.e. if no exception is raised within the body,
          it is called as '__exit__(None, None, None)', and return value is ignored.
        - On exceptional exit, i.e. if an exception is raised within the body,
          it is called as '__exit__(exc_type, exc_value, traceback)', and return
          value is used to determine whether the exception must be suppressed
          (True: suppress, False/None: propagate). 
        """

@contextmanager # decorator to create a context manager from a generator function
def make_manager(greeting: str) -> Iterator[str]:
    print("Entering 'with ...' context.") # 1.
    yield greeting # 2. generator function must yield exactly once
    print("Exiting 'with ...' context.")
    # implicitly returns None => exceptions are propagated

# Checking that our interface is as expected:
manager: ContextManager[str] = make_manager("Hello!")

with make_manager("Hello!") as greeting:
    print(f"Inside: {greeting = }.") # 3.
print(f"After exit: {greeting = }") # 4.
# 1. Entering 'with ...' context.
# 2. Inside: greeting = 'Hello!'.
# 3. Exiting 'with ...' context.
# 4. After exit: greeting = 'Hello!'

# Note: context managers produced by calling functions decorated by '@contextmanager'
#       can only be used once in a with statement. Using them twice raises error.
#       That's why functions decorated by '@contextmanager' are conventionally
#       called as part of the with statement, rather than before it.


# Example 2: Exception logging/catching/suppression

@contextmanager
def catch_exceptions(*, suppress: bool = False) -> Iterator[None]:
    try:
        yield None
    except BaseException as e:
        print(f"Caught {type(e).__name__}: {e}")
    return suppress # bool used by runtime to determine whether to suppress

with catch_exceptions(suppress=True):
    x = 10/0
print("If you see this, the exception has been successfully logged + suppressed.")
# Caught ZeroDivisionError: division by zero
# If you see this, the exception has been successfully logged + suppressed.


# Example 3: Option managers

class OptionsData(TypedDict, total=False):

    atol: float
    """Absolute tolerance used for numerical comparisons."""

    display_prec: int
    """Number of digits used when displaying floating point numbers."""

class Options:
    """A toy options container for a pretend numerical library."""

    __data: OptionsData

    def __new__(cls, **kwargs: Unpack[OptionsData]) -> Self:
        # Validate option values...
        self = object.__new__(cls)
        self.__data = {"atol": 1e-6, "display_prec": 3}
        self.__data.update(kwargs) # sets values for the options passed explicitly
        return self

    @property
    def data(self) -> OptionsData:
        return MappingProxyType(self.__data)

    @contextmanager
    def __call__(self, **kwargs: Unpack[OptionsData]) -> Iterator[None]:
        # Setup:
        data = self.__data
        prev_values = {key: data[key] for key in kwargs.keys()}
        data.update(kwargs)
        try:
            # Yield control:
            yield None
        finally:
            # Cleanup/teardown
            # Executed regardless of whether an exception was raised or not.
            data.update(prev_values)
        # Implicitly this returns None, and bool(None) is False
        # => the runtime will not suppress the exception

options = Options()
"""A global object in our pretend numerical library, storing config/options."""

# A couple of pretend library functions:

def are_close(lhs: float, rhs: float) -> bool:
    """Numerical comparison with library-wide tolerance."""
    return abs(lhs-rhs) < options.data["atol"]

def display(x: float) -> str:
    """Numerical display with library-wide precision."""
    return f"{x:.{options.data["display_prec"]}f}"

x = 1/3
y = 0.33333

# Print with default precision (3 digits):
print(f"With {options.data["display_prec"] = }: {display(x) = }")
# With options.data["display_prec"] = 3: display(x) = '0.333'

# Print with 6 digits of precision:
# _display_prec = options.display_prec
# options.display_prec = 6
# print(display(x))
# options.display_prec = _display_prec

# Print with 6 digits of precision:
with options(display_prec=6):
    print(f"With {options.data["display_prec"] = }: {display(x) = }")
# With options.data["display_prec"] = 6: display(x) = '0.333333'
print(f"{options.data["display_prec"] = }") # options.data["display_prec"] = 3

# An attempt at making a (simplified) version of contextmanager
# Bonus: an example of a decorator which takes a function and returns a class.

# TODO: add to this file

