"""Some random examples of disassembly done in class."""

from dis import dis


print("Example of operator associativity:")
dis("""
x = 7
y = -2
res = x+x+y    
""")
# Example of operator associativity:
#   0           RESUME                   0
#
#   2           LOAD_CONST               0 (7)
#               STORE_NAME               0 (x)
#
#   3           LOAD_CONST               1 (-2)
#               STORE_NAME               1 (y)
#
#   4           LOAD_NAME                0 (x)
#               LOAD_NAME                0 (x)
#               BINARY_OP                0 (+)
#               LOAD_NAME                1 (y)
#               BINARY_OP                0 (+)
#               STORE_NAME               2 (res)
#               RETURN_CONST             2 (None)


# == Examples to demonstrate the swap instruction ==

print("Example of swap:")
dis("""
x = 7
y = -2
y, x = x, y
""")
# Example of swap:
#   0           RESUME                   0
#
#   2           LOAD_CONST               0 (7)
#               STORE_NAME               0 (x)
#
#   3           LOAD_CONST               1 (-2)
#               STORE_NAME               1 (y)
#
#   4           LOAD_NAME                0 (x)
#               LOAD_NAME                1 (y)
#               SWAP                     2
#               STORE_NAME               1 (y)
#               STORE_NAME               0 (x)
#               RETURN_CONST             2 (None)

print("Example of double assignment (swap instruction):")
dis("""
x = 7
y = -2
a, b = x, y
""")
# Example of double assignment (swap instruction):
#   0           RESUME                   0
#
#   2           LOAD_CONST               0 (7)
#               STORE_NAME               0 (x)
#
#   3           LOAD_CONST               1 (-2)
#               STORE_NAME               1 (y)
#
#   4           LOAD_NAME                0 (x)
#               LOAD_NAME                1 (y)
#               SWAP                     2
#               STORE_NAME               2 (a)
#               STORE_NAME               3 (b)
#               RETURN_CONST             2 (None)

print("Example of triple assignment (swap instruction):")
dis("""
x = 7
y = -2
a, b, c = y, x, y
""")
# Example of triple assignment (swap instruction):
#   0           RESUME                   0
#
#   2           LOAD_CONST               0 (7)
#               STORE_NAME               0 (x)
#
#   3           LOAD_CONST               1 (-2)
#               STORE_NAME               1 (y)
#
#   4           LOAD_NAME                1 (y)
#               LOAD_NAME                0 (x)
#               LOAD_NAME                1 (y)
#               SWAP                     3
#               STORE_NAME               2 (a)
#               STORE_NAME               3 (b)
#               STORE_NAME               4 (c)
#               RETURN_CONST             2 (None)

print("Example of multiple assignment (tuple unpacking):")
dis("""
x = 7
y = -2
a, b, c, d = y, x, y, x
""")
# Example of multiple assignment (tuple unpacking):
#   0           RESUME                   0
#
#   2           LOAD_CONST               0 (7)
#               STORE_NAME               0 (x)
#
#   3           LOAD_CONST               1 (-2)
#               STORE_NAME               1 (y)
#
#   4           LOAD_NAME                1 (y)
#               LOAD_NAME                0 (x)
#               LOAD_NAME                1 (y)
#               LOAD_NAME                0 (x)
#               BUILD_TUPLE              4
#               UNPACK_SEQUENCE          4
#               STORE_NAME               2 (a)
#               STORE_NAME               3 (b)
#               STORE_NAME               4 (c)
#               STORE_NAME               5 (d)
#               RETURN_CONST             2 (None)


context = {"x": 5, "y": -2}
def foo(arg: dict[str, int]) -> int:
    #   ^ by default, arguments are both positional and keyword
    return arg["x"]+arg["x"]+arg["y"]
foo(context) # OK
foo({"x": 5, "y": -2}) # OK
foo(arg={"x": 5, "y": -2})
# foo(x=5, y=-2) # Not OK, foo expects no keyword arguments (other than context)

def bar(**kwargs: int) -> int:
    from typing import reveal_type
    reveal_type(kwargs) # kwargs: dict[str, int]
    return kwargs["x"]+kwargs["x"]+kwargs["y"]
# bar(context) # Not OK, bar does not expect a positional argument
bar(**context) # OK, spread the dictionary into kw arguments
#                The runtime will do the unpacking, and repacking, creating a new dict.

def foo2(arg: dict[str, int]) -> int:
    return foo(arg)+foo(arg)
    #          ^^^      ^^^ the value for both is the reference to the same arg object.

def bar2(**kwargs: int) -> int:
    return bar(**kwargs)+bar(**kwargs)
    #          ^^^^^^^^      ^^^^^^^^ kwargs dict unpacked twice and two dicts created

