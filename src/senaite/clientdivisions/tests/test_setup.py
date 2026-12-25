# -*- coding: utf-8 -*-
"""Setup tests for this package."""
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from senaite.clientdivisions.testing import SENAITE_CLIENTDIVISIONS_INTEGRATION_TESTING  # noqa: E501

import unittest


try:
    from Products.CMFPlone.utils import get_installer
except ImportError:
    get_installer = None


class TestSetup(unittest.TestCase):
    """Test that senaite.clientdivisions is properly installed."""

    layer = SENAITE_CLIENTDIVISIONS_INTEGRATION_TESTING

    def setUp(self):
        """Custom shared utility setup for tests."""
        self.portal = self.layer['portal']
        if get_installer:
            self.installer = get_installer(self.portal, self.layer['request'])
        else:
            self.installer = api.portal.get_tool('portal_quickinstaller')

    def test_division_id_format_on_dx_setup(self):
        from senaite.clientdivisions.setuphandlers import setup_id_formatting
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        setup = self.portal.setup
        formats = list(setup.getIDFormatting())
        divisions = [r for r in formats if r["portal_type"] == "Division"]
        self.assertEqual([r["form"] for r in divisions], ["DVN{seq:06d}"])
        divisions[0]["form"] = "CUSTOM{seq:06d}"
        setup.setIDFormatting(formats)
        setup_id_formatting(self.portal)
        self.assertEqual([r["form"] for r in setup.getIDFormatting()
                          if r["portal_type"] == "Division"],
                         ["CUSTOM{seq:06d}"])

    def test_client_division_types_and_action(self):
        client = self.portal.portal_types["Client"]
        for name in ("Division", "Divisions"):
            self.assertIn(name, client.allowed_content_types)
        self.assertEqual([a.id for a in client.listActions()].count("divisions"),
                         1)

    def test_divisions_page_requires_addon_layer(self):
        from bika.lims.interfaces import IClient
        from senaite.clientdivisions.interfaces import (
            ISenaiteClientdivisionsLayer)
        from senaite.core.interfaces import ISenaiteCore
        from zope.component import getSiteManager
        from zope.interface import Interface

        lookup = getSiteManager().adapters.lookup
        self.assertIsNone(lookup((IClient, ISenaiteCore),
                                 Interface, "divisions"))
        self.assertIsNotNone(lookup((IClient, ISenaiteClientdivisionsLayer),
                                    Interface, "divisions"))

    def test_division_creation_allowed_when_installed(self):
        from OFS.event import ObjectWillBeAddedEvent
        from senaite.clientdivisions.content.division import Division
        from zope.event import notify

        notify(ObjectWillBeAddedEvent(Division("division"),
                                      self.portal.clients, "division"))

    def test_product_installed(self):
        """Test if senaite.clientdivisions is installed."""
        self.assertTrue(self.installer.isProductInstalled(
            'senaite.clientdivisions'))

    def test_browserlayer(self):
        """Test that ISenaiteClientdivisionsLayer is registered."""
        from senaite.clientdivisions.interfaces import (
            ISenaiteClientdivisionsLayer)
        from plone.browserlayer import utils
        self.assertIn(
            ISenaiteClientdivisionsLayer,
            utils.registered_layers())


class TestUninstall(unittest.TestCase):

    layer = SENAITE_CLIENTDIVISIONS_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer['portal']
        if get_installer:
            self.installer = get_installer(self.portal, self.layer['request'])
        else:
            self.installer = api.portal.get_tool('portal_quickinstaller')
        roles_before = api.user.get_roles(TEST_USER_ID)
        setRoles(self.portal, TEST_USER_ID, ['Manager'])
        self.installer.uninstallProducts(['senaite.clientdivisions'])
        setRoles(self.portal, TEST_USER_ID, roles_before)

    def test_client_division_configuration_removed(self):
        client = self.portal.portal_types["Client"]
        self.assertNotIn("divisions", [a.id for a in client.listActions()])
        for name in ("Division", "Divisions"):
            self.assertNotIn(name, client.allowed_content_types)
        self.assertIn("AnalysisRequest", client.allowed_content_types)

    def test_division_creation_disabled(self):
        from AccessControl import Unauthorized
        from senaite.clientdivisions.content.division import Division
        from senaite.clientdivisions.content.divisions import Divisions

        folder = self.portal.portal_types.get("Divisions")
        if folder is not None:
            self.assertFalse(folder.global_allow)
            self.assertNotIn("Division", folder.allowed_content_types)
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        for obj in (Division("division"), Divisions("divisions")):
            self.assertRaises(Unauthorized, self.portal._setObject,
                              obj.getId(), obj)
            self.assertNotIn(obj.getId(), self.portal.objectIds())

    def test_product_uninstalled(self):
        """Test if senaite.clientdivisions is cleanly uninstalled."""
        self.assertFalse(self.installer.isProductInstalled(
            'senaite.clientdivisions'))

    def test_browserlayer_removed(self):
        """Test that ISenaiteClientdivisionsLayer is removed."""
        from senaite.clientdivisions.interfaces import \
            ISenaiteClientdivisionsLayer
        from plone.browserlayer import utils
        self.assertNotIn(
            ISenaiteClientdivisionsLayer,
            utils.registered_layers())


class TestClientSampleFilter(unittest.TestCase):

    layer = SENAITE_CLIENTDIVISIONS_INTEGRATION_TESTING

    def test_filter_follows_request_layer(self):
        from senaite.clientdivisions.browser.overrides.client import (
            ClientAnalysisRequestsView)
        from senaite.clientdivisions.interfaces import (
            ISenaiteClientdivisionsLayer)
        from zope.interface import alsoProvides
        from zope.interface import noLongerProvides

        request = self.layer["request"]
        context = self.layer["portal"].clients
        original = ISenaiteClientdivisionsLayer.providedBy(request)
        if not original:
            alsoProvides(request, ISenaiteClientdivisionsLayer)
        try:
            view = ClientAnalysisRequestsView(context, request)
            self.assertEqual(view.contentFilter["getDivisionUID"], "")
            noLongerProvides(request, ISenaiteClientdivisionsLayer)
            view = ClientAnalysisRequestsView(context, request)
            self.assertNotIn("getDivisionUID", view.contentFilter)
            self.assertIn("path", view.contentFilter)
        finally:
            if original and not ISenaiteClientdivisionsLayer.providedBy(request):
                alsoProvides(request, ISenaiteClientdivisionsLayer)
            if not original and ISenaiteClientdivisionsLayer.providedBy(request):
                noLongerProvides(request, ISenaiteClientdivisionsLayer)
