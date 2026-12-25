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
        "hook_line": "Google, Amazon, Meta interviews lo regular ga adige Container With Most Water question idhi! Ee vertical walls madhya maximum entha water store cheyyagalam?",
        "wrong_badges": ["O(N²)?", "32?"],
        "wrong_line": "Chala mandhi prathi pair check chesi O of N square rastharu — Google interview lo Time Limit Exceeded avtundhi!",
        "intuition_eq": "Area = min(H[L], H[R]) * (R - L)",
        "intuition_line": "Trick simple! Maximum width nunchi start chesi, shorter wall ni matrame lopaliki move cheyyali — endhukante shorter wall height water limit chesthundhi!",
        "step_highlight": "MAX AREA = 7 x 7 = 49",
        "step_eq": "L=1 (8), R=8 (7) -> Width 7 -> 49",
        "step_line": "Left pointer 1 daggara height 8, Right pointer 8 daggara height 7. Width 7 into min height 7 equals maximum area 49!",
        "step_active": [1, 8],
        "step_coins": {1: "H=8", 8: "H=7"},
        "code_line": "Python lo idhi chala clean two-pointer code! Height L, height R minimum into R minus L calculate chesi shorter pointer move chesthe O of N time and O of 1 space lo solve avtundhi!",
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
        "hook_line": "Positive and negative numbers unna array [-2, 1, -3, 4, -1, 2, 1, -5, 4] lo highest continuous sum entha?",
        "wrong_badges": ["Sum All?", "4?"],
        "wrong_line": "Motham array add chesthe negative values sum ni taggisthayi — andaru nested loops tho TLE తెచ్చుకుంటారు!",
        "intuition_eq": "curr = max(x, curr + x)",
        "intuition_line": "Running sum negative ayithe daanni akkade vadilesi kotha number nunchi fresh ga start cheyyadam Kadane's magic!",
        "step_highlight": "[4, -1, 2, 1] -> SUM = 6",
        "step_eq": "4 + (-1) + 2 + 1 = 6",
        "step_line": "Index 3 daggara nunchi 4, minus 1, 2, 1 kalipithe continuous subarray maximum sum exact ga 6 vasthundhi!",
        "step_active": [3, 4, 5, 6],
        "step_coins": {3: "+4", 5: "+2", 6: "=6"},
        "code_line": "Just four lines Kadane loop! O of N time and O of 1 space lo answer 6 calculate avtundhi!",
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
        "hook_line": "Stock market chart [7, 1, 5, 3, 6, 4] lo okasari buy chesi okasari sell chesthe maximum profit entha?",
        "wrong_badges": ["7 - 1?", "Buy Day 0?"],
        "wrong_line": "Peak 7 tarvata low 1 vachindhi — kani sell eppudu buy tarvate cheyyali, back in time vellalem!",
        "intuition_eq": "profit = price - min_buy_so_far",
        "intuition_line": "Ipputi varaku chusina lowest price gurthu pettukoni, prathi roju sell chesthe vache profit check cheyyali!",
        "step_highlight": "BUY AT 1 -> SELL AT 6 = +5",
        "step_eq": "Min Buy = 1  |  Max Profit = 6 - 1 = 5",
        "step_line": "Day 1 lo lowest price 1 ki buy chesi, Day 4 lo price 6 ki sell chesthe exact ga 5 profit vasthundhi!",
        "step_active": [1, 4],
        "step_coins": {1: "BUY 1", 4: "SELL 6"},
        "code_line": "Single loop lo low and best track chesthe O of N time and O of 1 space lo profit 5 vasthundhi!",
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
        "hook_line": "Python compiler lo brackets correct ga close ayyayo ledho ela check chestharu? Stack interview puzzle chuddham!",
        "wrong_badges": ["Count Only?", "Skip Order?"],
        "wrong_line": "Only bracket count check chesthe order break avtundhi — last open aina bracket mundhu close avvali!",
        "intuition_eq": "LIFO: Last Opened = First Closed",
        "intuition_line": "Opening bracket vasthe Stack lo push cheyyali, closing vasthe top match check chesi pop cheyyali!",
        "step_highlight": "ALL PAIRS MATCH -> VALID!",
        "step_eq": "( -> { -> [ -> ] -> } -> )  [EMPTY]",
        "step_line": "Openers anni stack loki push ayyi, closers tho one by one match ayyi stack empty avtundhi — so True!",
        "step_active": [0, 1, 2],
        "step_coins": {2: "MATCH", 5: "EMPTY"},
        "code_line": "Dictionary mapping and list stack tho O of N time lo clean ga bracket validation finish avtundhi!",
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
        "hook_line": "Division operator vadakunda array [1, 2, 3, 4] lo prathi index daggara migatha numbers product ela kanukkovali?",
        "wrong_badges": ["Divide by 0?", "O(N²)?"],
        "wrong_line": "Total product chesi divide chesthe zero unnapudu crash avtundhi — interview lo division allowed kuda kadhu!",
        "intuition_eq": "Out[i] = Left_Product * Right_Product",
        "intuition_line": "Oka element vadili left side product ni pass 1 lo, right side product ni pass 2 lo multiply chesthe chalu!",
        "step_highlight": "[24, 12, 8, 6]",
        "step_eq": "Prefix [1,1,2,6] * Suffix [24,12,4,1]",
        "step_line": "Left pass [1, 1, 2, 6] meedha right pass [24, 12, 4, 1] multiply chesthe exact output [24, 12, 8, 6] vasthundhi!",
        "step_active": [0, 1, 2, 3],
        "step_coins": {0: "24", 1: "12", 2: "8", 3: "6"},
        "code_line": "Two simple passes tho extra space lekunda O of N time lo answer [24, 12, 8, 6] ready!",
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
        "hook_line": "1, 2, 5 rupees coins use chesi exact ga 11 rupees ravataniki minimum enni coins padathayi?",
        "wrong_badges": ["Greedy Fails!", "4 Coins?"],
        "wrong_line": "Prathi sari greedy ga pedda coin tiskunte coins [1, 3, 4] target 6 daggara wrong answer vasthundhi!",
        "intuition_eq": "dp[a] = min(dp[a], 1 + dp[a - coin])",
        "intuition_line": "0 nunchi 11 varaku prathi chinnna amount ki minimum coins DP table lo save chesukuntu vellali!",
        "step_highlight": "5 + 5 + 1 = 11 (3 COINS)",
        "step_eq": "dp[1]=1, dp[5]=1, dp[10]=2, dp[11]=3",
        "step_line": "dp[10] ki 2 coins plus coin 1 add chesthe dp[11] lo minimum exact ga 3 coins ani dorukuthundhi!",
        "step_active": [5, 10, 11],
        "step_coins": {5: "1c", 10: "2c", 11: "3c"},
        "code_line": "Bottom-up DP table tho prathi sub-amount solve chesthe exact minimum 3 coins return avtundhi!",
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
        "hook_line": "Calendar meetings [1,3], [2,6], [8,10], [15,18] lo overlapping slots anni ela clean ga merge cheyyali?",
        "wrong_badges": ["4 Slots?", "Unsorted?"],
        "wrong_line": "Sort cheyyakunda compare chesthe out-of-order overlaps miss ayipothayi!",
        "intuition_eq": "if next_start <= prev_end: merge!",
        "intuition_line": "Mundhu start time meedha sort chesthe, overlapping intervals anni pakka pakkane vasthayi!",
        "step_highlight": "[1,3] + [2,6] -> [1,6]",
        "step_eq": "2 <= 3  ==>  [1, max(3,6)] = [1,6]",
        "step_line": "[1,3] and [2,6] lo 2 is less than 3 kabatti rendu merge ayyi [1,6] avtundhi — migatha 8-10, 15-18 separate!",
        "step_active": [0, 1],
        "step_coins": {0: "[1,6]"},
        "code_line": "Sort tarvata okka loop tho O of N log N lo merged schedule [[1,6], [8,10], [15,18]] ready!",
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
        "hook_line": "Sorted array rotate ayyi [4, 5, 6, 7, 0, 1, 2] la marindhi — O(log N) lo 0 index ela kanukkovali?",
        "wrong_badges": ["Linear O(N)?", "Normal BS?"],
        "wrong_line": "For loop linear search is O of N, reject avtundhi! Normal binary search kuda rotation valla fail avtundhi!",
        "intuition_eq": "One half [L..M] or [M..R] is ALWAYS sorted!",
        "intuition_line": "Mid point daggara split chesthe, kanisam oka side pakka sorted ga untundhi — target akkada undha ledha check cheyyali!",
        "step_highlight": "FOUND 0 AT INDEX 4",
        "step_eq": "Mid=7 (Left Sorted) -> Jump Right -> Index 4",
        "step_line": "Left half [4,5,6,7] lo 0 ledhu kabatti right half [0,1,2] ki jump ayyi exact index 4 return chesthundhi!",
        "step_active": [4],
        "step_coins": {4: "IDX 4"},
        "code_line": "Okkate while loop modified binary search tho O of log N speed lo index 4 dorukuthundhi!",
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
        "hook_line": "String 'abcabcbb' lo okka letter kuda repeat avvakunda vache longest substring length entha?",
        "wrong_badges": ["Set Len?", "O(N²)?"],
        "wrong_line": "Whole string ni Set lo vesthe order potundhi, contiguous substring rule break avtundhi!",
        "intuition_eq": "Duplicate seen? l = seen[ch] + 1",
        "intuition_line": "Right pointer move chesukuntu duplicate kanapadagane Left pointer ni aa old duplicate tarvataki jump cheyyali!",
        "step_highlight": "WINDOW 'abc' -> MAX LEN = 3",
        "step_eq": "[a b c] -> dup 'a' -> slide -> Max 3",
        "step_line": "'a b c' window length 3 tarvata duplicate 'a' ragane left jump ayyi best length 3 preserve chesthundhi!",
        "step_active": [0, 1, 2],
        "step_coins": {2: "LEN=3"},
        "code_line": "Dictionary last-seen index plus Sliding Window tho O of N lo answer 3 ready!",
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
        "hook_line": "Prathi roju temperature chusi, malli warmer day ravataniki enni days wait cheyyalo O(N) lo ela cheptharu?",
        "wrong_badges": ["Nested Lookahead?", "TLE!"],
        "wrong_line": "Prathi index nunchi right side scan chesthe O of N square ayyi big arrays lo Time Limit Exceeded avtundhi!",
        "intuition_eq": "Pop colder days when temp > t[stack.top]",
        "intuition_line": "Waiting indices ni Monotonic Stack lo petti, hotter day ragane wait finish aina days anni okesari pop cheyyali!",
        "step_highlight": "75 -> 76 WAITS 4 DAYS",
        "step_eq": "[73:1, 74:1, 75:4, 71:2, 69:1, 72:1, 76:0, 73:0]",
        "step_line": "Day 6 lo 76 degree ragane 75, 72 pop ayyi wait days 4 and 1 exact ga fill avtayi!",
        "step_active": [2, 6],
        "step_coins": {2: "+4d", 6: "76!"},
        "code_line": "Prathi index okkasare push and pop avtundhi — so guaranteed O of N time!",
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
        "hook_line": "Pakka pakka houses rob cheyyakunda [2, 7, 9, 3, 1] lo maximum cash entha collect cheyyagalam?",
        "wrong_badges": ["Odd+Even?", "7+3=10?"],
        "wrong_line": "Odd vs even indexes sum matrame chusthe konni sarlu 2 gaps vadili vache pedda total miss avtharu!",
        "intuition_eq": "best = max(skip_prev, two_back + house)",
        "intuition_line": "Prathi house daggara two choices: adjacent skip chesi r2 unchukovali leda r1 plus current cash tiskovali!",
        "step_highlight": "2 + 9 + 1 = 12 MAX CASH",
        "step_eq": "House[0](2) + House[2](9) + House[4](1) = 12",
        "step_line": "2, tarvata 9, tarvata 1 pick chesthe alarm mogakunda maximum 12 cash dorukuthundhi!",
        "step_active": [0, 2, 4],
        "step_coins": {0: "+2", 2: "+9", 4: "+1"},
        "code_line": "Four lines Python DP! Two variables r1, r2 tho O of N time and O of 1 space lo 12 return avtundhi!",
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
        "hook_line": "Million numbers stream lo sort cheyyakunda exact Kth largest number (k=2) ela pattukovali?",
        "wrong_badges": ["Full Sort?", "O(N log N)?"],
        "wrong_line": "Motham sort chesthe O of N log N and extra memory waste avtundhi — streaming data ki work avvadhu!",
        "intuition_eq": "Min-Heap of size K -> Top = Answer",
        "intuition_line": "Size K min-heap lo numbers push chesi excess chinna numbers pop chesthe top lo exact Kth largest untundhi!",
        "step_highlight": "TOP OF HEAP (SIZE 2) = 5",
        "step_eq": "Evict 1,2,3,4 -> Heap [5, 6] -> Top = 5",
        "step_line": "Chinna values 1, 2, 3, 4 pop ayyaka size 2 heap lo 5 and 6 migili top 5 return chesthundhi!",
        "step_active": [3, 4],
        "step_coins": {3: "TOP=5", 4: "6"},
        "code_line": "Python built-in heapq module tho O of N log K lo 2nd largest 5 neat ga dorukuthundhi!",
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
        "hook_line": "2D map lo green land 1s and blue water 0s unnayi — andulo total enni separate islands unnayo count cheddhama?",
        "wrong_badges": ["Count all 1s?", "Diagonal?"],
        "wrong_line": "Anni 1s count chesthe islands count kadhu — diagonal 1s kuda connected ga consider cheyyakudadhu!",
        "intuition_eq": "Hit '1' -> Count + 1 & Sink Neighbors!",
        "intuition_line": "Kotha land cell kanapadagane count plus 1 chesi, DFS flood-fill tho connected land motham water ga mark cheyyali!",
        "step_highlight": "TOTAL ISLANDS = 3",
        "step_eq": "Island #1 + Island #2 + Island #3 = 3",
        "step_line": "Three connected land clusters flood fill ayyi exact total 3 islands ani clean ga count avtundhi!",
        "step_active": [0, 1, 4, 10, 11, 12],
        "step_coins": {0: "#1", 10: "#2", 12: "#3"},
        "code_line": "Recursive sink helper tho O of R into C time lo exact count 3 islands vasthundhi!",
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
            duration_sec=9.0,
            title_top=comps,
            title_highlight=raw["title"].upper(),
            pill_badges=[f"LEETCODE #{raw['leetcode_number']}", raw["pattern"].upper()],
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
            duration_sec=8.5,
            title_top="BRUTE FORCE TRAP",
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
            duration_sec=10.5,
            title_top="KEY INSIGHT",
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
            duration_sec=12.5,
            title_top="DRY RUN STEP BY STEP",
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
            duration_sec=12.5,
            title_top="PYTHON OPTIMAL CODE",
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
