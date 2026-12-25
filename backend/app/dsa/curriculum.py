"""Curated Top-Company DSA Daily Curriculum (2 Important Interview Problems Per Day in Python).

Every problem (#1-#14) has its own problem-specific visual mode, executable sample call,
verified challenge test case, tailored 6-beat Telugu-English narration, and exact closing CTA.
"""

from typing import Any, Dict, List

from backend.app.dsa.curriculum_extra import EXTRA_DSA_PROBLEMS
from backend.app.dsa.h3_skill import build_dsa_h3_prompts, build_dsa_shot_table
from backend.app.dsa.models import DSABeatSpec, DSAProblemPackage


_LC_SLUG_BY_NUMBER: Dict[int, str] = {
    42: "trapping-rain-water",
    11: "container-with-most-water",
    53: "maximum-subarray",
    121: "best-time-to-buy-and-sell-stock",
    20: "valid-parentheses",
    238: "product-of-array-except-self",
    322: "coin-change",
    56: "merge-intervals",
    33: "search-in-rotated-sorted-array",
    3: "longest-substring-without-repeating-characters",
    739: "daily-temperatures",
    198: "house-robber",
    215: "kth-largest-element-in-an-array",
    200: "number-of-islands",
}


CLOSING_CTA_NARRATE = (
    "Ilanti questions Google, Amazon, Netflix lanti top companies lo roju aduguthuntaru. "
    "Ee questions gurinchi telusukovalante maa page ni follow avvandi. "
    "Ee questions anni meeku PDF roopam lo kavalante comment lo PDF ani type cheyyandi. "
    "PDF meeku neruga andhutundhi. Follow avvadam matram marchipokandi!"
)

CLOSING_CAPTION_TELUGU = (
    "ఇలాంటి questions గూగుల్, అమెజాన్, నెట్‌ఫ్లిక్స్ వంటి టాప్ కంపెనీల్లో రోజూ అడుగుతుంటారు.\n\n"
    "ఈ ప్రశ్నల గురించి తెలుసుకోవాలంటే మా పేజీని ఫాలో అవ్వండి.\n\n"
    "ఈ ప్రశ్నలన్నీ మీకు PDF రూపంలో కావాలంటే కామెంట్‌లో **PDF** అని టైప్ చేయండి. PDF మీకు నేరుగా అందుతుంది.\n\n"
    "ఫాలో అవ్వడం మాత్రం మర్చిపోకండి!"
)


