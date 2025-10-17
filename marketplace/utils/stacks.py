from __future__ import annotations

from collections.abc import Hashable


class WithdrawableStack[Item: Hashable]:
    """
    Stack with withdraw functionality.
    Elements needs to be hashable and unique.
    Currently removal is O(N), but we could use a dict only to get O(1).
    Python3.7 dicts are ordered, so we could use that.
    """
    _stack: list[Item]
    _element_set: set[Item]

    __slots__ = ('_stack', '_element_set')

    def __new__(cls) -> WithdrawableStack[Item]:
        # Create a blank instance
        self = super().__new__(cls)

        # Initialise attributes
        self._stack = []
        self._element_set = set()

        # Return the instance
        return self
    
    def push(self, item: Item) -> None:
        """
        Push item onto stack.
        """
        if item in self._element_set:
            raise ValueError(f"Item already in stack: {item}")
        self._element_set.add(item)
        self._stack.append(item)

    def pop(self) -> Item:
        """
        Pop item off stack.
        Raise IndexError if stack is empty.
        """
        if not self._stack:
            raise IndexError("Pop from empty stack")
        item = self._stack.pop()
        self._element_set.remove(item)
        return item
    
    def peek(self) -> Item:
        """
        Peek at top item of stack without removing it.
        Raise IndexError if stack is empty.
        """
        if not self._stack:
            raise IndexError("Peek from empty stack")
        
        return self._stack[-1]
    
    def remove(self, item: Item) -> None:
        """
        Remove first occurrence of item from stack.
        Raise ValueError if item not found.
        """
        # First check if item is in stack.
        if item not in self._element_set:
            raise ValueError(f"Item not in stack: {item}")
        self._element_set.remove(item)
        self._stack.remove(item)

    def __contains__(self, item: Item) -> bool:
        return item in self._element_set

    def __len__(self) -> int:
        return len(self._stack)
    
    def __str__(self) -> str:
        return f'{self._stack = }'
    
    def __repr__(self) -> str:
        return f'{self._stack = }'
    
    def __bool__(self) -> bool:
        return bool(self._stack)
    

if __name__ == "__main__":
    stack = WithdrawableStack[int]()
    stack.push(1)
    print(stack)
    stack.push(2)
    print(stack.peek())
    stack.push(3)
    print(stack)
    print(len(stack))
    stack.remove(2)
    print(stack)
    print(stack.pop())
    print(stack)
