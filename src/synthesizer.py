# Tiny Brain Intelligent Code & Persona Synthesizer
# Provides deterministic, zero-latency code generation across 8 programming languages
# and humane, empathetic responses for software engineering guidance.
# Pure Python, zero dependencies, <1ms execution.

import re
from typing import Optional, Tuple, Dict, Any
from src.backup_solutions import BACKUP_SOLUTIONS, ADDITIONAL_SOLUTIONS

LANG_ALIASES = {
    "python": "python", "py": "python", "python3": "python",
    "javascript": "javascript", "js": "javascript", "node": "javascript", "nodejs": "javascript",
    "typescript": "typescript", "ts": "typescript",
    "cpp": "cpp", "c++": "cpp", "cplusplus": "cpp",
    "c": "c",
    "java": "java",
    "go": "go", "golang": "go",
    "rust": "rust", "rs": "rust",
    "sql": "sql", "postgres": "sql", "mysql": "sql",
    "bash": "bash", "shell": "bash", "sh": "bash",
}


def _infer_concept(title: str, approach: str) -> str:
    """Infers the underlying computer science pattern or concept."""
    t_lower = title.lower()
    a_lower = approach.lower()
    if "binary search" in t_lower or "halve" in a_lower:
        return "Divide & Conquer (Binary Search Space Halving)"
    if "two pointer" in a_lower or "pointers" in a_lower or "palindrome" in t_lower:
        return "Two Pointers Technique"
    if "dynamic programming" in a_lower or "dp" in a_lower or "memoization" in a_lower or "coin change" in t_lower:
        return "Dynamic Programming (Optimal Substructure & Memoization)"
    if "sliding window" in t_lower or "window" in a_lower:
        return "Sliding Window Pattern"
    if "stack" in t_lower or "parenthes" in t_lower:
        return "LIFO Monotonic Stack Pattern"
    if "queue" in t_lower or "bfs" in t_lower or "level order" in t_lower:
        return "FIFO Breadth-First Traversal (Queue)"
    if "dfs" in t_lower or "recursive" in a_lower or "islands" in t_lower or "tree" in t_lower:
        return "Depth-First Search (Backtracking & Tree Traversal)"
    if "graph" in t_lower or "dijkstra" in t_lower:
        return "Greedy Graph Traversal & Priority Queue"
    if "sort" in t_lower:
        return "Comparative Sorting Algorithm"
    if "trie" in t_lower:
        return "Prefix Tree (Trie) Data Structure"
    if "hash" in a_lower or "map" in a_lower or "dictionary" in a_lower or "anagram" in t_lower or "two sum" in t_lower:
        return "Hash Table Lookup (O(1) Average Time)"
    if "math" in a_lower or "euclidean" in a_lower or "prime" in t_lower or "gcd" in t_lower or "calculator" in t_lower or "fibonacci" in t_lower:
        return "Mathematical & Modular Arithmetic Logic"
    return "Algorithmic Problem Solving"


def format_solution(
    title: str,
    approach: str,
    time_comp: str,
    space_comp: str,
    lang: str,
    code: str,
    example_in: str,
    example_out: str,
    backup_approach: Optional[str] = None,
    backup_code: Optional[str] = None,
    backup_time: Optional[str] = None,
    backup_space: Optional[str] = None,
    concept: Optional[str] = None,
    description: Optional[str] = None,
    trace: Optional[str] = None,
) -> str:
    """Standardizes every programming response into a high-grade AI Markdown response with concept, approach, code, and values."""
    desc = description or f"Here is the complete, verified solution for **{title}** in **{lang.capitalize()}**. It is designed for maximum clarity, optimal performance, and production readiness."
    concept_str = concept or _infer_concept(title, approach)

    res = (
        f"### Intuition & Approach: {title}\n"
        f"{desc}\n\n"
        f"#### Core Concept Used\n"
        f"- **Algorithmic Pattern**: `{concept_str}`\n"
        f"- **Time Complexity**: `{time_comp}`\n"
        f"- **Space Complexity**: `{space_comp}`\n\n"
        f"#### Strategy & Logic\n"
        f"{approach}\n\n"
        f"#### Approach 1: Optimal / Standard Method ({lang.capitalize()})\n"
        f"```{lang}\n"
        f"{code.strip()}\n"
        f"```\n\n"
    )

    if backup_code:
        b_app = backup_approach or "Alternative implementation (beginner-friendly or iterative/recursive alternative) providing another way to solve the problem."
        b_time = backup_time or time_comp
        b_space = backup_space or space_comp
        res += (
            f"#### Approach 2: Alternative / Beginner-Friendly Method\n"
            f"{b_app}\n\n"
            f"- **Time Complexity**: `{b_time}`\n"
            f"- **Space Complexity**: `{b_space}`\n\n"
            f"```{lang}\n"
            f"{backup_code.strip()}\n"
            f"```\n\n"
        )

    res += (
        f"### Example Walkthrough\n"
        f"- **Input Values Taken**: `{example_in}`\n"
    )
    if trace:
        res += f"- **Step-by-Step Execution**: {trace}\n"
    res += (
        f"- **Result (Output)**: `{example_out}`\n"
    )
    return res


