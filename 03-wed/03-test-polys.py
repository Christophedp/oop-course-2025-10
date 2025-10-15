from polys import AddExpr, Var

x = Var("x")
y = Var("y")

p = (2*x-y+1)*(x+y-2)
print(f"{p = }")
print(f"{p(x=5, y=-2) = }")

# p = (2*x**2 + 4*x*y + y**2)/(-x+3*y)

# # Feature 1: build Abstract Syntax Tree
# print(f"{p = }") # (2*x**2 + 4*x*y + y**2)/(x+3*y)

# # Feature 2: implement evaluation
# print(f"{p(x=3, y=-2) = }") # 2/3

# # Feature 3: implement substitution
# q = 4*x*y
# print(f"{p.subs(y=q)}")

# Printing some details of the Expr subclass tree.

# Let's take a leaf in the subclass tree of Expr:
print(f"{AddExpr = }")
# <class 'polys.AddExpr'>

# Look at the immediate super-classes (explicitly specified by class code):
print(f"{AddExpr.__bases__ = }")
# (<class 'polys.BinOpExpr'>,)
# comes from the statement class AddExpr(BinOpExpr)

# Recursively looking at base classes of base classes,
# you get the MRO (the Method Resolution Order, i.e. the sequence of all superclasses)
# †: Linearising the superclasses is trivial on class trees (single inheritance),
#    but quite complicated for multiple inheritance (sometimes impossible).
# The algorithm is called C3 linearisation, or simply the MRO.
# (Note: I later added the Loggable mixin, so this is no longer a class tree.)
print(f"{AddExpr.__mro__ = }")
# (
#     <class 'polys.AddExpr'>,
#     <class 'polys.BinOpExpr'>,
#     <class 'polys.Expr'>,
#     <class 'polys.Loggable'>,
#     <class 'abc.ABC'>,
#     <class 'object'>
# )