RAW_DSA_PROBLEMS: List[Dict[str, Any]] = [
    # =========================================================================
    # DAY 1 — SLOT 1 & SLOT 2
    # =========================================================================
    {
        "problem_index": 1,
        "slot_day": 1,
        "slot_number": 1,
        "leetcode_number": 42,
        "title": "Trapping Rain Water",
        "difficulty": "Hard",
        "companies": ["Google", "Amazon", "Meta"],
        "pattern": "Two Pointers",
        "visual_mode": "water_bars",
        "expected_output": "6",
        "sample_input_repr": "[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]",
        "sample_python_call": "trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1])",
        "challenge_python_call": "trap([3, 0, 2, 0, 4])",
        "problem_statement_simple": (
            "Given elevation bar heights height = [0,1,0,2,1,0,1,3,2,1,2,1], compute total units of rainwater trapped between bars after raining."
        ),
        "intuition_summary": (
            "Water above any bar i equals min(max_left, max_right) - height[i]. "
            "Move the pointer on the smaller side inward so you compute exact trapped water in O(N) time and O(1) space."
        ),
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def trap(h):\n"
            "    l, r = 0, len(h) - 1\n"
            "    lm = rm = water = 0\n"
            "    while l < r:\n"
            "        if h[l] < h[r]:\n"
            "            lm = max(lm, h[l])\n"
            "            water += lm - h[l]; l += 1\n"
            "        else:\n"
            "            rm = max(rm, h[r])\n"
            "            water += rm - h[r]; r -= 1\n"
            "    return water"
        ),
        "challenge_question": "For heights [3, 0, 2, 0, 4], how many units of rainwater get trapped?",
        "challenge_answer": "7",
        "comment_keyword": "PDF",
        "beats": [
            {
                "beat_number": 1,
                "beat_type": "hook",
                "duration_sec": 9.0,
                "title_top": "GOOGLE • AMAZON • META",
                "title_highlight": "TRAPPING RAIN WATER",
                "pill_badges": ["LEETCODE #42", "O(N) TWO POINTERS"],
                "visual_mode": "water_bars",
                "array_values": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
                "water_levels": [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 0],
                "expected_output": "6",
                "sfx": "chime",
                "narration_tenglish": (
                    "Google, Amazon lanti top companies interviews lo 90 percent mandhi confuse ayye famous question idhi! "
                    "Ee buildings madhya entha rainwater store avtundho cheppagalaru?"
                ),
            },
            {
                "beat_number": 2,
                "beat_type": "wrong_guess",
                "duration_sec": 8.5,
                "title_top": "QUICK GUESS — 3 SECONDS!",
                "title_highlight": "RENDU WRONG!",
                "wrong_badges": ["10?", "4?"],
                "visual_mode": "water_bars",
                "array_values": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
                "water_levels": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                "active_indices": [3, 7],
                "expected_output": "6",
                "sfx": "buzzer",
                "narration_tenglish": (
                    "Three seconds time tiskondi! Ten annara? Four annara? Rendu wrong! "
                    "Chala mandhi freshers total gaps count chesi ikkade fail avtharu."
                ),
            },
            {
                "beat_number": 3,
                "beat_type": "intuition",
                "duration_sec": 10.5,
                "title_top": "THE CORE TRICK",
                "title_highlight": "MIN(LEFT MAX, RIGHT MAX)",
                "equation_badges": ["Water[i] = min(L_max, R_max) - H[i]"],
                "visual_mode": "water_bars",
                "array_values": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
                "water_levels": [0, 0, 1, 0, 1, 2, 1, 0, 0, 0, 0, 0],
                "active_indices": [5, 7],
                "arc_from": 3,
                "arc_to": 7,
                "expected_output": "6",
                "sfx": "pop",
                "narration_tenglish": (
                    "Trick chala simple! Oka building paina entha water nilusthundho — "
                    "daani left lo tallest wall, and right lo tallest wall lo minimum height decide chesthundhi!"
                ),
            },
            {
                "beat_number": 4,
                "beat_type": "step_build",
                "duration_sec": 13.5,
                "title_top": "TWO POINTERS IN ACTION",
                "title_highlight": "TOTAL WATER = 6 UNITS",
                "equation_badges": ["1 + 1 + 2 + 1 + 1 = 6"],
                "visual_mode": "water_bars",
                "array_values": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
                "water_levels": [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 0],
                "active_indices": [2, 4, 5, 6, 9],
                "coin_badges": {2: "+1", 4: "+1", 5: "+2", 6: "+1", 9: "+1"},
                "arc_from": 1,
                "arc_to": 9,
                "expected_output": "6",
                "sfx": "pop",
                "narration_tenglish": (
                    "Left pointer L, Right pointer R inward move chesthe — gap by gap plus 1, plus 1, plus 2, plus 1, "
                    "and right nunchi plus 1 add ayyi exact ga 6 units water store avtundhi!"
                ),
            },
            {
                "beat_number": 5,
                "beat_type": "code_drop",
                "duration_sec": 13.5,
                "title_top": "PYTHON OPTIMAL SOLUTION",
                "title_highlight": "TIME O(N) • SPACE O(1)",
                "equation_badges": ["Time: O(N)", "Space: O(1)"],
                "visual_mode": "water_bars",
                "array_values": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
                "water_levels": [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 0],
                "expected_output": "6",
                "code_filename": "trap_rain_water.py",
                "code_lines": [
                    "def trap(h):",
                    "    l, r = 0, len(h) - 1",
                    "    lm = rm = water = 0",
                    "    while l < r:",
                    "        if h[l] < h[r]:",
                    "            lm = max(lm, h[l])",
                    "            water += lm - h[l]; l += 1",
                    "        else:",
                    "            rm = max(rm, h[r])",
                    "            water += rm - h[r]; r -= 1",
                    "    return water",
                ],
                "active_code_lines": [4, 5, 6, 7],
                "show_code_card": True,
                "sfx": "keyboard",
                "narration_tenglish": (
                    "Python lo idhi chala clean two-pointer code! Smaller wall side ni move chesukuntu lm, rm update chesthe "
                    "okkate loop lo O of N time and O of 1 space lo solve avtundhi!"
                ),
            },
            {
                "beat_number": 6,
                "beat_type": "challenge",
                "duration_sec": 14.0,
                "title_top": "COMMENT 'PDF' FOR NOTES",
                "title_highlight": "[3, 0, 2, 0, 4] = ?",
                "pill_badges": ["COMMENT 'PDF'", "FOLLOW FOR MORE"],
                "visual_mode": "water_bars",
                "array_values": [3, 0, 2, 0, 4],
                "water_levels": [0, 3, 1, 3, 0],
                "active_indices": [1, 2, 3],
                "coin_badges": {1: "?", 2: "?", 3: "?"},
                "expected_output": "6",
                "sfx": "success_ding",
                "narration_tenglish": (
                    "Meeru try cheyyandi! Buildings 3, 0, 2, 0, 4 lo enni units water store avtundho comment cheyyandi! "
                    + CLOSING_CTA_NARRATE
                ),
            },
        ],
    },
    {
        "problem_index": 2,
        "slot_day": 1,
        "slot_number": 2,
        "leetcode_number": 11,
        "title": "Container With Most Water",
        "difficulty": "Medium",
        "companies": ["Amazon", "Google", "Meta"],
        "pattern": "Greedy Two Pointers",
        "visual_mode": "container_walls",
        "expected_output": "49",
        "sample_input_repr": "[1, 8, 6, 2, 5, 4, 8, 3, 7]",
        "sample_python_call": "maxArea([1, 8, 6, 2, 5, 4, 8, 3, 7])",
        "challenge_python_call": "maxArea([4, 3, 2, 1, 4])",
        "problem_statement_simple": "Given heights [1,8,6,2,5,4,8,3,7], pick two vertical walls forming a container holding the maximum water area.",
        "intuition_summary": "Start with widest pointers (L=0, R=8) and always shrink the shorter wall inward to search for a taller height.",
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def maxArea(h):\n"
            "    l, r, best = 0, len(h) - 1, 0\n"
            "    while l < r:\n"
            "        best = max(best, min(h[l], h[r]) * (r - l))\n"
            "        if h[l] < h[r]:\n"
            "            l += 1\n"
            "        else:\n"
            "            r -= 1\n"
            "    return best"
        ),
        "challenge_question": "What is maxArea([4, 3, 2, 1, 4])?",
        "challenge_answer": "16",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 8, 6, 2, 5, 4, 8, 3, 7],
        "hook_line": "Hi friends! Imagine cheskondi, mana daggara ilanti vertical walls unnayi — heights 1, 8, 6, 2, 5, 4, 8, 3, 7. Question simple: ye rendu walls madhya maximum water store cheyyagalam?",
        "wrong_badges": ["8 & 8?", "Check All?"],
        "wrong_line": "Chala mandhi freshers rendu pedda walls 8 and 8 pick chestharu — leda prathi pair check chesthu slow ga rastharu. Kani gap entha ekkuva unte water kuda antha ekkuva padutundhi!",
        "intuition_eq": "Water = Shorter Wall x Gap Between Walls",
        "intuition_line": "Trick chala simple! Oka finger left first wall daggara, inkoka finger right last wall daggara pettandi. Renditilo ye wall chinnaga undo daanni matrame lopaliki jarapandi!",
        "step_highlight": "MAX AREA = 7 x 7 = 49",
        "step_eq": "Wall 1 (H=8) & Wall 8 (H=7) -> Gap 7 -> 49",
        "step_line": "Step by step chuddham! Index 1 lo height 8 wall, and index 8 lo height 7 wall unnayi. Veeti madhya gap 7, and chinna wall height 7. So 7 into 7 equals 49!",
        "step_active": [1, 8],
        "step_coins": {1: "H=8", 8: "H=7"},
        "code_line": "Ippudu ee chinna Python code chuddham. First left equal zero, right equal last index. While loop lo gap into chinna height check chestham. Left chinna unte left plus 1, lekapothe right minus 1. Chala easy kadha!",
        "challenge_highlight": "[4, 3, 2, 1, 4] = ?",
        "challenge_array": [4, 3, 2, 1, 4],
        "challenge_active": [0, 4],
        "challenge_line": "Array 4, 3, 2, 1, 4 ki maximum water area entho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 2
    # =========================================================================
    {
        "problem_index": 3,
        "slot_day": 2,
        "slot_number": 1,
        "leetcode_number": 53,
        "title": "Maximum Subarray (Kadane)",
        "difficulty": "Medium",
        "companies": ["Microsoft", "Amazon", "Google"],
        "pattern": "Kadane's Algorithm",
        "visual_mode": "kadane_subarray",
        "expected_output": "6",
        "sample_input_repr": "[-2, 1, -3, 4, -1, 2, 1, -5, 4]",
        "sample_python_call": "maxSubArray([-2, 1, -3, 4, -1, 2, 1, -5, 4])",
        "challenge_python_call": "maxSubArray([5, 4, -1, 7, 8])",
        "problem_statement_simple": "Find contiguous subarray with the largest sum inside [-2,1,-3,4,-1,2,1,-5,4].",
        "intuition_summary": "If running sum drops below current number x, drop the negative prefix and restart cleanly at x.",
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def maxSubArray(nums):\n"
            "    curr = best = nums[0]\n"
            "    for x in nums[1:]:\n"
            "        curr = max(x, curr + x)\n"
            "        best = max(best, curr)\n"
            "    return best"
        ),
        "challenge_question": "What is maxSubArray([5, 4, -1, 7, 8])?",
        "challenge_answer": "23",
        "comment_keyword": "PDF",
        "visual_arrays": [-2, 1, -3, 4, -1, 2, 1, -5, 4],
        "hook_line": "Hi friends! Ee question lo manaki konni positive and minus numbers unna list icharu. Pakka pakkana unna ye konni numbers ni add chesthe highest total vasthundho kanukkovali!",
        "wrong_badges": ["Add All?", "Guess?"],
        "wrong_line": "Motham list ni kalipithe minus numbers valla total thaggipothundhi! Alane okkoka group check chesthe chala time padutundhi.",
        "intuition_eq": "Total minus ayithe -> Fresh ga start!",
        "intuition_line": "Idea chala easy! Mundhu nunchi numbers add chesthu vellandi. Eppudaithe running total zero kanna taggi minus loki pothundho, paatha total vadilesi kotha number tho fresh ga start cheyyandi!",
        "step_highlight": "[4, -1, 2, 1] -> SUM = 6",
        "step_eq": "4 + (-1) + 2 + 1 = 6",
        "step_line": "Chudandi! Mundhu negative total vadilesi, index 3 daggara nunchi 4, minus 1, 2, 1 kalipithe maximum sum exact ga 6 vasthundhi!",
        "step_active": [3, 4, 5, 6],
        "step_coins": {3: "+4", 5: "+2", 6: "=6"},
        "code_line": "Ippudu ee 5 lines Python code chudandi. curr lo running total, best lo ippati varaku high sum pettam. For loop lo paatha total taggithe x tho fresh start chestham, ledante curr plus x add chestham!",
        "challenge_highlight": "[5, 4, -1, 7, 8] = ?",
        "challenge_array": [5, 4, -1, 7, 8],
        "challenge_active": [0, 1, 3, 4],
        "challenge_line": "Array 5, 4, minus 1, 7, 8 ki maximum subarray sum entho comment cheyyandi!",
    },
    {
        "problem_index": 4,
        "slot_day": 2,
        "slot_number": 2,
        "leetcode_number": 121,
        "title": "Best Time to Buy & Sell Stock",
        "difficulty": "Easy",
        "companies": ["Amazon", "Meta", "Netflix"],
        "pattern": "Sliding Min Price",
        "visual_mode": "stock_chart",
        "expected_output": "5",
        "sample_input_repr": "[7, 1, 5, 3, 6, 4]",
        "sample_python_call": "maxProfit([7, 1, 5, 3, 6, 4])",
        "challenge_python_call": "maxProfit([9, 2, 7, 1, 8])",
        "problem_statement_simple": "Given stock prices [7,1,5,3,6,4], maximize profit with 1 buy before 1 sell.",
        "intuition_summary": "Track the lowest buy price seen so far; on every day test price - min_buy.",
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def maxProfit(prices):\n"
            "    low, best = prices[0], 0\n"
            "    for p in prices[1:]:\n"
            "        low = min(low, p)\n"
            "        best = max(best, p - low)\n"
            "    return best"
        ),
        "challenge_question": "What is maxProfit([9, 2, 7, 1, 8])?",
        "challenge_answer": "7",
        "comment_keyword": "PDF",
        "visual_arrays": [7, 1, 5, 3, 6, 4],
        "hook_line": "Hi friends! Imagine cheskondi, prathi roju oka stock price maruthondhi: 7, 1, 5, 3, 6, 4. Okka roju buy chesi, tarvata okka roju sell chesthe maximum entha profit sampadinchavachu?",
        "wrong_badges": ["7 - 1?", "Buy Day 0?"],
        "wrong_line": "Chala mandhi highest 7, lowest 1 chusi 6 profit anukuntaru! Kani Day 0 lo 7 vachaka Day 1 lo 1 vachindhi — konakunda mundhe ammalem kadha!",
        "intuition_eq": "Profit = Today Price - Lowest Buy Seen",
        "intuition_line": "Simple idea: prathi roju veltunnappudu ippati varaku chusina takkuva rate ni note cheskondi. Aa rate lo koni eeroju ammuthay entha profit vasthundho check chesthe chalu!",
        "step_highlight": "BUY AT 1 -> SELL AT 6 = +5",
        "step_eq": "Buy at 1  |  Sell at 6  ->  6 - 1 = 5",
        "step_line": "Day 1 lo takkuva price 1 daggara buy chesi, tarvata Day 4 lo price 6 ki sell chesthe 6 minus 1 equals 5 maximum profit vasthundhi!",
        "step_active": [1, 4],
        "step_coins": {1: "BUY 1", 4: "SELL 6"},
        "code_line": "Ippudu ee 5 lines Python code chudandi. low lo lowest rate, best lo highest profit store chesam. Prathi price ki low update chesi, price minus low check chesthe answer ready!",
        "challenge_highlight": "[9, 2, 7, 1, 8] = ?",
        "challenge_array": [9, 2, 7, 1, 8],
        "challenge_active": [3, 4],
        "challenge_line": "Prices 9, 2, 7, 1, 8 lo maximum profit entho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 3
    # =========================================================================
    {
        "problem_index": 5,
        "slot_day": 3,
        "slot_number": 1,
        "leetcode_number": 20,
        "title": "Valid Parentheses",
        "difficulty": "Easy",
        "companies": ["Google", "Meta", "Amazon"],
        "pattern": "Stack Matching",
        "visual_mode": "stack_brackets",
        "expected_output": "True",
        "sample_input_repr": "({[]})",
        "sample_python_call": "isValid('({[]})')",
        "challenge_python_call": "isValid('([)]')",
        "problem_statement_simple": "Check if brackets s = '({[]})' open and close in valid nested order.",
        "intuition_summary": "Push openers onto a stack; on each closer pop top and confirm it matches.",
        "time_complexity": "O(N)",
        "space_complexity": "O(N)",
        "python_code": (
            "def isValid(s):\n"
            "    st, mp = [], {')':'(', '}':'{', ']':'['}\n"
            "    for c in s:\n"
            "        if c in mp:\n"
            "            if not st or st.pop() != mp[c]:\n"
            "                return False\n"
            "        else: st.append(c)\n"
            "    return not st"
        ),
        "challenge_question": "Does '([)]' return True or False?",
        "challenge_answer": "False",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 2, 3, -3, -2, -1],
        "visual_labels": ["(", "{", "[", "]", "}", ")"],
        "hook_line": "Hi friends! Code rasetappudu manam round, curly, square brackets open and close chestham kadha! Ee question simple: ichina brackets correct order lo close ayyayo ledho ela check cheyyali?",
        "wrong_badges": ["Count Only?", "Skip Order?"],
        "wrong_line": "Kevalam enni brackets open ayyayo count chesthe saripodhu! Open aina order prakaram close avvakapothe error vasthundhi.",
        "intuition_eq": "Last Opened = Must Close First!",
        "intuition_line": "Oka books pile gurinchi aalochinchandi: chivara pettina book ne mundhu tistham kadha! Alage open bracket ni pile lo vesi, close vachinappudu paina unna daanitho match cheyyali!",
        "step_highlight": "ALL PAIRS MATCH -> VALID!",
        "step_eq": "( -> { -> [ -> ] -> } -> )  [ALL CLEAR]",
        "step_line": "First round, curly, square brackets line ga store ayyayi. Tarvata closing brackets okkokati match ayyi pile empty avtundhi — kabatti answer True!",
        "step_active": [0, 1, 2],
        "step_coins": {2: "MATCH", 5: "EMPTY"},
        "code_line": "Ippudu ee chinna Python code chudandi. st ane list lo open brackets add chestham. Close bracket ragane top value tho pair match avtundho ledho check chesi pop chestham!",
        "challenge_highlight": "isValid('([)]') = ?",
        "challenge_array": [1, 3, -1, -3],
        "challenge_labels": ["(", "[", ")", "]"],
        "challenge_active": [1, 2],
        "challenge_line": "Input '([)]' ki True vasthundha False vasthundha comment cheyyandi!",
    },
    {
        "problem_index": 6,
        "slot_day": 3,
        "slot_number": 2,
        "leetcode_number": 238,
        "title": "Product of Array Except Self",
        "difficulty": "Medium",
        "companies": ["Meta", "Apple", "Amazon"],
        "pattern": "Prefix & Suffix Products",
        "visual_mode": "prefix_array",
        "expected_output": "[24, 12, 8, 6]",
        "sample_input_repr": "[1, 2, 3, 4]",
        "sample_python_call": "productExceptSelf([1, 2, 3, 4])",
        "challenge_python_call": "productExceptSelf([2, 3, 4])",
        "problem_statement_simple": "Return array where out[i] = product of all nums except nums[i], without division.",
        "intuition_summary": "First pass stores left prefix products; second pass multiplies right suffix products in-place.",
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def productExceptSelf(nums):\n"
            "    res = [1] * len(nums)\n"
            "    pre = suf = 1\n"
            "    for i in range(len(nums)):\n"
            "        res[i] = pre; pre *= nums[i]\n"
            "    for i in range(len(nums) - 1, -1, -1):\n"
            "        res[i] *= suf; suf *= nums[i]\n"
            "    return res"
        ),
        "challenge_question": "What is productExceptSelf([2, 3, 4])?",
        "challenge_answer": "[12, 8, 6]",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 2, 3, 4],
        "visual_labels": ["24", "12", "8", "6"],
        "hook_line": "Hi friends! Mana daggara [1, 2, 3, 4] ane list undhi. Question enti ante: prathi number ni vadilesi, migatha moodu numbers ni multiply chesthe vache answers kotha list lo ivvali — kani divide operator vadakudadhu!",
        "wrong_badges": ["Divide All?", "Zero Crash!"],
        "wrong_line": "Andaru mottam multiply chesi prathi number tho divide chestharu! Kani list lo zero unte divide error vasthundhi, plus question lo division vadakudadhu ani chepparu!",
        "intuition_eq": "Answer = Left Multiply x Right Multiply",
        "intuition_line": "Chala simple idea! Oka number ki left side unna numbers product mundhu save cheskondi. Tarvata right side unna numbers product tho daanni multiply cheyyandi!",
        "step_highlight": "[24, 12, 8, 6]",
        "step_eq": "Left [1,1,2,6] x Right [24,12,4,1]",
        "step_line": "Step by step chudandi! Left product [1, 1, 2, 6] meedha right product [24, 12, 4, 1] multiply chesthe exact answer [24, 12, 8, 6] vasthundhi!",
        "step_active": [0, 1, 2, 3],
        "step_coins": {0: "24", 1: "12", 2: "8", 3: "6"},
        "code_line": "Ippudu Python code chudandi. First loop left nunchi right ki velli pre multiply store chesthundhi. Second loop right nunchi left ki velli suf tho multiply chesthundhi!",
        "challenge_highlight": "[2, 3, 4] -> ?",
        "challenge_array": [2, 3, 4],
        "challenge_active": [0, 1, 2],
        "challenge_line": "Array [2, 3, 4] ki output list em vasthundho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 4
    # =========================================================================
    {
        "problem_index": 7,
        "slot_day": 4,
        "slot_number": 1,
        "leetcode_number": 322,
        "title": "Coin Change",
        "difficulty": "Medium",
        "companies": ["Google", "Netflix", "Amazon"],
        "pattern": "Bottom-Up Dynamic Programming",
        "visual_mode": "dp_coins",
        "expected_output": "3",
        "sample_input_repr": "coins=[1, 2, 5], amount=11",
        "sample_python_call": "coinChange([1, 2, 5], 11)",
        "challenge_python_call": "coinChange([1, 3, 4], 6)",
        "problem_statement_simple": "Find minimum coins from [1, 2, 5] needed to make target amount 11.",
        "intuition_summary": "Compute dp[a] = min coins for each amount 1..target using dp[a] = min(dp[a], 1 + dp[a - coin]).",
        "time_complexity": "O(A * C)",
        "space_complexity": "O(A)",
        "python_code": (
            "def coinChange(coins, amount):\n"
            "    dp = [amount + 1] * (amount + 1)\n"
            "    dp[0] = 0\n"
            "    for a in range(1, amount + 1):\n"
            "        for c in coins:\n"
            "            if a >= c:\n"
            "                dp[a] = min(dp[a], 1 + dp[a - c])\n"
            "    return -1 if dp[amount] > amount else dp[amount]"
        ),
        "challenge_question": "Min coins from [1, 3, 4] for amount 6?",
        "challenge_answer": "2",
        "comment_keyword": "PDF",
        "visual_arrays": [0, 1, 1, 2, 2, 1, 2, 2, 3, 3, 2, 3],
        "visual_labels": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"],
        "hook_line": "Hi friends! Imagine cheskondi, mana daggara 1, 2, and 5 rupees coins unnayi. Exact ga 11 rupees ravali ante, minimum enni coins use cheyyali? Idhi mana question!",
        "wrong_badges": ["Always Big Coin?", "Wrong Count!"],
        "wrong_line": "Chala mandhi eppudu pedda coin mundhu tiskuntaru. Kani coins 1, 3, 4 tho target 6 vachinappudu pedda coin 4 tiskunte 4+1+1 = 3 coins avthayi — kani correct answer 3+3 = 2 coins!",
        "intuition_eq": "Small amounts -> Big amount!",
        "intuition_line": "Simple idea: direct 11 solve cheyyakunda, mundhu 1 rupee ki, 2 rupees ki, ala chinna amounts ki enni coins kavalo table lo save chesthu vellandi!",
        "step_highlight": "5 + 5 + 1 = 11 (3 COINS)",
        "step_eq": "dp[5]=1  ->  dp[10]=2  ->  dp[11]=3",
        "step_line": "Chudandi! 5 ki 1 coin, 10 ki rendu 5 coins. So 11 kosam 10 plus oka 1 coin kalipithe exact minimum 3 coins dorukuthundhi!",
        "step_active": [5, 10, 11],
        "step_coins": {5: "1c", 10: "2c", 11: "3c"},
        "code_line": "Ippudu ee chinna Python code chuddham. dp list lo prathi amount ki min coins save chestham. Outer loop amount 1 nunchi 11 varaku, inner loop prathi coin check chesthe exact answer 3 vasthundhi!",
        "challenge_highlight": "coins=[1,3,4], target=6 -> ?",
        "challenge_array": [1, 3, 4, 6],
        "challenge_active": [1, 2],
        "challenge_line": "Coins 1, 3, 4 tho target 6 cheyyataniki minimum enni coins kavalo comment cheyyandi!",
    },
    {
        "problem_index": 8,
        "slot_day": 4,
        "slot_number": 2,
        "leetcode_number": 56,
        "title": "Merge Intervals",
        "difficulty": "Medium",
        "companies": ["Google", "Meta", "Microsoft"],
        "pattern": "Sorting Intervals",
        "visual_mode": "intervals_gantt",
        "expected_output": "[[1, 6], [8, 10], [15, 18]]",
        "sample_input_repr": "[[1,3],[2,6],[8,10],[15,18]]",
        "sample_python_call": "merge([[1, 3], [2, 6], [8, 10], [15, 18]])",
        "challenge_python_call": "merge([[1, 4], [4, 5]])",
        "problem_statement_simple": "Merge overlapping meeting intervals [[1,3],[2,6],[8,10],[15,18]].",
        "intuition_summary": "Sort by start time; if next start <= previous end, fuse them with max(end).",
        "time_complexity": "O(N log N)",
        "space_complexity": "O(N)",
        "python_code": (
            "def merge(intervals):\n"
            "    intervals.sort()\n"
            "    res = [intervals[0]]\n"
            "    for s, e in intervals[1:]:\n"
            "        if s <= res[-1][1]:\n"
            "            res[-1][1] = max(res[-1][1], e)\n"
            "        else: res.append([s, e])\n"
            "    return res"
        ),
        "challenge_question": "Merged output for [[1,4],[4,5]]?",
        "challenge_answer": "[[1, 5]]",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 3, 2, 6, 8, 10, 15, 18],
        "hook_line": "Hi friends! Mee calendar lo meetings 1 to 3, 2 to 6, 8 to 10, and 15 to 18 unnayi anukondi. Ye meetings overlap avthunnayo vaatini kalipi clean ga rayali — adhe ee question!",
        "wrong_badges": ["Keep All 4?", "No Sorting?"],
        "wrong_line": "Time slots ni order lo pettakunda compare chesthe overlap miss ayipothundhi! Mundhu start time prakaram sort cheyyadam chala important.",
        "intuition_eq": "Next Start <= Prev End -> MERGE!",
        "intuition_line": "Simple trick: mundhu start time meedha sort cheyyandi. Next meeting start time, mundhu meeting end time kanna takkuva leda equal unte renditini kalipesthamu!",
        "step_highlight": "[1,3] + [2,6] -> [1,6]",
        "step_eq": "2 <= 3  ==>  [1, max(3,6)] = [1,6]",
        "step_line": "Step by step chudandi! 1 to 3 and 2 to 6 lo 2 anedhi 3 kanna chinnadhi kabatti merge ayyi 1 to 6 avtundhi. Migatha 8 to 10, 15 to 18 separate ga untayi!",
        "step_active": [0, 1],
        "step_coins": {0: "[1,6]"},
        "code_line": "Ippudu Python code chuddham. First intervals.sort() chestham. res lo first slot petti, loop lo next start time <= last end unte end ni extend chestham. Chala easy kadha!",
        "challenge_highlight": "merge([[1,4],[4,5]]) = ?",
        "challenge_array": [1, 4, 4, 5],
        "challenge_active": [0, 1],
        "challenge_line": "Intervals [1,4] and [4,5] merge chesthe em vasthundho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 5
    # =========================================================================
    {
        "problem_index": 9,
        "slot_day": 5,
        "slot_number": 1,
        "leetcode_number": 33,
        "title": "Search in Rotated Sorted Array",
        "difficulty": "Medium",
        "companies": ["Amazon", "Microsoft", "Meta"],
        "pattern": "Modified Binary Search",
        "visual_mode": "binary_search",
        "expected_output": "4",
        "sample_input_repr": "[4,5,6,7,0,1,2], target=0",
        "sample_python_call": "search([4, 5, 6, 7, 0, 1, 2], 0)",
        "challenge_python_call": "search([4, 5, 6, 7, 0, 1, 2], 6)",
        "problem_statement_simple": "Find target 0 inside rotated sorted array [4,5,6,7,0,1,2] in O(log N).",
        "intuition_summary": "Either left half [l..m] or right half [m..r] is strictly sorted; discard the half that cannot hold target.",
        "time_complexity": "O(log N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def search(nums, t):\n"
            "    l, r = 0, len(nums) - 1\n"
            "    while l <= r:\n"
            "        m = (l + r) // 2\n"
            "        if nums[m] == t: return m\n"
            "        if nums[l] <= nums[m]:\n"
            "            if nums[l] <= t < nums[m]: r = m - 1\n"
            "            else: l = m + 1\n"
            "        else:\n"
            "            if nums[m] < t <= nums[r]: l = m + 1\n"
            "            else: r = m - 1\n"
            "    return -1"
        ),
        "challenge_question": "Index of 6 in [4,5,6,7,0,1,2]?",
        "challenge_answer": "2",
        "comment_keyword": "PDF",
        "visual_arrays": [4, 5, 6, 7, 0, 1, 2],
        "hook_line": "Hi friends! Mana daggara [4, 5, 6, 7, 0, 1, 2] ane list undhi — idhi mundhu sorted ga undi tarvata rotate ayyindhi. Question simple: number 0 ye index lo undo fast ga kanukkovali!",
        "wrong_badges": ["Check One by One?", "Normal BS?"],
        "wrong_line": "Okko number check cheyyadam slow avtundhi. Alane normal binary search direct ga apply chesthe list rotate ayyindhi kabatti wrong answer vasthundhi!",
        "intuition_eq": "One Half Is ALWAYS Sorted!",
        "intuition_line": "Smart trick idhi: middle element daggara list ni rendu halves cheste, kanisam oka side pakka sorted ga untundhi. Mana target aa sorted side lo undho ledho chusi half skip chestham!",
        "step_highlight": "FOUND 0 AT INDEX 4",
        "step_eq": "Mid=7 (Left Sorted) -> Go Right -> Index 4",
        "step_line": "Step by step chudandi! Left side 4, 5, 6, 7 lo 0 ledhu. Kabatti right side 0, 1, 2 ki velli check chesthe exact index 4 lo 0 dorukuthundhi!",
        "step_active": [4],
        "step_coins": {4: "IDX 4"},
        "code_line": "Ippudu Python code chuddham. While loop lo middle index m teeskoni, left sorted aa right sorted aa check chestham. Target lekapothe aa side ni skip chesthe fast ga index 4 dorukuthundhi!",
        "challenge_highlight": "Index of 6 in [4,5,6,7,0,1,2] = ?",
        "challenge_array": [4, 5, 6, 7, 0, 1, 2],
        "challenge_active": [2],
        "challenge_line": "Ide array lo target 6 ye index lo undo comment cheyyandi!",
    },
    {
        "problem_index": 10,
        "slot_day": 5,
        "slot_number": 2,
        "leetcode_number": 3,
        "title": "Longest Substring Without Repeating",
        "difficulty": "Medium",
        "companies": ["Amazon", "Google", "Netflix"],
        "pattern": "Sliding Window + HashMap",
        "visual_mode": "sliding_window_chars",
        "expected_output": "3",
        "sample_input_repr": "'abcabcbb'",
        "sample_python_call": "lengthOfLongestSubstring('abcabcbb')",
        "challenge_python_call": "lengthOfLongestSubstring('pwwkew')",
        "problem_statement_simple": "Find length of longest substring without repeating characters in 'abcabcbb'.",
        "intuition_summary": "Track last index of each char; jump left pointer past the duplicate whenever repeated inside window.",
        "time_complexity": "O(N)",
        "space_complexity": "O(min(N, A))",
        "python_code": (
            "def lengthOfLongestSubstring(s):\n"
            "    seen, l, best = {}, 0, 0\n"
            "    for r, ch in enumerate(s):\n"
            "        if ch in seen and seen[ch] >= l:\n"
            "            l = seen[ch] + 1\n"
            "        seen[ch] = r\n"
            "        best = max(best, r - l + 1)\n"
            "    return best"
        ),
        "challenge_question": "Longest unique substring length of 'pwwkew'?",
        "challenge_answer": "3",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 2, 3, 1, 2, 3, 2, 2],
        "visual_labels": ["a", "b", "c", "a", "b", "c", "b", "b"],
        "hook_line": "Hi friends! Mana daggara 'abcabcbb' ane word undhi. Question simple: pakka pakkane unna letters lo, okka letter kuda repeat avvakunda vache longest piece length entha?",
        "wrong_badges": ["Use Set Only?", "Slow Loop?"],
        "wrong_line": "Motham word ni Set lo vesthe letters order pothundhi! Manaku pakka pakkane unna continuous piece matrame kavali.",
        "intuition_eq": "Repeat letter? Move Left Window!",
        "intuition_line": "Simple idea: oka window ni right side ki move chesthu vellandi. Eppudaithe letter repeat avtundho, left side ni aa paatha letter tarvataki jaripithe chalu!",
        "step_highlight": "WINDOW 'abc' -> MAX LEN = 3",
        "step_eq": "[a b c] -> repeat 'a' -> slide window",
        "step_line": "Chudandi! First 'a', 'b', 'c' lo emi repeat kaledhu — so length 3. Next malli 'a' ragane left pointer jarigi fresh ga check chestham. Highest length 3!",
        "step_active": [0, 1, 2],
        "step_coins": {2: "LEN=3"},
        "code_line": "Ippudu ee chinna Python code chuddham. seen dictionary lo prathi letter last position save chestham. Repeat kanapadithe left pointer L ni mundhuki jaripi, best length update chestham!",
        "challenge_highlight": "'pwwkew' Max Len = ?",
        "challenge_array": [1, 2, 2, 3, 4, 2],
        "challenge_labels": ["p", "w", "w", "k", "e", "w"],
        "challenge_active": [2, 3, 4],
        "challenge_line": "String 'pwwkew' lo longest non-repeating substring length entho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 6
    # =========================================================================
    {
        "problem_index": 11,
        "slot_day": 6,
        "slot_number": 1,
        "leetcode_number": 739,
        "title": "Daily Temperatures",
        "difficulty": "Medium",
        "companies": ["Meta", "Amazon", "Google"],
        "pattern": "Monotonic Stack",
        "visual_mode": "monotonic_stack",
        "expected_output": "[1, 1, 4, 2, 1, 1, 0, 0]",
        "sample_input_repr": "[73,74,75,71,69,72,76,73]",
        "sample_python_call": "dailyTemperatures([73, 74, 75, 71, 69, 72, 76, 73])",
        "challenge_python_call": "dailyTemperatures([70, 68, 75])[0]",
        "problem_statement_simple": "For each day's temperature [73,74,75,71,69,72,76,73], find days until a warmer day.",
        "intuition_summary": "Keep decreasing indices on a stack; whenever today is warmer, pop colder indices and store i - prev.",
        "time_complexity": "O(N)",
        "space_complexity": "O(N)",
        "python_code": (
            "def dailyTemperatures(t):\n"
            "    res, st = [0] * len(t), []\n"
            "    for i, temp in enumerate(t):\n"
            "        while st and temp > t[st[-1]]:\n"
            "            j = st.pop()\n"
            "            res[j] = i - j\n"
            "        st.append(i)\n"
            "    return res"
        ),
        "challenge_question": "Days wait for [70, 68, 75] at index 0?",
        "challenge_answer": "2",
        "comment_keyword": "PDF",
        "visual_arrays": [73, 74, 75, 71, 69, 72, 76, 73],
        "hook_line": "Hi friends! Ee question lo prathi roju temperature list icharu. Question simple: ee roju kanna ekkuva vedi unna roju ravataniki enni days wait cheyyalo prathi day ki cheppali!",
        "wrong_badges": ["Check All Right?", "Too Slow!"],
        "wrong_line": "Prathi roju nunchi migatha anni days loop cheyyadam chala slow avtundhi! Pedda list unte time aypothundhi.",
        "intuition_eq": "Keep Waiting Days in a Stack!",
        "intuition_line": "Simple idea: yedhi inka warmer day chudaledho aa days index ni oka stack lo pettandi. Hotter day ragane wait finish aina days anni bayatiki tisi difference rayandi!",
        "step_highlight": "75 -> 76 WAITS 4 DAYS",
        "step_eq": "Day 2 (75) waits till Day 6 (76) = 4 days",
        "step_line": "Chudandi! Day 6 lo 76 temperature ragane, Day 2 lo wait chesthunna 75 ki answer 6 minus 2 equals 4 days ani ventane fill avtundhi!",
        "step_active": [2, 6],
        "step_coins": {2: "+4d", 6: "76!"},
        "code_line": "Ippudu ee Python code chuddham. st ane list lo waiting indices pettam. Eeroju temp ekkuva unte while loop lo pop chesi, i minus j days difference res lo save chestham!",
        "challenge_highlight": "[70, 68, 75] wait at idx 0 = ?",
        "challenge_array": [70, 68, 75],
        "challenge_active": [0, 2],
        "challenge_line": "Temperatures [70, 68, 75] lo Day 0 ki enni days wait paduthundho comment cheyyandi!",
    },
    {
        "problem_index": 12,
        "slot_day": 6,
        "slot_number": 2,
        "leetcode_number": 198,
        "title": "House Robber",
        "difficulty": "Medium",
        "companies": ["Google", "Amazon", "Apple"],
        "pattern": "1D Dynamic Programming",
        "visual_mode": "dp_robber",
        "expected_output": "12",
        "sample_input_repr": "[2, 7, 9, 3, 1]",
        "sample_python_call": "rob([2, 7, 9, 3, 1])",
        "challenge_python_call": "rob([1, 2, 3, 1])",
        "problem_statement_simple": "Maximize stolen cash without robbing two adjacent houses [2,7,9,3,1].",
        "intuition_summary": "At each house choose max(skip_prev, rob_two_back + current_cash) using O(1) space.",
        "time_complexity": "O(N)",
        "space_complexity": "O(1)",
        "python_code": (
            "def rob(nums):\n"
            "    r1 = r2 = 0\n"
            "    for n in nums:\n"
            "        r1, r2 = r2, max(r1 + n, r2)\n"
            "    return r2"
        ),
        "challenge_question": "Max loot for [1, 2, 3, 1]?",
        "challenge_answer": "4",
        "comment_keyword": "PDF",
        "visual_arrays": [2, 7, 9, 3, 1],
        "hook_line": "Hi friends! Imagine cheskondi, line lo 5 illu unnayi — cash values [2, 7, 9, 3, 1]. Rule simple: pakka pakka unna rendu illu tiskokudadhu. Maximum entha cash collect cheyyagalam?",
        "wrong_badges": ["Only Odd/Even?", "7+3 = 10?"],
        "wrong_line": "Chala mandhi only odd positions leda even positions add chestharu. Kani konni sarlu rendu illu gap ichi tiskunte inka ekkuva cash vasthundhi!",
        "intuition_eq": "Pick = Skip Prev OR Two Back + Now",
        "intuition_line": "Simple logic! Prathi illu daggara rendu options: ee illu skip chesi mundhu best unchukovadam, leda rendu illu mundhu best plus ee illu cash tiskovadam!",
        "step_highlight": "2 + 9 + 1 = 12 MAX CASH",
        "step_eq": "House 0 (2) + House 2 (9) + House 4 (1) = 12",
        "step_line": "Step by step chudandi! House 0 nunchi 2, House 2 nunchi 9, and House 4 nunchi 1 tiskunte pakka pakka rule break avvakunda max 12 cash dorukuthundhi!",
        "step_active": [0, 2, 4],
        "step_coins": {0: "+2", 2: "+9", 4: "+1"},
        "code_line": "Ippudu ee 4 lines Python code chuddham. r1 lo two-back best, r2 lo previous best pettam. Loop lo max(r1 plus n, r2) update chesthe chivara exact answer 12 vasthundhi!",
        "challenge_highlight": "rob([1, 2, 3, 1]) = ?",
        "challenge_array": [1, 2, 3, 1],
        "challenge_active": [0, 2],
        "challenge_line": "Houses [1, 2, 3, 1] lo maximum cash entha vastundho comment cheyyandi!",
    },
    # =========================================================================
    # DAY 7
    # =========================================================================
    {
        "problem_index": 13,
        "slot_day": 7,
        "slot_number": 1,
        "leetcode_number": 215,
        "title": "Kth Largest Element",
        "difficulty": "Medium",
        "companies": ["Meta", "Amazon", "Google"],
        "pattern": "Min-Heap of Size K",
        "visual_mode": "min_heap",
        "expected_output": "5",
        "sample_input_repr": "[3,2,1,5,6,4], k=2",
        "sample_python_call": "findKthLargest([3, 2, 1, 5, 6, 4], 2)",
        "challenge_python_call": "findKthLargest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4)",
        "problem_statement_simple": "Find kth largest element in unsorted stream [3,2,1,5,6,4] for k=2.",
        "intuition_summary": "Maintain a min-heap of size k; smallest elements get evicted so top is always kth largest.",
        "time_complexity": "O(N log K)",
        "space_complexity": "O(K)",
        "python_code": (
            "import heapq\n"
            "def findKthLargest(nums, k):\n"
            "    hp = []\n"
            "    for n in nums:\n"
            "        heapq.heappush(hp, n)\n"
            "        if len(hp) > k:\n"
            "            heapq.heappop(hp)\n"
            "    return hp[0]"
        ),
        "challenge_question": "4th largest of [3,2,3,1,2,4,5,5,6]?",
        "challenge_answer": "4",
        "comment_keyword": "PDF",
        "visual_arrays": [3, 2, 1, 5, 6, 4],
        "hook_line": "Hi friends! Mana daggara [3, 2, 1, 5, 6, 4] ane unsorted list undhi. Question simple: mottam list sort cheyyakunda, 2nd largest number (k=2) ela find cheyyali?",
        "wrong_badges": ["Sort Everything?", "Too Much Memory!"],
        "wrong_line": "Million numbers unna list ni mottam sort chesthe chala time and memory waste avtundhi! Manaku kevalam top 2 numbers matrame kavali.",
        "intuition_eq": "Keep Only Top K Numbers!",
        "intuition_line": "Simple idea: oka small basket (min-heap) lo size k=2 varake numbers unchandi. Size 2 datagane andhulo unna chinnadhi bayatiki pampandi!",
        "step_highlight": "TOP OF HEAP (SIZE 2) = 5",
        "step_eq": "Remove 1,2,3,4  ->  Left [5, 6]  ->  Top = 5",
        "step_line": "Chudandi! Chinna numbers 1, 2, 3, 4 anni bayatiki vellipothayi. Basket lo chivara [5, 6] miguluthayi — andhulo chinna top value 5 mana 2nd largest!",
        "step_active": [3, 4],
        "step_coins": {3: "TOP=5", 4: "6"},
        "code_line": "Ippudu Python code chuddham. heapq.heappush tho number add chestham. Length k kanna ekkuva ayithe heappop tho chinnadhi tisetham. Chivara hp[0] mana answer 5!",
        "challenge_highlight": "4th largest of [3,2,3,1,2,4,5,5,6] = ?",
        "challenge_array": [3, 2, 3, 1, 2, 4, 5, 5, 6],
        "challenge_active": [5],
        "challenge_line": "Ee list lo 4th largest number ento comment cheyyandi!",
    },
    {
        "problem_index": 14,
        "slot_day": 7,
        "slot_number": 2,
        "leetcode_number": 200,
        "title": "Number of Islands",
        "difficulty": "Medium",
        "companies": ["Amazon", "Google", "Microsoft"],
        "pattern": "Grid DFS / Flood Fill",
        "visual_mode": "grid_islands",
        "expected_output": "3",
        "sample_input_repr": "4x4 grid with 3 islands",
        "sample_python_call": "numIslands([['1','1','0','0'],['1','0','0','0'],['0','0','1','1'],['1','0','0','0']])",
        "challenge_python_call": "numIslands([['1','0'],['0','1']])",
        "problem_statement_simple": "Count connected 1s (land) surrounded by 0s (water) in a 2D map grid.",
        "intuition_summary": "Whenever grid[r][c] == '1', add 1 island and flood-fill all connected 1s to '0' via DFS.",
        "time_complexity": "O(R * C)",
        "space_complexity": "O(R * C)",
        "python_code": (
            "def numIslands(g):\n"
            "    def sink(r, c):\n"
            "        if 0<=r<len(g) and 0<=c<len(g[0]) and g[r][c]=='1':\n"
            "            g[r][c] = '0'\n"
            "            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):\n"
            "                sink(r+dr, c+dc)\n"
            "    ans = 0\n"
            "    for r in range(len(g)):\n"
            "        for c in range(len(g[0])):\n"
            "            if g[r][c] == '1':\n"
            "                ans += 1; sink(r, c)\n"
            "    return ans"
        ),
        "challenge_question": "Total islands in diagonal grid [['1','0'],['0','1']]?",
        "challenge_answer": "2",
        "comment_keyword": "PDF",
        "visual_arrays": [1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0],
        "hook_line": "Hi friends! Imagine cheskondi, ee box map lo green 1 ante land, blue 0 ante water. Question chala simple: up, down, left, right kalisina land groups — ante total enni islands unnayo count cheyyali!",
        "wrong_badges": ["Count All 1s?", "Diagonal?"],
        "wrong_line": "Prathi 1 ni separate ga count cheyyakudadhu! Alane diagonal ga unna 1s kalisinavi kadhu — kevalam pakka pakka unna 1s matrame oka island.",
        "intuition_eq": "See '1' -> Count + 1 & Clear Island!",
        "intuition_line": "Simple idea: map ni scan chesthu kotha 1 kanapadagane count plus 1 cheyyandi. Tarvata aa island lo kalisina anni 1s ni 0 cheseyandi, malli double count avvakunda!",
        "step_highlight": "TOTAL ISLANDS = 3",
        "step_eq": "Island #1 + Island #2 + Island #3 = 3",
        "step_line": "Step by step chudandi! Top-left group okati, middle-right group rendu, bottom-left single land moodu — total exact 3 islands!",
        "step_active": [0, 1, 4, 10, 11, 12],
        "step_coins": {0: "#1", 10: "#2", 12: "#3"},
        "code_line": "Ippudu Python code chuddham. sink function okate island ni 0 ga marusthundhi. Outer loops lo 1 kanapadagane ans plus 1 chesi sink call chestham. Chala clear kadha!",
        "challenge_highlight": "[['1','0'],['0','1']] Islands = ?",
        "challenge_array": [1, 0, 0, 1],
        "challenge_active": [0, 3],
        "challenge_line": "Grid [[1,0],[0,1]] lo enni islands unnayo comment cheyyandi!",
    },
]


