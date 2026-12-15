import unittest
from unittest.mock import patch

import clubgg_bot as bot


class ClubRefFieldsTests(unittest.TestCase):
    def test_target_fields_digits_only_and_club_id_defaults_to_code(self):
        fields = bot.club_ref_fields({"club_code": "3272-19", "club_name": None})
        self.assertEqual({"club_code": "327219", "club_id": "327219"}, fields)

    def test_saved_club_carries_dashboard_id_and_name(self):
        target = {"club_code": "924529", "club_id": "924529", "club_name": "hj",
                  "dashboard_club_id": "8f6a2c1e-0000-4000-8000-000000000001"}
        self.assertEqual(target, bot.club_ref_fields(target))

    def test_falls_back_to_result_and_never_invents_a_club(self):
        self.assertEqual({"club_code": "327219", "club_id": "327219"},
                         bot.club_ref_fields(None, {"club_code": "327219"}))
        self.assertEqual({}, bot.club_ref_fields(None, None))
        self.assertEqual({}, bot.club_ref_fields({"club_code": "--"}))

    def test_failure_update_names_the_club(self):
        with patch.object(bot, "update_animator_fields") as update:
            bot.update_animator_for_club_access_failure(
                "a1", task_id="t1", current_task="join_club",
                result={"club_join_status": "failed"}, target={"club_code": "327219"})
        kwargs = update.call_args.kwargs
        self.assertEqual("327219", kwargs["club_code"])
        self.assertEqual("327219", kwargs["club_id"])
        self.assertEqual("failed", kwargs["club_join_status"])


if __name__ == "__main__":
    unittest.main()