# Comprehensive Universal Algorithms & Solutions Catalog
SOLUTIONS = {
    "binary_search": {
        "title": "Binary Search",
        "approach": "Halve the search space repeatedly on a sorted array using two pointers (left and right). Compute mid safely with left + (right - left) // 2 to avoid integer overflow.",
        "time": "O(log n)",
        "space": "O(1)",
        "in": "nums = [-1, 0, 3, 5, 9, 12], target = 9",
        "out": "4 (index of target)",
        "code": {
            "python": """def binary_search(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1""",
            "javascript": """function binarySearch(nums, target) {
    let left = 0, right = nums.length - 1;
    while (left <= right) {
        const mid = Math.floor(left + (right - left) / 2);
        if (nums[mid] === target) return mid;
        if (nums[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}""",
            "cpp": """#include <vector>

int binarySearch(const std::vector<int>& nums, int target) {
    int left = 0, right = static_cast<int>(nums.size()) - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}""",
            "java": """public class BinarySearch {
    public static int search(int[] nums, int target) {
        int left = 0, right = nums.length - 1;
        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] < target) left = mid + 1;
            else right = mid - 1;
        }
        return -1;
    }
}""",
            "go": """package main

func binarySearch(nums []int, target int) int {
    left, right := 0, len(nums)-1
    for left <= right {
        mid := left + (right-left)/2
        if nums[mid] == target {
            return mid
        } else if nums[mid] < target {
            left = mid + 1
        } else {
            right = mid - 1
        }
    }
    return -1
}""",
            "rust": """pub fn binary_search(nums: &[i32], target: i32) -> Option<usize> {
    let mut left = 0;
    let mut right = nums.len();
    while left < right {
        let mid = left + (right - left) / 2;
        if nums[mid] == target {
            return Some(mid);
        } else if nums[mid] < target {
            left = mid + 1;
        } else {
            right = mid;
        }
    }
    None
}""",
        }
    },
    "two_sum": {
        "title": "Two Sum",
        "approach": "Store previously seen numbers in a hash map mapping value to index. For each number, check if target - num exists in the map for a single O(n) pass.",
        "time": "O(n)",
        "space": "O(n)",
        "in": "nums = [2, 7, 11, 15], target = 9",
        "out": "[0, 1] (indices of 2 and 7)",
        "code": {
            "python": """def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in seen:
            return [seen[diff], i]
        seen[num] = i
    return []""",
            "javascript": """function twoSum(nums, target) {
    const seen = new Map();
    for (let i = 0; i < nums.length; i++) {
        const diff = target - nums[i];
        if (seen.has(diff)) {
            return [seen.get(diff), i];
        }
        seen.set(nums[i], i);
    }
    return [];
}""",
            "cpp": """#include <vector>
#include <unordered_map>

std::vector<int> twoSum(const std::vector<int>& nums, int target) {
    std::unordered_map<int, int> seen;
    for (int i = 0; i < static_cast<int>(nums.size()); ++i) {
        int diff = target - nums[i];
        if (seen.count(diff)) {
            return {seen[diff], i};
        }
        seen[nums[i]] = i;
    }
    return {};
}""",
            "java": """import java.util.HashMap;
import java.util.Map;

public class TwoSum {
    public static int[] find(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            int diff = target - nums[i];
            if (seen.containsKey(diff)) {
                return new int[]{seen.get(diff), i};
            }
            seen.put(nums[i], i);
        }
        return new int[]{};
    }
}""",
            "go": """func twoSum(nums []int, target int) []int {
    seen := make(map[int]int)
    for i, num := range nums {
        diff := target - num
        if idx, ok := seen[diff]; ok {
            return []int{idx, i}
        }
        seen[num] = i
    }
    return nil
}""",
            "rust": """use std::collections::HashMap;

pub fn two_sum(nums: &[i32], target: i32) -> Option<(usize, usize)> {
    let mut seen = HashMap::new();
    for (i, &num) in nums.iter().enumerate() {
        let diff = target - num;
        if let Some(&prev_idx) = seen.get(&diff) {
            return Some((prev_idx, i));
        }
        seen.insert(num, i);
    }
    None
}"""
        }
    },
    "reverse_string": {
        "title": "Reverse String",
        "approach": "Swap characters inward from both ends using two pointers, or use language-native reverse operations.",
        "time": "O(n)",
        "space": "O(1) in-place or O(n) new string",
        "in": "'hello'",
        "out": "'olleh'",
        "code": {
            "python": """def reverse_string(s: str) -> str:
    return s[::-1]""",
            "javascript": """function reverseString(str) {
    return str.split('').reverse().join('');
}""",
            "cpp": """#include <string>
#include <algorithm>

std::string reverseString(std::string s) {
    std::reverse(s.begin(), s.end());
    return s;
}""",
            "java": """public class StringReversal {
    public static String reverse(String str) {
        return new StringBuilder(str).reverse().toString();
    }
}""",
            "go": """func reverseString(s string) string {
    runes := []rune(s)
    for i, j := 0, len(runes)-1; i < j; i, j = i+1, j-1 {
        runes[i], runes[j] = runes[j], runes[i]
    }
    return string(runes)
}""",
            "rust": """pub fn reverse_string(s: &str) -> String {
    s.chars().rev().collect()
}"""
        }
    },
    "kadane": {
        "title": "Maximum Subarray (Kadane's Algorithm)",
        "approach": "Maintain the current running sum and the global maximum sum. If running sum becomes negative, reset it to 0 at the next element.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]",
        "out": "6 (subarray [4, -1, 2, 1])",
        "code": {
            "python": """def max_subarray(nums):
    max_sum = current_sum = nums[0]
    for num in nums[1:]:
        current_sum = max(num, current_sum + num)
        max_sum = max(max_sum, current_sum)
    return max_sum""",
            "javascript": """function maxSubArray(nums) {
    let maxSum = nums[0], currentSum = nums[0];
    for (let i = 1; i < nums.length; i++) {
        currentSum = Math.max(nums[i], currentSum + nums[i]);
        maxSum = Math.max(maxSum, currentSum);
    }
    return maxSum;
}""",
            "cpp": """#include <vector>
#include <algorithm>

int maxSubArray(const std::vector<int>& nums) {
    int maxSum = nums[0], currentSum = nums[0];
    for (size_t i = 1; i < nums.size(); ++i) {
        currentSum = std::max(nums[i], currentSum + nums[i]);
        maxSum = std::max(maxSum, currentSum);
    }
    return maxSum;
}""",
            "java": """public class Kadane {
    public static int maxSubArray(int[] nums) {
        int maxSum = nums[0], currentSum = nums[0];
        for (int i = 1; i < nums.length; i++) {
            currentSum = Math.max(nums[i], currentSum + nums[i]);
            maxSum = Math.max(maxSum, currentSum);
        }
        return maxSum;
    }
}""",
            "go": """func maxSubArray(nums []int) int {
    maxSum, curSum := nums[0], nums[0]
    for i := 1; i < len(nums); i++ {
        if curSum < 0 {
            curSum = nums[i]
        } else {
            curSum += nums[i]
        }
        if curSum > maxSum {
            maxSum = curSum
        }
    }
    return maxSum
}""",
            "rust": """pub fn max_sub_array(nums: &[i32]) -> i32 {
    let mut max_sum = nums[0];
    let mut cur_sum = nums[0];
    for &num in nums.iter().skip(1) {
        cur_sum = cur_sum.max(0) + num;
        max_sum = max_sum.max(cur_sum);
    }
    max_sum
}"""
        }
    },
    "sliding_window": {
        "title": "Longest Substring Without Repeating Characters",
        "approach": "Maintain a sliding window [left, right] and store the last seen index of each character in a map. When a repeat is found, jump left pointer past it.",
        "time": "O(n)",
        "space": "O(min(n, m)) where m is charset size",
        "in": "s = 'abcabcbb'",
        "out": "3 (substring 'abc')",
        "code": {
            "python": """def length_of_longest_substring(s: str) -> int:
    char_map = {}
    left = max_len = 0
    for right, ch in enumerate(s):
        if ch in char_map and char_map[ch] >= left:
            left = char_map[ch] + 1
        char_map[ch] = right
        max_len = max(max_len, right - left + 1)
    return max_len""",
            "javascript": """function lengthOfLongestSubstring(s) {
    const map = new Map();
    let left = 0, maxLen = 0;
    for (let right = 0; right < s.length; right++) {
        const ch = s[right];
        if (map.has(ch) && map.get(ch) >= left) {
            left = map.get(ch) + 1;
        }
        map.set(ch, right);
        maxLen = Math.max(maxLen, right - left + 1);
    }
    return maxLen;
}""",
            "cpp": """#include <string>
#include <unordered_map>
#include <algorithm>

int lengthOfLongestSubstring(const std::string& s) {
    std::unordered_map<char, int> seen;
    int left = 0, maxLen = 0;
    for (int right = 0; right < static_cast<int>(s.length()); ++right) {
        if (seen.count(s[right]) && seen[s[right]] >= left) {
            left = seen[s[right]] + 1;
        }
        seen[s[right]] = right;
        maxLen = std::max(maxLen, right - left + 1);
    }
    return maxLen;
}""",
            "java": """import java.util.HashMap;
import java.util.Map;

public class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> seen = new HashMap<>();
        int left = 0, maxLen = 0;
        for (int right = 0; right < s.length(); right++) {
            char ch = s.charAt(right);
            if (seen.containsKey(ch) && seen.get(ch) >= left) {
                left = seen.get(ch) + 1;
            }
            seen.put(ch, right);
            maxLen = Math.max(maxLen, right - left + 1);
        }
        return maxLen;
    }
}""",
            "go": """func lengthOfLongestSubstring(s string) int {
    seen := make(map[byte]int)
    left, maxLen := 0, 0
    for right := 0; right < len(s); right++ {
        ch := s[right]
        if idx, ok := seen[ch]; ok && idx >= left {
            left = idx + 1
        }
        seen[ch] = right
        if cur := right - left + 1; cur > maxLen {
            maxLen = cur
        }
    }
    return maxLen
}"""
        }
    },
    "three_sum": {
        "title": "3Sum (Three Sum)",
        "approach": "Sort the array. Fix element nums[i] with an outer loop, then use two pointers (left and right) on the remaining subarray to find pairs summing to -nums[i]. Skip duplicates.",
        "time": "O(n^2)",
        "space": "O(1) extra auxiliary space beyond result",
        "in": "nums = [-1, 0, 1, 2, -1, -4]",
        "out": "[[-1, -1, 2], [-1, 0, 1]]",
        "code": {
            "python": """def three_sum(nums):
    nums.sort()
    res = []
    for i in range(len(nums) - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        l, r = i + 1, len(nums) - 1
        while l < r:
            total = nums[i] + nums[l] + nums[r]
            if total == 0:
                res.append([nums[i], nums[l], nums[r]])
                while l < r and nums[l] == nums[l + 1]: l += 1
                while l < r and nums[r] == nums[r - 1]: r -= 1
                l += 1; r -= 1
            elif total < 0:
                l += 1
            else:
                r -= 1
    return res""",
            "javascript": """function threeSum(nums) {
    nums.sort((a, b) => a - b);
    const res = [];
    for (let i = 0; i < nums.length - 2; i++) {
        if (i > 0 && nums[i] === nums[i - 1]) continue;
        let l = i + 1, r = nums.length - 1;
        while (l < r) {
            const sum = nums[i] + nums[l] + nums[r];
            if (sum === 0) {
                res.push([nums[i], nums[l], nums[r]]);
                while (l < r && nums[l] === nums[l + 1]) l++;
                while (l < r && nums[r] === nums[r - 1]) r--;
                l++; r--;
            } else if (sum < 0) l++;
            else r--;
        }
    }
    return res;
}"""
        }
    },
    "trapping_rain_water": {
        "title": "Trapping Rain Water",
        "approach": "Use two pointers from left and right. Track max_left and max_right. The smaller max boundary determines water capacity at the current position.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]",
        "out": "6",
        "code": {
            "python": """def trap(height):
    if not height: return 0
    l, r = 0, len(height) - 1
    max_l, max_r = height[l], height[r]
    water = 0
    while l < r:
        if max_l < max_r:
            l += 1
            max_l = max(max_l, height[l])
            water += max_l - height[l]
        else:
            r -= 1
            max_r = max(max_r, height[r])
            water += max_r - height[r]
    return water""",
            "cpp": """#include <vector>
#include <algorithm>

int trap(const std::vector<int>& height) {
    if (height.empty()) return 0;
    int l = 0, r = height.size() - 1;
    int max_l = height[l], max_r = height[r], water = 0;
    while (l < r) {
        if (max_l < max_r) {
            max_l = std::max(max_l, height[++l]);
            water += max_l - height[l];
        } else {
            max_r = std::max(max_r, height[--r]);
            water += max_r - height[r];
        }
    }
    return water;
}"""
        }
    },
    "linked_list_cycle": {
        "title": "Detect Cycle in Linked List (Floyd's Algorithm)",
        "approach": "Run two pointers: slow moves 1 step, fast moves 2 steps. If a cycle exists, fast will inevitably lap slow and they will collide.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "head = [3, 2, 0, -4] with pos = 1 (cycle points back to 2)",
        "out": "True",
        "code": {
            "python": """def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            return True
    return False""",
            "javascript": """function hasCycle(head) {
    let slow = head, fast = head;
    while (fast && fast.next) {
        slow = slow.next;
        fast = fast.next.next;
        if (slow === fast) return true;
    }
    return false;
}""",
            "cpp": """struct ListNode { int val; ListNode *next; };

bool hasCycle(ListNode *head) {
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;
    }
    return false;
}"""
        }
    },
    "invert_tree": {
        "title": "Invert / Mirror Binary Tree",
        "approach": "Recursively swap the left and right children for every node in the binary tree.",
        "time": "O(n)",
        "space": "O(h) recursion stack where h is tree height",
        "in": "root = [4, 2, 7, 1, 3, 6, 9]",
        "out": "[4, 7, 2, 9, 6, 3, 1]",
        "code": {
            "python": """class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def invert_tree(root):
    if not root:
        return None
    root.left, root.right = invert_tree(root.right), invert_tree(root.left)
    return root""",
            "javascript": """function invertTree(root) {
    if (!root) return null;
    const temp = root.left;
    root.left = invertTree(root.right);
    root.right = invertTree(temp);
    return root;
}""",
            "cpp": """struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
};

TreeNode* invertTree(TreeNode* root) {
    if (!root) return nullptr;
    TreeNode* temp = root->left;
    root->left = invertTree(root->right);
    root->right = invertTree(temp);
    return root;
}""",
            "java": """public class InvertTree {
    public TreeNode invert(TreeNode root) {
        if (root == null) return null;
        TreeNode temp = root.left;
        root.left = invert(root.right);
        root.right = invert(temp);
        return root;
    }
}"""
        }
    },
    "level_order": {
        "title": "Binary Tree Level Order Traversal (BFS)",
        "approach": "Use a queue to process nodes level by level. In each iteration, pop exactly queue.length nodes to group nodes on the same level together.",
        "time": "O(n)",
        "space": "O(n)",
        "in": "root = [3, 9, 20, null, null, 15, 7]",
        "out": "[[3], [9, 20], [15, 7]]",
        "code": {
            "python": """from collections import deque

def level_order(root):
    if not root: return []
    res = []
    q = deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left: q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)
    return res""",
            "javascript": """function levelOrder(root) {
    if (!root) return [];
    const res = [], q = [root];
    while (q.length > 0) {
        const len = q.length, level = [];
        for (let i = 0; i < len; i++) {
            const node = q.shift();
            level.push(node.val);
            if (node.left) q.push(node.left);
            if (node.right) q.push(node.right);
        }
        res.push(level);
    }
    return res;
}"""
        }
    },
    "number_of_islands": {
        "title": "Number of Islands",
        "approach": "Iterate through the 2D grid. When a '1' (land) is found, increment island count and trigger a BFS/DFS to sink all connected land cells by marking them '0'.",
        "time": "O(M * N)",
        "space": "O(M * N) worst case recursion stack",
        "in": "grid of 1s and 0s",
        "out": "Total number of connected components",
        "code": {
            "python": """def num_islands(grid):
    if not grid: return 0
    rows, cols = len(grid), len(grid[0])
    count = 0
    
    def dfs(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != '1':
            return
        grid[r][c] = '0'
        dfs(r + 1, c); dfs(r - 1, c)
        dfs(r, c + 1); dfs(r, c - 1)
        
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '1':
                count += 1
                dfs(r, c)
    return count""",
            "cpp": """#include <vector>

void dfs(std::vector<std::vector<char>>& grid, int r, int c) {
    if (r < 0 || r >= grid.size() || c < 0 || c >= grid[0].size() || grid[r][c] != '1') return;
    grid[r][c] = '0';
    dfs(grid, r + 1, c); dfs(grid, r - 1, c);
    dfs(grid, r, c + 1); dfs(grid, r, c - 1);
}

int numIslands(std::vector<std::vector<char>>& grid) {
    int count = 0;
    for (int r = 0; r < grid.size(); ++r) {
        for (int c = 0; c < grid[0].size(); ++c) {
            if (grid[r][c] == '1') {
                count++;
                dfs(grid, r, c);
            }
        }
    }
    return count;
}"""
        }
    },
    "coin_change": {
        "title": "Coin Change (Fewest Coins)",
        "approach": "Bottom-up Dynamic Programming. dp[i] represents minimum coins needed for amount i. For each coin, dp[i] = min(dp[i], dp[i - coin] + 1).",
        "time": "O(amount * len(coins))",
        "space": "O(amount)",
        "in": "coins = [1, 2, 5], amount = 11",
        "out": "3 (5 + 5 + 1)",
        "code": {
            "python": """def coin_change(coins, amount):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for i in range(1, amount + 1):
        for coin in coins:
            if i - coin >= 0:
                dp[i] = min(dp[i], dp[i - coin] + 1)
    return dp[amount] if dp[amount] != float('inf') else -1""",
            "javascript": """function coinChange(coins, amount) {
    const dp = new Array(amount + 1).fill(Infinity);
    dp[0] = 0;
    for (let i = 1; i <= amount; i++) {
        for (const coin of coins) {
            if (i - coin >= 0) {
                dp[i] = Math.min(dp[i], dp[i - coin] + 1);
            }
        }
    }
    return dp[amount] === Infinity ? -1 : dp[amount];
}"""
        }
    },
    "longest_increasing_subsequence": {
        "title": "Longest Increasing Subsequence (LIS)",
        "approach": "Maintain a tails array representing the smallest tail of all increasing subsequences of length i + 1. Use binary search (bisect_left) to update or append in O(n log n).",
        "time": "O(n log n)",
        "space": "O(n)",
        "in": "nums = [10, 9, 2, 5, 3, 7, 101, 18]",
        "out": "4 (subsequence [2, 3, 7, 101])",
        "code": {
            "python": """import bisect

def length_of_lis(nums):
    tails = []
    for num in nums:
        idx = bisect.bisect_left(tails, num)
        if idx == len(tails):
            tails.append(num)
        else:
            tails[idx] = num
    return len(tails)""",
            "cpp": """#include <vector>
#include <algorithm>

int lengthOfLIS(const std::vector<int>& nums) {
    std::vector<int> tails;
    for (int num : nums) {
        auto it = std::lower_bound(tails.begin(), tails.end(), num);
        if (it == tails.end()) tails.push_back(num);
        else *it = num;
    }
    return tails.size();
}"""
        }
    },
    "dijkstra": {
        "title": "Dijkstra's Shortest Path Algorithm",
        "approach": "Greedy algorithm using a min-heap priority queue to explore the lowest-cost unvisited vertex, relaxing neighboring edges until all shortest paths are resolved.",
        "time": "O((V + E) log V)",
        "space": "O(V + E)",
        "in": "graph edges with weights, start vertex = 0",
        "out": "Dictionary of shortest distances to all reachable vertices",
        "code": {
            "python": """import heapq

def dijkstra(graph, start):
    # graph: {u: [(v, weight), ...]}
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, float('inf')):
            continue
        for v, weight in graph.get(u, []):
            new_dist = d + weight
            if new_dist < dist.get(v, float('inf')):
                dist[v] = new_dist
                heapq.heappush(pq, (new_dist, v))
    return dist"""
        }
    },
    "sql_window_functions": {
        "title": "Advanced SQL: Nth Highest Salary & Deduplication",
        "approach": "Use the DENSE_RANK() window function partitioned by key to rank salaries or values deterministically across rows.",
        "time": "O(N log N) database index scan",
        "space": "O(N) working memory",
        "in": "Table Employee (id, salary, department_id)",
        "out": "Second highest salary without duplicates",
        "code": {
            "sql": """-- 1. Second Highest Salary with DENSE_RANK
WITH RankedSalaries AS (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rank_pos
    FROM Employee
)
SELECT MAX(salary) AS SecondHighestSalary
FROM RankedSalaries
WHERE rank_pos = 2;

-- 2. Top Earner per Department
WITH DeptRanking AS (
    SELECT d.name AS Department, e.name AS Employee, e.salary,
           DENSE_RANK() OVER (PARTITION BY e.department_id ORDER BY e.salary DESC) AS ranking
    FROM Employee e
    JOIN Department d ON e.department_id = d.id
)
SELECT Department, Employee, salary
FROM DeptRanking
WHERE ranking = 1;"""
        }
    },
    "bash_automation": {
        "title": "Linux & Bash Production Automation",
        "approach": "Standard production bash automation recipes with safe error handling (set -euo pipefail).",
        "time": "O(N) filesystem traversal",
        "space": "O(1)",
        "in": "Local system filesystem / directory",
        "out": "Formatted diagnostic alerts and cleanup actions",
        "code": {
            "bash": """#!/usr/bin/env bash
set -euo pipefail

# 1. Alert if disk usage exceeds 85%
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | tr -d '%')
if [ "$DISK_USAGE" -gt 85 ]; then
    echo "[CRITICAL] Disk space low: ${DISK_USAGE}% utilized on /"
fi

# 2. Find and list files larger than 100MB safely
echo "=== Top Large Files (>100MB) ==="
find /var/log -type f -size +100M -exec ls -lh {} + 2>/dev/null || true

# 3. Safe log rotation / cleanup older than 14 days
find /var/log -name "*.log" -type f -mtime +14 -delete"""
        }
    },
    "simple_calculator": {
        "title": "Simple Calculator CLI Application",
        "approach": "Accept two numeric inputs and an arithmetic operator (+, -, *, /). Execute the corresponding operation with defensive error handling for division by zero and invalid operators.",
        "time": "O(1)",
        "space": "O(1)",
        "in": "a = 20, op = '/', b = 4",
        "out": "5.0",
        "code": {
            "python": """def calculate(a: float, op: str, b: float) -> float:
    if op == '+':
        return a + b
    elif op == '-':
        return a - b
    elif op == '*':
        return a * b
    elif op == '/':
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        return a / b
    raise ValueError(f"Unsupported operator: {op}")

def main():
    try:
        a = float(input("Enter first number: "))
        op = input("Enter operator (+, -, *, /): ").strip()
        b = float(input("Enter second number: "))
        result = calculate(a, op, b)
        print(f"Result: {a} {op} {b} = {result}")
    except (ValueError, ZeroDivisionError) as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    main()""",
            "javascript": """function calculate(a, op, b) {
  switch (op) {
    case '+': return a + b;
    case '-': return a - b;
    case '*': return a * b;
    case '/':
      if (b === 0) throw new Error("Cannot divide by zero.");
      return a / b;
    default:
      throw new Error(`Unsupported operator: ${op}`);
  }
}

// Example usage:
console.log("15 + 4 =", calculate(15, '+', 4));
console.log("20 / 4 =", calculate(20, '/', 4));""",
            "cpp": """#include <iostream>
#include <stdexcept>

double calculate(double a, char op, double b) {
    switch (op) {
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/':
            if (b == 0.0) throw std::runtime_error("Cannot divide by zero.");
            return a / b;
        default:
            throw std::invalid_argument("Unsupported operator");
    }
}

int main() {
    double a = 20.0, b = 4.0;
    char op = '/';
    std::cout << a << " " << op << " " << b << " = " << calculate(a, op, b) << std::endl;
    return 0;
}""",
            "java": """public class SimpleCalculator {
    public static double calculate(double a, char op, double b) {
        switch (op) {
            case '+': return a + b;
            case '-': return a - b;
            case '*': return a * b;
            case '/':
                if (b == 0.0) throw new ArithmeticException("Cannot divide by zero.");
                return a / b;
            default:
                throw new IllegalArgumentException("Unsupported operator: " + op);
        }
    }

    public static void main(String[] args) {
        System.out.println("20 / 4 = " + calculate(20.0, '/', 4.0));
    }
}""",
            "c": """#include <stdio.h>

double calculate(double a, char op, double b, int *err) {
    *err = 0;
    switch (op) {
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/':
            if (b == 0.0) { *err = 1; return 0.0; }
            return a / b;
        default:
            *err = 2; return 0.0;
    }
}

int main(void) {
    int err = 0;
    double res = calculate(24.0, '/', 6.0, &err);
    if (!err) printf("Result: 24.0 / 6.0 = %.2f\\n", res);
    return 0;
}""",
            "go": """package main

import (
	"errors"
	"fmt"
)

func calculate(a float64, op string, b float64) (float64, error) {
	switch op {
	case "+":
		return a + b, nil
	case "-":
		return a - b, nil
	case "*":
		return a * b, nil
	case "/":
		if b == 0 {
			return 0, errors.New("cannot divide by zero")
		}
		return a / b, nil
	default:
		return 0, fmt.Errorf("unsupported operator: %s", op)
	}
}

func main() {
	res, err := calculate(12.0, "*", 5.0)
	if err == nil {
		fmt.Printf("12.0 * 5.0 = %.2f\\n", res)
	}
}""",
            "rust": """fn calculate(a: f64, op: char, b: f64) -> Result<f64, String> {
    match op {
        '+' => Ok(a + b),
        '-' => Ok(a - b),
        '*' => Ok(a * b),
        '/' => {
            if b == 0.0 {
                Err("Cannot divide by zero.".to_string())
            } else {
                Ok(a / b)
            }
        }
        _ => Err(format!("Unsupported operator: {}", op)),
    }
}

fn main() {
    match calculate(50.0, '/', 5.0) {
        Ok(val) => println!("Result: {}", val),
        Err(e) => eprintln!("Error: {}", e),
    }
}"""
        }
    },
    "fibonacci": {
        "title": "Fibonacci Sequence Generator",
        "approach": "Iterate from 2 up to N keeping track of the previous two numbers (a, b) in O(N) time and O(1) space, avoiding exponential recursion.",
        "time": "O(N)",
        "space": "O(1)",
        "in": "n = 10",
        "out": "55 (10th Fibonacci number)",
        "code": {
            "python": """def fibonacci(n: int) -> int:
    if n <= 0:
        return 0
    if n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def fibonacci_series(n: int) -> list[int]:
    if n <= 0:
        return []
    series = [0, 1]
    while len(series) < n:
        series.append(series[-1] + series[-2])
    return series[:n]

print("10th Fibonacci:", fibonacci(10))
print("First 10 terms:", fibonacci_series(10))""",
            "javascript": """function fibonacci(n) {
  if (n <= 0) return 0;
  if (n === 1) return 1;
  let a = 0, b = 1;
  for (let i = 2; i <= n; i++) {
    const next = a + b;
    a = b;
    b = next;
  }
  return b;
}

console.log("10th Fibonacci:", fibonacci(10));""",
            "cpp": """#include <iostream>

long long fibonacci(int n) {
    if (n <= 0) return 0;
    if (n == 1) return 1;
    long long a = 0, b = 1;
    for (int i = 2; i <= n; ++i) {
        long long next = a + b;
        a = b;
        b = next;
    }
    return b;
}

int main() {
    std::cout << "10th Fibonacci: " << fibonacci(10) << std::endl;
    return 0;
}""",
            "java": """public class Fibonacci {
    public static long fibonacci(int n) {
        if (n <= 0) return 0;
        if (n == 1) return 1;
        long a = 0, b = 1;
        for (int i = 2; i <= n; i++) {
            long next = a + b;
            a = b;
            b = next;
        }
        return b;
    }

    public static void main(String[] args) {
        System.out.println("10th Fibonacci: " + fibonacci(10));
    }
}""",
            "go": """package main

import "fmt"

func fibonacci(n int) int64 {
	if n <= 0 {
		return 0
	}
	if n == 1 {
		return 1
	}
	var a, b int64 = 0, 1
	for i := 2; i <= n; i++ {
		a, b = b, a+b
	}
	return b
}

func main() {
	fmt.Println("10th Fibonacci:", fibonacci(10))
}""",
            "rust": """fn fibonacci(n: u32) -> u64 {
    if n == 0 { return 0; }
    if n == 1 { return 1; }
    let mut a: u64 = 0;
    let mut b: u64 = 1;
    for _ in 2..=n {
        let next = a + b;
        a = b;
        b = next;
    }
    b
}

fn main() {
    println!("10th Fibonacci: {}", fibonacci(10));
}"""
        }
    },
    "palindrome": {
        "title": "Palindrome Verification (String & Number)",
        "approach": "Use two pointers moving inward from both ends to verify character symmetry in O(N) time and O(1) space.",
        "time": "O(N)",
        "space": "O(1)",
        "in": "s = 'A man, a plan, a canal: Panama'",
        "out": "True",
        "code": {
            "python": """def is_palindrome(s: str) -> bool:
    left, right = 0, len(s) - 1
    while left < right:
        while left < right and not s[left].isalnum():
            left += 1
        while left < right and not s[right].isalnum():
            right -= 1
        if s[left].lower() != s[right].lower():
            return False
        left += 1
        right -= 1
    return True

print(is_palindrome("racecar"))  # True
print(is_palindrome("hello"))    # False""",
            "javascript": """function isPalindrome(s) {
  let left = 0, right = s.length - 1;
  while (left < right) {
    while (left < right && !/[a-zA-Z0-9]/.test(s[left])) left++;
    while (left < right && !/[a-zA-Z0-9]/.test(s[right])) right--;
    if (s[left].toLowerCase() !== s[right].toLowerCase()) return false;
    left++;
    right--;
  }
  return true;
}

console.log(isPalindrome("racecar")); // true""",
            "cpp": """#include <iostream>
#include <string>
#include <cctype>

bool isPalindrome(const std::string& s) {
    int left = 0, right = static_cast<int>(s.size()) - 1;
    while (left < right) {
        while (left < right && !std::isalnum(s[left])) left++;
        while (left < right && !std::isalnum(s[right])) right--;
        if (std::tolower(s[left]) != std::tolower(s[right])) return false;
        left++;
        right--;
    }
    return true;
}

int main() {
    std::cout << std::boolalpha << isPalindrome("racecar") << std::endl;
    return 0;
}""",
            "java": """public class PalindromeChecker {
    public static boolean isPalindrome(String s) {
        int left = 0, right = s.length() - 1;
        while (left < right) {
            while (left < right && !Character.isLetterOrDigit(s.charAt(left))) left++;
            while (left < right && !Character.isLetterOrDigit(s.charAt(right))) right--;
            if (Character.toLowerCase(s.charAt(left)) != Character.toLowerCase(s.charAt(right))) {
                return false;
            }
            left++;
            right--;
        }
        return true;
    }

    public static void main(String[] args) {
        System.out.println(isPalindrome("racecar")); // true
    }
}""",
            "go": """package main

import (
	"fmt"
	"strings"
	"unicode"
)

func isPalindrome(s string) bool {
	runes := []rune(s)
	left, right := 0, len(runes)-1
	for left < right {
		for left < right && !unicode.IsLetter(runes[left]) && !unicode.IsDigit(runes[left]) {
			left++
		}
		for left < right && !unicode.IsLetter(runes[right]) && !unicode.IsDigit(runes[right]) {
			right--
		}
		if unicode.ToLower(runes[left]) != unicode.ToLower(runes[right]) {
			return false
		}
		left++
		right--
	}
	return true
}

func main() {
	fmt.Println(isPalindrome("racecar")) // true
}"""
        }
    },
    "factorial": {
        "title": "Factorial Calculation",
        "approach": "Iterate from 1 up to N multiplying accumulator in O(N) time and O(1) space, with guard case 0! = 1.",
        "time": "O(N)",
        "space": "O(1)",
        "in": "n = 5",
        "out": "120",
        "code": {
            "python": """def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers.")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

print("5! =", factorial(5))   # 120
print("0! =", factorial(0))   # 1""",
            "javascript": """function factorial(n) {
  if (n < 0) throw new Error("Negative numbers not supported.");
  let result = 1;
  for (let i = 2; i <= n; i++) result *= i;
  return result;
}

console.log("5! =", factorial(5)); // 120""",
            "cpp": """#include <iostream>

long long factorial(int n) {
    if (n < 0) return -1;
    long long result = 1;
    for (int i = 2; i <= n; ++i) result *= i;
    return result;
}

int main() {
    std::cout << "5! = " << factorial(5) << std::endl;
    return 0;
}""",
            "java": """public class Factorial {
    public static long factorial(int n) {
        if (n < 0) throw new IllegalArgumentException("Negative input not allowed");
        long result = 1;
        for (int i = 2; i <= n; i++) result *= i;
        return result;
    }

    public static void main(String[] args) {
        System.out.println("5! = " + factorial(5));
    }
}""",
            "go": """package main

import "fmt"

func factorial(n int) int64 {
	if n < 0 {
		return -1
	}
	var res int64 = 1
	for i := 2; i <= n; i++ {
		res *= int64(i)
	}
	return res
}

func main() {
	fmt.Println("5! =", factorial(5))
}"""
        }
    },
    "prime_checker": {
        "title": "Prime Number Verification",
        "approach": "Trial division test up to sqrt(N). If no integer divides N up to its square root, N has no divisors and is prime.",
        "time": "O(sqrt(N))",
        "space": "O(1)",
        "in": "n = 29",
        "out": "True",
        "code": {
            "python": """import math

def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

print("Is 29 prime?", is_prime(29)) # True
print("Is 30 prime?", is_prime(30)) # False""",
            "javascript": """function isPrime(n) {
  if (n <= 1) return false;
  if (n <= 3) return true;
  if (n % 2 === 0 || n % 3 === 0) return false;
  for (let i = 5; i * i <= n; i += 6) {
    if (n % i === 0 || n % (i + 2) === 0) return false;
  }
  return true;
}

console.log("Is 29 prime?", isPrime(29)); // true""",
            "cpp": """#include <iostream>

bool isPrime(int n) {
    if (n <= 1) return false;
    if (n <= 3) return true;
    if (n % 2 == 0 || n % 3 == 0) return false;
    for (int i = 5; i * i <= n; i += 6) {
        if (n % i == 0 || n % (i + 2) == 0) return false;
    }
    return true;
}

int main() {
    std::cout << "Is 29 prime? " << (isPrime(29) ? "true" : "false") << std::endl;
    return 0;
}""",
            "java": """public class PrimeChecker {
    public static boolean isPrime(int n) {
        if (n <= 1) return false;
        if (n <= 3) return true;
        if (n % 2 == 0 || n % 3 == 0) return false;
        for (int i = 5; i * i <= n; i += 6) {
            if (n % i == 0 || n % (i + 2) == 0) return false;
        }
        return true;
    }

    public static void main(String[] args) {
        System.out.println("Is 29 prime? " + isPrime(29));
    }
}""",
            "go": """package main

import "fmt"

func isPrime(n int) bool {
	if n <= 1 {
		return false
	}
	if n <= 3 {
		return true
	}
	if n%2 == 0 || n%3 == 0 {
		return false
	}
	for i := 5; i*i <= n; i += 6 {
		if n%i == 0 || n%(i+2) == 0 {
			return false
		}
	}
	return true
}

func main() {
	fmt.Println("Is 29 prime?", isPrime(29))
}"""
        }
    },
    "valid_parentheses": {
        "title": "Valid Parentheses (Bracket Matching)",
        "approach": "Use a stack to track open brackets. For every closing bracket, ensure it matches the top of the stack and pop. If stack is empty at end, string is valid.",
        "time": "O(N)",
        "space": "O(N)",
        "in": "s = '()[]{}'",
        "out": "True",
        "code": {
            "python": """def is_valid(s: str) -> bool:
    stack = []
    mapping = {')': '(', '}': '{', ']': '['}
    for char in s:
        if char in mapping:
            top = stack.pop() if stack else '#'
            if mapping[char] != top:
                return False
        else:
            stack.append(char)
    return not stack

print(is_valid("()[]{}"))  # True
print(is_valid("(]"))      # False""",
            "javascript": """function isValid(s) {
  const stack = [];
  const map = { ')': '(', '}': '{', ']': '[' };
  for (const c of s) {
    if (map[c]) {
      if (stack.pop() !== map[c]) return false;
    } else {
      stack.push(c);
    }
  }
  return stack.length === 0;
}

console.log(isValid("()[]{}")); // true""",
            "cpp": """#include <iostream>
#include <stack>
#include <unordered_map>
#include <string>

bool isValid(const std::string& s) {
    std::stack<char> st;
    std::unordered_map<char, char> map = {{')', '('}, {'}', '{'}, {']', '['}};
    for (char c : s) {
        if (map.count(c)) {
            if (st.empty() || st.top() != map[c]) return false;
            st.pop();
        } else {
            st.push(c);
        }
    }
    return st.empty();
}

int main() {
    std::cout << std::boolalpha << isValid("()[]{}") << std::endl;
    return 0;
}""",
            "java": """import java.util.*;

public class ValidParentheses {
    public static boolean isValid(String s) {
        Deque<Character> stack = new ArrayDeque<>();
        Map<Character, Character> map = Map.of(')', '(', '}', '{', ']', '[');
        for (char c : s.toCharArray()) {
            if (map.containsKey(c)) {
                if (stack.isEmpty() || stack.pop() != map.get(c)) return false;
            } else {
                stack.push(c);
            }
        }
        return stack.isEmpty();
    }

    public static void main(String[] args) {
        System.out.println(isValid("()[]{}")); // true
    }
}""",
            "go": """package main

import "fmt"

func isValid(s string) bool {
	stack := []rune{}
	pairs := map[rune]rune{')': '(', '}': '{', ']': '['}
	for _, ch := range s {
		if open, isClose := pairs[ch]; isClose {
			if len(stack) == 0 || stack[len(stack)-1] != open {
				return false
			}
			stack = stack[:len(stack)-1]
		} else {
			stack = append(stack, ch)
		}
	}
	return len(stack) == 0
}

func main() {
	fmt.Println(isValid("()[]{}")) // true
}"""
        }
    }
,
    "merge_sort": {
        "title": "Merge Sort Algorithm",
        "approach": "Divide array recursively into two halves until single elements remain, then merge the sorted halves back together in linear time.",
        "time": "O(N log N)",
        "space": "O(N)",
        "in": "nums = [38, 27, 43, 3, 9, 82, 10]",
        "out": "[3, 9, 10, 27, 38, 43, 82]",
        "code": {
            "python": """def merge_sort(nums: list[int]) -> list[int]:
    if len(nums) <= 1:
        return nums
    mid = len(nums) // 2
    left = merge_sort(nums[:mid])
    right = merge_sort(nums[mid:])
    
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

print(merge_sort([38, 27, 43, 3, 9, 82, 10]))""",
            "javascript": """function mergeSort(arr) {
  if (arr.length <= 1) return arr;
  const mid = Math.floor(arr.length / 2);
  const left = mergeSort(arr.slice(0, mid));
  const right = mergeSort(arr.slice(mid));
  
  const merged = [];
  let i = 0, j = 0;
  while (i < left.length && j < right.length) {
    if (left[i] <= right[j]) merged.push(left[i++]);
    else merged.push(right[j++]);
  }
  return merged.concat(left.slice(i)).concat(right.slice(j));
}

console.log(mergeSort([38, 27, 43, 3, 9, 82, 10]));""",
            "cpp": """#include <iostream>
#include <vector>

void merge(std::vector<int>& arr, int l, int m, int r) {
    std::vector<int> left(arr.begin() + l, arr.begin() + m + 1);
    std::vector<int> right(arr.begin() + m + 1, arr.begin() + r + 1);
    int i = 0, j = 0, k = l;
    while (i < left.size() && j < right.size()) {
        if (left[i] <= right[j]) arr[k++] = left[i++];
        else arr[k++] = right[j++];
    }
    while (i < left.size()) arr[k++] = left[i++];
    while (j < right.size()) arr[k++] = right[j++];
}

void mergeSort(std::vector<int>& arr, int l, int r) {
    if (l >= r) return;
    int m = l + (r - l) / 2;
    mergeSort(arr, l, m);
    mergeSort(arr, m + 1, r);
    merge(arr, l, m, r);
}

int main() {
    std::vector<int> nums = {38, 27, 43, 3, 9, 82, 10};
    mergeSort(nums, 0, nums.size() - 1);
    for (int n : nums) std::cout << n << " ";
    std::cout << std::endl;
    return 0;
}""",
            "java": """import java.util.Arrays;

public class MergeSort {
    public static void mergeSort(int[] arr, int l, int r) {
        if (l >= r) return;
        int m = l + (r - l) / 2;
        mergeSort(arr, l, m);
        mergeSort(arr, m + 1, r);
        merge(arr, l, m, r);
    }

    private static void merge(int[] arr, int l, int m, int r) {
        int[] left = Arrays.copyOfRange(arr, l, m + 1);
        int[] right = Arrays.copyOfRange(arr, m + 1, r + 1);
        int i = 0, j = 0, k = l;
        while (i < left.length && j < right.length) {
            if (left[i] <= right[j]) arr[k++] = left[i++];
            else arr[k++] = right[j++];
        }
        while (i < left.length) arr[k++] = left[i++];
        while (j < right.length) arr[k++] = right[j++];
    }

    public static void main(String[] args) {
        int[] nums = {38, 27, 43, 3, 9, 82, 10};
        mergeSort(nums, 0, nums.length - 1);
        System.out.println(Arrays.toString(nums));
    }
}""",
            "go": """package main

import "fmt"

func mergeSort(nums []int) []int {
	if len(nums) <= 1 {
		return nums
	}
	mid := len(nums) / 2
	left := mergeSort(nums[:mid])
	right := mergeSort(nums[mid:])
	return merge(left, right)
}

func merge(left, right []int) []int {
	res := make([]int, 0, len(left)+len(right))
	i, j := 0, 0
	for i < len(left) && j < len(right) {
		if left[i] <= right[j] {
			res = append(res, left[i])
			i++
		} else {
			res = append(res, right[j])
			j++
		}
	}
	res = append(res, left[i:]...)
	res = append(res, right[j:]...)
	return res
}

func main() {
	fmt.Println(mergeSort([]int{38, 27, 43, 3, 9, 82, 10}))
}"""
        }
    },
    "quick_sort": {
        "title": "Quick Sort Algorithm",
        "approach": "Choose a pivot element, partition the array in-place so elements smaller than pivot are on left and larger on right, then recursively sort subarrays.",
        "time": "O(N log N) average, O(N^2) worst case",
        "space": "O(log N)",
        "in": "nums = [10, 80, 30, 90, 40, 50, 70]",
        "out": "[10, 30, 40, 50, 70, 80, 90]",
        "code": {
            "python": """def quick_sort(nums: list[int], low: int, high: int) -> None:
    if low < high:
        pi = partition(nums, low, high)
        quick_sort(nums, low, pi - 1)
        quick_sort(nums, pi + 1, high)

def partition(nums: list[int], low: int, high: int) -> int:
    pivot = nums[high]
    i = low - 1
    for j in range(low, high):
        if nums[j] <= pivot:
            i += 1
            nums[i], nums[j] = nums[j], nums[i]
    nums[i + 1], nums[high] = nums[high], nums[i + 1]
    return i + 1

nums = [10, 80, 30, 90, 40, 50, 70]
quick_sort(nums, 0, len(nums) - 1)
print(nums)""",
            "javascript": """function quickSort(arr, low = 0, high = arr.length - 1) {
  if (low < high) {
    const pi = partition(arr, low, high);
    quickSort(arr, low, pi - 1);
    quickSort(arr, pi + 1, high);
  }
  return arr;
}

function partition(arr, low, high) {
  const pivot = arr[high];
  let i = low - 1;
  for (let j = low; j < high; j++) {
    if (arr[j] <= pivot) {
      i++;
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
  }
  [arr[i + 1], arr[high]] = [arr[high], arr[i + 1]];
  return i + 1;
}

console.log(quickSort([10, 80, 30, 90, 40, 50, 70]));""",
            "cpp": """#include <iostream>
#include <vector>

int partition(std::vector<int>& arr, int low, int high) {
    int pivot = arr[high];
    int i = low - 1;
    for (int j = low; j < high; ++j) {
        if (arr[j] <= pivot) {
            std::swap(arr[++i], arr[j]);
        }
    }
    std::swap(arr[i + 1], arr[high]);
    return i + 1;
}

void quickSort(std::vector<int>& arr, int low, int high) {
    if (low < high) {
        int pi = partition(arr, low, high);
        quickSort(arr, low, pi - 1);
        quickSort(arr, pi + 1, high);
    }
}

int main() {
    std::vector<int> nums = {10, 80, 30, 90, 40, 50, 70};
    quickSort(nums, 0, nums.size() - 1);
    for (int n : nums) std::cout << n << " ";
    std::cout << std::endl;
    return 0;
}""",
            "java": """import java.util.Arrays;

public class QuickSort {
    public static void quickSort(int[] arr, int low, int high) {
        if (low < high) {
            int pi = partition(arr, low, high);
            quickSort(arr, low, pi - 1);
            quickSort(arr, pi + 1, high);
        }
    }

    private static int partition(int[] arr, int low, int high) {
        int pivot = arr[high];
        int i = low - 1;
        for (int j = low; j < high; j++) {
            if (arr[j] <= pivot) {
                int temp = arr[++i];
                arr[i] = arr[j];
                arr[j] = temp;
            }
        }
        int temp = arr[i + 1];
        arr[i + 1] = arr[high];
        arr[high] = temp;
        return i + 1;
    }

    public static void main(String[] args) {
        int[] nums = {10, 80, 30, 90, 40, 50, 70};
        quickSort(nums, 0, nums.length - 1);
        System.out.println(Arrays.toString(nums));
    }
}""",
            "go": """package main

import "fmt"

func quickSort(arr []int, low, high int) {
	if low < high {
		pi := partition(arr, low, high)
		quickSort(arr, low, pi-1)
		quickSort(arr, pi+1, high)
	}
}

func partition(arr []int, low, high int) int {
	pivot := arr[high]
	i := low - 1
	for j := low; j < high; j++ {
		if arr[j] <= pivot {
			i++
			arr[i], arr[j] = arr[j], arr[i]
		}
	}
	arr[i+1], arr[high] = arr[high], arr[i+1]
	return i + 1
}

func main() {
	nums := []int{10, 80, 30, 90, 40, 50, 70}
	quickSort(nums, 0, len(nums)-1)
	fmt.Println(nums)
}"""
        }
    },
    "anagram": {
        "title": "Valid Anagram Verification",
        "approach": "Count character frequencies using a fixed-size array or hash map. Increment counts for the first string and decrement for the second; verify all frequencies return to zero.",
        "time": "O(N)",
        "space": "O(1) (26 alphabetic characters)",
        "in": "s = 'anagram', t = 'nagaram'",
        "out": "True",
        "code": {
            "python": """def is_anagram(s: str, t: str) -> bool:
    if len(s) != len(t):
        return False
    counts = [0] * 26
    for c1, c2 in zip(s, t):
        counts[ord(c1) - ord('a')] += 1
        counts[ord(c2) - ord('a')] -= 1
    return all(c == 0 for c in counts)

print(is_anagram("anagram", "nagaram")) # True
print(is_anagram("rat", "car"))         # False""",
            "javascript": """function isAnagram(s, t) {
  if (s.length !== t.length) return false;
  const count = {};
  for (const c of s) count[c] = (count[c] || 0) + 1;
  for (const c of t) {
    if (!count[c]) return false;
    count[c]--;
  }
  return true;
}

console.log(isAnagram("anagram", "nagaram")); // true""",
            "cpp": """#include <iostream>
#include <string>
#include <vector>

bool isAnagram(const std::string& s, const std::string& t) {
    if (s.size() != t.size()) return false;
    std::vector<int> counts(26, 0);
    for (int i = 0; i < s.size(); ++i) {
        counts[s[i] - 'a']++;
        counts[t[i] - 'a']--;
    }
    for (int c : counts) {
        if (c != 0) return false;
    }
    return true;
}

int main() {
    std::cout << std::boolalpha << isAnagram("anagram", "nagaram") << std::endl;
    return 0;
}""",
            "java": """public class AnagramChecker {
    public static boolean isAnagram(String s, String t) {
        if (s.length() != t.length()) return false;
        int[] counts = new int[26];
        for (int i = 0; i < s.length(); i++) {
            counts[s.charAt(i) - 'a']++;
            counts[t.charAt(i) - 'a']--;
        }
        for (int count : counts) {
            if (count != 0) return false;
        }
        return true;
    }

    public static void main(String[] args) {
        System.out.println(isAnagram("anagram", "nagaram")); // true
    }
}""",
            "go": """package main

import "fmt"

func isAnagram(s, t string) bool {
	if len(s) != len(t) {
		return false
	}
	counts := [26]int{}
	for i := 0; i < len(s); i++ {
		counts[s[i]-'a']++
		counts[t[i]-'a']--
	}
	for _, c := range counts {
		if c != 0 {
			return false
		}
	}
	return true
}

func main() {
	fmt.Println(isAnagram("anagram", "nagaram")) // true
}"""
        }
    },
    "lru_cache": {
        "title": "LRU (Least Recently Used) Cache",
        "approach": "Combine a hash map for O(1) key lookup with a doubly linked list for O(1) eviction of the least recently used element when capacity is exceeded.",
        "time": "O(1) for get and put",
        "space": "O(capacity)",
        "in": "cache = LRUCache(2); cache.put(1, 1); cache.put(2, 2); cache.get(1); cache.put(3, 3)",
        "out": "cache.get(2) returns -1 (evicted)",
        "code": {
            "python": """class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None

class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.cache = {}
        self.head, self.tail = Node(), Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node: Node):
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key in self.cache:
            node = self.cache[key]
            self._remove(node)
            self._add_to_front(node)
            return node.val
        return -1

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self._remove(self.cache[key])
        node = Node(key, value)
        self.cache[key] = node
        self._add_to_front(node)
        if len(self.cache) > self.cap:
            lru = self.tail.prev
            self._remove(lru)
            del self.cache[lru.key]

lru = LRUCache(2)
lru.put(1, 1)
lru.put(2, 2)
print("get(1):", lru.get(1)) # 1
lru.put(3, 3)                # evicts key 2
print("get(2):", lru.get(2)) # -1""",
            "cpp": """#include <iostream>
#include <unordered_map>
#include <list>

class LRUCache {
    int cap;
    std::list<std::pair<int, int>> dll;
    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> map;

public:
    LRUCache(int capacity) : cap(capacity) {}

    int get(int key) {
        if (!map.count(key)) return -1;
        dll.splice(dll.begin(), dll, map[key]);
        return map[key]->second;
    }

    void put(int key, int value) {
        if (map.count(key)) {
            dll.splice(dll.begin(), dll, map[key]);
            map[key]->second = value;
            return;
        }
        if (dll.size() == cap) {
            int d_key = dll.back().first;
            dll.pop_back();
            map.erase(d_key);
        }
        dll.emplace_front(key, value);
        map[key] = dll.begin();
    }
};

int main() {
    LRUCache lru(2);
    lru.put(1, 1);
    lru.put(2, 2);
    std::cout << lru.get(1) << std::endl; // 1
    lru.put(3, 3);
    std::cout << lru.get(2) << std::endl; // -1
    return 0;
}"""
        }
    },
    "trie": {
        "title": "Trie (Prefix Tree) Implementation",
        "approach": "Store strings in a 26-ary tree where each node represents a character. Support O(L) insertion, exact search, and prefix matching.",
        "time": "O(L) per operation where L is word length",
        "space": "O(N * L)",
        "in": "insert('apple'); search('apple'); startsWith('app')",
        "out": "True, True",
        "code": {
            "python": """class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        curr = self.root
        for ch in word:
            if ch not in curr.children:
                curr.children[ch] = TrieNode()
            curr = curr.children[ch]
        self.is_end = True

    def search(self, word: str) -> bool:
        curr = self.root
        for ch in word:
            if ch not in curr.children:
                return False
            curr = curr.children[ch]
        return self.is_end

    def starts_with(self, prefix: str) -> bool:
        curr = self.root
        for ch in prefix:
            if ch not in curr.children:
                return False
            curr = curr.children[ch]
        return True

t = Trie()
t.insert("apple")
print("search('apple'):", t.search("apple"))       # True
print("search('app'):", t.search("app"))           # False
print("starts_with('app'):", t.starts_with("app")) # True""",
            "cpp": """#include <iostream>
#include <string>
#include <vector>

struct TrieNode {
    std::vector<TrieNode*> children;
    bool is_end;
    TrieNode() : children(26, nullptr), is_end(false) {}
};

class Trie {
    TrieNode* root;
public:
    Trie() { root = new TrieNode(); }

    void insert(const std::string& word) {
        TrieNode* curr = root;
        for (char c : word) {
            int idx = c - 'a';
            if (!curr->children[idx]) curr->children[idx] = new TrieNode();
            curr = curr->children[idx];
        }
        curr->is_end = true;
    }

    bool search(const std::string& word) {
        TrieNode* curr = root;
        for (char c : word) {
            int idx = c - 'a';
            if (!curr->children[idx]) return false;
            curr = curr->children[idx];
        }
        return curr->is_end;
    }

    bool startsWith(const std::string& prefix) {
        TrieNode* curr = root;
        for (char c : prefix) {
            int idx = c - 'a';
            if (!curr->children[idx]) return false;
            curr = curr->children[idx];
        }
        return true;
    }
};

int main() {
    Trie t;
    t.insert("apple");
    std::cout << std::boolalpha << t.search("apple") << std::endl; // true
    std::cout << t.startsWith("app") << std::endl;                 // true
    return 0;
}"""
        }
    },
    "matrix_multiplication": {
        "title": "Matrix Multiplication",
        "approach": "Compute row-column dot products: C[i][j] = sum(A[i][k] * B[k][j]) for k in range cols(A). Verify columns of A match rows of B.",
        "time": "O(R1 * C1 * C2)",
        "space": "O(R1 * C2)",
        "in": "A = [[1, 2], [3, 4]], B = [[5, 6], [7, 8]]",
        "out": "[[19, 22], [43, 50]]",
        "code": {
            "python": """def multiply_matrices(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    r1, c1 = len(A), len(A[0])
    r2, c2 = len(B), len(B[0])
    if c1 != r2:
        raise ValueError(f"Cannot multiply: cols(A)={c1} != rows(B)={r2}")
    
    C = [[0.0] * c2 for _ in range(r1)]
    for i in range(r1):
        for k in range(c1):
            for j in range(c2):
                C[i][j] += A[i][k] * B[k][j]
    return C

A = [[1, 2], [3, 4]]
B = [[5, 6], [7, 8]]
print("A x B =", multiply_matrices(A, B))""",
            "javascript": """function multiplyMatrices(A, B) {
  const r1 = A.length, c1 = A[0].length;
  const r2 = B.length, c2 = B[0].length;
  if (c1 !== r2) throw new Error("Incompatible dimensions");

  const C = Array.from({ length: r1 }, () => Array(c2).fill(0));
  for (let i = 0; i < r1; i++) {
    for (let k = 0; k < c1; k++) {
      for (let j = 0; j < c2; j++) {
        C[i][j] += A[i][k] * B[k][j];
      }
    }
  }
  return C;
}

console.log(multiplyMatrices([[1, 2], [3, 4]], [[5, 6], [7, 8]]));""",
            "cpp": """#include <iostream>
#include <vector>

std::vector<std::vector<int>> multiply(const std::vector<std::vector<int>>& A,
                                       const std::vector<std::vector<int>>& B) {
    int r1 = A.size(), c1 = A[0].size(), c2 = B[0].size();
    std::vector<std::vector<int>> C(r1, std::vector<int>(c2, 0));
    for (int i = 0; i < r1; ++i) {
        for (int k = 0; k < c1; ++k) {
            for (int j = 0; j < c2; ++j) {
                C[i][j] += A[i][k] * B[k][j];
            }
        }
    }
    return C;
}

int main() {
    std::vector<std::vector<int>> A = {{1, 2}, {3, 4}};
    std::vector<std::vector<int>> B = {{5, 6}, {7, 8}};
    auto C = multiply(A, B);
    for (const auto& row : C) {
        for (int val : row) std::cout << val << " ";
        std::cout << std::endl;
    }
    return 0;
}"""
        }
    },
    "bfs_graph": {
        "title": "Breadth-First Search (BFS) on Graph",
        "approach": "Traverse graph level by level starting from source node using a FIFO queue and a visited set to avoid infinite loops in cyclic graphs.",
        "time": "O(V + E)",
        "space": "O(V)",
        "in": "graph = {0: [1, 2], 1: [2], 2: [0, 3], 3: [3]}, start = 2",
        "out": "[2, 0, 3, 1]",
        "code": {
            "python": """from collections import deque

def bfs(graph: dict[int, list[int]], start: int) -> list[int]:
    visited = {start}
    queue = deque([start])
    traversal = []

    while queue:
        node = queue.popleft()
        traversal.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return traversal

g = {0: [1, 2], 1: [2], 2: [0, 3], 3: [3]}
print("BFS Traversal from node 2:", bfs(g, 2))""",
            "javascript": """function bfs(graph, start) {
  const visited = new Set([start]);
  const queue = [start];
  const result = [];

  while (queue.length > 0) {
    const node = queue.shift();
    result.push(node);
    for (const neighbor of graph[node] || []) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push(neighbor);
      }
    }
  }
  return result;
}

const g = { 0: [1, 2], 1: [2], 2: [0, 3], 3: [3] };
console.log("BFS from 2:", bfs(g, 2));""",
            "cpp": """#include <iostream>
#include <vector>
#include <queue>
#include <unordered_set>

std::vector<int> bfs(const std::vector<std::vector<int>>& adj, int start) {
    std::unordered_set<int> visited;
    std::queue<int> q;
    std::vector<int> result;

    visited.insert(start);
    q.push(start);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        result.push_back(u);
        for (int v : adj[u]) {
            if (!visited.count(v)) {
                visited.insert(v);
                q.push(v);
            }
        }
    }
    return result;
}

int main() {
    std::vector<std::vector<int>> adj = {{1, 2}, {2}, {0, 3}, {3}};
    auto res = bfs(adj, 2);
    for (int n : res) std::cout << n << " ";
    std::cout << std::endl;
    return 0;
}"""
        }
    },
    "dfs_graph": {
        "title": "Depth-First Search (DFS) on Graph",
        "approach": "Explore as far as possible along each branch before backtracking using recursion or an explicit stack and a visited set.",
        "time": "O(V + E)",
        "space": "O(V)",
        "in": "graph = {0: [1, 2], 1: [2], 2: [0, 3], 3: [3]}, start = 2",
        "out": "[2, 0, 1, 3]",
        "code": {
            "python": """def dfs(graph: dict[int, list[int]], start: int) -> list[int]:
    visited = set()
    result = []

    def explore(node: int):
        visited.add(node)
        result.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                explore(neighbor)

    explore(start)
    return result

g = {0: [1, 2], 1: [2], 2: [0, 3], 3: [3]}
print("DFS Traversal from node 2:", dfs(g, 2))""",
            "javascript": """function dfs(graph, start) {
  const visited = new Set();
  const result = [];

  function explore(node) {
    visited.add(node);
    result.push(node);
    for (const neighbor of graph[node] || []) {
      if (!visited.has(neighbor)) {
        explore(neighbor);
      }
    }
  }
  explore(start);
  return result;
}

const g = { 0: [1, 2], 1: [2], 2: [0, 3], 3: [3] };
console.log("DFS from 2:", dfs(g, 2));""",
            "cpp": """#include <iostream>
#include <vector>
#include <unordered_set>

void dfsUtil(int u, const std::vector<std::vector<int>>& adj,
             std::unordered_set<int>& visited, std::vector<int>& result) {
    visited.insert(u);
    result.push_back(u);
    for (int v : adj[u]) {
        if (!visited.count(v)) {
            dfsUtil(v, adj, visited, result);
        }
    }
}

std::vector<int> dfs(const std::vector<std::vector<int>>& adj, int start) {
    std::unordered_set<int> visited;
    std::vector<int> result;
    dfsUtil(start, adj, visited, result);
    return result;
}

int main() {
    std::vector<std::vector<int>> adj = {{1, 2}, {2}, {0, 3}, {3}};
    auto res = dfs(adj, 2);
    for (int n : res) std::cout << n << " ";
    std::cout << std::endl;
    return 0;
}"""
        }
    },
    "gcd_lcm": {
        "title": "Greatest Common Divisor (GCD) & LCM",
        "approach": "Euclidean algorithm: gcd(a, b) = gcd(b, a % b) until b is zero in O(log min(a, b)). Compute lcm(a, b) = (a * b) // gcd(a, b).",
        "time": "O(log min(a, b))",
        "space": "O(1)",
        "in": "a = 48, b = 18",
        "out": "GCD: 6, LCM: 144",
        "code": {
            "python": """def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)

def lcm(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd(a, b)

print("GCD(48, 18) =", gcd(48, 18)) # 6
print("LCM(48, 18) =", lcm(48, 18)) # 144""",
            "javascript": """function gcd(a, b) {
  while (b) {
    const t = b;
    b = a % b;
    a = t;
  }
  return Math.abs(a);
}

function lcm(a, b) {
  return a === 0 || b === 0 ? 0 : Math.abs(a * b) / gcd(a, b);
}

console.log("GCD(48, 18) =", gcd(48, 18)); // 6
console.log("LCM(48, 18) =", lcm(48, 18)); // 144""",
            "cpp": """#include <iostream>
#include <numeric>

long long gcd(long long a, long long b) {
    while (b) {
        long long t = b;
        b = a % b;
        a = t;
    }
    return std::abs(a);
}

long long lcm(long long a, long long b) {
    if (a == 0 || b == 0) return 0;
    return std::abs(a * b) / gcd(a, b);
}

int main() {
    std::cout << "GCD(48, 18) = " << gcd(48, 18) << std::endl;
    std::cout << "LCM(48, 18) = " << lcm(48, 18) << std::endl;
    return 0;
}"""
        }
    },
    "fast_power": {
        "title": "Fast Binary Exponentiation (Pow(x, n))",
        "approach": "Square the base x when exponent n is even (x^(2k) = (x^2)^k) and multiply when odd, reducing computation time from O(N) to O(log N).",
        "time": "O(log N)",
        "space": "O(1)",
        "in": "x = 2.0, n = 10",
        "out": "1024.0",
        "code": {
            "python": """def my_pow(x: float, n: int) -> float:
    if n < 0:
        x = 1.0 / x
        n = -n
    result = 1.0
    current_product = x
    while n > 0:
        if n % 2 == 1:
            result *= current_product
        current_product *= current_product
        n //= 2
    return result

print("2^10 =", my_pow(2.0, 10))   # 1024.0
print("2^-2 =", my_pow(2.0, -2))   # 0.25""",
            "javascript": """function myPow(x, n) {
  if (n < 0) {
    x = 1 / x;
    n = -n;
  }
  let res = 1.0;
  let curr = x;
  while (n > 0) {
    if (n % 2 === 1) res *= curr;
    curr *= curr;
    n = Math.floor(n / 2);
  }
  return res;
}

console.log("2^10 =", myPow(2.0, 10)); // 1024""",
            "cpp": """#include <iostream>

double myPow(double x, long long n) {
    if (n < 0) {
        x = 1.0 / x;
        n = -n;
    }
    double result = 1.0;
    double current = x;
    while (n > 0) {
        if (n % 2 == 1) result *= current;
        current *= current;
        n /= 2;
    }
    return result;
}

int main() {
    std::cout << "2^10 = " << myPow(2.0, 10) << std::endl;
    return 0;
}"""
        }
    },
    "missing_number": {
        "title": "Find Missing Number in Array",
        "approach": "Compute expected sum of numbers 0 to N using Gauss formula N*(N+1)/2, then subtract the actual sum of array elements in O(N) time and O(1) space.",
        "time": "O(N)",
        "space": "O(1)",
        "in": "nums = [3, 0, 1]",
        "out": "2",
        "code": {
            "python": """def missing_number(nums: list[int]) -> int:
    n = len(nums)
    expected_sum = n * (n + 1) // 2
    actual_sum = sum(nums)
    return expected_sum - actual_sum

print(missing_number([3, 0, 1]))       # 2
print(missing_number([9,6,4,2,3,5,7,0,1])) # 8""",
            "javascript": """function missingNumber(nums) {
  const n = nums.length;
  const expected = (n * (n + 1)) / 2;
  const actual = nums.reduce((acc, curr) => acc + curr, 0);
  return expected - actual;
}

console.log(missingNumber([3, 0, 1])); // 2""",
            "cpp": """#include <iostream>
#include <vector>
#include <numeric>

int missingNumber(const std::vector<int>& nums) {
    int n = nums.size();
    int expected = n * (n + 1) / 2;
    int actual = std::accumulate(nums.begin(), nums.end(), 0);
    return expected - actual;
}

int main() {
    std::cout << missingNumber({3, 0, 1}) << std::endl; // 2
    return 0;
}"""
        }
    },
    "min_stack": {
        "title": "Min Stack (O(1) Minimum Retrieval)",
        "approach": "Maintain an auxiliary min_stack alongside the main stack to track the running minimum at each stack level in O(1) time.",
        "time": "O(1) for push, pop, top, get_min",
        "space": "O(N)",
        "in": "push(-2); push(0); push(-3); getMin(); pop(); top(); getMin()",
        "out": "-3, 0, -2",
        "code": {
            "python": """class MinStack:
    def __init__(self):
        self.stack = []
        self.min_stack = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        current_min = min(val, self.min_stack[-1] if self.min_stack else val)
        self.min_stack.append(current_min)

    def pop(self) -> None:
        self.stack.pop()
        self.min_stack.pop()

    def top(self) -> int:
        return self.stack[-1]

    def get_min(self) -> int:
        return self.min_stack[-1]

ms = MinStack()
ms.push(-2)
ms.push(0)
ms.push(-3)
print("min:", ms.get_min()) # -3
ms.pop()
print("top:", ms.top())     # 0
print("min:", ms.get_min()) # -2""",
            "javascript": """class MinStack {
  constructor() {
    this.stack = [];
    this.minStack = [];
  }

  push(val) {
    this.stack.push(val);
    const min = this.minStack.length === 0 ? val : Math.min(val, this.minStack[this.minStack.length - 1]);
    this.minStack.push(min);
  }

  pop() {
    this.stack.pop();
    this.minStack.pop();
  }

  top() {
    return this.stack[this.stack.length - 1];
  }

  getMin() {
    return this.minStack[this.minStack.length - 1];
  }
}

const ms = new MinStack();
ms.push(-2);
ms.push(0);
ms.push(-3);
console.log("min:", ms.getMin()); // -3
ms.pop();
console.log("top:", ms.top());    // 0
console.log("min:", ms.getMin()); // -2""",
            "cpp": """#include <iostream>
#include <stack>

class MinStack {
    std::stack<int> s;
    std::stack<int> min_s;

public:
    void push(int val) {
        s.push(val);
        if (min_s.empty() || val <= min_s.top()) min_s.push(val);
        else min_s.push(min_s.top());
    }

    void pop() {
        s.pop();
        min_s.pop();
    }

    int top() { return s.top(); }
    int getMin() { return min_s.top(); }
};

int main() {
    MinStack ms;
    ms.push(-2);
    ms.push(0);
    ms.push(-3);
    std::cout << ms.getMin() << std::endl; // -3
    ms.pop();
    std::cout << ms.top() << std::endl;    // 0
    std::cout << ms.getMin() << std::endl; // -2
    return 0;
}"""
        }
    }
}

