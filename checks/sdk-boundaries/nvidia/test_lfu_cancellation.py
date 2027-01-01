import asyncio
import unittest

from nemoguardrails.llm.cache.lfu import LFUCache


class TestLFUCancellation(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.cache = LFUCache(maxsize=2)
        self.started = asyncio.Event()
        self.release = asyncio.Event()
        self.calls = 0
        self.fail_compute = False

    async def compute(self):
        self.calls += 1
        self.started.set()
        await self.release.wait()
        if self.fail_compute:
            raise ValueError("failed")
        return 42

    def request(self, default=None):
        return asyncio.create_task(self.cache.get_or_compute("key", self.compute, default))

    async def start_owner(self):
        owner = self.request("owner")
        await asyncio.wait_for(self.started.wait(), timeout=1)
        return owner

    async def assert_cancelled(self, task):
        with self.assertRaises(asyncio.CancelledError):
            await asyncio.wait_for(task, timeout=1)

    async def assert_recovered(self):
        self.release.set()
        self.assertEqual(await asyncio.wait_for(self.request(), timeout=1), 42)
        self.assertEqual(await asyncio.wait_for(self.request(), timeout=1), 42)
        self.assertEqual(self.calls, 2)

    async def test_cancel_waiter(self):
        owner = await self.start_owner()
        waiter = self.request()
        survivor = self.request()
        await asyncio.sleep(0)
        waiter.cancel()
        await self.assert_cancelled(waiter)

        self.release.set()
        results = await asyncio.wait_for(asyncio.gather(owner, survivor), timeout=1)
        self.assertEqual(results, [42, 42])
        self.assertEqual(await asyncio.wait_for(self.request(), timeout=1), 42)
        self.assertEqual(self.calls, 1)

    async def test_cancel_owner_without_followers(self):
        owner = await self.start_owner()
        owner.cancel()
        await self.assert_cancelled(owner)
        await self.assert_recovered()

    async def test_put_wins_during_compute(self):
        owner = await self.start_owner()
        self.cache.put("key", 99)
        self.release.set()
        self.assertEqual(await asyncio.wait_for(owner, timeout=1), 99)
        self.assertEqual(await self.request(), 99)
        self.assertEqual(self.calls, 1)

    async def test_cancel_owner(self):
        owner = await self.start_owner()
        follower = self.request()
        await asyncio.sleep(0)
        owner.cancel()
        await self.assert_cancelled(owner)
        await self.assert_cancelled(follower)
        self.assertEqual(self.calls, 1)
        await self.assert_recovered()

    async def test_failure_returns_individual_defaults(self):
        self.fail_compute = True
        owner = await self.start_owner()
        follower = self.request("follower")
        await asyncio.sleep(0)
        self.release.set()
        results = await asyncio.wait_for(asyncio.gather(owner, follower), timeout=1)
        self.assertEqual(results, ["owner", "follower"])
        self.assertEqual(self.calls, 1)

        self.fail_compute = False
        await self.assert_recovered()
