import unittest

from agent_knowledge import (
    get_agent_policy,
    get_knowledge_sources,
    get_static_editorial_defaults,
    assert_motion_permission,
)


class AgentKnowledgeTests(unittest.TestCase):
    def test_only_two_approved_sources(self):
        sources = get_knowledge_sources()
        self.assertEqual(len(sources), 2)
        self.assertEqual([s["id"] for s in sources],
                         ["manual-mestre", "kit-edicao"])

    def test_motion_is_off_unless_explicitly_enabled(self):
        self.assertFalse(get_agent_policy()["motion_default"])
        self.assertFalse(assert_motion_permission())
        self.assertTrue(assert_motion_permission(explicitly_enabled=True))

    def test_static_editorial_profile_has_no_animation(self):
        profile = get_static_editorial_defaults()
        self.assertFalse(profile["motion"])
        self.assertEqual(profile["animation"], "none")

    def test_policy_is_returned_as_copy(self):
        policy = get_agent_policy()
        policy["motion_default"] = True
        self.assertFalse(get_agent_policy()["motion_default"])


if __name__ == "__main__":
    unittest.main()