SOLUTIONS.update(ADDITIONAL_SOLUTIONS)

# Persona & Humane Guidance Engine
PERSONA_PATTERNS = [
    (
        r"\b(?:overwhelm|overwhelmed|stressed|anxious|burnout|burnt out|imposter syndrome)\b",
        (
            "It is completely normal to feel overwhelmed or deal with imposter syndrome, especially in computer science. "
            "Technology moves fast, and nobody knows everything. Here is a grounded approach to reset:\n\n"
            "1. **Narrow Your Scope**: Instead of trying to master all frameworks at once, pick one small goal (e.g., solve one LeetCode problem or write one clean function today).\n"
            "2. **Build and Break Things**: Real understanding comes from debugging errors, not from watching endless tutorials.\n"
            "3. **Track Your Wins**: Look back at code you wrote 6 months ago. You have learned more than you realize.\n"
            "Take a short walk, drink some water, and tackle one problem at a time. You've got this!"
        )
    ),
    (
        r"\b(?:how to (?:study|prepare|learn)|study (?:plan|tips)|engineering exams?|pass (?:exams?|interviews?))\b",
        (
            "Here is a proven, high-yield strategy for engineering students to master CS subjects and exams:\n\n"
            "1. **Feynman Technique**: Explain concepts (like paging, dynamic programming, or indexing) out loud in plain words as if teaching a freshman.\n"
            "2. **Active Recall & Spaced Repetition**: Test yourself without looking at notes. Solve 2-3 previous exam papers under timed conditions.\n"
            "3. **Code the Theory**: When studying data structures or OS algorithms (LRU, round robin, binary search), implement them in 30 lines of Python or C++.\n"
            "4. **Sleep Prioritization**: Neural memory consolidation happens during deep sleep. Pulling all-nighters degrades recall by 40%."
        )
    ),
    (
        r"\b(?:clean code|best practices|code review tips|how to write clean code)\b",
        (
            "Writing clean, professional code comes down to five fundamental habits:\n\n"
            "1. **Clear, Intention-Revealing Names**: Avoid single letters like `d` or `tmp`. Use descriptive names like `elapsed_time_seconds` or `user_by_id`.\n"
            "2. **Single Responsibility (SRP)**: Each function should do exactly one thing well. If a function parses a file AND updates a database, split it.\n"
            "3. **Fail Fast with Guard Clauses**: Handle edge cases and invalid inputs at the top of the function to avoid deep nested `if` blocks.\n"
            "4. **Don't Repeat Yourself (DRY)**: Abstract repeated logic into reusable helper functions.\n"
            "5. **Write Self-Documenting Code**: Good code clarifies *how*; concise comments explain *why* non-obvious trade-offs were made."
        )
    ),
    (
        r"\b(?:how to debug|debugging tips|my code (?:is not working|fails|crashes))\b",
        (
            "When debugging software, follow a systematic 4-step scientific method instead of random guesswork:\n\n"
            "1. **Reproduce with Minimal Input**: Strip away complexity until you have the smallest possible test case that triggers the bug.\n"
            "2. **Inspect State at the Boundary**: Check the values right before the crash. Are inputs `None`, out of bounds, or of an unexpected type?\n"
            "3. **Binary Search the Code**: Comment out halves of the logic or place print/log breakpoints to isolate exactly which line changes state unexpectedly.\n"
            "4. **Verify the Fix**: Test against edge cases (empty list, 0, negative numbers, single element) to ensure the bug is truly resolved."
        )
    ),
    (
        r"\b(?:what'?s\s+up|sup|how\s+are\s+you\s+doing|how'?s\s+it\s+going|how\s+is\s+life)\b",
        (
            "Hey! Everything is running smooth and ready to code. What are we tackling today — writing a new feature, preparing for an interview, or tracking down a bug?"
        )
    ),
    (
        r"\b(?:feeling\s+lazy|procrastinat(?:ing|ion)|cant\s+focus|can'?t\s+focus|no\s+motivation)\b",
        (
            "We have all been there! The secret to breaking inertia is the 5-Minute Rule: commit to writing just 5 lines of code or understanding 1 small function. "
            "Once you start, momentum takes over. What is one tiny step we can knock out right now?"
        )
    ),
    (
        r"\b(?:give\s+me\s+a\s+coding\s+tip|quick\s+coding\s+tip|cool\s+programming\s+fact)\b",
        (
            "Here is a golden software engineering tip: When you get stuck on a difficult bug, explain your code line-by-line out loud to a rubber duck or write it in plain English. "
            "Articulating your hidden assumptions resolves the bug over 70% of the time before you even finish speaking!"
        )
    ),
    (
        r"\b(?:tabs\s+or\s+spaces|spaces\s+or\s+tabs)\b",
        (
            "Spaces for strict cross-editor visual consistency (4 spaces for Python/Java, 2 for JS/TS), but tabs for custom indentation accessibility and smaller file sizes! "
            "The real industry rule: whichever convention your team codebase already uses, follow it 100%."
        )
    ),
    (
        r"\b(?:why\s+is\s+programming\s+so\s+hard|coding\s+is\s+hard|i\s+feel\s+stupid)\b",
        (
            "Programming feels hard because you are translating high-level human ideas into exact machine instructions with zero room for ambiguity. "
            "Even senior engineers spend hours reading stack traces and docs. That struggle is literally your brain building new mental pathways — keep going!"
        )
    )
]

