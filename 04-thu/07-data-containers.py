"""
Discussion of suitable low-level structured data containers:

- tuples
- dataclasses
- typed dictionaries
- typing variadic args and kwargs

"""

# Warning: For the assignment, don't use custom classes for data containers.
# If there is little/no logic associated, use one of the options below instead.

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, NotRequired, Self, TypedDict, Unpack

# ❌ Classic example of how to waste marks in your assignment.
# 1. Using a bare custom class for data only, no logic.
class BadVec2:
    # 2. Now this class has publicly settable attributes.
    x: int
    y: int
    # 3. Now you waste 5 more lines for a custom constructor.
    def __new__(cls, x: int, y: int) -> Self:
        self = object.__new__(cls)
        self.x = x
        self.y = y
        return self
    # 4. Maybe you waste more lines for __eq__ or __str__ or __hash__

# ✔️ Good option #1: dataclasses (for when you really want a class)
# For data that is passed around in your library, I heavily recommend using frozen+slots
# https://docs.python.org/3.13/library/dataclasses.html#dataclasses.dataclass
@dataclass(frozen=True, slots=True) # frozen = immutable (+ hashable)
class Vec2:
    x: int
    y: int

# Constructor automatically implemented:
v = Vec2(2, 3)

# Representation automatically implemented:
print(f"{v = }") # v = Vec2(x=2, y=3)

# Hashing automatically implemented (if frozen=True):
d = {Vec2(0, 0): 1, Vec2(0, 1): 0, Vec2(1, 0): 0} # ✔️ Vec2 instances are hashable

assert not hasattr(v, "__dict__") # ✔️ class is slotted, as requested

# ✔️ Good option #2: typed dictionaries (for when you want JSON-like data)
# Unlike dataclasses, this is a structural type:
# - aka an interface (pre Java 8)
# - aka an object literal type (in JS)
# Instances are just dictionaries, not custom constructor, no overhead at runtime.
# It's just a static typechecking thing.
class Vec2Data(TypedDict):
    x: int
    y: int

v_data: Vec2Data = {"x": 2, "y": 3} # instance is just a dictionary
print(f"{v_data = }") # No surprise: {'x': 2, 'y': 3}

# A classic example of typed dictionary usage is JSON data.
# Another classic example of type dictionary usage are kwargs for functions.

# Example taken from the Kraken Rest API
# https://docs.kraken.com/api/docs/rest-api/get-ohlc-data

# Literal types: one of a finite set of literal values
type OHLCInterval = Literal[1, 5, 15, 30, 60, 240, 1440, 10080, 21600]
"""Limited set of allowed values for OHLC data intervals (in seconds)."""

type Timestamp = int
"""Type alias to add semantics to integer timestamps."""

class OHLCDatapoint(TypedDict):
    """Data for a single OHLC datapoint."""
    time: Timestamp
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    vwap: Decimal
    volume: Decimal
    count: int

class OHLCResponse(TypedDict):
    """Responds to an OHLC query."""
    last: Timestamp
    data: list[OHLCDatapoint]

# def get_ohlc_data(
#     pair: str,
#     interval: OHLCInterval = 1,
#     since: int = 0
# ) -> OHLCResponse:
#     raise NotImplementedError() # just a dummy example

# request = {"pair": "BTCUSD", "interval": 1, "since": 0}
# response = get_ohlc_data(**request) # typechecking error (request: dict[str, Any])

# class OHLCRequest(TypedDict):
#     pair: str
#     interval: OHLCInterval
#     since: int

# request: OHLCRequest = {"pair": "BTCUSD", "interval": 1, "since": 0} # OK
# response = get_ohlc_data(**request) # OK: static typechecker knows kwargs work.

# request = {"pair": "BTCUSD", "interval": 1}
# # type error: Missing key "since" for TypedDict "OHLCRequest"

# Now I redesign OHLCRequest and get_ohlc_data to support optionality.

class OHLCRequest(TypedDict):
    # By default, total=True, which means all keys are required.
    pair: str
    interval: NotRequired[OHLCInterval]
    since: NotRequired[int]
    #      ^^^^^^^^^^^ hint to typecheckers that key is not required

request: OHLCRequest = {"pair": "BTCUSD", "interval": 1} # OK: 'since' is optional

# The nice part about using typed dictionaries and Unpack for kwargs
# is that it makes for modular API design: all you have to do is update OHLCRequest,
# the arguments to get_ohlc_data are automatically matching.
def get_ohlc_data(**args: Unpack[OHLCRequest]) -> OHLCResponse:
    pair = args["pair"] # required
    # interval = args.get("interval", 1) # optional with default
    interval = args["interval"] if "interval" in args else 1
    # since = args.get("since", 0) # optional with default
    since = args["since"] if "since" in args else 0
    # I will lament the absence of dictionary destructuring in Python.
    # I don't know what they're thinking, it's such a common feature,
    # why not introduce it. Rant over.
    # One day, we will have it.
    raise NotImplementedError() # just a dummy example

response = get_ohlc_data(**request)

# Note: this is now pretty much the recommended design for JSON-facing APIs.

# The reason why kwargs are nicer than just passing the request dictionary
# is that Python users of the function are still able to call by name:

response = get_ohlc_data(pair="BTCUSD", interval=1)

# Without unpack you'd force Python code to look like this instead:
# response = get_ohlc_data({"pair": "BTCUSD", "interval": 1})
# Additionally, you're unnecessarily creating, destructuring and destroying a dict.
# If your implementation is never meant to be used "by hand", and always receives a dict,
# then it's actually better to pass the dict directly without destructuring.

# ✔️ Good option #3: tuples (for ordered, unnamed data)
# For example, fixed vector data is modelled well by a tuple
# Who cares if it's called (x, y, z) or (r, g, b)

type Vec3Coords = tuple[int, int, int]
"""Type alias for 3-dim integer vector coordinates."""

w_coords: Vec3Coords = (1, 2, 3) # value is just a tuple, no heavy machinery
print(f"{w_coords = }") # No surprise: (1, 2, 3)

def vec3_add(u: Vec3Coords, v: Vec3Coords) -> Vec3Coords:
    return (u[0] + v[0], u[1] + v[1], u[2] + v[2])

def vec3_inner(u: Vec3Coords, v: Vec3Coords) -> int:
    # Nice thing about tuples is that they support destructuring (and are cheap):
    ux, uy, uz = u
    vx, vy, vz = v
    return ux*vx+uy*vy+uz*vz

# def vec3_sum(x: int, y: int, z: int) -> int:
#     return x+y+z # this is silly, but I'm hungry and it's 12:13 on a Thursday.

# For functions which clearly have structured positional data as input,
# there is an unpack option akin to typed dictionaries, but using tuples.

def vec3_sum(*args: Unpack[Vec3Coords]) -> int:
    # Again: this is silly, but I'm hungry and it's 12:13 on a Thursday.
    x, y, z = args
    return x+y+z

# Another nice feature is that you can destructure/spread tuples
# and pass the components as positional arguments to functions.
print(f"{vec3_sum(*w_coords) = }")
print(f"{vec3_sum(1, 2, 3) = }")

# def mymax(lhs: int, rhs: int) -> int:
#     return lhs if lhs >= rhs else rhs

# mymax(2, 3)

