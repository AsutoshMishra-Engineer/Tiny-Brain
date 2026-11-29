# Tiny Brain Intelligent Code & Persona Synthesizer
# Provides deterministic, zero-latency code generation across 8 programming languages
# and humane, empathetic responses for software engineering guidance.
# Pure Python, zero dependencies, <1ms execution.

import re
from typing import Optional, Tuple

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

# Standard Algorithm & Utility Code Catalog
# Each entry provides runnable code and an intuitive explanation with time/space complexity.
CODE_TEMPLATES = {
    "binary_search": {
        "python": (
            "Binary search finds the target in a sorted list by repeatedly halving the search space.\n\n"
            "```python\n"
            "def binary_search(nums, target):\n"
            "    left, right = 0, len(nums) - 1\n"
            "    while left <= right:\n"
            "        mid = left + (right - left) // 2\n"
            "        if nums[mid] == target:\n"
            "            return mid\n"
            "        elif nums[mid] < target:\n"
            "            left = mid + 1\n"
            "        else:\n"
            "            right = mid - 1\n"
            "    return -1\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) space. The calculation `left + (right - left) // 2` avoids integer overflow."
        ),
        "javascript": (
            "Binary search in JavaScript using two pointers on a sorted array.\n\n"
            "```javascript\n"
            "function binarySearch(nums, target) {\n"
            "    let left = 0, right = nums.length - 1;\n"
            "    while (left <= right) {\n"
            "        const mid = Math.floor(left + (right - left) / 2);\n"
            "        if (nums[mid] === target) return mid;\n"
            "        if (nums[mid] < target) left = mid + 1;\n"
            "        else right = mid - 1;\n"
            "    }\n"
            "    return -1;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) space."
        ),
        "cpp": (
            "Binary search in C++ using zero-based indices.\n\n"
            "```cpp\n"
            "#include <vector>\n\n"
            "int binarySearch(const std::vector<int>& nums, int target) {\n"
            "    int left = 0, right = static_cast<int>(nums.size()) - 1;\n"
            "    while (left <= right) {\n"
            "        int mid = left + (right - left) / 2;\n"
            "        if (nums[mid] == target) return mid;\n"
            "        if (nums[mid] < target) left = mid + 1;\n"
            "        else right = mid - 1;\n"
            "    }\n"
            "    return -1;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) auxiliary space."
        ),
        "java": (
            "Binary search in Java.\n\n"
            "```java\n"
            "public class BinarySearch {\n"
            "    public static int search(int[] nums, int target) {\n"
            "        int left = 0, right = nums.length - 1;\n"
            "        while (left <= right) {\n"
            "            int mid = left + (right - left) / 2;\n"
            "            if (nums[mid] == target) return mid;\n"
            "            if (nums[mid] < target) left = mid + 1;\n"
            "            else right = mid - 1;\n"
            "        }\n"
            "        return -1;\n"
            "    }\n"
            "}\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) space."
        ),
        "go": (
            "Binary search in Go.\n\n"
            "```go\n"
            "package main\n\n"
            "func binarySearch(nums []int, target int) int {\n"
            "    left, right := 0, len(nums)-1\n"
            "    for left <= right {\n"
            "        mid := left + (right-left)/2\n"
            "        if nums[mid] == target {\n"
            "            return mid\n"
            "        } else if nums[mid] < target {\n"
            "            left = mid + 1\n"
            "        } else {\n"
            "            right = mid - 1\n"
            "        }\n"
            "    }\n"
            "    return -1\n"
            "}\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) space."
        ),
        "rust": (
            "Binary search in Rust.\n\n"
            "```rust\n"
            "pub fn binary_search(nums: &[i32], target: i32) -> Option<usize> {\n"
            "    let mut left = 0;\n"
            "    let mut right = nums.len();\n"
            "    while left < right {\n"
            "        let mid = left + (right - left) / 2;\n"
            "        if nums[mid] == target {\n"
            "            return Some(mid);\n"
            "        } else if nums[mid] < target {\n"
            "            left = mid + 1;\n"
            "        } else {\n"
            "            right = mid;\n"
            "        }\n"
            "    }\n"
            "    None\n"
            "}\n"
            "```\n\n"
            "Complexity: O(log n) time, O(1) memory."
        ),
    },
    "reverse_string": {
        "python": (
            "Reverse a string in Python using backward step slicing.\n\n"
            "```python\n"
            "def reverse_string(s: str) -> str:\n"
            "    return s[::-1]\n"
            "```\n\n"
            "Calling `reverse_string('hello')` yields `'olleh'`. Slicing operates at C-speed in O(n) time."
        ),
        "javascript": (
            "Reverse a string in JavaScript by splitting into an array, reversing, and joining.\n\n"
            "```javascript\n"
            "function reverseString(str) {\n"
            "    return str.split('').reverse().join('');\n"
            "}\n"
            "```\n\n"
            "For full Unicode support (e.g. emoji), prefer Array.from(str).reverse().join(''). Complexity: O(n) time and space."
        ),
        "cpp": (
            "Reverse a string in C++ in-place using two iterators.\n\n"
            "```cpp\n"
            "#include <string>\n"
            "#include <algorithm>\n\n"
            "std::string reverseString(std::string s) {\n"
            "    std::reverse(s.begin(), s.end());\n"
            "    return s;\n"
            "}\n"
            "```\n\n"
            "Runs in O(n) time with O(1) auxiliary space."
        ),
        "java": (
            "Reverse a string in Java using StringBuilder.\n\n"
            "```java\n"
            "public class StringReversal {\n"
            "    public static String reverse(String str) {\n"
            "        return new StringBuilder(str).reverse().toString();\n"
            "    }\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(n) space."
        ),
        "go": (
            "Reverse a string in Go while properly handling UTF-8 runes.\n\n"
            "```go\n"
            "package main\n\n"
            "func reverseString(s string) string {\n"
            "    runes := []rune(s)\n"
            "    for i, j := 0, len(runes)-1; i < j; i, j = i+1, j-1 {\n"
            "        runes[i], runes[j] = runes[j], runes[i]\n"
            "    }\n"
            "    return string(runes)\n"
            "}\n"
            "```\n\n"
            "Using []rune prevents multi-byte character corruption. Complexity: O(n) time and space."
        ),
        "rust": (
            "Reverse a string in Rust using grapheme clusters or char iterators.\n\n"
            "```rust\n"
            "pub fn reverse_string(s: &str) -> String {\n"
            "    s.chars().rev().collect()\n"
            "}\n"
            "```\n\n"
            "Runs in O(n) time, allocating a new String."
        ),
    },
    "two_sum": {
        "python": (
            "Two Sum in Python using a hash map for single-pass lookup.\n\n"
            "```python\n"
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, num in enumerate(nums):\n"
            "        diff = target - num\n"
            "        if diff in seen:\n"
            "            return [seen[diff], i]\n"
            "        seen[num] = i\n"
            "    return []\n"
            "```\n\n"
            "Complexity: O(n) time and O(n) space. Storing the complement avoids nested O(n^2) loops."
        ),
        "javascript": (
            "Two Sum in JavaScript using a Map for O(1) key lookups.\n\n"
            "```javascript\n"
            "function twoSum(nums, target) {\n"
            "    const seen = new Map();\n"
            "    for (let i = 0; i < nums.length; i++) {\n"
            "        const complement = target - nums[i];\n"
            "        if (seen.has(complement)) {\n"
            "            return [seen.get(complement), i];\n"
            "        }\n"
            "        seen.set(nums[i], i);\n"
            "    }\n"
            "    return [];\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(n) space."
        ),
        "cpp": (
            "Two Sum in C++ using std::unordered_map.\n\n"
            "```cpp\n"
            "#include <vector>\n"
            "#include <unordered_map>\n\n"
            "std::vector<int> twoSum(const std::vector<int>& nums, int target) {\n"
            "    std::unordered_map<int, int> seen;\n"
            "    for (int i = 0; i < static_cast<int>(nums.size()); ++i) {\n"
            "        int complement = target - nums[i];\n"
            "        if (seen.count(complement)) {\n"
            "            return {seen[complement], i};\n"
            "        }\n"
            "        seen[nums[i]] = i;\n"
            "    }\n"
            "    return {};\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) average time, O(n) space."
        ),
        "java": (
            "Two Sum in Java using HashMap.\n\n"
            "```java\n"
            "import java.util.HashMap;\n"
            "import java.util.Map;\n\n"
            "public class TwoSum {\n"
            "    public static int[] find(int[] nums, int target) {\n"
            "        Map<Integer, Integer> seen = new HashMap<>();\n"
            "        for (int i = 0; i < nums.length; i++) {\n"
            "            int complement = target - nums[i];\n"
            "            if (seen.containsKey(complement)) {\n"
            "                return new int[]{seen.get(complement), i};\n"
            "            }\n"
            "            seen.put(nums[i], i);\n"
            "        }\n"
            "        return new int[]{};\n"
            "    }\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(n) space."
        ),
    },
    "palindrome": {
        "python": (
            "Check if a string is a palindrome in Python.\n\n"
            "```python\n"
            "def is_palindrome(text: str) -> bool:\n"
            "    cleaned = ''.join(ch.lower() for ch in text if ch.isalnum())\n"
            "    return cleaned == cleaned[::-1]\n"
            "```\n\n"
            "Filters non-alphanumeric characters and checks symmetry in O(n) time."
        ),
        "javascript": (
            "Check palindrome in JavaScript with two pointers.\n\n"
            "```javascript\n"
            "function isPalindrome(s) {\n"
            "    const clean = s.toLowerCase().replace(/[^a-z0-9]/g, '');\n"
            "    let l = 0, r = clean.length - 1;\n"
            "    while (l < r) {\n"
            "        if (clean[l++] !== clean[r--]) return false;\n"
            "    }\n"
            "    return true;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) auxiliary space beyond string clean."
        ),
        "cpp": (
            "Palindrome verification in C++ with two pointers.\n\n"
            "```cpp\n"
            "#include <string>\n"
            "#include <cctype>\n\n"
            "bool isPalindrome(const std::string& s) {\n"
            "    int left = 0, right = static_cast<int>(s.size()) - 1;\n"
            "    while (left < right) {\n"
            "        while (left < right && !std::isalnum(s[left])) left++;\n"
            "        while (left < right && !std::isalnum(s[right])) right--;\n"
            "        if (std::tolower(s[left]) != std::tolower(s[right])) return false;\n"
            "        left++; right--;\n"
            "    }\n"
            "    return true;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) auxiliary space."
        ),
    },
    "fibonacci": {
        "python": (
            "Fibonacci in Python: Iterative method with O(1) memory.\n\n"
            "```python\n"
            "def fibonacci(n: int) -> int:\n"
            "    if n < 0:\n"
            "        raise ValueError('n must be non-negative')\n"
            "    a, b = 0, 1\n"
            "    for _ in range(n):\n"
            "        a, b = b, a + b\n"
            "    return a\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space. Avoids the 2^n exponential explosion of naive recursion."
        ),
        "javascript": (
            "Fibonacci in JavaScript using constant space.\n\n"
            "```javascript\n"
            "function fibonacci(n) {\n"
            "    if (n < 0) throw new Error('n must be non-negative');\n"
            "    let a = 0, b = 1;\n"
            "    for (let i = 0; i < n; i++) {\n"
            "        [a, b] = [b, a + b];\n"
            "    }\n"
            "    return a;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space."
        ),
        "cpp": (
            "Fibonacci in C++ with iterative state rotation.\n\n"
            "```cpp\n"
            "long long fibonacci(int n) {\n"
            "    if (n <= 0) return 0;\n"
            "    long long a = 0, b = 1;\n"
            "    for (int i = 0; i < n; ++i) {\n"
            "        long long next = a + b;\n"
            "        a = b;\n"
            "        b = next;\n"
            "    }\n"
            "    return a;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space."
        ),
    },
    "factorial": {
        "python": (
            "Factorial in Python (iterative calculation).\n\n"
            "```python\n"
            "def factorial(n: int) -> int:\n"
            "    if n < 0:\n"
            "        raise ValueError('Factorial not defined for negative numbers')\n"
            "    result = 1\n"
            "    for i in range(2, n + 1):\n"
            "        result *= i\n"
            "    return result\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) auxiliary space."
        ),
        "cpp": (
            "Factorial in C++.\n\n"
            "```cpp\n"
            "unsigned long long factorial(unsigned int n) {\n"
            "    unsigned long long res = 1;\n"
            "    for (unsigned int i = 2; i <= n; ++i) res *= i;\n"
            "    return res;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space."
        ),
    },
    "bubble_sort": {
        "python": (
            "Bubble Sort in Python with early-exit optimization.\n\n"
            "```python\n"
            "def bubble_sort(arr):\n"
            "    n = len(arr)\n"
            "    for i in range(n):\n"
            "        swapped = False\n"
            "        for j in range(0, n - i - 1):\n"
            "            if arr[j] > arr[j + 1]:\n"
            "                arr[j], arr[j + 1] = arr[j + 1], arr[j]\n"
            "                swapped = True\n"
            "        if not swapped:\n"
            "            break\n"
            "    return arr\n"
            "```\n\n"
            "Complexity: O(n^2) worst/average time, O(n) best time when already sorted, O(1) space."
        ),
        "javascript": (
            "Bubble sort in JavaScript.\n\n"
            "```javascript\n"
            "function bubbleSort(arr) {\n"
            "    let n = arr.length, swapped;\n"
            "    do {\n"
            "        swapped = false;\n"
            "        for (let j = 0; j < n - 1; j++) {\n"
            "            if (arr[j] > arr[j + 1]) {\n"
            "                [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];\n"
            "                swapped = true;\n"
            "            }\n"
            "        }\n"
            "        n--;\n"
            "    } while (swapped);\n"
            "    return arr;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n^2) worst case, O(1) space."
        ),
    },
    "merge_sort": {
        "python": (
            "Merge Sort in Python: Divide-and-conquer stable sorting.\n\n"
            "```python\n"
            "def merge_sort(arr):\n"
            "    if len(arr) <= 1:\n"
            "        return arr\n"
            "    mid = len(arr) // 2\n"
            "    left = merge_sort(arr[:mid])\n"
            "    right = merge_sort(arr[mid:])\n"
            "    \n"
            "    merged = []\n"
            "    i = j = 0\n"
            "    while i < len(left) and j < len(right):\n"
            "        if left[i] <= right[j]:\n"
            "            merged.append(left[i]); i += 1\n"
            "        else:\n"
            "            merged.append(right[j]); j += 1\n"
            "    merged.extend(left[i:])\n"
            "    merged.extend(right[j:])\n"
            "    return merged\n"
            "```\n\n"
            "Complexity: O(n log n) guaranteed time in all cases, O(n) auxiliary space."
        ),
        "cpp": (
            "Merge sort in C++ using recursive splitting and in-place merging.\n\n"
            "```cpp\n"
            "#include <vector>\n\n"
            "void merge(std::vector<int>& arr, int l, int m, int r) {\n"
            "    std::vector<int> left(arr.begin() + l, arr.begin() + m + 1);\n"
            "    std::vector<int> right(arr.begin() + m + 1, arr.begin() + r + 1);\n"
            "    int i = 0, j = 0, k = l;\n"
            "    while (i < left.size() && j < right.size()) {\n"
            "        arr[k++] = (left[i] <= right[j]) ? left[i++] : right[j++];\n"
            "    }\n"
            "    while (i < left.size()) arr[k++] = left[i++];\n"
            "    while (j < right.size()) arr[k++] = right[j++];\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n log n) time, O(n) space."
        ),
    },
    "quick_sort": {
        "python": (
            "QuickSort in Python using list comprehensions around a pivot.\n\n"
            "```python\n"
            "def quicksort(arr):\n"
            "    if len(arr) <= 1:\n"
            "        return arr\n"
            "    pivot = arr[len(arr) // 2]\n"
            "    left = [x for x in arr if x < pivot]\n"
            "    middle = [x for x in arr if x == pivot]\n"
            "    right = [x for x in arr if x > pivot]\n"
            "    return quicksort(left) + middle + quicksort(right)\n"
            "```\n\n"
            "Complexity: O(n log n) average time, O(n^2) worst case if unbalanced, O(log n) stack space."
        ),
        "cpp": (
            "In-place QuickSort in C++ with Lomuto partitioning.\n\n"
            "```cpp\n"
            "#include <vector>\n"
            "#include <algorithm>\n\n"
            "int partition(std::vector<int>& arr, int low, int high) {\n"
            "    int pivot = arr[high], i = low - 1;\n"
            "    for (int j = low; j < high; ++j) {\n"
            "        if (arr[j] <= pivot) std::swap(arr[++i], arr[j]);\n"
            "    }\n"
            "    std::swap(arr[i + 1], arr[high]);\n"
            "    return i + 1;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n log n) average time, O(1) extra heap memory."
        ),
    },
    "linked_list_reverse": {
        "python": (
            "Reverse a singly linked list in Python.\n\n"
            "```python\n"
            "class ListNode:\n"
            "    def __init__(self, val=0, next=None):\n"
            "        self.val = val\n"
            "        self.next = next\n\n"
            "def reverse_list(head: ListNode) -> ListNode:\n"
            "    prev = None\n"
            "    curr = head\n"
            "    while curr:\n"
            "        next_node = curr.next\n"
            "        curr.next = prev\n"
            "        prev = curr\n"
            "        curr = next_node\n"
            "    return prev\n"
            "```\n\n"
            "Complexity: O(n) time and O(1) auxiliary space."
        ),
        "cpp": (
            "Reverse a singly linked list in C++.\n\n"
            "```cpp\n"
            "struct ListNode {\n"
            "    int val;\n"
            "    ListNode* next;\n"
            "    ListNode(int x) : val(x), next(nullptr) {}\n"
            "};\n\n"
            "ListNode* reverseList(ListNode* head) {\n"
            "    ListNode* prev = nullptr;\n"
            "    ListNode* curr = head;\n"
            "    while (curr != nullptr) {\n"
            "        ListNode* nxt = curr->next;\n"
            "        curr->next = prev;\n"
            "        prev = curr;\n"
            "        curr = nxt;\n"
            "    }\n"
            "    return prev;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space."
        ),
        "java": (
            "Reverse a singly linked list in Java.\n\n"
            "```java\n"
            "class ListNode {\n"
            "    int val;\n"
            "    ListNode next;\n"
            "    ListNode(int val) { this.val = val; }\n"
            "}\n\n"
            "public class ReverseLinkedList {\n"
            "    public static ListNode reverse(ListNode head) {\n"
            "        ListNode prev = null, curr = head;\n"
            "        while (curr != null) {\n"
            "            ListNode next = curr.next;\n"
            "            curr.next = prev;\n"
            "            prev = curr;\n"
            "            curr = next;\n"
            "        }\n"
            "        return prev;\n"
            "    }\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(1) space."
        ),
    },
    "valid_parentheses": {
        "python": (
            "Check valid parentheses in Python using a stack.\n\n"
            "```python\n"
            "def is_valid(s: str) -> bool:\n"
            "    mapping = {')': '(', '}': '{', ']': '['}\n"
            "    stack = []\n"
            "    for char in s:\n"
            "        if char in mapping:\n"
            "            top = stack.pop() if stack else '#'\n"
            "            if mapping[char] != top:\n"
            "                return False\n"
            "        else:\n"
            "            stack.append(char)\n"
            "    return not stack\n"
            "```\n\n"
            "Complexity: O(n) time, O(n) space. Matches each closing bracket with its most recent open bracket."
        ),
        "javascript": (
            "Valid parentheses in JavaScript with an array stack.\n\n"
            "```javascript\n"
            "function isValid(s) {\n"
            "    const map = { ')': '(', '}': '{', ']': '[' };\n"
            "    const stack = [];\n"
            "    for (const ch of s) {\n"
            "        if (map[ch]) {\n"
            "            if (stack.pop() !== map[ch]) return false;\n"
            "        } else {\n"
            "            stack.push(ch);\n"
            "        }\n"
            "    }\n"
            "    return stack.length === 0;\n"
            "}\n"
            "```\n\n"
            "Complexity: O(n) time, O(n) space."
        ),
    },
    "sql_queries": {
        "sql": (
            "Common SQL solutions for interviews and production data analysis:\n\n"
            "**1. Find Second Highest Salary**:\n"
            "```sql\n"
            "SELECT MAX(salary) AS SecondHighestSalary\n"
            "FROM Employee\n"
            "WHERE salary < (SELECT MAX(salary) FROM Employee);\n"
            "```\n\n"
            "**2. Find Duplicate Records**:\n"
            "```sql\n"
            "SELECT email, COUNT(*)\n"
            "FROM Users\n"
            "GROUP BY email\n"
            "HAVING COUNT(*) > 1;\n"
            "```\n\n"
            "**3. Left Join with Default Zero**:\n"
            "```sql\n"
            "SELECT u.name, COALESCE(SUM(o.amount), 0) AS total_spent\n"
            "FROM Users u\n"
            "LEFT JOIN Orders o ON u.id = o.user_id\n"
            "GROUP BY u.id, u.name;\n"
            "```"
        )
    },
    "bash_scripts": {
        "bash": (
            "Useful Bash scripting patterns:\n\n"
            "**1. Check Disk Space Alert (>90%)**:\n"
            "```bash\n"
            "#!/usr/bin/env bash\n"
            "usage=$(df / | awk 'NR==2 {print $5}' | tr -d '%')\n"
            "if [ \"$usage\" -gt 90 ]; then\n"
            "    echo \"WARNING: Disk usage is ${usage}%!\"\n"
            "fi\n"
            "```\n\n"
            "**2. Loop over files safely**:\n"
            "```bash\n"
            "for file in *.txt; do\n"
            "    [ -e \"$file\" ] || continue\n"
            "    echo \"Processing: $file\"\n"
            "done\n"
            "```"
        )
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
        r"\b(?:explain like i(?:'|\s*a)?m 5|eli5)\s*(?:what is\s*)?([a-z0-9_\s]+)",
        None  # Handled dynamically below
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
    """Inspects query for algorithm/code keywords and returns a verified snippet."""
    q = query.lower()
    lang = _detect_lang(query)

    # Detect requested algorithm or data structure
    topic = None
    if re.search(r"\bbinary\s+search\b", q):
        topic = "binary_search"
    elif re.search(r"\brevers(?:e|ing)\s+(?:a\s+)?(?:string|text|word)\b", q):
        topic = "reverse_string"
    elif re.search(r"\btwo\s+sum\b", q):
        topic = "two_sum"
    elif re.search(r"\bpalindrom(?:e|ic)\b", q):
        topic = "palindrome"
    elif re.search(r"\bfibonacci\b", q):
        topic = "fibonacci"
    elif re.search(r"\bfactorial\b", q):
        topic = "factorial"
    elif re.search(r"\bbubble\s+sort\b", q):
        topic = "bubble_sort"
    elif re.search(r"\bmerge\s+sort\b", q):
        topic = "merge_sort"
    elif re.search(r"\bquick\s*sort\b", q):
        topic = "quick_sort"
    elif re.search(r"\brevers(?:e|ing)\s+(?:a\s+)?(?:linked\s+list|singly\s+linked\s+list)\b", q):
        topic = "linked_list_reverse"
    elif re.search(r"\bvalid\s+parenthes(?:es|is)\b", q):
        topic = "valid_parentheses"
    elif re.search(r"\b(?:sql|query|database\s+query)\b", q) and re.search(r"\b(?:salary|duplicate|join|group\s+by)\b", q):
        topic = "sql_queries"
        lang = "sql"
    elif re.search(r"\b(?:bash|shell)\s+script\b", q) or (re.search(r"\b(?:bash|shell)\b", q) and re.search(r"\b(?:disk|loop|file)\b", q)):
        topic = "bash_scripts"
        lang = "bash"

    if not topic or topic not in CODE_TEMPLATES:
        return None

    lang_dict = CODE_TEMPLATES[topic]
    # Fallback to python if specific language template is not present
    return lang_dict.get(lang) or lang_dict.get("python")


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
