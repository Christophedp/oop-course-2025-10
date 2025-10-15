"""
A structured discussion of the anatomy of objects in Python.
"""
from __future__ import annotations
# Allows you to reference classes for static typechecking within their own scope.
# It will be fixed in Python 3.14 (🤞).
# If you don't include this import, types that don't yet exist can be specified
# by "forward reference", i.e. by writing them as a string which the typechecker
# will later try to interpret with the correct type.


# Quick note: Classes in Python are themselves objects,
#             constructed dynamically when the module code is executed the 1st time.

print("Demonstration of dynamic class object instantiation.")
print("1. I'm in the module scope, just before class declaration.")
# Scopes in Python are (essentially) dictionaries: (name, reference) pairs.
print(f"{locals() = }")
# List of names currently defined in module scope.
# locals() =  {
#     '__name__': '__main__',
#     '__doc__': '\nA structured discussion of the anatomy of objects in Python.\n',
#     '__package__': None,
#     '__loader__': <_frozen_importlib_external.SourceFileLoader object at 0x00000251FA04BB60>,
#     '__spec__': None,
#     '__annotations__': {},
#     '__builtins__': <module 'builtins' (built-in)>,
#     '__file__': 'C:\\Users\\Stefa\\Documents\\git\\sg495\\oop-course-2025-10\\02-tue\\02-objects.py',
#     '__cached__': None,
#     'annotations': _Feature((3, 7, 0, 'beta', 1), None, 16777216)
# }
# The only name that I explicitly created so far is 'annotations', from the import


class SomeClass:
    print(f"{locals() = }")
    # List of names currently defined in class scope.
    # locals() = {
    #     '__module__': '__main__',
    #     '__qualname__': 'SomeClass',
    #     '__firstlineno__': 31,
    #     '__annotations__': {}
    # }
    print("2. I'm in the class scope, just after class declaration.")
    x: int
    y: str
    print(f"{locals() = }")
    # List of names currently defined in class scope.
    # locals() = {
    #     ...
    #     '__annotations__': {'x': 'int', 'y': 'str'}
    # }
    # => attribute declarations don't create local names, just type annotations.
    # Note: class doesn't carry data, just logic
    #       => attributes are not stored in the class object.
    print("3. I'm in the class scope, just after attribute declaration.")
    def __init__(self, x: int, y: str = "Hello") -> None:
        print("   I'm in the __init__ method scope, at start.")    
        print(f"{locals() = }")
        # locals() = {
        #     'self': <__main__.SomeClass object at 0x000002097EF374D0>,
        #     'x': 10,
        #     'y': 'Hello'
        # }
        self.x = x
        self.y = y
        print("   I'm in the __init__ method scope, at end.")
    print("4. I'm in the class scope, just after __init__ declaration.")
    print(f"{locals() = }")
    # List of names currently defined in class scope.
    # locals() = {
    #     ...
    #     '__init__': <function SomeClass.__init__ at 0x0000021B63B90220>
    # }
    # => the initialiser defines a local name with a function associated

    # Anatomy of a method/function definition:
    def foo(self) -> int:
        # The body defines a function object
        print("   I'm in the foo method scope, at start.")
        return self.x + len(self.y)
    # The function object is assigned to the name 'foo' in scope.    

    print("5. I'm in the class scope, just after __init__ declaration.")

    def update(self, new_x: int) -> SomeClass: # Allows thanks to annotations import
        self.x = new_x
        return self
    print(f"{locals() = }")
    # List of names currently defined in class scope.
    # locals() = {
    #     ...
    #     '__init__': <function SomeClass.__init__ at 0x0000021B63B90220>,
    #     'foo': <function SomeClass.foo at 0x0000021B63B90180>,
    #     'update': <function SomeClass.update at 0x0000021B63B90540>
    # }
    # => all methods define local names with a function associated

    try:
        print(f"{SomeClass = }")
    except NameError as e:
        # The SomeClass object does not exist yet at this point.
        # That's a problem if I want to use SomeClass as a type annotation,
        # i.e. only for static typechecking purposes.
        # The 'from __future__ import annotations' statement at the top
        # makes it possible to use SomeClass for static type hints,
        # but still doesn't make the object available (it can't).
        print(f"NameError: {e}")

    print(f"{locals() = }") # Still inside class scope, at the very end.
    # All that changed from previous locals() call is the try/except block above.
    # List of names currently defined in class scope.
    # locals() = same as before.

print(f"{locals() = }")
# List of names currently defined in module scope.
# locals() = {
#   ...
#   'SomeClass': <class '__main__.SomeClass'>}
# }
# => None of the names from the class scope, but class object is now there.

print(f"{SomeClass = }, {id(SomeClass) = }, {type(SomeClass) = }") # SomeClass object

print("6. I'm in the module scope, just after class declaration")
some_instance = SomeClass(10, "Banana") # as part of this, __init__ is called.
# Variable data is stored in the locals() dictionary.
# Attribute data is stored on the instance, in some other dictionary.
# If you don't know where to start, use dir() to look up some object descriptors:
print(f"{dir(some_instance) = }")
# dir(some_instance) = [
#     '__dict__',
#     ...33 other names...
# ]
# The special (builtin/runtime) __dict__ descriptor stores the attribute data:
print(f"{some_instance.__dict__ = }")
# some_instance.__dict__ = {'x': 10, 'y': 'Banana'}

# Attribute type vs attribute value:
# attribute values: __dict__ dictionary on instance object (some_instance)
# attribute type annotations: __annotations__ dictionary on class object (SomeClass)
print(f"{SomeClass.__annotations__ = }")
# SomeClass.__annotation__ = {'x': 'int', 'y': 'str'}

# __dict__ allows for dynamic editing of attributes at instance level.
print(f"{some_instance.__dict__["x"] = }") # 10
some_instance.__dict__["x"] = 20 # OK
print(f"{some_instance.__dict__["x"] = }") # 20
print(f"{some_instance.x = }") # 20 (the __dict__ truly stores the data)
# For attributes, the . is syntactic sugar for a __dict__ getitem call.
# Interestingly, you can dynamically add/remove attributes
# (but the typecheckers are designed not to allow this without complaint.)
some_instance.__dict__["color"] = "yellow"
print(f"{some_instance.color = }") # type: ignore[attr-defined]
# Mypy is unhappy, but the attribute 'color' has been dynamically defined:
# some_instance.color = 'yellow'
print("7. I'm in the module scope, just after instantiation.")
print(f"{some_instance.foo() = }") # foo() is called
print("8. I'm in the module scope, just after foo() call.")
print()

# Conclusions:
# 1. Module code is executed in order when module is first imported/executed.
# 2. Class code is executed in order when class is defined (in whichever scope).
#    Note: classes can be defined anywhere (in functions, in classes, in modules)
# 3. Function code (incl methods) is executed when function is called.
# 4. (Technically, exception variables in an except block are scoped).
# Only three scopes in Python: module/file, class, function.
# NB: loops are not scoped, if/else are not scoped, with contexts are not scoped.
# Python doesn't have blocks.
