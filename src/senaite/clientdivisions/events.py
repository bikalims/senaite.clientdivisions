# -*- coding: utf-8 -*-
from AccessControl import Unauthorized
from plone.browserlayer.interfaces import ILocalBrowserLayerType
from senaite.clientdivisions.config import PRODUCT_NAME
from zope.component import queryUtility


def require_installation(obj, event):
    """Check the site registration even for requests without browser layers."""
    if queryUtility(ILocalBrowserLayerType, name=PRODUCT_NAME) is None:
        raise Unauthorized("Client Divisions is not installed")
