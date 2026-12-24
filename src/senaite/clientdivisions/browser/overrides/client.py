# -*- coding: utf-8 -*-

from bika.lims.browser.client import ClientAnalysisRequestsView as CoreClientView
from senaite.clientdivisions.interfaces import ISenaiteClientdivisionsLayer


class ClientAnalysisRequestsView(CoreClientView):

    def __init__(self, context, request):
        super(ClientAnalysisRequestsView, self).__init__(context, request)

        # The base_view override is registered for all Bika sites.
        if ISenaiteClientdivisionsLayer.providedBy(request):
            self.contentFilter["getDivisionUID"] = ""
            self.remove_column("Division")