ELI5_TOPICS = {
    "api": "Think of an API like a waiter at a restaurant. You (the client) sit at a table and look at the menu. The waiter takes your order to the kitchen (the server/database) and brings your food back to you. You do not need to know how the kitchen cooks; the waiter handles communication.",
    "recursion": "Recursion is like looking into two mirrors facing each other: you see yourself holding a mirror, inside another mirror, until it gets too small to see. In code, a function calls itself with a smaller version of the problem until it hits a base case where it stops.",
    "database": "A database is like a giant, super-organized digital filing cabinet with search superpowers. Instead of messy papers, it keeps information in tables (like spreadsheets) so you can find any record in milliseconds.",
    "docker": "Docker is like shipping cargo containers. Before containers, shipping cars, bananas, and furniture on the same boat was chaotic. Docker packs your code and all its dependencies into one sealed container so it runs identically on any computer or cloud server.",
    "git": "Git is like a video game save system for your project files. Whenever you beat a boss or write working code, you make a save point (a commit). If a new feature ruins your code tomorrow, you can load your old save point instantly.",
    "pointers": "A pointer is like a piece of paper with someone's home address written on it, instead of having the actual house in your hands. You use the address to go visit the house whenever you need to read or change what is inside."
}


def _detect_lang(query: str) -> str:
    """Identify requested programming language from prompt, defaulting to python."""
    q = query.lower()
    for alias, canonical in LANG_ALIASES.items():
        if re.search(r"\b" + re.escape(alias) + r"\b", q):
            return canonical
    return "python"