def _beats_from_problem(raw: Dict[str, Any]) -> List[DSABeatSpec]:
    """Build 6 tailored, problem-matched beats with synced code, output, visuals, and exact CTA."""
    comps = " • ".join(raw["companies"][:3]).upper()
    code_lines = raw["python_code"].splitlines()
    vals = raw["visual_arrays"]
    vlabels = raw.get("visual_labels", [])
    vmode = raw.get("visual_mode", "array_bars")
    expected_out = str(raw["expected_output"])

    return [
        DSABeatSpec(
            beat_number=1,
            beat_type="hook",
            duration_sec=11.0,
            title_top="UNDERSTAND THE QUESTION",
            title_highlight=raw["title"].upper(),
            pill_badges=[f"LEETCODE #{raw['leetcode_number']}", comps.split(" • ")[0]],
            visual_mode=vmode,
            array_values=vals,
            visual_labels=vlabels,
            active_indices=raw.get("step_active", []),
            expected_output=expected_out,
            sfx="chime",
            narration_tenglish=raw["hook_line"],
        ),
        DSABeatSpec(
            beat_number=2,
            beat_type="wrong_guess",
            duration_sec=10.0,
            title_top="COMMON MISTAKE",
            title_highlight="AVOID THIS MISTAKE!",
            wrong_badges=raw["wrong_badges"],
            visual_mode=vmode,
            array_values=vals,
            visual_labels=vlabels,
            expected_output=expected_out,
            sfx="buzzer",
            narration_tenglish=raw["wrong_line"],
        ),
        DSABeatSpec(
            beat_number=3,
            beat_type="intuition",
            duration_sec=12.5,
            title_top="SIMPLE TRICK",
            title_highlight=raw["pattern"].upper(),
            equation_badges=[raw["intuition_eq"]],
            visual_mode=vmode,
            array_values=vals,
            visual_labels=vlabels,
            active_indices=raw.get("step_active", []),
            expected_output=expected_out,
            sfx="pop",
            narration_tenglish=raw["intuition_line"],
        ),
        DSABeatSpec(
            beat_number=4,
            beat_type="step_build",
            duration_sec=14.0,
            title_top="STEP BY STEP EXAMPLE",
            title_highlight=raw["step_highlight"],
            equation_badges=[raw["step_eq"]],
            visual_mode=vmode,
            array_values=vals,
            visual_labels=vlabels,
            active_indices=raw.get("step_active", []),
            coin_badges=raw.get("step_coins", {}),
            expected_output=expected_out,
            sfx="pop",
            narration_tenglish=raw["step_line"],
        ),
        DSABeatSpec(
            beat_number=5,
            beat_type="code_drop",
            duration_sec=15.0,
            title_top="EASY PYTHON CODE",
            title_highlight=f"{raw['time_complexity']} • {raw['space_complexity']}",
            equation_badges=[f"Time: {raw['time_complexity']}", f"Space: {raw['space_complexity']}"],
            visual_mode=vmode,
            array_values=vals,
            visual_labels=vlabels,
            active_indices=raw.get("step_active", []),
            expected_output=expected_out,
            code_filename=f"lc_{raw['leetcode_number']}.py",
            code_lines=code_lines,
            active_code_lines=list(range(2, min(7, len(code_lines) + 1))),
            show_code_card=True,
            sfx="keyboard",
            narration_tenglish=raw["code_line"],
        ),
        DSABeatSpec(
            beat_number=6,
            beat_type="challenge",
            duration_sec=14.0,
            title_top="COMMENT 'PDF' FOR NOTES",
            title_highlight=raw["challenge_highlight"],
            pill_badges=["COMMENT 'PDF'", "FOLLOW FOR MORE"],
            visual_mode=vmode,
            array_values=raw.get("challenge_array", vals),
            visual_labels=raw.get("challenge_labels", vlabels),
            active_indices=raw.get("challenge_active", []),
            coin_badges={i: "?" for i in raw.get("challenge_active", [])[:2]},
            expected_output=expected_out,
            sfx="success_ding",
            narration_tenglish=f"{raw['challenge_line']} {CLOSING_CTA_NARRATE}",
        ),
    ]


