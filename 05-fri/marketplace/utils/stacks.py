
from __future__ import annotations
from collections.abc import Hashable
from dataclasses import dataclass
from re import S
from typing import Literal, Protocol, Self

# An example of dependency inversion:
# I use a list internally, but I mark the __items with a restricted interface
# so that I can force myself to only use methods of a stack (not a list).

class Stack[Item](Protocol):
    """
    An interface for lists marauding as stacks.
    
    A list is already a stack data structure:
    
    - O(1) append operation (the push operation for the stack)
    - O(1) pop operation
    
    """

    # Peek operation:
    def __getitem__(self, idx: Literal[-1]) -> Item: ...

    # Push operation:
    def append(self, item: Item) -> None: ...
    
    # Pop operation:
    def pop(self) -> Item: ...

    # Size property:
    def __len__(self) -> int: ...

# Example of using dataclasses for low-level mutable data 
# Conceptually, the closest thing to a C struct I have in Python.

@dataclass(slots=True)
class Removable[Value]:
    value: Value
    removed: bool

class WithdrawableStack[Value: Hashable]:
    """
    An example of a generic reusable data structure:

    - generic: the data is not library-specific
    - reusable: the logic is not library-specific

    """

    class EmptyError(Exception):
        """Error raised when the stack is unexpectedly empty."""

    __items_stack: Stack[Removable[Value]]
    __items_dict: dict[Value, Removable[Value]]
    # Invariant: a value is in __item_dict iff it is not removed
    # Note: using pointers as values in __items_dict (instead of e.g. int indices)
    #       does not unnecessarily allocate new object on the heap.

    def __new__(cls) -> Self:
        """Creates a new stack instance."""
        self = object.__new__(cls)
        self.__items_stack = []
        self.__items_dict = {}
        return self

    @property
    def is_empty(self) -> bool:
        """Returns whether the stack is empty."""
        return not self.__items_stack
        # In Python, __bool__ on collections is conventionally implemented
        # to return whether the collection is not empty.

    def _pop_removed_items(self) -> None:
        """
        Pops all removed items from the top of the stack.
        
        After this call, the internal stack __items is either:

        - empty
        - not empty, and top item was not removed

        """
        items = self.__items_stack
        while items and items[-1].removed:
            items.pop()

    def peek(self) -> Value:
        """
        Peeks at the top item of the stack.
        :raises WithdrawableStack.EmptyError: if stack is empty.
        """
        self._pop_removed_items() # either empty or top element is not removed
        items = self.__items_stack
        if not items:
            raise WithdrawableStack.EmptyError("Stack is empty.")
        return items[-1].value
            
    def push(self, value: Value) -> None:
        """Pushes an item at the top of the stack."""
        if value in self:
            raise ValueError("Value already present in the stack.")
        item = Removable(value, False)
        self.__items_stack.append(item) # push value+flag on stack
        self.__items_dict[value] = item # store pointer to value+flag

    def pop(self) -> Value:
        """
        Pops the top item of the stack.
        :raises WithdrawableStack.EmptyError: if stack is empty.
        """
        self._pop_removed_items() # either empty or top element is not removed
        items = self.__items_stack
        if not items:
            raise WithdrawableStack.EmptyError("Stack is empty.")
        return items.pop().value

    def __len__(self) -> int:
        """Returns the number of items in the stack."""
        return len(self.__items_dict)

    def __contains__(self, value: Value) -> bool:
        """Checks if an item is in the stack."""
        # Use the invariant imposed on __item_directory for faster lookup.
        return value in self.__items_dict

    def remove(self, value: Value) -> None:
        """Removes an item from the stack, if it is in the stack."""
        item_directory = self.__items_dict
        if value not in item_directory:
            raise KeyError("Value not in stack.")
        self.__items_dict[value].removed = True
        del self.__items_dict[value]