def synthesize_code(query: str) -> Optional[str]:
    """Inspects query for algorithm/code keywords and returns a formatted solution."""
    q = query.lower()
    lang = _detect_lang(query)

    topic = None
    if re.search(r"\bbinary\s+search\b", q):
        topic = "binary_search"
    elif re.search(r"\btwo\s+sum\b", q) and not re.search(r"\bthree\s+sum|3sum\b", q):
        topic = "two_sum"
    elif re.search(r"\b(?:three\s+sum|3sum)\b", q):
        topic = "three_sum"
    elif re.search(r"\brevers(?:e|ing)\s+(?:a\s+)?(?:string|text|word)\b", q):
        topic = "reverse_string"
    elif re.search(r"\b(?:kadane|max(?:imum)?\s+sub\s*array)\b", q):
        topic = "kadane"
    elif re.search(r"\b(?:sliding\s+window|longest\s+substring\s+without\s+repeat)\b", q):
        topic = "sliding_window"
    elif re.search(r"\btrap(?:ping)?\s+rain\s*water\b", q):
        topic = "trapping_rain_water"
    elif re.search(r"\b(?:cycle\s+in\s+linked\s+list|detect\s+cycle|floyd)\b", q):
        topic = "linked_list_cycle"
    elif re.search(r"\binvert\s+(?:binary\s+)?tree\b", q):
        topic = "invert_tree"
    elif re.search(r"\b(?:level\s+order|tree\s+bfs)\b", q):
        topic = "level_order"
    elif re.search(r"\b(?:number\s+of\s+islands|num\s+islands)\b", q):
        topic = "number_of_islands"
    elif re.search(r"\bcoin\s+change\b", q):
        topic = "coin_change"
    elif re.search(r"\b(?:longest\s+increasing\s+subsequence|lis)\b", q):
        topic = "longest_increasing_subsequence"
    elif re.search(r"\bdijkstra\b", q):
        topic = "dijkstra"
    elif re.search(r"\b(?:sql|query)\b", q) and re.search(r"\b(?:window|rank|salary|dense_rank)\b", q):
        topic = "sql_window_functions"
        lang = "sql"
