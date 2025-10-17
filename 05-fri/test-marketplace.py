from datetime import timedelta
from decimal import Decimal
from marketplace import Marketplace
from marketplace.users import Seller
from marketplace.listings import ConcreteListing

marketplace = Marketplace()
mario = Seller()
listing = (
    ConcreteListing(marketplace, mario, 0)
    .titled("Magic Mushrooms x3")
    .described_as("These make you go big.")
    .priced_at(Decimal("10"))
)
# ... bla bla bla ...
listing.with_min_bidding_time(timedelta(days=5))

active_listing = listing.activate()
