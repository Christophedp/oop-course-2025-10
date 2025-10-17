"""An implementation of the marketplace backend."""

# In the assignment, this file should only contain the import and __all__.

from .marketplace import Marketplace
#    ^ all imports in the package should be relative (i.e. start with .).

__all__ = ("Marketplace",)

# Omitting the __all__ variable raises the following error on external imports:
# Module "marketplace" does not explicitly export attribute "Marketplace"