def detect_coding_topic(query: str) -> Optional[str]:
    """Predicts and identifies the algorithm topic from prompt keywords."""
    q = query.lower()
    # Batch 4 practical engineering topics: specific phrases, checked before the generic algorithm keywords.
    if re.search(r"\b(?:web\s*scrap\w*|scrap(?:e|es|ing|er|ers)\b(?:\s+\w+){0,3}\s+(?:web\s*sites?|web\s*pages?|pages?|html|urls?|data)|"
                 r"http\s+(?:get|post)|(?:get|post)\s+requests?|requests\s+library|fetch\s+api|"
                 r"(?:make|send)\s+(?:an?\s+)?(?:http|api)\s+(?:request|call)s?)\b", q):
        return "web_scraper"
    if re.search(r"\b(?:hash(?:ing)?\s+(?:a\s+|the\s+|user\s+)?passwords?|passwords?\s+hash\w*|pbkdf2|bcrypt|scrypt|argon2|"
                 r"(?:store|storing|save|saving)\s+passwords?\s+(?:securely|safely)|secure\s+passwords?\s+storage|"
                 r"salt(?:ed|ing)?\s+(?:and\s+hash(?:ed|ing)?\s+)?passwords?|verify\s+(?:a\s+)?(?:hashed\s+)?passwords?)\b", q):
        return "password_hashing"
    if re.search(r"\b(?:asyncio|async\s*/\s*await|async\s+await|promise\.(?:all|allsettled|race)|promise\s+all|"
                 r"run\s+(?:\w+\s+)?(?:tasks|requests|functions|jobs)\s+(?:concurrently|in\s+parallel|at\s+the\s+same\s+time)|"
                 r"concurrent\s+(?:tasks|requests|async)|asynchronous\s+(?:tasks|programming|execution|code))\b", q):
        return "async_concurrency"
    if re.search(r"\b(?:argparse|parseargs|sys\.argv|process\.argv|command[\s-]+line\s+(?:arguments?|args|flags|options|parser|parsing)|"
                 r"cli\s+(?:arguments?|args|flags|options|parser|parsing)|parse\s+(?:command[\s-]+line\s+|cli\s+)?(?:arguments|args|argv|flags))\b", q):
        return "cli_arg_parser"
    if re.search(r"\bsingletons?\b", q):
        return "singleton_pattern"
    if re.search(r"\bfactory\b", q):
        return "factory_pattern"
    # Batch 5 advanced algorithms & system design topics
    if re.search(r"\b(?:lru\s*cache|least\s+recently\s+used\s+cache)\b", q):
        return "lru_cache"
    if re.search(r"\b(?:graph\s+travers\w*|breadth\s+first\s+search\s+(?:and|or)\s+depth\s+first\s+search|graph\s+bfs\s+dfs|bfs\s+and\s+dfs\s+(?:on\s+)?graph)\b", q):
        return "graph_traversal"
    if re.search(r"\b(?:dijkstra\w*|shortest\s+path\s+algorithm|single\s+source\s+shortest\s+path)\b", q):
        return "dijkstra_shortest_path"
    if re.search(r"\b(?:top\s*k\s+frequent|k\s+most\s+frequent)\b", q):
        return "top_k_frequent"
    if re.search(r"\b(?:rate\s*limit(?:er|ing)?|token\s*bucket(?:\s+algorithm)?)\b", q):
        return "rate_limiter"
    if re.search(r"\b(?:producer\s+consumer(?:\s+problem|\s+queue)?|bounded\s+buffer(?:\s+problem)?)\b", q):
        return "producer_consumer"
    # Batch 6 essential algorithms & advanced data structures
    if re.search(r"\b(?:subsets?|power\s*sets?|all\s+subsets)\b", q):
        return "subsets_backtracking"
    if re.search(r"\b(?:edit\s+distance|levenshtein(?:\s+distance)?)\b", q):
        return "edit_distance"
    if re.search(r"\b(?:diameter\s+of\s+(?:a\s+|the\s+)?(?:binary\s+)?tree|tree\s+diameter)\b", q):
        return "binary_tree_diameter"
    if re.search(r"\b(?:lowest\s+common\s+ancestor|lca)\b", q):
        return "lowest_common_ancestor"
    if re.search(r"\b(?:topological\s+sort(?:ing)?|topo\s*sort|kahn(?:'s)?\s+algorithm|course\s+schedule\b[\w\s]*\bprerequisites)\b", q):
        return "topological_sort"
    if re.search(r"\b(?:ttl\s*cache|time\s*to\s*live\s*cache|cache\s+with\s+expiry|in[\s-]memory\s+cache)\b", q):
        return "ttl_cache"
    # Batch 7: Graph, Interval, Backtracking & Segment Tree topics
    if re.search(r"\b(?:union[\s-]+find|disjoint\s+set(?:\s+union)?|dsu)\b", q):
        return "union_find_dsu"
    if re.search(r"\bn[\s-]*queens?\b", q):
        return "n_queens"
    if re.search(r"\bmerge\s+(?:overlapping\s+)?intervals?\b", q):
        return "merge_intervals"
    if re.search(r"\b(?:cycle\s+detection\s+in\s+(?:a\s+)?directed\s+graph|detect\s+(?:a\s+)?cycle\s+in\s+(?:a\s+)?directed\s+graph|3[\s-]*color\s+dfs|course\s+schedule\s+cycle)\b", q):
        return "course_schedule_cycle"
    if re.search(r"\bsegment\s+trees?\b", q):
        return "segment_tree"
    if re.search(r"\bfloyd[\s-]+warshall\b", q):
        return "floyd_warshall"
    # Batch 2 data structures: checked first because "binary search tree" contains "binary search"
    # and "circular queue implementation" contains "queue implementation".
    if re.search(r"\b(?:binary\s+search\s+trees?|bsts?)\b", q):
        return "bst_implementation"
    if re.search(r"\b(?:(?:height|depth)\s+of\s+(?:a\s+|the\s+)?(?:binary\s+)?tree|max(?:imum)?\s+depth|"
                 r"tree\s+(?:height|depth))\b", q):
        return "height_of_tree"
    if re.search(r"\binfix\b[\w\s]*\bpostfix\b", q):
        return "infix_to_postfix"
    if re.search(r"\b(?:(?:evaluat\w*|calculat\w*|comput\w*|solv\w*)\s+(?:a\s+|the\s+)?postfix|"
                 r"postfix\s+(?:expression\s+)?(?:evaluation|evaluator|calculator)|reverse\s+polish|rpn)\b", q):
        return "evaluate_postfix"
    if re.search(r"\bdoubly\s+linked\s+lists?\b", q):
        return "doubly_linked_list"
    if re.search(r"\b(?:circular\s+(?:queue|buffer)|ring\s+buffer)\b", q):
        return "circular_queue"
    if re.search(r"\b(?:k-?th|k\s+th)\s+(?:smallest|largest|biggest|minimum|maximum)\b|\bquick\s*select\b", q):
        return "kth_smallest_largest"
    if re.search(r"\b(?:longest\s+common\s+subsequence|lcs)\b", q):
        return "longest_common_subsequence"
    if re.search(r"\bknapsack\b", q) and not re.search(r"\b(?:fractional|unbounded)\b", q):
        return "knapsack_01"
    if re.search(r"\b(?:matri(?:x|ces)\s+multipl\w*|multiply(?:ing)?\s+(?:two\s+)?matri(?:x|ces))\b", q):
        return "matrix_multiplication"
    if re.search(r"\bbinary\s+search\b", q):
        return "binary_search"
    if re.search(r"\btwo\s+sum\b", q) and not re.search(r"\bthree\s+sum|3sum\b", q):
        return "two_sum"
    if re.search(r"\b(?:three\s+sum|3sum)\b", q):
        return "three_sum"
    if re.search(r"\brevers(?:e|ing)\s+(?:a\s+)?(?:string|text|word)\b", q):
        return "reverse_string"
    if re.search(r"\b(?:kadane|max(?:imum)?\s+sub\s*array)\b", q):
        return "kadane"
    if re.search(r"\b(?:sliding\s+window|longest\s+substring\s+without\s+repeat)\b", q):
        return "sliding_window"
    if re.search(r"\btrap(?:ping)?\s+rain\s*water\b", q):
        return "trapping_rain_water"
    if re.search(r"\b(?:cycle\s+in\s+linked\s+list|detect\s+cycle|floyd)\b", q):
        return "linked_list_cycle"
    if re.search(r"\binvert\s+(?:binary\s+)?tree\b", q):
        return "invert_tree"
    if re.search(r"\b(?:level\s+order|tree\s+bfs)\b", q):
        return "level_order"
    if re.search(r"\b(?:number\s+of\s+islands|num\s+islands)\b", q):
        return "number_of_islands"
    if re.search(r"\bcoin\s+change\b", q):
        return "coin_change"
    if re.search(r"\b(?:longest\s+increasing\s+subsequence|lis)\b", q):
        return "longest_increasing_subsequence"
    if re.search(r"\bdijkstra\b", q):
        return "dijkstra"
    if re.search(r"\b(?:sql|query)\b", q) and re.search(r"\b(?:window|rank|salary|dense_rank)\b", q):
        return "sql_window_functions"
    if re.search(r"\b(?:bash|shell)\b", q) and re.search(r"\b(?:script|automation|disk|log|cleanup)\b", q):
        return "bash_automation"
    if re.search(r"\b(?:calculator|arithmetic\s+calculator|calc\s+program|simple\s+calculator)\b", q):
        return "simple_calculator"
    if re.search(r"\b(?:fibonacci|fib\s+series|fibonacci\s+number)\b", q):
        return "fibonacci"
    if re.search(r"\b(?:palindrome|check\s+palindrome|is\s+palindrome)\b", q):
        return "palindrome"
    if re.search(r"\b(?:factorial|find\s+factorial)\b", q):
        return "factorial"
    if re.search(r"\b(?:prime\s+number|check\s+prime|is\s+prime|sieve\s+of\s+eratosthenes)\b", q):
        return "prime_checker"
    if re.search(r"\b(?:valid\s+parenthes(?:es|is)|balanced\s+brackets|matching\s+brackets)\b", q):
        return "valid_parentheses"
    if re.search(r"\b(?:merge\s+sort)\b", q):
        return "merge_sort"
    if re.search(r"\b(?:quick\s+sort|quicksort)\b", q):
        return "quick_sort"
    if re.search(r"\b(?:valid\s+anagram|is\s+anagram|check\s+anagram|anagram)\b", q):
        return "anagram"
    if re.search(r"\b(?:lru\s+cache|least\s+recently\s+used)\b", q):
        return "lru_cache"
    if re.search(r"\b(?:trie|prefix\s+tree)\b", q):
        return "trie"
    if re.search(r"\b(?:matrix\s+multiplication|multiply\s+(?:two\s+)?matrices)\b", q):
        return "matrix_multiplication"
    if re.search(r"\b(?:breadth\s+first\s+search|bfs\s+graph|bfs\s+traversal|bfs)\b", q):
        return "bfs_graph"
    if re.search(r"\b(?:depth\s+first\s+search|dfs\s+graph|dfs\s+traversal|dfs)\b", q):
        return "dfs_graph"
    if re.search(r"\b(?:gcd|greatest\s+common\s+divisor|hcf|lcm|euclidean\s+algorithm)\b", q):
        return "gcd_lcm"
    if re.search(r"\b(?:fast\s+power|pow\(x|power\s+function|binary\s+exponentiation)\b", q):
        return "fast_power"
    if re.search(r"\b(?:missing\s+number|find\s+missing\s+number)\b", q):
        return "missing_number"
    if re.search(r"\b(?:min\s+stack|minimum\s+stack)\b", q):
        return "min_stack"
    if re.search(r"\b(?:bubble\s+sort|bubblesort)\b", q):
        return "bubble_sort"
    if re.search(r"\b(?:linear\s+search|sequential\s+search)\b", q):
        return "linear_search"
    if re.search(r"\b(?:reverse\s+linked\s+list|reverse\s+list)\b", q):
        return "reverse_linked_list"
    if re.search(r"\b(?:armstrong\s+number|check\s+armstrong|is\s+armstrong)\b", q):
        return "armstrong_number"
    if re.search(r"\b(?:stack\s+implementation|implement\s+stack|create\s+stack|stack\s+data\s+structure)\b", q):
        return "stack_implementation"
    if re.search(r"\b(?:queue\s+implementation|implement\s+queue|create\s+queue|queue\s+data\s+structure)\b", q):
        return "queue_implementation"
    if re.search(r"\b(?:singly\s+linked\s+list|implement\s+linked\s+list|create\s+linked\s+list)\b", q):
        return "singly_linked_list"
    if re.search(r"\b(?:second\s+largest|2nd\s+largest)\b", q):
        return "second_largest"
    if re.search(r"\b(?:remove\s+duplicates?\s+from\s+(?:sorted\s+)?array|deduplicate\s+array)\b", q):
        return "remove_duplicates_array"
    if re.search(r"\b(?:rotate\s+array|cyclic\s+rotation)\b", q):
        return "rotate_array"
    if re.search(r"\b(?:merge\s+two\s+sorted\s+arrays|merge\s+sorted\s+arrays)\b", q):
        return "merge_sorted_arrays"
    if re.search(r"\b(?:sum\s+of\s+digits|digit\s+sum)\b", q):
        return "sum_of_digits"
    if re.search(r"\b(?:perfect\s+number|check\s+perfect\s+number|is\s+perfect\s+number)\b", q):
        return "perfect_number"
    if re.search(r"\b(?:file\s+handling|read\s+(?:and\s+write\s+)?file|write\s+to\s+file|read\s+json|read\s+csv)\b", q):
        return "file_handling"
    if re.search(r"\b(?:sqlite|database\s+crud|connect\s+(?:to\s+)?database|sqlite3\s+crud|sqlite3)\b", q):
        return "sqlite_crud"
    if re.search(r"\b(?:rest\s+api|api\s+endpoint|fastapi|flask\s+app|create\s+api)\b", q):
        return "rest_api_endpoint"
    if re.search(r"\b(?:regex\s+validation|validate\s+email|email\s+validator|phone\s+regex|regex\s+pattern)\b", q):
        return "regex_validator"
    if re.search(r"\b(?:custom\s+exception|custom\s+error|exception\s+handling|try\s+except|handle\s+errors)\b", q):
        return "custom_exception"
    return None


