import unittest
from contextlib import ExitStack
from unittest.mock import patch

import clubgg_bot as bot


class LoginWithJoinPendingTests(unittest.TestCase):
    """2026-12-02: a login task whose auto-join ended in "awaiting the club master's
    approval" was failed with "Join club failed". Pending approval must complete."""

    def _run(self, join_result):
        animator = {"id": "a1", "name": "acct", "registration_status": "registered"}
        task = {"id": "t1", "action": "login_animator", "animator_id": "a1"}
        with ExitStack() as s:
            for name, value in [("get_bot_task_detail", {}), ("extract_bot_task", task),
                                ("extract_animator_from_task", animator), ("worker_handles_action", True),
                                ("claim_bot_task", {"success": True}), ("update_bot_task_status", None),
                                ("is_loginable_status", True), ("fetch_animator", animator),
                                ("animator_for_task", animator), ("session_belongs_to", False),
                                ("update_login_status", None),
                                ("perform_login_v2", {"success": True, "ui_ready": True}),
                                ("maybe_join_club_after_login", join_result)]:
                s.enter_context(patch.object(bot, name, return_value=value))
            complete = s.enter_context(patch.object(bot, "complete_bot_task"))
            fail = s.enter_context(patch.object(bot, "fail_bot_task"))
            bot.process_bot_task_item({"id": "t1"})
        return complete, fail

    def test_pending_approval_completes_the_login_task(self):
        complete, fail = self._run({"attempted": True, "joined": False, "pending_approval": True,
                                    "club_join_status": "pending_approval", "club_code": "511851"})
        fail.assert_not_called()
        payload = complete.call_args.args[1]
        self.assertEqual("pending_approval", payload["club_join_status"])
        self.assertEqual("511851", payload["club_code"])

    def test_real_join_failure_still_fails(self):
        complete, fail = self._run({"attempted": True, "joined": False, "club_join_error": "Join not confirmed"})
        complete.assert_not_called()
        fail.assert_called_once()


if __name__ == "__main__":
    unittest.main()
