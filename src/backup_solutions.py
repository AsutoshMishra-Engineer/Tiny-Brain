# Tiny Brain Intelligent Backup & Simplified Code Engine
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
    },

    "armstrong_number": {
        "title": "Armstrong Number Check",
        "approach": "Extract each digit using modulo 10, raise it to the power of total digits (order), and sum them. If the total equals the original number, it is an Armstrong number.",
        "time": "O(log10 n)",
        "space": "O(1)",
        "in": "n = 153",
        "out": "True (1^3 + 5^3 + 3^3 = 1 + 125 + 27 = 153)",
        "code": {
            "python": """def is_armstrong(n: int) -> bool:
    if n < 0:
        return False
    digits = str(n)
    power = len(digits)
    total = sum(int(d) ** power for d in digits)
    return total == n""",
            "javascript": """function isArmstrong(n) {
    if (n < 0) return false;
    const s = String(n);
    const p = s.length;
    let sum = 0;
    for (let char of s) {
        sum += Math.pow(Number(char), p);
    }
    return sum === n;
}"""
        }
    },

    "stack_implementation": {
        "title": "Stack Implementation (LIFO)",
        "approach": "Implement Last-In-First-Out data structure with push, pop, peek, is_empty, and size operations using dynamic array storage.",
        "time": "O(1) per operation",
        "space": "O(n)",
        "in": "push(10), push(20), peek(), pop()",
        "out": "peek() -> 20, pop() -> 20, size() -> 1",
        "code": {
            "python": """class Stack:
    def __init__(self):
        self._items = []

    def push(self, val):
        self._items.append(val)

    def pop(self):
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)""",
            "javascript": """class Stack {
    constructor() {
        this.items = [];
    }
    push(val) { this.items.push(val); }
    pop() {
        if (this.isEmpty()) throw new Error("Stack underflow");
        return this.items.pop();
    }
    peek() {
        if (this.isEmpty()) throw new Error("Stack is empty");
        return this.items[this.items.length - 1];
    }
    isEmpty() { return this.items.length === 0; }
    size() { return this.items.length; }
}"""
        }
    },

    "queue_implementation": {
        "title": "Queue Implementation (FIFO)",
        "approach": "Implement First-In-First-Out data structure using collections.deque with O(1) enqueue and dequeue operations.",
        "time": "O(1) per operation",
        "space": "O(n)",
        "in": "enqueue(10), enqueue(20), dequeue()",
        "out": "dequeue() -> 10, peek() -> 20",
        "code": {
            "python": """from collections import deque

class Queue:
    def __init__(self):
        self._items = deque()

    def enqueue(self, val):
        self._items.append(val)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._items.popleft()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty queue")
        return self._items[0]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)""",
            "javascript": """class Queue {
    constructor() {
        this.items = [];
    }
    enqueue(val) { this.items.push(val); }
    dequeue() {
        if (this.isEmpty()) throw new Error("Queue underflow");
        return this.items.shift();
    }
    peek() {
        if (this.isEmpty()) throw new Error("Queue is empty");
        return this.items[0];
    }
    isEmpty() { return this.items.length === 0; }
    size() { return this.items.length; }
}"""
        }
    },

    "singly_linked_list": {
        "title": "Singly Linked List",
        "approach": "Create linear node structure holding value and next pointer. Support insert_head in O(1), append in O(n), and delete by value in O(n).",
        "time": "O(1) head insert, O(n) search/delete",
        "space": "O(n)",
        "in": "insert_head(10), append(20), append(30)",
        "out": "[10 -> 20 -> 30 -> None]",
        "code": {
            "python": """class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

class SinglyLinkedList:
    def __init__(self):
        self.head = None

    def insert_head(self, val):
        self.head = Node(val, self.head)

    def append(self, val):
        if not self.head:
            self.head = Node(val)
            return
        curr = self.head
        while curr.next:
            curr = curr.next
        curr.next = Node(val)

    def delete(self, val):
        if not self.head:
            return False
        if self.head.val == val:
            self.head = self.head.next
            return True
        curr = self.head
        while curr.next and curr.next.val != val:
            curr = curr.next
        if curr.next:
            curr.next = curr.next.next
            return True
        return False

    def to_list(self):
        res = []
        curr = self.head
        while curr:
            res.append(curr.val)
            curr = curr.next
        return res""",
            "javascript": """class Node {
    constructor(val, next = null) {
        this.val = val;
        this.next = next;
    }
}
class SinglyLinkedList {
    constructor() { this.head = null; }
    insertHead(val) { this.head = new Node(val, this.head); }
    append(val) {
        if (!this.head) { this.head = new Node(val); return; }
        let curr = this.head;
        while (curr.next) curr = curr.next;
        curr.next = new Node(val);
    }
    delete(val) {
        if (!this.head) return false;
        if (this.head.val === val) { this.head = this.head.next; return true; }
        let curr = this.head;
        while (curr.next && curr.next.val !== val) curr = curr.next;
        if (curr.next) { curr.next = curr.next.next; return true; }
        return false;
    }
}"""
        }
    },

    "second_largest": {
        "title": "Find Second Largest Element in Array",
        "approach": "Track first and second largest elements in a single linear pass without sorting.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "nums = [12, 35, 1, 10, 34, 1]",
        "out": "34",
        "code": {
            "python": """def find_second_largest(nums):
    if len(nums) < 2:
        return None
    first = second = float('-inf')
    for num in nums:
        if num > first:
            second = first
            first = num
        elif first > num > second:
            second = num
    return second if second != float('-inf') else None""",
            "javascript": """function findSecondLargest(nums) {
    if (nums.length < 2) return null;
    let first = -Infinity, second = -Infinity;
    for (let num of nums) {
        if (num > first) {
            second = first;
            first = num;
        } else if (num < first && num > second) {
            second = num;
        }
    }
    return second === -Infinity ? null : second;
}"""
        }
    },

    "remove_duplicates_array": {
        "title": "Remove Duplicates from Sorted Array",
        "approach": "Two-pointer in-place deduplication. Slow pointer tracks unique boundary, fast pointer iterates through elements.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "nums = [1, 1, 2, 2, 3, 4, 4]",
        "out": "k = 4, unique elements = [1, 2, 3, 4]",
        "code": {
            "python": """def remove_duplicates(nums):
    if not nums:
        return 0
    k = 0
    for i in range(1, len(nums)):
        if nums[i] != nums[k]:
            k += 1
            nums[k] = nums[i]
    return k + 1""",
            "javascript": """function removeDuplicates(nums) {
    if (nums.length === 0) return 0;
    let k = 0;
    for (let i = 1; i < nums.length; i++) {
        if (nums[i] !== nums[k]) {
            k++;
            nums[k] = nums[i];
        }
    }
    return k + 1;
}"""
        }
    },

    "rotate_array": {
        "title": "Rotate Array by K Steps",
        "approach": "Three-reversal algorithm: reverse entire array, reverse first k elements, then reverse remaining n - k elements in-place.",
        "time": "O(n)",
        "space": "O(1)",
        "in": "nums = [1, 2, 3, 4, 5, 6, 7], k = 3",
        "out": "[5, 6, 7, 1, 2, 3, 4]",
        "code": {
            "python": """def rotate_array(nums, k):
    n = len(nums)
    if n == 0:
        return nums
    k %= n

    def reverse(start, end):
        while start < end:
            nums[start], nums[end] = nums[end], nums[start]
            start += 1
            end -= 1

    reverse(0, n - 1)
    reverse(0, k - 1)
    reverse(k, n - 1)
    return nums""",
            "javascript": """function rotateArray(nums, k) {
    const n = nums.length;
    if (n === 0) return nums;
    k %= n;
    const reverse = (l, r) => {
        while (l < r) {
            [nums[l], nums[r]] = [nums[r], nums[l]];
            l++; r--;
        }
    };
    reverse(0, n - 1);
    reverse(0, k - 1);
    reverse(k, n - 1);
    return nums;
}"""
        }
    },

    "merge_sorted_arrays": {
        "title": "Merge Two Sorted Arrays",
        "approach": "Three-pointer backward placement. Compare ends of both arrays and place the larger element at the back of the merged buffer.",
        "time": "O(m + n)",
        "space": "O(1)",
        "in": "nums1 = [1, 2, 3, 0, 0, 0], m = 3, nums2 = [2, 5, 6], n = 3",
        "out": "[1, 2, 2, 3, 5, 6]",
        "code": {
            "python": """def merge_sorted_arrays(nums1, m, nums2, n):
    p1 = m - 1
    p2 = n - 1
    p = m + n - 1
    while p1 >= 0 and p2 >= 0:
        if nums1[p1] > nums2[p2]:
            nums1[p] = nums1[p1]
            p1 -= 1
        else:
            nums1[p] = nums2[p2]
            p2 -= 1
        p -= 1
    while p2 >= 0:
        nums1[p] = nums2[p2]
        p2 -= 1
        p -= 1
    return nums1""",
            "javascript": """function mergeSortedArrays(nums1, m, nums2, n) {
    let p1 = m - 1, p2 = n - 1, p = m + n - 1;
    while (p1 >= 0 && p2 >= 0) {
        if (nums1[p1] > nums2[p2]) {
            nums1[p--] = nums1[p1--];
        } else {
            nums1[p--] = nums2[p2--];
        }
    }
    while (p2 >= 0) {
        nums1[p--] = nums2[p2--];
    }
    return nums1;
}"""
        }
    },

    "sum_of_digits": {
        "title": "Sum of Digits of a Number",
        "approach": "Extract digits iteratively using modulo 10 and divide by 10 until the number becomes zero.",
        "time": "O(log10 n)",
        "space": "O(1)",
        "in": "n = 9875",
        "out": "29 (9 + 8 + 7 + 5)",
        "code": {
            "python": """def sum_of_digits(n: int) -> int:
    n = abs(n)
    total = 0
    while n > 0:
        total += n % 10
        n //= 10
    return total""",
            "javascript": """function sumOfDigits(n) {
    n = Math.abs(n);
    let total = 0;
    while (n > 0) {
        total += n % 10;
        n = Math.floor(n / 10);
    }
    return total;
}"""
        }
    },

    "perfect_number": {
        "title": "Perfect Number Check",
        "approach": "Sum all proper divisors of n up to sqrt(n). If the sum of proper divisors equals n, the number is perfect.",
        "time": "O(sqrt n)",
        "space": "O(1)",
        "in": "n = 28",
        "out": "True (1 + 2 + 4 + 7 + 14 = 28)",
        "code": {
            "python": """def is_perfect_number(n: int) -> bool:
    if n <= 1:
        return False
    divisor_sum = 1
    d = 2
    while d * d <= n:
        if n % d == 0:
            divisor_sum += d
            if d * d != n:
                divisor_sum += n // d
        d += 1
    return divisor_sum == n""",
            "javascript": """function isPerfectNumber(n) {
    if (n <= 1) return false;
    let sum = 1;
    for (let d = 2; d * d <= n; d++) {
        if (n % d === 0) {
            sum += d;
            if (d * d !== n) sum += Math.floor(n / d);
        }
    }
    return sum === n;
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
    },

    "armstrong_number": {
        "approach": "Mathematical digit extraction using while loop with modulo 10 and integer division.",
        "time": "O(log10 n)",
        "space": "O(1)",
        "code": {
            "python": """def is_armstrong_math(n: int) -> bool:
    if n < 0:
        return False
    orig = n
    order = 0
    temp = n
    while temp > 0:
        order += 1
        temp //= 10
    total = 0
    temp = n
    while temp > 0:
        digit = temp % 10
        total += digit ** order
        temp //= 10
    return total == orig"""
        },
        "simplified": """# Ultra-simple beginner Armstrong number check
def simple_armstrong(n):
    # Step 1: Convert number to string to count digits easily
    digits_str = str(n)
    power = len(digits_str)
    
    # Step 2: Sum each digit raised to the power
    total = 0
    for d in digits_str:
        total += int(d) ** power
        
    # Step 3: Check if total matches original number
    return total == n"""
    },

    "stack_implementation": {
        "approach": "Node-based singly linked list implementation of a stack (LIFO).",
        "time": "O(1) push and pop",
        "space": "O(n)",
        "code": {
            "python": """class StackNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

class LinkedStack:
    def __init__(self):
        self.top = None
        self._size = 0

    def push(self, val):
        self.top = StackNode(val, self.top)
        self._size += 1

    def pop(self):
        if not self.top:
            raise IndexError("pop from empty stack")
        val = self.top.val
        self.top = self.top.next
        self._size -= 1
        return val

    def peek(self):
        if not self.top:
            raise IndexError("peek from empty stack")
        return self.top.val"""
        },
        "simplified": """# Ultra-simple beginner Stack using Python list
class SimpleStack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if len(self.items) == 0:
            return "Stack is empty"
        return self.items.pop()

    def peek(self):
        if len(self.items) == 0:
            return "Stack is empty"
        return self.items[-1]"""
    },

    "queue_implementation": {
        "approach": "Queue implementation using two stacks (in_stack and out_stack) for amortized O(1) operations.",
        "time": "O(1) amortized",
        "space": "O(n)",
        "code": {
            "python": """class MyQueueTwoStacks:
    def __init__(self):
        self.in_stack = []
        self.out_stack = []

    def push(self, x: int) -> None:
        self.in_stack.append(x)

    def pop(self) -> int:
        self._shift()
        return self.out_stack.pop()

    def peek(self) -> int:
        self._shift()
        return self.out_stack[-1]

    def _shift(self):
        if not self.out_stack:
            while self.in_stack:
                self.out_stack.append(self.in_stack.pop())"""
        },
        "simplified": """# Ultra-simple beginner Queue using list
class SimpleQueue:
    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if len(self.items) == 0:
            return "Queue is empty"
        return self.items.pop(0)"""
    },

    "singly_linked_list": {
        "approach": "Recursive search and traversal methods for linked list nodes.",
        "time": "O(n)",
        "space": "O(n) call stack",
        "code": {
            "python": """def search_recursive(node, target):
    if not node:
        return False
    if node.val == target:
        return True
    return search_recursive(node.next, target)"""
        },
        "simplified": """# Ultra-simple beginner Node and List
class SimpleNode:
    def __init__(self, value):
        self.value = value
        self.next = None

# Connect two nodes manually
first = SimpleNode(10)
second = SimpleNode(20)
first.next = second"""
    },

    "second_largest": {
        "approach": "Remove duplicates using set, sort descending, and return second element.",
        "time": "O(n log n)",
        "space": "O(n)",
        "code": {
            "python": """def find_second_largest_sort(nums):
    unique = sorted(list(set(nums)), reverse=True)
    return unique[1] if len(unique) >= 2 else None"""
        },
        "simplified": """# Ultra-simple beginner Second Largest
def simple_second_largest(numbers):
    unique = list(set(numbers))
    if len(unique) < 2:
        return None
    unique.sort()
    return unique[-2]"""
    },

    "remove_duplicates_array": {
        "approach": "Auxiliary list storing seen elements preserving order.",
        "time": "O(n)",
        "space": "O(n)",
        "code": {
            "python": """def remove_duplicates_aux(nums):
    seen = set()
    result = []
    for x in nums:
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result"""
        },
        "simplified": """# Ultra-simple beginner remove duplicates
def simple_remove_duplicates(sorted_nums):
    # Two-pointer in-place method
    if not sorted_nums:
        return 0
    write_index = 1
    for i in range(1, len(sorted_nums)):
        if sorted_nums[i] != sorted_nums[i - 1]:
            sorted_nums[write_index] = sorted_nums[i]
            write_index += 1
    return write_index"""
    },

    "rotate_array": {
        "approach": "Slice and concatenate using Python list slicing syntax.",
        "time": "O(n)",
        "space": "O(n)",
        "code": {
            "python": """def rotate_array_slice(nums, k):
    if not nums:
        return nums
    k %= len(nums)
    return nums[-k:] + nums[:-k]"""
        },
        "simplified": """# Ultra-simple beginner rotate array
def simple_rotate(nums, k):
    k = k % len(nums)
    # Take last k items and put them in front
    return nums[-k:] + nums[:-k]"""
    },

    "merge_sorted_arrays": {
        "approach": "Create a new result array and compare headers of both sorted lists.",
        "time": "O(m + n)",
        "space": "O(m + n)",
        "code": {
            "python": """def merge_sorted_new(a, b):
    i = j = 0
    result = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    result.extend(a[i:])
    result.extend(b[j:])
    return result"""
        },
        "simplified": """# Ultra-simple beginner merge sorted arrays
def simple_merge(a, b):
    # Combine and sort
    return sorted(a + b)"""
    },

    "sum_of_digits": {
        "approach": "Recursive sum of digits breaking down the number.",
        "time": "O(log10 n)",
        "space": "O(log10 n) call stack",
        "code": {
            "python": """def sum_of_digits_rec(n: int) -> int:
    n = abs(n)
    if n == 0:
        return 0
    return (n % 10) + sum_of_digits_rec(n // 10)"""
        },
        "simplified": """# Ultra-simple beginner sum of digits
def simple_sum_of_digits(number):
    total = 0
    for digit_char in str(abs(number)):
        total += int(digit_char)
    return total"""
    },

    "perfect_number": {
        "approach": "Iterate from 1 up to n // 2 and sum every integer that divides n evenly.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """def is_perfect_number_linear(n: int) -> bool:
    if n <= 1:
        return False
    return sum(i for i in range(1, n // 2 + 1) if n % i == 0) == n"""
        },
        "simplified": """# Ultra-simple beginner perfect number check
def simple_perfect_number(n):
    if n <= 1:
        return False
    divisors_sum = 0
    for i in range(1, n):
        if n % i == 0:
            divisors_sum += i
    return divisors_sum == n"""
    }
}