def synthesize_code(query: str) -> Optional[str]:
    """Inspects query for algorithm/code keywords and returns a formatted solution with 2 backup options."""
    topic = detect_coding_topic(query)
    if not topic or topic not in SOLUTIONS:
        return None
    return synthesize_code_for_topic(topic, _detect_lang(query))


def synthesize_code_for_topic(topic: str, lang: str = "python") -> Optional[str]:
    """The formatted solution for a known topic key, in the requested language when available."""
    if topic not in SOLUTIONS:
        return None
    lang = LANG_ALIASES.get((lang or "python").lower(), (lang or "python").lower())
    if topic == "sql_window_functions":
        lang = "sql"
    elif topic == "bash_automation":
        lang = "bash"

    entry = SOLUTIONS[topic]
    codes = entry["code"]
    selected_code = codes.get(lang) or codes.get("python") or next(iter(codes.values()))
    selected_lang = lang if lang in codes else "python"

    backup_entry = BACKUP_SOLUTIONS.get(topic, {})
    backup_codes = backup_entry.get("code", {})
    backup_code = backup_codes.get(selected_lang) or backup_codes.get("python")

    return format_solution(
        title=entry["title"],
        approach=entry["approach"],
        time_comp=entry["time"],
        space_comp=entry["space"],
        lang=selected_lang,
        code=selected_code,
        example_in=entry["in"],
        example_out=entry["out"],
        backup_approach=backup_entry.get("approach"),
        backup_code=backup_code,
        backup_time=backup_entry.get("time"),
        backup_space=backup_entry.get("space"),
        concept=entry.get("concept"),
        description=entry.get("description"),
        trace=entry.get("trace"),
    )


