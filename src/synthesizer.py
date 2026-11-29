# Tiny Brain Intelligent Code & Persona Synthesizer
# Provides deterministic, zero-latency code generation across 8 programming languages
# and humane, empathetic responses for software engineering guidance.
# Pure Python, zero dependencies, <1ms execution.

import re
from typing import Optional, Tuple, Dict, Any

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


def format_solution(
    title: str,
    approach: str,
    time_comp: str,
    space_comp: str,
    lang: str,
    code: str,
    example_in: str,
    example_out: str,
) -> str:
    """Standardizes every programming response into clean Markdown with approach, complexity, code box, and example."""
    return (
        f"### Intuition & Approach: {title}\n"
        f"{approach}\n\n"
        f"- **Time Complexity**: `{time_comp}`\n"
        f"- **Space Complexity**: `{space_comp}`\n\n"
        f"```{lang}\n"
        f"{code.strip()}\n"
        f"```\n\n"
        f"### Example Walkthrough\n"
        f"- **Input**: `{example_in}`\n"
        f"- **Output**: `{example_out}`\n"
    )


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
}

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
    elif re.search(r"\b(?:bash|shell)\b", q) and re.search(r"\b(?:script|automation|disk|log|cleanup)\b", q):
        topic = "bash_automation"
        lang = "bash"
    elif re.search(r"\b(?:calculator|arithmetic\s+calculator|calc\s+program|simple\s+calculator)\b", q):
        topic = "simple_calculator"
    elif re.search(r"\b(?:fibonacci|fib\s+series|fibonacci\s+number)\b", q):
        topic = "fibonacci"
    elif re.search(r"\b(?:palindrome|check\s+palindrome|is\s+palindrome)\b", q):
        topic = "palindrome"
    elif re.search(r"\b(?:factorial|find\s+factorial)\b", q):
        topic = "factorial"
    elif re.search(r"\b(?:prime\s+number|check\s+prime|is\s+prime|sieve\s+of\s+eratosthenes)\b", q):
        topic = "prime_checker"
    elif re.search(r"\b(?:valid\s+parenthes(?:es|is)|balanced\s+brackets|matching\s+brackets)\b", q):
        topic = "valid_parentheses"

    if not topic or topic not in SOLUTIONS:
        return None

    entry = SOLUTIONS[topic]
    codes = entry["code"]
    selected_code = codes.get(lang) or codes.get("python") or next(iter(codes.values()))
    selected_lang = lang if lang in codes else "python"

    return format_solution(
        title=entry["title"],
        approach=entry["approach"],
        time_comp=entry["time"],
        space_comp=entry["space"],
        lang=selected_lang,
        code=selected_code,
        example_in=entry["in"],
        example_out=entry["out"],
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
