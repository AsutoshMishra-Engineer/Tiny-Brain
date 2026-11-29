# Generate src/backup_solutions.py with complete Approach 2 backups & simplified beginner versions
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "src" / "backup_solutions.py"

content = r'''# Tiny Brain Intelligent Backup & Simplified Code Engine
# Provides Approach 2 (Alternative / Beginner-Friendly) and ultra-simple versions
# for zero-latency, multi-code fallback and beginner explanation.

ADDITIONAL_SOLUTIONS = {
    "bubble_sort": {
        "title": "Bubble Sort",
        "approach": "Iterate through the array repeatedly, comparing adjacent elements and swapping them if out of order until no swaps occur.",
        "time": "O(n^2)",
        "space": "O(1)",
        "in": "nums = [64, 34, 25, 12, 22, 11, 90]",
        "out": "[11, 12, 22, 25, 34, 64, 90]",
        "code": {
            "python": """def bubble_sort(nums):
    n = len(nums)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if nums[j] > nums[j + 1]:
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                swapped = True
        if not swapped:
            break
    return nums""",
            "javascript": """function bubbleSort(nums) {
    const n = nums.length;
    for (let i = 0; i < n; i++) {
        let swapped = false;
        for (let j = 0; j < n - i - 1; j++) {
            if (nums[j] > nums[j + 1]) {
                [nums[j], nums[j + 1]] = [nums[j + 1], nums[j]];
                swapped = true;
            }
        }
        if (!swapped) break;
    }
    return nums;
}""",
            "cpp": """#include <vector>
#include <algorithm>

std::vector<int> bubbleSort(std::vector<int>& nums) {
    int n = nums.size();
    for (int i = 0; i < n; ++i) {
        bool swapped = false;
        for (int j = 0; j < n - i - 1; ++j) {
            if (nums[j] > nums[j + 1]) {
                std::swap(nums[j], nums[j + 1]);
                swapped = true;
            }
        }
        if (!swapped) break;
    }
    return nums;
}"""
        }
    },
    "linear_search": {
        "title": "Linear Search",
        "approach": "Sequentially inspect each element from index 0 to n-1 until target is located or end is reached.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "nums = [10, 23, 45, 70, 11], target = 70",
        "out": "3 (index of target)",
        "code": {
            "python": """def linear_search(nums, target):
    for index, value in enumerate(nums):
        if value == target:
            return index
    return -1""",
            "javascript": """function linearSearch(nums, target) {
    for (let i = 0; i < nums.length; i++) {
        if (nums[i] === target) return i;
    }
    return -1;
}""",
            "cpp": """#include <vector>

int linearSearch(const std::vector<int>& nums, int target) {
    for (size_t i = 0; i < nums.size(); ++i) {
        if (nums[i] == target) return static_cast<int>(i);
    }
    return -1;
}"""
        }
    },
    "reverse_linked_list": {
        "title": "Reverse Linked List",
        "approach": "Iterate through the linked list, redirecting each node's next pointer to the previous node.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "head = 1 -> 2 -> 3 -> 4 -> 5 -> None",
        "out": "5 -> 4 -> 3 -> 2 -> 1 -> None",
        "code": {
            "python": """class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def reverse_list(head):
    prev = None
    curr = head
    while curr:
        next_temp = curr.next
        curr.next = prev
        prev = curr
        curr = next_temp
    return prev""",
            "javascript": """function reverseList(head) {
    let prev = null, curr = head;
    while (curr) {
        const nextTemp = curr.next;
        curr.next = prev;
        prev = curr;
        curr = nextTemp;
    }
    return prev;
}""",
            "cpp": """struct ListNode {
    int val;
    ListNode *next;
    ListNode(int x) : val(x), next(nullptr) {}
};

ListNode* reverseList(ListNode* head) {
    ListNode* prev = nullptr;
    ListNode* curr = head;
    while (curr) {
        ListNode* nextTemp = curr->next;
        curr->next = prev;
        prev = curr;
        curr = nextTemp;
    }
    return prev;
}"""
        }
    }
}

BACKUP_SOLUTIONS = {
    "binary_search": {
        "approach": "Recursive binary search halves the search space using a recursive helper function passing low and high bounds.",
        "time": "O(log n)",
        "space": "O(log n) call stack",
        "code": {
            "python": """def binary_search_recursive(nums, target, low=0, high=None):
    if high is None:
        high = len(nums) - 1
    if low > high:
        return -1
    mid = low + (high - low) // 2
    if nums[mid] == target:
        return mid
    elif nums[mid] > target:
        return binary_search_recursive(nums, target, low, mid - 1)
    else:
        return binary_search_recursive(nums, target, mid + 1, high)""",
            "javascript": """function binarySearchRecursive(nums, target, low = 0, high = nums.length - 1) {
    if (low > high) return -1;
    const mid = Math.floor(low + (high - low) / 2);
    if (nums[mid] === target) return mid;
    if (nums[mid] > target) return binarySearchRecursive(nums, target, low, mid - 1);
    return binarySearchRecursive(nums, target, mid + 1, high);
}""",
            "cpp": """#include <vector>

int binarySearchRecursive(const std::vector<int>& nums, int target, int low, int high) {
    if (low > high) return -1;
    int mid = low + (high - low) / 2;
    if (nums[mid] == target) return mid;
    if (nums[mid] > target) return binarySearchRecursive(nums, target, low, mid - 1);
    return binarySearchRecursive(nums, target, mid + 1, high);
}"""
        },
        "simplified": """# Ultra-simple step-by-step binary search for beginners
def simple_binary_search(numbers, target):
    # Step 1: Set our left and right boundaries
    left = 0
    right = len(numbers) - 1
    
    # Step 2: Keep narrowing down until left passes right
    while left <= right:
        # Step 3: Pick the exact middle element
        mid = (left + right) // 2
        
        # Step 4: Did we find the target?
        if numbers[mid] == target:
            return mid  # Success! Return the position
            
        # Step 5: If target is smaller, search the left half
        if target < numbers[mid]:
            right = mid - 1
        # Step 6: If target is bigger, search the right half
        else:
            left = mid + 1
            
    # Step 7: Not found in the list
    return -1"""
    },

    "two_sum": {
        "approach": "Sort the array and use Two Pointers from both ends to find the pair that sums to target.",
        "time": "O(n log n)",
        "space": "O(n)",
        "code": {
            "python": """def two_sum_two_pointers(nums, target):
    indexed = sorted([(val, i) for i, val in enumerate(nums)])
    left, right = 0, len(indexed) - 1
    while left < right:
        current_sum = indexed[left][0] + indexed[right][0]
        if current_sum == target:
            return [indexed[left][1], indexed[right][1]]
        elif current_sum < target:
            left += 1
        else:
            right -= 1
    return []""",
            "javascript": """function twoSumTwoPointers(nums, target) {
    const indexed = nums.map((val, i) => [val, i]).sort((a, b) => a[0] - b[0]);
    let left = 0, right = indexed.length - 1;
    while (left < right) {
        const sum = indexed[left][0] + indexed[right][0];
        if (sum === target) return [indexed[left][1], indexed[right][1]];
        if (sum < target) left++;
        else right--;
    }
    return [];
}""",
            "cpp": """#include <vector>
#include <algorithm>

std::vector<int> twoSumTwoPointers(std::vector<int>& nums, int target) {
    std::vector<std::pair<int, int>> indexed;
    for (int i = 0; i < nums.size(); ++i) indexed.push_back({nums[i], i});
    std::sort(indexed.begin(), indexed.end());
    int left = 0, right = indexed.size() - 1;
    while (left < right) {
        int sum = indexed[left].first + indexed[right].first;
        if (sum == target) return {indexed[left].second, indexed[right].second};
        if (sum < target) left++;
        else right--;
    }
    return {};
}"""
        },
        "simplified": """# Ultra-simple beginner version using a dictionary (hash table)
def simple_two_sum(nums, target):
    # Step 1: Create a dictionary to remember numbers we have seen
    seen = {}  # maps number -> its index
    
    # Step 2: Loop through every number with its index
    for current_index, current_num in enumerate(nums):
        # Step 3: Calculate what number we need to reach target
        needed_num = target - current_num
        
        # Step 4: Have we already seen this needed number?
        if needed_num in seen:
            previous_index = seen[needed_num]
            return [previous_index, current_index]  # Pair found!
            
        # Step 5: Save current number and its index for later checks
        seen[current_num] = current_index
        
    return []  # No pair found"""
    },

    "reverse_string": {
        "approach": "Reverse string in-place using two pointers swapping characters from the edges inward.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """def reverse_string_pointers(s):
    chars = list(s)
    left, right = 0, len(chars) - 1
    while left < right:
        chars[left], chars[right] = chars[right], chars[left]
        left += 1
        right -= 1
    return "".join(chars)""",
            "javascript": """function reverseStringPointers(str) {
    const arr = str.split("");
    let left = 0, right = arr.length - 1;
    while (left < right) {
        [arr[left], arr[right]] = [arr[right], arr[left]];
        left++;
        right--;
    }
    return arr.join("");
}""",
            "cpp": """#include <string>
#include <algorithm>

std::string reverseStringPointers(std::string s) {
    int left = 0, right = static_cast<int>(s.length()) - 1;
    while (left < right) {
        std::swap(s[left], s[right]);
        left++;
        right--;
    }
    return s;
}"""
        },
        "simplified": """# Ultra-simple beginner version: build reversed string backwards
def simple_reverse_string(text):
    # Step 1: Start with an empty result string
    reversed_text = ""
    
    # Step 2: Loop backwards from last character to first
    for character in text:
        # Prepend character to the front
        reversed_text = character + reversed_text
        
    return reversed_text"""
    },

    "simple_calculator": {
        "approach": "Safe operator dispatch using dictionary mapping to avoid nested conditional branching.",
        "time": "O(1)",
        "space": "O(1)",
        "code": {
            "python": """import operator

def calculate_dispatch(a, op, b):
    ops = {
        '+': operator.add,
        '-': operator.sub,
        '*': operator.mul,
        '/': operator.truediv,
        '%': operator.mod,
        '**': operator.pow
    }
    if op not in ops:
        raise ValueError(f"Unknown operator: {op}")
    if op == '/' and b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return ops[op](a, b)""",
            "javascript": """function calculateDispatch(a, op, b) {
    const ops = {
        '+': (x, y) => x + y,
        '-': (x, y) => x - y,
        '*': (x, y) => x * y,
        '/': (x, y) => { if (y === 0) throw new Error("Division by zero"); return x / y; },
        '%': (x, y) => x % y
    };
    if (!(op in ops)) throw new Error("Unknown operator: " + op);
    return ops[op](a, b);
}""",
            "cpp": """#include <iostream>
#include <stdexcept>

double calculateDispatch(double a, char op, double b) {
    switch (op) {
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/':
            if (b == 0) throw std::runtime_error("Division by zero");
            return a / b;
        default: throw std::invalid_argument("Unknown operator");
    }
}"""
        },
        "simplified": """# Ultra-simple beginner calculator with plain if-else logic
def simple_calculator(num1, operation, num2):
    # Check addition
    if operation == "+":
        return num1 + num2
    # Check subtraction
    elif operation == "-":
        return num1 - num2
    # Check multiplication
    elif operation == "*":
        return num1 * num2
    # Check division with zero safety
    elif operation == "/":
        if num2 == 0:
            return "Error: Cannot divide by zero"
        return num1 / num2
    else:
        return "Error: Unsupported operator" """
    },

    "fibonacci": {
        "approach": "Space-optimized iterative Fibonacci keeping only two variables a and b.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """def fibonacci_iterative(n):
    if n <= 0:
        return 0
    if n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b""",
            "javascript": """function fibonacciIterative(n) {
    if (n <= 0) return 0;
    if (n === 1) return 1;
    let a = 0, b = 1;
    for (let i = 2; i <= n; i++) {
        const next = a + b;
        a = b;
        b = next;
    }
    return b;
}""",
            "cpp": """int fibonacciIterative(int n) {
    if (n <= 0) return 0;
    if (n == 1) return 1;
    int a = 0, b = 1;
    for (int i = 2; i <= n; ++i) {
        int next = a + b;
        a = b;
        b = next;
    }
    return b;
}"""
        },
        "simplified": """# Ultra-simple beginner version generating the first n numbers
def simple_fibonacci_list(count):
    if count <= 0:
        return []
    if count == 1:
        return [0]
        
    sequence = [0, 1]
    while len(sequence) < count:
        next_number = sequence[-1] + sequence[-2]
        sequence.append(next_number)
        
    return sequence"""
    },

    "palindrome": {
        "approach": "Reverse string slice check comparing the original string directly with its reversed copy.",
        "time": "O(n)",
        "space": "O(n)",
        "code": {
            "python": """def is_palindrome_reverse(s):
    cleaned = "".join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]""",
            "javascript": """function isPalindromeReverse(s) {
    const cleaned = s.toLowerCase().replace(/[^a-z0-9]/g, "");
    return cleaned === cleaned.split("").reverse().join("");
}""",
            "cpp": """#include <string>
#include <algorithm>
#include <cctype>

bool isPalindromeReverse(const std::string& s) {
    std::string cleaned;
    for (char c : s) if (std::isalnum(c)) cleaned += std::tolower(c);
    std::string rev = cleaned;
    std::reverse(rev.begin(), rev.end());
    return cleaned == rev;
}"""
        },
        "simplified": """# Ultra-simple beginner version comparing letters from start and end
def simple_is_palindrome(word):
    # Step 1: Convert to lowercase
    word = word.lower()
    
    # Step 2: Compare front and back characters
    start = 0
    end = len(word) - 1
    
    while start < end:
        if word[start] != word[end]:
            return False  # Mismatch found
        start += 1
        end -= 1
        
    return True  # All matched!"""
    },

    "factorial": {
        "approach": "Iterative loop accumulating product from 1 up to n.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """def factorial_iterative(n):
    if n < 0:
        raise ValueError("Factorial is undefined for negative numbers")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result""",
            "javascript": """function factorialIterative(n) {
    if (n < 0) throw new Error("Factorial undefined for negative numbers");
    let result = 1;
    for (let i = 2; i <= n; i++) result *= i;
    return result;
}""",
            "cpp": """long long factorialIterative(int n) {
    if (n < 0) return -1;
    long long result = 1;
    for (int i = 2; i <= n; ++i) result *= i;
    return result;
}"""
        },
        "simplified": """# Ultra-simple beginner factorial
def simple_factorial(n):
    # Step 1: Base case for 0 or 1
    if n <= 1:
        return 1
        
    # Step 2: Multiply each number from 1 to n
    total = 1
    for number in range(1, n + 1):
        total = total * number
        
    return total"""
    },

    "prime_checker": {
        "approach": "Sieve of Eratosthenes generating all primes up to n.",
        "time": "O(n log log n)",
        "space": "O(n)",
        "code": {
            "python": """def sieve_primes_up_to(n):
    if n < 2:
        return []
    is_prime = [True] * (n + 1)
    is_prime[0] = is_prime[1] = False
    for p in range(2, int(n**0.5) + 1):
        if is_prime[p]:
            for multiple in range(p * p, n + 1, p):
                is_prime[multiple] = False
    return [i for i, prime in enumerate(is_prime) if prime]""",
            "javascript": """function sievePrimes(n) {
    if (n < 2) return [];
    const isPrime = new Array(n + 1).fill(true);
    isPrime[0] = isPrime[1] = false;
    for (let p = 2; p * p <= n; p++) {
        if (isPrime[p]) {
            for (let m = p * p; m <= n; m += p) isPrime[m] = false;
        }
    }
    return isPrime.map((v, i) => v ? i : null).filter(v => v !== null);
}""",
            "cpp": """#include <vector>

std::vector<int> sievePrimes(int n) {
    if (n < 2) return {};
    std::vector<bool> isPrime(n + 1, true);
    isPrime[0] = isPrime[1] = false;
    for (int p = 2; p * p <= n; ++p) {
        if (isPrime[p]) {
            for (int m = p * p; m <= n; m += p) isPrime[m] = false;
        }
    }
    std::vector<int> primes;
    for (int i = 2; i <= n; ++i) if (isPrime[i]) primes.push_back(i);
    return primes;
}"""
        },
        "simplified": """# Ultra-simple beginner prime checker
def simple_is_prime(number):
    # Step 1: Numbers less than 2 are not prime
    if number < 2:
        return False
        
    # Step 2: Try dividing by every number from 2 up to number - 1
    for divisor in range(2, int(number ** 0.5) + 1):
        if number % divisor == 0:
            return False  # Divisible! Not a prime
            
    return True  # No divisors found, it is prime!"""
    },

    "valid_parentheses": {
        "approach": "String reduction algorithm repeatedly removing matching adjacent pairs until empty or static.",
        "time": "O(n^2)",
        "space": "O(n)",
        "code": {
            "python": """def is_valid_replace(s):
    prev_len = -1
    while len(s) != prev_len:
        prev_len = len(s)
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return len(s) == 0""",
            "javascript": """function isValidReplace(s) {
    let prev = -1;
    while (s.length !== prev) {
        prev = s.length;
        s = s.replace(/\\(\\)|[\\[\\]]|\\{\\}/g, "");
    }
    return s.length === 0;
}""",
            "cpp": """#include <string>

bool isValidReplace(std::string s) {
    size_t prev = std::string::npos;
    while (s.length() != prev) {
        prev = s.length();
        size_t p;
        if ((p = s.find("()")) != std::string::npos) s.erase(p, 2);
        else if ((p = s.find("[]")) != std::string::npos) s.erase(p, 2);
        else if ((p = s.find("{}")) != std::string::npos) s.erase(p, 2);
    }
    return s.empty();
}"""
        },
        "simplified": """# Ultra-simple beginner version using a list as a stack
def simple_valid_brackets(text):
    stack = []
    matches = {')': '(', '}': '{', ']': '['}
    
    for char in text:
        # If opening bracket, push onto stack
        if char in "({[":
            stack.append(char)
        # If closing bracket, check top of stack
        elif char in ")}]":
            if not stack:
                return False  # Closing bracket without opening
            last_open = stack.pop()
            if last_open != matches[char]:
                return False  # Mismatch
                
    # Valid only if no open brackets remain
    return len(stack) == 0"""
    },

    "merge_sort": {
        "approach": "Iterative bottom-up merge sort merging small subarrays of width 1, 2, 4, etc. without recursion.",
        "time": "O(n log n)",
        "space": "O(n)",
        "code": {
            "python": """def merge_sort_iterative(nums):
    width = 1
    n = len(nums)
    while width < n:
        for i in range(0, n, 2 * width):
            left = nums[i:i + width]
            right = nums[i + width:i + 2 * width]
            # Merge left and right
            merged = []
            l, r = 0, 0
            while l < len(left) and r < len(right):
                if left[l] <= right[r]:
                    merged.append(left[l]); l += 1
                else:
                    merged.append(right[r]); r += 1
            merged.extend(left[l:])
            merged.extend(right[r:])
            nums[i:i + len(merged)] = merged
        width *= 2
    return nums"""
        },
        "simplified": """# Ultra-simple beginner merge sort
def simple_merge_sort(nums):
    if len(nums) <= 1:
        return nums
        
    mid = len(nums) // 2
    left = simple_merge_sort(nums[:mid])
    right = simple_merge_sort(nums[mid:])
    
    # Merge two sorted lists
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result"""
    },

    "quick_sort": {
        "approach": "List comprehension partition choosing a pivot and building less, equal, and greater lists.",
        "time": "O(n log n)",
        "space": "O(n)",
        "code": {
            "python": """def quick_sort_clean(nums):
    if len(nums) <= 1:
        return nums
    pivot = nums[len(nums) // 2]
    left = [x for x in nums if x < pivot]
    mid = [x for x in nums if x == pivot]
    right = [x for x in nums if x > pivot]
    return quick_sort_clean(left) + mid + quick_sort_clean(right)"""
        },
        "simplified": """# Ultra-simple beginner quicksort
def simple_quicksort(nums):
    if len(nums) <= 1:
        return nums
        
    pivot = nums[0]  # Pick the first number as pivot
    smaller = []
    equal = []
    larger = []
    
    for x in nums:
        if x < pivot:
            smaller.append(x)
        elif x == pivot:
            equal.append(x)
        else:
            larger.append(x)
            
    return simple_quicksort(smaller) + equal + simple_quicksort(larger)"""
    },

    "anagram": {
        "approach": "Character count comparison using sorted strings comparison.",
        "time": "O(n log n)",
        "space": "O(n)",
        "code": {
            "python": """def is_anagram_sort(s, t):
    return sorted(s) == sorted(t)"""
        },
        "simplified": """# Ultra-simple beginner anagram checker
def simple_is_anagram(word1, word2):
    # Anagrams must have the exact same length
    if len(word1) != len(word2):
        return False
        
    # Count frequencies of each character
    counts = {}
    for letter in word1:
        counts[letter] = counts.get(letter, 0) + 1
        
    for letter in word2:
        if letter not in counts or counts[letter] == 0:
            return False
        counts[letter] -= 1
        
    return True"""
    },

    "missing_number": {
        "approach": "Bitwise XOR method canceling out all matching numbers from 0 to n.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """def missing_number_xor(nums):
    xor = len(nums)
    for i, num in enumerate(nums):
        xor ^= i ^ num
    return xor"""
        },
        "simplified": """# Ultra-simple beginner missing number using math formula
def simple_missing_number(nums):
    n = len(nums)
    # The sum of numbers from 0 to n is: n * (n + 1) / 2
    expected_sum = n * (n + 1) // 2
    actual_sum = sum(nums)
    return expected_sum - actual_sum"""
    },

    "gcd_lcm": {
        "approach": "Iterative modulo Euclidean algorithm finding the greatest common divisor and least common multiple.",
        "time": "O(log(min(a, b)))",
        "space": "O(1)",
        "code": {
            "python": """def gcd_lcm_iterative(a, b):
    orig_a, orig_b = a, b
    while b:
        a, b = b, a % b
    g = a
    l = (orig_a * orig_b) // g if g != 0 else 0
    return g, l"""
        },
        "simplified": """# Ultra-simple beginner GCD
def simple_gcd(a, b):
    # Keep remainder until b reaches 0
    while b != 0:
        remainder = a % b
        a = b
        b = remainder
    return a"""
    }
}
'''

TARGET.write_text(content, encoding="utf-8")
print(f"Generated {TARGET}")
