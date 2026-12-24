import unittest

from agent_knowledge import (
    get_agent_policy,
    get_knowledge_sources,
    get_static_editorial_defaults,\n    get_editorial_method,\n    build_system_rules,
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

    def test_manual_and_kit_rules_are_injected_as_operational_method(self):\n        method = get_editorial_method()\n        self.assertIn("source_integrity", method)\n        self.assertIn("approval_delivery", method)\n        rules = build_system_rules()\n        self.assertEqual([x["id"] for x in rules["approved_sources"]],\n                         ["manual-mestre", "kit-edicao"])\n        self.assertFalse(rules["hard_policy"]["motion_default"])\n\n    def test_policy_is_returned_as_copy(self):
        policy = get_agent_policy()
        policy["motion_default"] = True
        self.assertFalse(get_agent_policy()["motion_default"])


if __name__ == "__main__":
    unittest.main()