def get_all_dsa_problems() -> List[DSAProblemPackage]:
    """Build all 60 DSAProblemPackages including MiniMax-H3 shot tables and prompts."""
    out: List[DSAProblemPackage] = []
    for raw in [*RAW_DSA_PROBLEMS, *EXTRA_DSA_PROBLEMS]:
        beats = [DSABeatSpec(**b) for b in raw["beats"]] if "beats" in raw else _beats_from_problem(raw)
        comps = raw["companies"]
        comp_tags = " ".join(f"#{c}" for c in comps)
        slug = raw.get("leetcode_slug") or _LC_SLUG_BY_NUMBER.get(raw["leetcode_number"], "")
        lc_url = f"https://leetcode.com/problems/{slug}/" if slug else f"https://leetcode.com/problemset/?search={raw['leetcode_number']}"
        caption = (
            f"DSA #{raw['problem_index']:02d} (LeetCode #{raw['leetcode_number']}) — {raw['title']} ({raw['difficulty']})\n\n"
            f"Pattern: {raw['pattern']} | Time: {raw['time_complexity']} | Space: {raw['space_complexity']}\n"
            f"Challenge: {raw['challenge_question']}\n\n"
            f"{CLOSING_CAPTION_TELUGU}\n\n"
            f"#Python #DSA #CodingInterview {comp_tags} #LeetCode #TopTech #TeluguTech"
        )
        shots = build_dsa_shot_table(raw["title"], comps, beats)
        h3 = build_dsa_h3_prompts(raw["title"], raw["leetcode_number"], comps, beats)
        out.append(
            DSAProblemPackage(
                problem_index=raw["problem_index"],
                slot_day=raw["slot_day"],
                slot_number=raw["slot_number"],
                leetcode_number=raw["leetcode_number"],
                leetcode_url=lc_url,
                title=raw["title"],
                difficulty=raw["difficulty"],
                companies=comps,
                pattern=raw["pattern"],
                visual_mode=raw["visual_mode"],
                expected_output=str(raw["expected_output"]),
                sample_input_repr=raw.get("sample_input_repr", ""),
                sample_python_call=raw.get("sample_python_call", ""),
                challenge_python_call=raw.get("challenge_python_call", ""),
                problem_statement_simple=raw["problem_statement_simple"],
                intuition_summary=raw["intuition_summary"],
                time_complexity=raw["time_complexity"],
                space_complexity=raw["space_complexity"],
                python_code=raw["python_code"],
                challenge_question=raw["challenge_question"],
                challenge_answer=raw["challenge_answer"],
                comment_keyword=raw["comment_keyword"],
                instagram_caption=caption,
                beats=beats,
                shot_table=shots,
                h3_prompts=h3,
            )
        )
    return out


def get_dsa_problem(problem_index: int) -> DSAProblemPackage:
    """Lookup single DSA problem by index (1..14)."""
    for pkg in get_all_dsa_problems():
        if pkg.problem_index == problem_index:
            return pkg
    raise KeyError(f"DSA problem #{problem_index} not found in curriculum.")
