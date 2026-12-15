# ClubGG Registration Bot — Screenshots Guide
#
# Place your ClubGG UI screenshots here.
# The bot uses these images to find and click buttons via pyautogui.
#
# ═══════════════════════════════════════════════════════════
# REQUIRED SCREENSHOTS (take from your VPS at 1920x1080):
# ═══════════════════════════════════════════════════════════
#
# btn_join.png         → The "Join" / "Sign Up" button on the ClubGG login screen
# btn_next.png         → The "Next" button (used multiple times during registration)
# btn_verify.png       → The "Verify" button on the code entry screen
# btn_skip.png         → The "Skip" button on the survey screen
# btn_confirm.png      → The "Confirm" button at the final step
# input_email.png      → The email input field (empty state)
# input_code.png       → The first digit box of the verification code entry
# input_password.png   → The password field (empty state)
# input_nickname.png   → The nickname/display name field (empty state)
# checkbox_terms.png   → The terms & conditions checkbox (unchecked state)
#
# ═══════════════════════════════════════════════════════════
# HOW TO CAPTURE:
# ═══════════════════════════════════════════════════════════
#
# 1. Open ClubGG on the VPS (same resolution the bot will use)
# 2. Use Windows Snipping Tool (Win+Shift+S) to capture each element
# 3. Crop tightly around the button/field — no extra whitespace
# 4. Save as PNG in this folder
# 5. Test with: python -c "import pyautogui; print(pyautogui.locateOnScreen('screenshots/btn_join.png', confidence=0.8))"
#
# TIP: If confidence matching fails, try lowering confidence to 0.7 or retaking at exact screen DPI
