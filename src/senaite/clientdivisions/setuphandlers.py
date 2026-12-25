# -*- coding: utf-8 -*-

from Products.CMFPlone.interfaces import INonInstallable
from zope.interface import implementer

from bika.lims import api
from senaite.clientdivisions.config import PROFILE_ID
from senaite.clientdivisions.config import logger
from senaite.core.catalog import CLIENT_CATALOG
from senaite.core.catalog import SAMPLE_CATALOG
from senaite.core.catalog import SENAITE_CATALOG
from senaite.core.setuphandlers import setup_catalog_mappings
from senaite.core.setuphandlers import setup_other_catalogs

# Tuples of (catalog, index_name, index_attribute, index_type)
INDEXES = [
    (SAMPLE_CATALOG, "getDivisionUID", "", "FieldIndex"),
    (SENAITE_CATALOG, "getBatchDivisionUID", "", "FieldIndex"),
]

CATALOG_MAPPINGS = [
    ("Division", [CLIENT_CATALOG]),
]

# Tuples of (catalog, column_name)
COLUMNS = [
    (SAMPLE_CATALOG, "getDivisionUID"),
    (SENAITE_CATALOG, "getBatchDivisionUID"),
]


ID_FORMATTING = [
    {
        "portal_type": "Division",
        "form": "DVN{seq:06d}",
        "prefix": "location",
        "sequence_type": "generated",
        "counter_type": "",
        "split_length": 1,
    }
]


@implementer(INonInstallable)
class HiddenProfiles(object):

    def getNonInstallableProfiles(self):
        """Hide uninstall profile from site-creation and quickinstaller."""
        return [
            'senaite.clientdivisions:uninstall',
        ]


def post_install(context):
    """Post install script"""
    # Do something at the end of the installation of this package.
    logger.info("SENAITE.CLIENTDIVISIONS post install handler [BEGIN]")
    profile_id = PROFILE_ID
    context = context._getImportContext(profile_id)
    portal = context.getSite()
    # _run_import_step(portal, "typeinfo", "profile-senaite.clientdivisions:default")
    setup_id_formatting(portal)
    add_division_to_client(portal)
    setup_catalogs(portal)


def uninstall(context):
    """Uninstall script"""
    remove_division_from_client(context.aq_parent)


def remove_division_from_client(portal):
    """Undo the Client configuration without deleting division content."""
    folder = portal.portal_types.get("Divisions")
    if folder is not None:
        folder.global_allow = False
        folder.allowed_content_types = tuple(
            t for t in folder.allowed_content_types if t != "Division")
    client = portal.portal_types.get("Client")
    if client is None:
        return
    indices = [i for i, action in enumerate(client.listActions())
               if action.id == "divisions"]
    if indices:
        client.deleteActions(selections=indices)
    allowed = client.allowed_content_types
    if allowed and any(t in allowed for t in ("Division", "Divisions")):
        client.allowed_content_types = [
            t for t in allowed if t not in ("Division", "Divisions")]


def setup_catalogs(portal):
    """Setup patient catalogs"""
    setup_other_catalogs(portal, indexes=INDEXES, columns=COLUMNS)
    setup_catalog_mappings(portal, catalog_mappings=CATALOG_MAPPINGS)


def setup_id_formatting(portal, format_definition=None):
    """Setup default ID formatting"""
    if not format_definition:
        logger.info("Setting up ID formatting ...")
        for formatting in ID_FORMATTING:
            setup_id_formatting(portal, format_definition=formatting)
        logger.info("Setting up ID formatting [DONE]")
        return

    setup = portal.setup
    p_type = format_definition.get("portal_type", None)
    if not p_type:
        return

    form = format_definition.get("form", "")
    if not form:
        logger.info("Param 'form' for portal type {} not set [SKIP")
        return

    logger.info("Applying format '{}' for {}".format(form, p_type))
    ids = list()
    for record in setup.getIDFormatting():
        if record.get("portal_type", "") == p_type:
            return  # Keep an existing site-specific format.
        ids.append(record)
    ids.append(format_definition)
    setup.setIDFormatting(ids)


def add_division_to_client(portal):
    pt = api.get_tool("portal_types", context=portal)
    fti = pt.get("Client")

    # add to allowed types
    allowed_types = fti.allowed_content_types
    if allowed_types:
        allowed_types = list(allowed_types)
        if "Divisions" not in allowed_types:
            allowed_types.append("Divisions")
            fti.allowed_content_types = allowed_types

    if allowed_types:
        allowed_types = list(allowed_types)
        if "Division" not in allowed_types:
            allowed_types.append("Division")
            fti.allowed_content_types = allowed_types

    actions = fti.listActions()
    action_ids = [a.id for a in actions]
    if "divisions" not in action_ids:
        fti.addAction(
            id="divisions",
            name="Divisions",
            permission="View",
            category="object",
            visible=True,
            icon_expr="string:${portal_url}/images/samplepoint.png",
            action="string:${object_url}/divisions",
            condition="",
            link_target="",
        )
