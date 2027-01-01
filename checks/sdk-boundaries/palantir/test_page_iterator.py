import unittest

from foundry_sdk import AsyncPageIterator
from foundry_sdk import PageIterator
from foundry_sdk import ResourceIterator


class TestPageIterator(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.calls = []
        self.pages = {
            None: ("a", [1, 2]),
            "a": ("b", []),
            "b": (None, [3]),
        }

    def fetch(self, page_size, next_page_token):
        self.calls.append((page_size, next_page_token))
        return self.pages[next_page_token]

    def assert_exhausted(self, iterator, final_page):
        calls = self.calls.copy()
        for _ in range(2):
            with self.assertRaises(StopIteration):
                next(iterator)
            self.assertEqual(iterator.data, final_page)
            self.assertIsNone(iterator.next_page_token)
            self.assertEqual(self.calls, calls)

    def test_single_page(self):
        self.pages[None] = (None, [1, 2])
        iterator = PageIterator(self.fetch, page_size=2)
        self.assertEqual(list(iterator), [[1, 2]])
        self.assertEqual(self.calls, [(2, None)])
        self.assert_exhausted(iterator, [1, 2])

    def test_initial_token(self):
        iterator = PageIterator(self.fetch, page_size=2, page_token="b")
        self.assertEqual(self.calls, [(2, "b")])
        self.assertEqual(iterator.data, [3])
        self.assertIsNone(iterator.next_page_token)
        self.assertEqual(list(iterator), [[3]])
        self.assertEqual(self.calls, [(2, "b")])
        self.assert_exhausted(iterator, [3])

    def test_multiple_pages(self):
        iterator = PageIterator(self.fetch, page_size=2)
        self.assertEqual(self.calls, [(2, None)])
        self.assertEqual(iterator.data, [1, 2])
        self.assertEqual(iterator.next_page_token, "a")
        self.assertEqual(next(iterator), [1, 2])
        self.assertEqual(iterator.data, [])
        self.assertEqual(iterator.next_page_token, "b")
        self.assertEqual(next(iterator), [])
        self.assertEqual(iterator.data, [3])
        self.assertIsNone(iterator.next_page_token)
        self.assertEqual(next(iterator), [3])
        self.assertEqual(self.calls, [(2, None), (2, "a"), (2, "b")])
        self.assert_exhausted(iterator, [3])

    def test_empty_terminal_page(self):
        self.pages["a"] = (None, [])
        for cls, expected in ((PageIterator, [[1, 2], []]), (ResourceIterator, [1, 2])):
            with self.subTest(iterator=cls):
                self.calls.clear()
                iterator = cls(self.fetch)
                self.assertEqual(list(iterator), expected)
                self.assertEqual(self.calls, [(None, None), (None, "a")])
                self.assert_exhausted(iterator, [])

    def test_resource_iteration(self):
        iterator = ResourceIterator(self.fetch, page_size=2)
        self.assertEqual(list(iterator), [1, 2, 3])
        self.assertEqual(self.calls, [(2, None), (2, "a"), (2, "b")])
        self.assert_exhausted(iterator, [3])

    def test_retry_after_fetch_error(self):
        iterator = PageIterator(self.fetch)
        del self.pages["a"]
        with self.assertRaises(KeyError):
            next(iterator)
        self.assertEqual(iterator.data, [1, 2])
        self.assertEqual(iterator.next_page_token, "a")
        self.pages["a"] = (None, [3])
        self.assertEqual(list(iterator), [[1, 2], [3]])
        self.assertEqual(self.calls, [(None, None), (None, "a"), (None, "a")])
        self.assert_exhausted(iterator, [3])

    async def test_async_parity(self):
        async def fetch_async(page_size, next_page_token):
            return self.fetch(page_size, next_page_token)

        expected = [page async for page in AsyncPageIterator(fetch_async)]
        self.assertEqual(expected, [[1, 2], [], [3]])
        self.assertEqual(list(PageIterator(self.fetch)), expected)
