# -*- coding: utf-8 -*-
from senaite.core.tests.layers import BASE_LAYER_FIXTURE
from plone.app.robotframework.testing import REMOTE_LIBRARY_BUNDLE_FIXTURE
from plone.app.testing import (
    applyProfile,
    FunctionalTesting,
    IntegrationTesting,
    PloneSandboxLayer,
)
from plone.testing import z2

import senaite.clientdivisions
import transaction


class SenaiteClientdivisionsLayer(PloneSandboxLayer):

    defaultBases = (BASE_LAYER_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        # Load any other ZCML that is required for your tests.
        # The z3c.autoinclude feature is disabled in the Plone fixture base
        # layer.
        self.loadZCML(package=senaite.clientdivisions)
        z2.installProduct(app, "senaite.clientdivisions")

    def setUpPloneSite(self, portal):
        applyProfile(portal, 'senaite.clientdivisions:default')
        transaction.commit()


SENAITE_CLIENTDIVISIONS_FIXTURE = SenaiteClientdivisionsLayer()


SENAITE_CLIENTDIVISIONS_INTEGRATION_TESTING = IntegrationTesting(
    bases=(SENAITE_CLIENTDIVISIONS_FIXTURE,),
    name='SenaiteClientdivisionsLayer:IntegrationTesting',
)


SENAITE_CLIENTDIVISIONS_FUNCTIONAL_TESTING = FunctionalTesting(
    bases=(SENAITE_CLIENTDIVISIONS_FIXTURE,),
    name='SenaiteClientdivisionsLayer:FunctionalTesting',
)


SENAITE_CLIENTDIVISIONS_ACCEPTANCE_TESTING = FunctionalTesting(
    bases=(
        SENAITE_CLIENTDIVISIONS_FIXTURE,
        REMOTE_LIBRARY_BUNDLE_FIXTURE,
        z2.ZSERVER_FIXTURE,
    ),
    name='SenaiteClientdivisionsLayer:AcceptanceTesting',
)
