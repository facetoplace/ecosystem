import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import httpx
from starlette.requests import Request

from ecosystem.common import Denied, Identity


class IdentityTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        key = Path(folder) / 'principal.key'
        key.write_text('a' * 64)
        self.enterContext(patch.dict(os.environ, F2P_PRINCIPAL_KEY=str(key)))
        self.status = 200
        self.calls = []
        self.owner = {'account': 'a' * 24, 'binding': 'b' * 64, 'sub': 'c' * 24,
                      'manage': True, 'agent': False}

        async def upstream(request):
            self.calls.append(request)
            self.assertEqual(request.url.path, '/internal/mcp/principal')
            self.assertEqual(request.headers['x-service-key'], 'a' * 64)
            return httpx.Response(self.status, json=self.owner)

        self.identity = Identity(httpx.MockTransport(upstream))

    def request(self, secure=True, token='f2p_mcp_test'):
        headers = [(b'x-f2p-secure', b'1' if secure else b'0')]
        if token is not None:
            headers.append((b'authorization', ('Bearer ' + token).encode()))
        return Request({'type': 'http', 'method': 'POST', 'path': '/eco', 'headers': headers})

    async def test_guest_and_insecure_credentials(self):
        self.assertIsNone(await self.identity.verify(self.request(token=None)))
        for request, status in [(self.request(secure=False), 426), (self.request(token='invalid'), 401)]:
            with self.assertRaises(Denied) as caught:
                await self.identity.verify(request)
            self.assertEqual(caught.exception.status, status)
        self.assertFalse(self.calls)

    async def test_issuer_checks_every_request_and_fails_closed(self):
        owner = await self.identity.verify(self.request())
        self.assertEqual(owner.model_dump(), self.owner)
        for status, expected in [(403, 'ECOSYSTEM_KEY_REQUIRED'), (401, 'INVALID_TOKEN'),
                                 (503, 'IDENTITY_UNAVAILABLE')]:
            self.status = status
            with self.assertRaises(Denied) as caught:
                await self.identity.verify(self.request())
            self.assertEqual(caught.exception.message, expected)
        self.assertEqual(len(self.calls), 4)
