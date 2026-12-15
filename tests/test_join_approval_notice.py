import unittest
from unittest.mock import patch

import clubgg_bot as bot


# Real OCR of the ClubGG screens captured live on 2026-12-01 (club 327219).
APPROVAL_SCREEN = ("ClubGG Search Club Club Circus (ID : 327219) CLUB Free Level Club Master EspritLibre "
                   "Club Members 98 Players You have joined. The club can be used after the master's approval. Confirm x")
LOBBY_SCREEN = ("@ ClubGG mxrvktplq330 Q Search Club NPN massiv NPN MASSIV (ID : 924529) 745 $230,000 x 306 "
                "ROAD TO WSOP CIRCUIT Club Live Event Stage I Stage 2")
SEARCH_RESULT_SCREEN = ("ClubGG Search Club Club Circus (ID : 327219) Club Master EspritLibre Club Members 98 Players Join")


class ApprovalNoticeTextTests(unittest.TestCase):
    def test_real_approval_notice_matches(self):
        self.assertTrue(bot.approval_dialog_text_matches(APPROVAL_SCREEN))

    def test_lobby_and_search_result_do_not_match(self):
        # "Club Master" alone (search result header) must not count as approval.
        for text in (LOBBY_SCREEN, SEARCH_RESULT_SCREEN, "", None):
            with self.subTest(text=text):
                self.assertFalse(bot.approval_dialog_text_matches(text))

    def test_unreadable_capture_is_not_pending(self):
        with patch.object(bot, 'force_foreground_window'), patch.object(bot, 'find_clubgg_hwnd', return_value=1), \
             patch.object(bot.time, 'sleep'), patch.object(bot, 'capture_clubgg_window_image', return_value=None):
            self.assertFalse(bot.join_approval_dialog_visible())


if __name__ == '__main__':
    unittest.main()