def synthesize_simplification(topic_or_query: str, lang: Optional[str] = None) -> Optional[str]:
    """Produces an ultra-simple, beginner-friendly version when user asks to simplify."""
    q = topic_or_query.lower()
    selected_lang = lang or _detect_lang(q)

    topic = detect_coding_topic(q)
    if not topic:
        for k in SOLUTIONS:
            if k in q:
                topic = k
                break
    if not topic or topic not in SOLUTIONS:
        return None

    entry = SOLUTIONS[topic]
    backup_entry = BACKUP_SOLUTIONS.get(topic, {})
    simp_code = backup_entry.get("simplified")
    if not simp_code:
        simp_code = backup_entry.get("code", {}).get(selected_lang) or entry["code"].get(selected_lang, "")

    return (
        f"### Simplified Beginner Version: {entry['title']}\n\n"
        f"Here is an ultra-simple, step-by-step beginner version written with plain English logic and explanatory comments:\n\n"
        f"```{selected_lang}\n"
        f"{simp_code.strip()}\n"
        f"```\n\n"
        f"### Beginner Walkthrough:\n"
        f"- **Input**: `{entry.get('in', 'Sample input')}`\n"
        f"- **Expected Result**: `{entry.get('out', 'Sample output')}`\n"
        f"- **Simplicity Key**: Each variable has an intuitive name, and operations run step-by-step with zero complex one-liners.\n"
    )


def synthesize_persona(query: str) -> Optional[str]:
    """Inspects query for emotional, motivational, or conversational guidance needs."""
    q = query.lower()

    # Check ELI5 dynamic topic
    eli5_m = re.search(r"\b(?:explain like i(?:'|\s*a)?m 5|eli5)\s*(?:what is\s*)?([a-z0-9_\s]+)", q)
    if eli5_m:
        target = eli5_m.group(1).strip()
        for topic_key, explanation in ELI5_TOPICS.items():
            if topic_key in target:
                return (
                    f"**Explain Like I'm 5: {topic_key.upper()}**\n\n"
                    f"{explanation}\n\n"
                    "Does that make the picture clearer?"
                )

    for pattern, answer in PERSONA_PATTERNS:
        if answer and re.search(pattern, q, re.I):
            return answer

    return None


def synthesize_response(query: str) -> Optional[Tuple[str, str]]:
    """Synthesizes an intelligent, structured response if query is a code or persona question.
    Returns (response_text, category) or None.
    """
    code_res = synthesize_code(query)
    if code_res:
        return code_res, "code"

    persona_res = synthesize_persona(query)
    if persona_res:
        return persona_res, "persona"

    return None
