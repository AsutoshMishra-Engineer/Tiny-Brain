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
    },
    "bst_implementation": {
        "title": "Binary Search Tree (Insert, Search, Inorder Traversal)",
        "approach": "Keep every left subtree smaller and every right subtree larger than its node. Insert and search walk down one branch per level, and an inorder traversal (left, node, right) returns the keys in sorted order.",
        "time": "O(h) per insert/search (O(log n) balanced, O(n) skewed); O(n) inorder",
        "space": "O(n) for the nodes, O(h) for the traversal stack",
        "in": "insert 50, 30, 70, 20, 40, 60, 80; then search 60 and 65",
        "out": "inorder = [20, 30, 40, 50, 60, 70, 80], search(60) = True, search(65) = False",
        "code": {
            "python": """class TreeNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = TreeNode(key)
            return
        node = self.root
        while True:
            if key < node.key:
                if node.left is None:
                    node.left = TreeNode(key)
                    return
                node = node.left
            elif key > node.key:
                if node.right is None:
                    node.right = TreeNode(key)
                    return
                node = node.right
            else:
                return  # duplicate keys are ignored

    def search(self, key):
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def inorder(self):
        result, stack, node = [], [], self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            result.append(node.key)
            node = node.right
        return result


tree = BST()
for value in [50, 30, 70, 20, 40, 60, 80]:
    tree.insert(value)
print(tree.inorder())   # [20, 30, 40, 50, 60, 70, 80]
print(tree.search(60))  # True
print(tree.search(65))  # False""",
            "javascript": """class TreeNode {
    constructor(key) {
        this.key = key;
        this.left = null;
        this.right = null;
    }
}

class BST {
    constructor() {
        this.root = null;
    }

    insert(key) {
        if (this.root === null) {
            this.root = new TreeNode(key);
            return;
        }
        let node = this.root;
        while (true) {
            if (key < node.key) {
                if (node.left === null) { node.left = new TreeNode(key); return; }
                node = node.left;
            } else if (key > node.key) {
                if (node.right === null) { node.right = new TreeNode(key); return; }
                node = node.right;
            } else {
                return; // duplicate keys are ignored
            }
        }
    }

    search(key) {
        let node = this.root;
        while (node !== null) {
            if (key === node.key) return true;
            node = key < node.key ? node.left : node.right;
        }
        return false;
    }

    inorder() {
        const result = [];
        const stack = [];
        let node = this.root;
        while (stack.length > 0 || node !== null) {
            while (node !== null) {
                stack.push(node);
                node = node.left;
            }
            node = stack.pop();
            result.push(node.key);
            node = node.right;
        }
        return result;
    }
}

const tree = new BST();
[50, 30, 70, 20, 40, 60, 80].forEach((value) => tree.insert(value));
console.log(tree.inorder());   // [20, 30, 40, 50, 60, 70, 80]
console.log(tree.search(60));  // true
console.log(tree.search(65));  // false"""
        }
    },

    "height_of_tree": {
        "title": "Maximum Depth / Height of a Binary Tree",
        "approach": "Recursive DFS: an empty tree has height 0, and any other node has height 1 + max(height(left), height(right)).",
        "time": "O(n)",
        "space": "O(h) recursion stack (O(log n) balanced, O(n) skewed)",
        "in": "Tree: 3 with children 9 and 20; 20 has children 15 and 7",
        "out": "3 (the longest path is 3 -> 20 -> 15)",
        "code": {
            "python": """class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def max_depth(root):
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))


root = TreeNode(3, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))
print(max_depth(root))  # 3""",
            "javascript": """class TreeNode {
    constructor(val, left = null, right = null) {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}

function maxDepth(root) {
    if (root === null) return 0;
    return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}

const root = new TreeNode(3, new TreeNode(9), new TreeNode(20, new TreeNode(15), new TreeNode(7)));
console.log(maxDepth(root)); // 3"""
        }
    },

    "infix_to_postfix": {
        "title": "Infix to Postfix Conversion (Operator Stack)",
        "approach": "Scan tokens left to right: operands go straight to the output, '(' is pushed, ')' pops operators until the matching '(', and an operator first pops every stacked operator with higher precedence (or equal precedence when left-associative). Pop whatever remains at the end.",
        "time": "O(n)",
        "space": "O(n)",
        "in": "expression = 'A + B * (C - D) / E'",
        "out": "'A B C D - * E / +'",
        "code": {
            "python": """import re

PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
RIGHT_ASSOCIATIVE = {"^"}


def infix_to_postfix(expression):
    tokens = re.findall(r"[A-Za-z0-9]+|[-+*/^()]", expression)
    output, stack = [], []
    for token in tokens:
        if token.isalnum():
            output.append(token)
        elif token == "(":
            stack.append(token)
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses")
            stack.pop()  # discard the "("
        else:
            while stack and stack[-1] != "(":
                top = stack[-1]
                higher = PRECEDENCE[top] > PRECEDENCE[token]
                equal_left = PRECEDENCE[top] == PRECEDENCE[token] and token not in RIGHT_ASSOCIATIVE
                if not (higher or equal_left):
                    break
                output.append(stack.pop())
            stack.append(token)
    while stack:
        top = stack.pop()
        if top == "(":
            raise ValueError("Mismatched parentheses")
        output.append(top)
    return " ".join(output)


print(infix_to_postfix("A + B * (C - D) / E"))  # A B C D - * E / +
print(infix_to_postfix("2 ^ 3 ^ 2"))            # 2 3 2 ^ ^""",
            "javascript": """const PRECEDENCE = { "+": 1, "-": 1, "*": 2, "/": 2, "^": 3 };
const RIGHT_ASSOCIATIVE = new Set(["^"]);

function infixToPostfix(expression) {
    const tokens = expression.match(/[A-Za-z0-9]+|[-+*/^()]/g) || [];
    const output = [];
    const stack = [];
    for (const token of tokens) {
        if (/^[A-Za-z0-9]+$/.test(token)) {
            output.push(token);
        } else if (token === "(") {
            stack.push(token);
        } else if (token === ")") {
            while (stack.length && stack[stack.length - 1] !== "(") output.push(stack.pop());
            if (!stack.length) throw new Error("Mismatched parentheses");
            stack.pop(); // discard the "("
        } else {
            while (stack.length && stack[stack.length - 1] !== "(") {
                const top = stack[stack.length - 1];
                const higher = PRECEDENCE[top] > PRECEDENCE[token];
                const equalLeft = PRECEDENCE[top] === PRECEDENCE[token] && !RIGHT_ASSOCIATIVE.has(token);
                if (!(higher || equalLeft)) break;
                output.push(stack.pop());
            }
            stack.push(token);
        }
    }
    while (stack.length) {
        const top = stack.pop();
        if (top === "(") throw new Error("Mismatched parentheses");
        output.push(top);
    }
    return output.join(" ");
}

console.log(infixToPostfix("A + B * (C - D) / E")); // A B C D - * E / +
console.log(infixToPostfix("2 ^ 3 ^ 2"));           // 2 3 2 ^ ^"""
        }
    },

    "evaluate_postfix": {
        "title": "Postfix Expression Evaluation (Operand Stack)",
        "approach": "Read space-separated tokens left to right. Push numbers onto a stack; for an operator, pop the right operand then the left operand, apply the operator, and push the result. A valid expression leaves exactly one value.",
        "time": "O(n)",
        "space": "O(n)",
        "in": "expression = '2 3 1 * + 9 -'",
        "out": "-4 (2 + 3 * 1 - 9)",
        "code": {
            "python": """import operator

OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "^": operator.pow,
}


def evaluate_postfix(expression):
    stack = []
    for token in expression.split():
        if token in OPERATORS:
            if len(stack) < 2:
                raise ValueError("Malformed expression: not enough operands")
            right = stack.pop()
            left = stack.pop()
            if token == "/" and right == 0:
                raise ZeroDivisionError("Division by zero")
            stack.append(OPERATORS[token](left, right))
        else:
            number = float(token)
            stack.append(int(number) if number.is_integer() else number)
    if len(stack) != 1:
        raise ValueError("Malformed expression: leftover operands")
    result = stack[0]
    return int(result) if isinstance(result, float) and result.is_integer() else result


print(evaluate_postfix("2 3 1 * + 9 -"))  # -4
print(evaluate_postfix("5 1 2 + 4 * + 3 -"))  # 14""",
            "javascript": """const OPERATORS = {
    "+": (a, b) => a + b,
    "-": (a, b) => a - b,
    "*": (a, b) => a * b,
    "/": (a, b) => a / b,
    "^": (a, b) => a ** b,
};

function evaluatePostfix(expression) {
    const stack = [];
    for (const token of expression.trim().split(/ +/)) {
        if (token in OPERATORS) {
            if (stack.length < 2) throw new Error("Malformed expression: not enough operands");
            const right = stack.pop();
            const left = stack.pop();
            if (token === "/" && right === 0) throw new Error("Division by zero");
            stack.push(OPERATORS[token](left, right));
        } else {
            const number = Number(token);
            if (Number.isNaN(number)) throw new Error("Invalid token: " + token);
            stack.push(number);
        }
    }
    if (stack.length !== 1) throw new Error("Malformed expression: leftover operands");
    return stack[0];
}

console.log(evaluatePostfix("2 3 1 * + 9 -"));     // -4
console.log(evaluatePostfix("5 1 2 + 4 * + 3 -")); // 14"""
        }
    },

    "doubly_linked_list": {
        "title": "Doubly Linked List (prev/next Pointers, Insert, Delete)",
        "approach": "Each node stores prev and next pointers, and the list tracks both head and tail. Appending or prepending relinks O(1) pointers, and deleting a node connects its prev and next neighbours directly, updating head or tail when the node is at an end.",
        "time": "O(1) append/prepend, O(n) delete by value (O(1) once the node is found)",
        "space": "O(n)",
        "in": "append 10, 20, 30; prepend 5; delete 20",
        "out": "forward = [5, 10, 30], backward = [30, 10, 5]",
        "code": {
            "python": """class Node:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, data):
        node = Node(data)
        if self.tail is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.size += 1

    def prepend(self, data):
        node = Node(data)
        if self.head is None:
            self.head = self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self.size += 1

    def delete(self, data):
        node = self.head
        while node is not None and node.data != data:
            node = node.next
        if node is None:
            return False
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        self.size -= 1
        return True

    def forward(self):
        items, node = [], self.head
        while node:
            items.append(node.data)
            node = node.next
        return items

    def backward(self):
        items, node = [], self.tail
        while node:
            items.append(node.data)
            node = node.prev
        return items


dll = DoublyLinkedList()
for value in [10, 20, 30]:
    dll.append(value)
dll.prepend(5)
dll.delete(20)
print(dll.forward())   # [5, 10, 30]
print(dll.backward())  # [30, 10, 5]""",
            "javascript": """class Node {
    constructor(data) {
        this.data = data;
        this.prev = null;
        this.next = null;
    }
}

class DoublyLinkedList {
    constructor() {
        this.head = null;
        this.tail = null;
        this.size = 0;
    }

    append(data) {
        const node = new Node(data);
        if (this.tail === null) {
            this.head = this.tail = node;
        } else {
            node.prev = this.tail;
            this.tail.next = node;
            this.tail = node;
        }
        this.size++;
    }

    prepend(data) {
        const node = new Node(data);
        if (this.head === null) {
            this.head = this.tail = node;
        } else {
            node.next = this.head;
            this.head.prev = node;
            this.head = node;
        }
        this.size++;
    }

    delete(data) {
        let node = this.head;
        while (node !== null && node.data !== data) node = node.next;
        if (node === null) return false;
        if (node.prev !== null) node.prev.next = node.next;
        else this.head = node.next;
        if (node.next !== null) node.next.prev = node.prev;
        else this.tail = node.prev;
        this.size--;
        return true;
    }

    forward() {
        const items = [];
        for (let node = this.head; node !== null; node = node.next) items.push(node.data);
        return items;
    }

    backward() {
        const items = [];
        for (let node = this.tail; node !== null; node = node.prev) items.push(node.data);
        return items;
    }
}

const dll = new DoublyLinkedList();
[10, 20, 30].forEach((value) => dll.append(value));
dll.prepend(5);
dll.delete(20);
console.log(dll.forward());  // [5, 10, 30]
console.log(dll.backward()); // [30, 10, 5]"""
        }
    },

    "circular_queue": {
        "title": "Circular Queue (Fixed-Size Array, Modulo Pointers)",
        "approach": "Store items in a fixed-size array with a front index and a count. The rear slot is (front + count) % capacity, and dequeue advances front with (front + 1) % capacity, so freed slots at the start are reused without shifting elements.",
        "time": "O(1) enqueue, dequeue and peek",
        "space": "O(capacity)",
        "in": "capacity = 3; enqueue 1, 2, 3, 4; dequeue; enqueue 4",
        "out": "enqueue(4) first returns False (full), dequeue() = 1, final queue = [2, 3, 4]",
        "code": {
            "python": """class CircularQueue:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.items = [None] * capacity
        self.capacity = capacity
        self.front = 0
        self.count = 0

    def is_empty(self):
        return self.count == 0

    def is_full(self):
        return self.count == self.capacity

    def enqueue(self, value):
        if self.is_full():
            return False
        rear = (self.front + self.count) % self.capacity
        self.items[rear] = value
        self.count += 1
        return True

    def dequeue(self):
        if self.is_empty():
            return None
        value = self.items[self.front]
        self.items[self.front] = None
        self.front = (self.front + 1) % self.capacity
        self.count -= 1
        return value

    def peek(self):
        return None if self.is_empty() else self.items[self.front]

    def to_list(self):
        return [self.items[(self.front + i) % self.capacity] for i in range(self.count)]


q = CircularQueue(3)
print([q.enqueue(v) for v in [1, 2, 3, 4]])  # [True, True, True, False]
print(q.dequeue())                           # 1
print(q.enqueue(4))                          # True (reuses the freed slot)
print(q.to_list())                           # [2, 3, 4]""",
            "javascript": """class CircularQueue {
    constructor(capacity) {
        if (capacity <= 0) throw new Error("capacity must be positive");
        this.items = new Array(capacity).fill(null);
        this.capacity = capacity;
        this.front = 0;
        this.count = 0;
    }

    isEmpty() { return this.count === 0; }
    isFull() { return this.count === this.capacity; }

    enqueue(value) {
        if (this.isFull()) return false;
        const rear = (this.front + this.count) % this.capacity;
        this.items[rear] = value;
        this.count++;
        return true;
    }

    dequeue() {
        if (this.isEmpty()) return null;
        const value = this.items[this.front];
        this.items[this.front] = null;
        this.front = (this.front + 1) % this.capacity;
        this.count--;
        return value;
    }

    peek() { return this.isEmpty() ? null : this.items[this.front]; }

    toList() {
        const out = [];
        for (let i = 0; i < this.count; i++) out.push(this.items[(this.front + i) % this.capacity]);
        return out;
    }
}

const q = new CircularQueue(3);
console.log([1, 2, 3, 4].map((v) => q.enqueue(v))); // [true, true, true, false]
console.log(q.dequeue());                           // 1
console.log(q.enqueue(4));                          // true (reuses the freed slot)
console.log(q.toList());                            // [2, 3, 4]"""
        }
    },

    "kth_smallest_largest": {
        "title": "K-th Smallest and K-th Largest Element (QuickSelect)",
        "approach": "QuickSelect partitions around a random pivot like quicksort but keeps only the side that contains the target index. The k-th smallest sits at sorted index k - 1 and the k-th largest at index n - k.",
        "time": "O(n) average, O(n^2) worst case",
        "space": "O(n) for the working copy (O(1) extra beyond it)",
        "in": "nums = [7, 10, 4, 3, 20, 15], k = 3",
        "out": "3rd smallest = 7, 3rd largest = 10",
        "code": {
            "python": """import random


def quickselect(nums, index):
    arr = list(nums)  # work on a copy so the caller's list is unchanged
    left, right = 0, len(arr) - 1
    while True:
        if left == right:
            return arr[left]
        pivot_index = random.randint(left, right)
        arr[pivot_index], arr[right] = arr[right], arr[pivot_index]
        pivot = arr[right]
        store = left
        for i in range(left, right):
            if arr[i] < pivot:
                arr[store], arr[i] = arr[i], arr[store]
                store += 1
        arr[store], arr[right] = arr[right], arr[store]
        if store == index:
            return arr[store]
        if store < index:
            left = store + 1
        else:
            right = store - 1


def kth_smallest(nums, k):
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    return quickselect(nums, k - 1)


def kth_largest(nums, k):
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    return quickselect(nums, len(nums) - k)


nums = [7, 10, 4, 3, 20, 15]
print(kth_smallest(nums, 3))  # 7
print(kth_largest(nums, 3))   # 10""",
            "javascript": """function quickselect(nums, index) {
    const arr = [...nums]; // work on a copy so the caller's array is unchanged
    let left = 0;
    let right = arr.length - 1;
    while (true) {
        if (left === right) return arr[left];
        const pivotIndex = left + Math.floor(Math.random() * (right - left + 1));
        [arr[pivotIndex], arr[right]] = [arr[right], arr[pivotIndex]];
        const pivot = arr[right];
        let store = left;
        for (let i = left; i < right; i++) {
            if (arr[i] < pivot) {
                [arr[store], arr[i]] = [arr[i], arr[store]];
                store++;
            }
        }
        [arr[store], arr[right]] = [arr[right], arr[store]];
        if (store === index) return arr[store];
        if (store < index) left = store + 1;
        else right = store - 1;
    }
}

function kthSmallest(nums, k) {
    if (k < 1 || k > nums.length) throw new Error("k must be between 1 and nums.length");
    return quickselect(nums, k - 1);
}

function kthLargest(nums, k) {
    if (k < 1 || k > nums.length) throw new Error("k must be between 1 and nums.length");
    return quickselect(nums, nums.length - k);
}

const nums = [7, 10, 4, 3, 20, 15];
console.log(kthSmallest(nums, 3)); // 7
console.log(kthLargest(nums, 3));  // 10"""
        }
    },

    "longest_common_subsequence": {
        "title": "Longest Common Subsequence (2D DP Table)",
        "approach": "Fill a (m + 1) x (n + 1) table where dp[i][j] is the LCS length of the first i characters of text1 and the first j of text2. Matching characters extend the diagonal (dp[i-1][j-1] + 1); otherwise take max(dp[i-1][j], dp[i][j-1]). Walk back from dp[m][n] to rebuild the subsequence.",
        "time": "O(m * n)",
        "space": "O(m * n)",
        "in": "text1 = 'abcde', text2 = 'ace'",
        "out": "length = 3, subsequence = 'ace'",
        "code": {
            "python": """def longest_common_subsequence(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    # Walk back through the table to rebuild one LCS
    chars, i, j = [], m, n
    while i > 0 and j > 0:
        if text1[i - 1] == text2[j - 1]:
            chars.append(text1[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return dp[m][n], "".join(reversed(chars))


print(longest_common_subsequence("abcde", "ace"))  # (3, 'ace')
print(longest_common_subsequence("abc", "def"))    # (0, '')""",
            "javascript": """function longestCommonSubsequence(text1, text2) {
    const m = text1.length;
    const n = text2.length;
    const dp = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));
    for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
            if (text1[i - 1] === text2[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
        }
    }

    // Walk back through the table to rebuild one LCS
    const chars = [];
    let i = m;
    let j = n;
    while (i > 0 && j > 0) {
        if (text1[i - 1] === text2[j - 1]) {
            chars.push(text1[i - 1]);
            i--;
            j--;
        } else if (dp[i - 1][j] >= dp[i][j - 1]) {
            i--;
        } else {
            j--;
        }
    }
    return { length: dp[m][n], subsequence: chars.reverse().join("") };
}

console.log(longestCommonSubsequence("abcde", "ace")); // { length: 3, subsequence: 'ace' }
console.log(longestCommonSubsequence("abc", "def"));   // { length: 0, subsequence: '' }"""
        }
    },

    "knapsack_01": {
        "title": "0/1 Knapsack (Dynamic Programming)",
        "approach": "Build a table where dp[i][w] is the best value using the first i items with capacity w. For each item either skip it (dp[i-1][w]) or take it once if it fits (dp[i-1][w - weight] + value). Trace back from dp[n][capacity] to list the chosen items.",
        "time": "O(n * W) where W is the capacity",
        "space": "O(n * W)",
        "in": "weights = [1, 3, 4, 5], values = [1, 4, 5, 7], capacity = 7",
        "out": "max value = 9 using items at indices [1, 2] (weights 3 + 4)",
        "code": {
            "python": """def knapsack_01(weights, values, capacity):
    if len(weights) != len(values):
        raise ValueError("weights and values must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        weight, value = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]  # skip item i - 1
            if weight <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - weight] + value)  # take it once

    # Trace back to find which items were taken
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    return dp[n][capacity], sorted(chosen)


print(knapsack_01([1, 3, 4, 5], [1, 4, 5, 7], 7))  # (9, [1, 2])""",
            "javascript": """function knapsack01(weights, values, capacity) {
    if (weights.length !== values.length) throw new Error("weights and values must have the same length");
    if (capacity < 0) throw new Error("capacity must be non-negative");
    const n = weights.length;
    const dp = Array.from({ length: n + 1 }, () => new Array(capacity + 1).fill(0));
    for (let i = 1; i <= n; i++) {
        const weight = weights[i - 1];
        const value = values[i - 1];
        for (let w = 0; w <= capacity; w++) {
            dp[i][w] = dp[i - 1][w]; // skip item i - 1
            if (weight <= w) dp[i][w] = Math.max(dp[i][w], dp[i - 1][w - weight] + value); // take it once
        }
    }

    // Trace back to find which items were taken
    const chosen = [];
    let w = capacity;
    for (let i = n; i > 0; i--) {
        if (dp[i][w] !== dp[i - 1][w]) {
            chosen.push(i - 1);
            w -= weights[i - 1];
        }
    }
    return { maxValue: dp[n][capacity], items: chosen.reverse() };
}

console.log(knapsack01([1, 3, 4, 5], [1, 4, 5, 7], 7)); // { maxValue: 9, items: [1, 2] }"""
        }
    },

    "matrix_multiplication": {
        "title": "Matrix Multiplication (with Dimension Validation)",
        "approach": "An R1 x C1 matrix A can multiply a R2 x C2 matrix B only when C1 == R2, and the result is R1 x C2. Validate that both matrices are non-empty and rectangular, then compute C[i][j] = sum(A[i][k] * B[k][j]) over k.",
        "time": "O(R1 * C1 * C2)",
        "space": "O(R1 * C2) for the result",
        "in": "A = [[1, 2, 3], [4, 5, 6]] (2 x 3), B = [[7, 8], [9, 10], [11, 12]] (3 x 2)",
        "out": "[[58, 64], [139, 154]] (2 x 2)",
        "code": {
            "python": """def shape(matrix, name):
    if not matrix or not matrix[0]:
        raise ValueError(f"{name} must be a non-empty matrix")
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError(f"{name} has rows of different lengths")
    return len(matrix), cols


def multiply_matrices(A, B):
    r1, c1 = shape(A, "A")
    r2, c2 = shape(B, "B")
    if c1 != r2:
        raise ValueError(f"Cannot multiply {r1}x{c1} by {r2}x{c2}: columns of A must equal rows of B")
    C = [[0] * c2 for _ in range(r1)]
    for i in range(r1):
        for k in range(c1):
            a_ik = A[i][k]
            for j in range(c2):
                C[i][j] += a_ik * B[k][j]
    return C


A = [[1, 2, 3], [4, 5, 6]]
B = [[7, 8], [9, 10], [11, 12]]
print(multiply_matrices(A, B))  # [[58, 64], [139, 154]]""",
            "javascript": """function shape(matrix, name) {
    if (!Array.isArray(matrix) || matrix.length === 0 || matrix[0].length === 0) {
        throw new Error(name + " must be a non-empty matrix");
    }
    const cols = matrix[0].length;
    if (matrix.some((row) => row.length !== cols)) throw new Error(name + " has rows of different lengths");
    return [matrix.length, cols];
}

function multiplyMatrices(A, B) {
    const [r1, c1] = shape(A, "A");
    const [r2, c2] = shape(B, "B");
    if (c1 !== r2) {
        throw new Error(`Cannot multiply ${r1}x${c1} by ${r2}x${c2}: columns of A must equal rows of B`);
    }
    const C = Array.from({ length: r1 }, () => new Array(c2).fill(0));
    for (let i = 0; i < r1; i++) {
        for (let k = 0; k < c1; k++) {
            const aik = A[i][k];
            for (let j = 0; j < c2; j++) C[i][j] += aik * B[k][j];
        }
    }
    return C;
}

console.log(multiplyMatrices([[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 10], [11, 12]])); // [[58, 64], [139, 154]]""",
            "cpp": """#include <iostream>
#include <stdexcept>
#include <vector>

using Matrix = std::vector<std::vector<int>>;

Matrix multiply(const Matrix& A, const Matrix& B) {
    if (A.empty() || B.empty() || A[0].empty() || B[0].empty()) {
        throw std::invalid_argument("matrices must be non-empty");
    }
    size_t r1 = A.size(), c1 = A[0].size(), r2 = B.size(), c2 = B[0].size();
    if (c1 != r2) throw std::invalid_argument("columns of A must equal rows of B");
    Matrix C(r1, std::vector<int>(c2, 0));
    for (size_t i = 0; i < r1; ++i)
        for (size_t k = 0; k < c1; ++k)
            for (size_t j = 0; j < c2; ++j)
                C[i][j] += A[i][k] * B[k][j];
    return C;
}

int main() {
    Matrix A = {{1, 2, 3}, {4, 5, 6}};
    Matrix B = {{7, 8}, {9, 10}, {11, 12}};
    for (const auto& row : multiply(A, B)) {
        for (int value : row) std::cout << value << " ";
        std::cout << std::endl;
    }
    return 0;  // prints: 58 64 / 139 154
}"""
        }
    },

    "file_handling": {
        "title": "File Handling (Read, Write & Append)",
        "approach": "Use Python context manager ('with open(...)') ensuring automatic closing of file descriptors and safe UTF-8 reading and writing.",
        "time": "O(n) where n is file size",
        "space": "O(n) buffer",
        "in": "filename = 'demo.txt', text = 'Hello, Tiny Brains!'",
        "out": "Content written and verified: 'Hello, Tiny Brains!'",
        "code": {
            "python": """def file_operations(filepath, content):
    # 1. Write text to file
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    # 2. Append additional text
    with open(filepath, "a", encoding="utf-8") as f:
        f.write("\\nAppended second line.")

    # 3. Read back line-by-line safely
    lines = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            lines.append(line.rstrip())

    return lines""",
            "javascript": """import { promises as fs } from 'fs';

async function fileOperations(filepath, content) {
    // 1. Write to file
    await fs.writeFile(filepath, content, 'utf8');

    // 2. Append line
    await fs.appendFile(filepath, '\\nAppended second line.', 'utf8');

    // 3. Read content back
    const data = await fs.readFile(filepath, 'utf8');
    return data.split('\\n');
}"""
        }
    },

    "sqlite_crud": {
        "title": "SQLite Database CRUD Operations",
        "approach": "Execute Create, Read, Update, Delete queries using parameterized SQL (?) with connection transactions preventing SQL injection.",
        "time": "O(1) indexed lookups, O(n) table scans",
        "space": "O(1) disk-backed",
        "in": "User(id=1, name='Alice', email='alice@example.com')",
        "out": "User created, retrieved, updated, and deleted cleanly",
        "code": {
            "python": """import sqlite3

def run_sqlite_crud():
    # Connect to in-memory database
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

    # 1. Create Table
    cursor.execute('''CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)''')

    # 2. Create (Insert)
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Alice", "alice@test.com"))
    conn.commit()

    # 3. Read (Select)
    cursor.execute("SELECT id, name, email FROM users WHERE name = ?", ("Alice",))
    user = cursor.fetchone()

    # 4. Update
    cursor.execute("UPDATE users SET email = ? WHERE id = ?", ("alice_new@test.com", user[0]))
    conn.commit()

    # 5. Delete
    cursor.execute("DELETE FROM users WHERE id = ?", (user[0],))
    conn.commit()

    conn.close()
    return user""",
            "javascript": """// Using sqlite3 / better-sqlite3 in Node.js
const sqlite3 = require('sqlite3').verbose();

function runSqliteCRUD() {
    const db = new sqlite3.Database(':memory:');
    db.serialize(() => {
        db.run('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)');
        const stmt = db.prepare('INSERT INTO users (name, email) VALUES (?, ?)');
        stmt.run('Alice', 'alice@test.com');
        stmt.finalize();

        db.each('SELECT id, name, email FROM users', (err, row) => {
            console.log(row.id + ': ' + row.name + ' (' + row.email + ')');
        });
    });
    db.close();
}"""
        }
    },

    "rest_api_endpoint": {
        "title": "REST API Endpoint Implementation",
        "approach": "Create standard HTTP routes (GET, POST, PUT, DELETE) handling JSON request bodies and returning structured status codes.",
        "time": "O(1) route dispatch",
        "space": "O(k) payload buffer",
        "in": "POST /items {'name': 'Notebook', 'price': 4.99}",
        "out": "201 Created -> {'id': 1, 'name': 'Notebook', 'price': 4.99}",
        "code": {
            "python": """from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

items_db: Dict[int, Item] = {}

@app.get("/items")
def get_all_items():
    return items_db

@app.post("/items", status_code=201)
def create_item(item: Item):
    item_id = len(items_db) + 1
    items_db[item_id] = item
    return {"id": item_id, "item": item}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]""",
            "javascript": """const express = require('express');
const app = express();
app.use(express.json());

const items = {};
let nextId = 1;

app.get('/items', (req, res) => res.json(items));

app.post('/items', (req, res) => {
    const { name, price } = req.body;
    const id = nextId++;
    items[id] = { id, name, price };
    res.status(201).json(items[id]);
});

app.get('/items/:id', (req, res) => {
    const item = items[req.params.id];
    if (!item) return res.status(404).json({ error: 'Item not found' });
    res.json(item);
});"""
        }
    },

    "regex_validator": {
        "title": "Regular Expression Validators (Email, Phone, URL)",
        "approach": "Use compiled regular expressions to validate common data input formats including standard email, phone number, and web URL.",
        "time": "O(n) where n is string length",
        "space": "O(1)",
        "in": "email = 'dev@tinybrain.ai', phone = '+1-800-555-0199', url = 'https://tinybrain.ai'",
        "out": "{'email': True, 'phone': True, 'url': True}",
        "code": {
            "python": """import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$")
PHONE_REGEX = re.compile(r"^\\+?[0-9]{1,4}?[-.\\s]?\\(?\\d{1,3}?\\)?[-.\\s]?\\d{1,4}[-.\\s]?\\d{1,9}$")
URL_REGEX = re.compile(r"^(https?://)?([a-zA-Z0-9.-]+(\\.[a-zA-Z]{2,}))(:\\d+)?(/.*)?$")

def validate_inputs(email: str, phone: str, url: str) -> dict:
    return {
        "email_valid": bool(EMAIL_REGEX.match(email.strip())),
        "phone_valid": bool(PHONE_REGEX.match(phone.strip())),
        "url_valid": bool(URL_REGEX.match(url.strip())),
    }""",
            "javascript": """const EMAIL_RE = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$/;
const PHONE_RE = /^\\+?[0-9]{1,4}?[-.\\s]?\\(?\\d{1,3}?\\)?[-.\\s]?\\d{1,4}[-.\\s]?\\d{1,9}$/;
const URL_RE = /^(https?:\\/\\/)?([a-zA-Z0-9.-]+(\\.[a-zA-Z]{2,}))(:\\d+)?(\\/.*)?$/;

function validateInputs(email, phone, url) {
    return {
        emailValid: EMAIL_RE.test(email.trim()),
        phoneValid: PHONE_RE.test(phone.trim()),
        urlValid: URL_RE.test(url.trim()),
    };
}"""
        }
    },

    "custom_exception": {
        "title": "Custom Exception & Error Handling",
        "approach": "Subclass the base Exception class to create domain-specific error hierarchies with contextual error codes and message parameters.",
        "time": "O(1)",
        "space": "O(1)",
        "in": "Bank account withdraw with insufficient balance",
        "out": "Catches InsufficientFundsError and reports clean failure",
        "code": {
            "python": """class BankAccountError(Exception):
    '''Base exception for banking operations.'''
    pass

class InsufficientFundsError(BankAccountError):
    def __init__(self, requested: float, balance: float):
        super().__init__(f"Cannot withdraw ${requested:.2f}; available balance is ${balance:.2f}.")
        self.requested = requested
        self.balance = balance

def withdraw(balance: float, amount: float) -> float:
    if amount <= 0:
        raise ValueError("Withdrawal amount must be positive.")
    if amount > balance:
        raise InsufficientFundsError(amount, balance)
    return balance - amount""",
            "javascript": """class BankAccountError extends Error {
    constructor(message) {
        super(message);
        this.name = "BankAccountError";
    }
}

class InsufficientFundsError extends BankAccountError {
    constructor(requested, balance) {
        super(`Cannot withdraw $${requested}; balance is $${balance}.`);
        this.name = "InsufficientFundsError";
        this.requested = requested;
        this.balance = balance;
    }
}

function withdraw(balance, amount) {
    if (amount <= 0) throw new Error("Amount must be positive.");
    if (amount > balance) throw new InsufficientFundsError(amount, balance);
    return balance - amount;
}"""
        }
    },
    "web_scraper": {
        "title": "Web Scraper & HTTP GET/POST with Error Handling",
        "approach": "Send requests with a timeout and a descriptive User-Agent, allow only http/https URLs, retry network errors and 5xx responses with exponential backoff, and fail fast on 4xx. Parse the HTML with a real parser (html.parser) instead of string slicing. Respect robots.txt and the site's terms, and keep request rates low.",
        "time": "O(n) in the size of the response body (plus network latency)",
        "space": "O(n) for the downloaded page",
        "in": "scrape('https://example.com') and post_json('https://httpbin.org/post', {'name': 'Ada'})",
        "out": "{'status': 200, 'title': 'Example Domain', 'links': ['https://www.iana.org/domains/example']} and the JSON echo of the POST",
        "code": {
            "python": """import json
import time
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

USER_AGENT = "TinyBrainsBot/1.0 (+https://example.com/contact)"


class TitleAndLinkParser(HTMLParser):
    def __init__(self, base_url):
        super().__init__()
        self.base_url = base_url
        self.title = ""
        self.links = []
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        elif tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(urljoin(self.base_url, href))  # make relative links absolute

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data.strip()


def http_request(url, method="GET", payload=None, timeout=10, retries=2):
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("Only http and https URLs are allowed")
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/json"}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    for attempt in range(retries + 1):
        try:
            request = Request(url, data=body, headers=headers, method=method)
            with urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.status, response.read().decode(charset, errors="replace")
        except HTTPError as err:
            if err.code < 500 or attempt == retries:  # 4xx errors will not fix themselves
                raise RuntimeError(f"HTTP {err.code} from {url}") from err
        except (URLError, TimeoutError) as err:
            if attempt == retries:
                raise RuntimeError(f"Network error for {url}: {err}") from err
        time.sleep(2 ** attempt)  # back off: 1s, 2s, ...


def scrape(url):
    status, html = http_request(url)
    parser = TitleAndLinkParser(url)
    parser.feed(html)
    return {"status": status, "title": parser.title, "links": parser.links}


def post_json(url, data):
    status, text = http_request(url, method="POST", payload=data)
    return status, json.loads(text)


if __name__ == "__main__":
    try:
        print(scrape("https://example.com"))
        print(post_json("https://httpbin.org/post", {"name": "Ada"}))
    except (RuntimeError, ValueError) as err:
        print("Request failed:", err)""",
            "javascript": """// Node 18+ and browsers: fetch is built in, no packages needed.
const USER_AGENT = "TinyBrainsBot/1.0 (+https://example.com/contact)";

async function httpRequest(url, { method = "GET", body, timeoutMs = 10000, retries = 2 } = {}) {
    const { protocol } = new URL(url);
    if (protocol !== "http:" && protocol !== "https:") throw new Error("Only http and https URLs are allowed");
    const headers = { "User-Agent": USER_AGENT, Accept: "text/html,application/json" };
    if (body !== undefined) headers["Content-Type"] = "application/json";

    for (let attempt = 0; attempt <= retries; attempt++) {
        try {
            const response = await fetch(url, {
                method,
                headers,
                body: body === undefined ? undefined : JSON.stringify(body),
                signal: AbortSignal.timeout(timeoutMs), // abort slow requests
            });
            if (response.ok) return { status: response.status, text: await response.text() };
            if (response.status < 500 || attempt === retries) {
                throw new Error(`HTTP ${response.status} from ${url}`); // 4xx will not fix itself
            }
        } catch (err) {
            if (err.message.startsWith("HTTP 4") || attempt === retries) throw err;
        }
        await new Promise((resolve) => setTimeout(resolve, 1000 * 2 ** attempt)); // back off
    }
}

async function scrape(url) {
    const { status, text } = await httpRequest(url);
    const titleMatch = text.match(new RegExp("<title[^>]*>([^<]*)</title>", "i"));
    const links = [...text.matchAll(new RegExp('<a[^>]+href="([^"]+)"', "gi"))].map((m) => new URL(m[1], url).href);
    return { status, title: titleMatch ? titleMatch[1].trim() : "", links };
}

async function postJson(url, data) {
    const { status, text } = await httpRequest(url, { method: "POST", body: data });
    return { status, json: JSON.parse(text) };
}

(async () => {
    try {
        console.log(await scrape("https://example.com"));
        console.log(await postJson("https://httpbin.org/post", { name: "Ada" }));
    } catch (err) {
        console.error("Request failed:", err.message);
    }
})();"""
        }
    },

    "password_hashing": {
        "title": "Secure Password Hashing & Verification (PBKDF2-HMAC-SHA256)",
        "approach": "Never store plain passwords or a bare SHA-256 digest, because plain SHA-256 is fast enough to brute-force. Use a slow key-derivation function such as PBKDF2-HMAC-SHA256 with a random 16-byte salt per user and a high iteration count (600,000 is current OWASP guidance), store algorithm$iterations$salt$hash, and compare hashes in constant time.",
        "time": "O(iterations) per hash or verify (deliberately slow, about 0.2-0.5 s)",
        "space": "O(1)",
        "in": "stored = hash_password('correct horse battery staple'); verify with the right and a wrong password",
        "out": "stored looks like 'pbkdf2_sha256$600000$<salt hex>$<hash hex>'; verify(right) = True, verify(wrong) = False",
        "code": {
            "python": """import hashlib
import hmac
import secrets

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000  # OWASP guidance for PBKDF2-HMAC-SHA256
SALT_BYTES = 16


def hash_password(password: str, iterations: int = ITERATIONS) -> str:
    if not password:
        raise ValueError("password must not be empty")
    salt = secrets.token_bytes(SALT_BYTES)  # a new random salt for every password
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt_hex, hash_hex = stored.split("$")
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        rounds = int(iterations)
    except ValueError:
        return False  # malformed record
    if algorithm != ALGORITHM:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, rounds)
    return hmac.compare_digest(digest, expected)  # constant-time comparison


stored = hash_password("correct horse battery staple")
print(stored[:30] + "...")
print(verify_password("correct horse battery staple", stored))  # True
print(verify_password("wrong password", stored))                # False""",
            "javascript": """// Node.js built-in crypto module, no packages needed.
const crypto = require("crypto");
const { promisify } = require("util");
const pbkdf2 = promisify(crypto.pbkdf2); // async, so the event loop is not blocked

const ALGORITHM = "pbkdf2_sha256";
const ITERATIONS = 600000; // OWASP guidance for PBKDF2-HMAC-SHA256
const KEY_LENGTH = 32;

async function hashPassword(password, iterations = ITERATIONS) {
    if (!password) throw new Error("password must not be empty");
    const salt = crypto.randomBytes(16); // a new random salt for every password
    const digest = await pbkdf2(password, salt, iterations, KEY_LENGTH, "sha256");
    return `${ALGORITHM}$${iterations}$${salt.toString("hex")}$${digest.toString("hex")}`;
}

async function verifyPassword(password, stored) {
    const parts = stored.split("$");
    if (parts.length !== 4 || parts[0] !== ALGORITHM) return false;
    const [, iterations, saltHex, hashHex] = parts;
    const expected = Buffer.from(hashHex, "hex");
    if (expected.length !== KEY_LENGTH) return false;
    const digest = await pbkdf2(password, Buffer.from(saltHex, "hex"), Number(iterations), KEY_LENGTH, "sha256");
    return crypto.timingSafeEqual(digest, expected); // constant-time comparison
}

(async () => {
    const stored = await hashPassword("correct horse battery staple");
    console.log(stored.slice(0, 30) + "...");
    console.log(await verifyPassword("correct horse battery staple", stored)); // true
    console.log(await verifyPassword("wrong password", stored));               // false
})();"""
        }
    },

    "async_concurrency": {
        "title": "Asynchronous Concurrency (asyncio.gather & Promise.all)",
        "approach": "Start every I/O-bound task at once and await them together, so the total wait is roughly the slowest task instead of the sum. Cap how many run at the same time with a semaphore, give each task a timeout, and collect failures (return_exceptions=True, or a per-task catch) so one error does not hide the other results.",
        "time": "O(n) tasks; wall-clock about max(delay) * ceil(n / limit) instead of sum(delay)",
        "space": "O(n) for the pending tasks and results",
        "in": "jobs = [(1, 0.3), (2, 0.2), (3, 0.1), (4, 0.3)] (task id, seconds); task 3 fails; limit = 3",
        "out": "tasks 1, 2 and 4 succeed, task 3 reports its error, total time about 0.4 s instead of 0.9 s run one by one",
        "code": {
            "python": """import asyncio
import time


async def fetch_data(task_id: int, delay: float) -> str:
    await asyncio.sleep(delay)  # stands in for a network or database call
    if task_id == 3:
        raise ValueError(f"task {task_id} failed")
    return f"task {task_id} finished after {delay}s"


async def run_all(jobs, limit=3, timeout=5.0):
    semaphore = asyncio.Semaphore(limit)  # at most `limit` tasks run at the same time

    async def guarded(task_id, delay):
        async with semaphore:
            return await asyncio.wait_for(fetch_data(task_id, delay), timeout)

    # return_exceptions=True keeps going when one task fails and returns the error in its slot
    return await asyncio.gather(*(guarded(t, d) for t, d in jobs), return_exceptions=True)


start = time.perf_counter()
results = asyncio.run(run_all([(1, 0.3), (2, 0.2), (3, 0.1), (4, 0.3)]))
for result in results:
    print("error:" if isinstance(result, Exception) else "ok:", result)
print(f"total {time.perf_counter() - start:.1f}s")  # about 0.4s""",
            "javascript": """const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function fetchData(taskId, delayMs) {
    await sleep(delayMs); // stands in for a network or database call
    if (taskId === 3) throw new Error(`task ${taskId} failed`);
    return `task ${taskId} finished after ${delayMs}ms`;
}

function withTimeout(promise, ms) {
    let timer;
    const timeout = new Promise((_, reject) => { timer = setTimeout(() => reject(new Error("timed out")), ms); });
    return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

async function runAll(jobs, limit = 3, timeoutMs = 5000) {
    let active = 0;
    const waiting = [];
    const acquire = () => (active < limit ? (active++, Promise.resolve()) : new Promise((r) => waiting.push(r)));
    const release = () => (waiting.length ? waiting.shift()() : active--);

    // Each task catches its own error, so Promise.all never rejects early.
    return Promise.all(jobs.map(async ([taskId, delayMs]) => {
        await acquire();
        try {
            return { ok: true, value: await withTimeout(fetchData(taskId, delayMs), timeoutMs) };
        } catch (err) {
            return { ok: false, error: err.message };
        } finally {
            release();
        }
    }));
}

(async () => {
    const start = Date.now();
    const results = await runAll([[1, 300], [2, 200], [3, 100], [4, 300]]);
    results.forEach((r) => console.log(r.ok ? "ok:" : "error:", r.ok ? r.value : r.error));
    console.log(`total ${((Date.now() - start) / 1000).toFixed(1)}s`); // about 0.4s
})();"""
        }
    },

    "cli_arg_parser": {
        "title": "Command-Line Argument Parsing (Flags & Help Menu)",
        "approach": "Declare every positional argument and flag once, with its type, default, allowed choices and help text, and let the parser validate input, print usage errors and generate --help automatically. Keep parsing in a main(argv) function so it can be tested without a real terminal.",
        "time": "O(a) where a is the number of arguments",
        "space": "O(a)",
        "in": "python greet.py Ada --times 2 --greeting hi --upper",
        "out": "HI, ADA! printed twice; --help prints the usage and every flag; --times abc exits with an error message",
        "code": {
            "python": """import argparse


def build_parser():
    parser = argparse.ArgumentParser(prog="greet", description="Greet someone from the command line.")
    parser.add_argument("name", help="who to greet")
    parser.add_argument("-n", "--times", type=int, default=1, help="how many times to greet (default: 1)")
    parser.add_argument("-g", "--greeting", choices=["hello", "hi", "hey"], default="hello",
                        help="which greeting to use (default: hello)")
    parser.add_argument("-u", "--upper", action="store_true", help="print the greeting in capitals")
    parser.add_argument("--version", action="version", version="%(prog)s 1.0")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)  # argv=None reads sys.argv[1:]
    if args.times < 1:
        parser.error("--times must be at least 1")  # prints usage and exits with code 2
    message = f"{args.greeting.capitalize()}, {args.name}!"
    if args.upper:
        message = message.upper()
    for _ in range(args.times):
        print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Try it:
#   python greet.py Ada --times 2 --greeting hi --upper   ->  HI, ADA! (twice)
#   python greet.py --help                                ->  usage and all flags""",
            "javascript": """// Node 18.3+: util.parseArgs is built in, no packages needed.
const { parseArgs } = require("util");

const HELP = `Usage: node greet.js <name> [options]

Options:
  -n, --times <count>     how many times to greet (default: 1)
  -g, --greeting <word>   hello | hi | hey (default: hello)
  -u, --upper             print the greeting in capitals
  -h, --help              show this help`;

function main(argv = process.argv.slice(2)) {
    let parsed;
    try {
        parsed = parseArgs({
            args: argv,
            allowPositionals: true,
            options: {
                times: { type: "string", short: "n", default: "1" },
                greeting: { type: "string", short: "g", default: "hello" },
                upper: { type: "boolean", short: "u", default: false },
                help: { type: "boolean", short: "h", default: false },
            },
        });
    } catch (err) {
        console.error(err.message + "\\n\\n" + HELP); // unknown flag or missing value
        return 2;
    }
    const { values, positionals } = parsed;
    if (values.help) { console.log(HELP); return 0; }
    const times = Number(values.times);
    if (positionals.length !== 1 || !Number.isInteger(times) || times < 1 ||
        !["hello", "hi", "hey"].includes(values.greeting)) {
        console.error(HELP);
        return 2;
    }
    let message = `${values.greeting[0].toUpperCase()}${values.greeting.slice(1)}, ${positionals[0]}!`;
    if (values.upper) message = message.toUpperCase();
    for (let i = 0; i < times; i++) console.log(message);
    return 0;
}

process.exitCode = main();
// node greet.js Ada --times 2 --greeting hi --upper  ->  HI, ADA! (twice)"""
        }
    },

    "singleton_pattern": {
        "title": "Singleton Design Pattern (Thread-Safe)",
        "approach": "Keep one shared instance on the class and hand it out on every construction. In Python, threads could race on the first creation, so use double-checked locking: check without the lock, then check again inside a threading.Lock before creating. JavaScript runs one thread per event loop, so a private static field is enough.",
        "time": "O(1) per access (the lock is only taken until the instance exists)",
        "space": "O(1)",
        "in": "create AppConfig() from 10 threads at once, then change a setting through one reference",
        "out": "all 10 references are the same object (1 unique id), and the change is visible everywhere",
        "code": {
            "python": """import threading


class AppConfig:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:              # fast path: no locking once created
            with cls._lock:
                if cls._instance is None:      # second check: another thread may have won the race
                    instance = super().__new__(cls)
                    instance.settings = {"debug": False, "theme": "light"}
                    cls._instance = instance
        return cls._instance


instances = []
threads = [threading.Thread(target=lambda: instances.append(AppConfig())) for _ in range(10)]
for t in threads:
    t.start()
for t in threads:
    t.join()

print(len({id(obj) for obj in instances}))  # 1
AppConfig().settings["debug"] = True
print(instances[0].settings["debug"])       # True""",
            "javascript": """class AppConfig {
    static #instance = null; // private: cannot be replaced from outside

    constructor() {
        if (AppConfig.#instance) return AppConfig.#instance; // reuse the existing object
        this.settings = { debug: false, theme: "light" };
        AppConfig.#instance = this;
    }

    static getInstance() {
        return AppConfig.#instance ?? new AppConfig();
    }
}

const a = new AppConfig();
const b = AppConfig.getInstance();
console.log(a === b);          // true
b.settings.debug = true;
console.log(a.settings.debug); // true"""
        }
    },

    "factory_pattern": {
        "title": "Factory Method Design Pattern (Polymorphic Objects)",
        "approach": "Define a common interface (an abstract base class), implement it in several concrete classes, and let a factory map a name to the right class. Callers only depend on the interface, and new types are added by registering a class instead of editing if/elif chains.",
        "time": "O(1) per object creation (dictionary lookup)",
        "space": "O(k) for the registry of k product types",
        "in": "NotifierFactory.create('sms').send('Your code is 4821')",
        "out": "'SMS: Your code is 4821'; create('fax') raises ValueError listing the valid kinds",
        "code": {
            "python": """from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        ...


class NotifierFactory:
    _registry = {}

    @classmethod
    def register(cls, kind):
        def decorator(notifier_class):
            cls._registry[kind] = notifier_class
            return notifier_class
        return decorator

    @classmethod
    def create(cls, kind: str, **options) -> Notifier:
        notifier_class = cls._registry.get(kind.lower())
        if notifier_class is None:
            valid = ", ".join(sorted(cls._registry))
            raise ValueError(f"Unknown notifier '{kind}'. Choose from: {valid}")
        return notifier_class(**options)


@NotifierFactory.register("email")
class EmailNotifier(Notifier):
    def send(self, message):
        return f"Email: {message}"


@NotifierFactory.register("sms")
class SmsNotifier(Notifier):
    def send(self, message):
        return f"SMS: {message}"


@NotifierFactory.register("push")
class PushNotifier(Notifier):
    def send(self, message):
        return f"Push: {message}"


for kind in ["email", "sms", "push"]:
    print(NotifierFactory.create(kind).send("Your code is 4821"))
try:
    NotifierFactory.create("fax")
except ValueError as err:
    print(err)  # Unknown notifier 'fax'. Choose from: email, push, sms""",
            "javascript": """class Notifier {
    send(message) {
        throw new Error("send() must be implemented by a subclass");
    }
}

class EmailNotifier extends Notifier { send(message) { return `Email: ${message}`; } }
class SmsNotifier extends Notifier { send(message) { return `SMS: ${message}`; } }
class PushNotifier extends Notifier { send(message) { return `Push: ${message}`; } }

class NotifierFactory {
    static #registry = new Map();

    static register(kind, NotifierClass) {
        NotifierFactory.#registry.set(kind, NotifierClass);
    }

    static create(kind, options = {}) {
        const NotifierClass = NotifierFactory.#registry.get(kind.toLowerCase());
        if (!NotifierClass) {
            const valid = [...NotifierFactory.#registry.keys()].sort().join(", ");
            throw new Error(`Unknown notifier '${kind}'. Choose from: ${valid}`);
        }
        return new NotifierClass(options);
    }
}

NotifierFactory.register("email", EmailNotifier);
NotifierFactory.register("sms", SmsNotifier);
NotifierFactory.register("push", PushNotifier);

for (const kind of ["email", "sms", "push"]) {
    console.log(NotifierFactory.create(kind).send("Your code is 4821"));
}
try {
    NotifierFactory.create("fax");
} catch (err) {
    console.log(err.message); // Unknown notifier 'fax'. Choose from: email, push, sms
}"""
        }
    },
    "lru_cache": {
        "title": "LRU (Least Recently Used) Cache",
        "approach": "Maintain a hash map of keys to doubly linked list nodes. On get(key) or put(key, val), move the accessed node to the head (most recently used). When capacity is exceeded during put, evict the tail node (least recently used) and delete its key from the hash map in O(1) time.",
        "time": "O(1) time for both get and put operations",
        "space": "O(capacity) space for the doubly linked list and hash map",
        "in": "cache = LRUCache(2); cache.put(1, 1); cache.put(2, 2); cache.get(1); cache.put(3, 3); cache.get(2)",
        "out": "1 (for get(1)), -1 (for get(2) since key 2 was evicted as least recently used)",
        "code": {
            "python": """class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}
        # Dummy head and tail to simplify boundary pointer updates
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node: Node) -> None:
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_head(self, node: Node) -> None:
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        node = self.cache[key]
        self._remove(node)
        self._add_to_head(node)
        return node.val

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self._remove(self.cache[key])
        node = Node(key, value)
        self._add_to_head(node)
        self.cache[key] = node
        if len(self.cache) > self.capacity:
            lru = self.tail.prev
            self._remove(lru)
            del self.cache[lru.key]


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    print("get(1):", cache.get(1))  # returns 1
    cache.put(3, 3)                # evicts key 2
    print("get(2):", cache.get(2))  # returns -1 (not found)
    cache.put(4, 4)                # evicts key 1
    print("get(1):", cache.get(1))  # returns -1 (not found)
    print("get(3):", cache.get(3))  # returns 3
    print("get(4):", cache.get(4))  # returns 4""",
            "javascript": """class LRUCache {
    constructor(capacity) {
        this.capacity = capacity;
        this.cache = new Map(); // JavaScript Map preserves insertion order
    }

    get(key) {
        if (!this.cache.has(key)) return -1;
        const val = this.cache.get(key);
        // Refresh position: delete and re-insert to make it most recent
        this.cache.delete(key);
        this.cache.set(key, val);
        return val;
    }

    put(key, value) {
        if (this.cache.has(key)) {
            this.cache.delete(key);
        }
        this.cache.set(key, value);
        if (this.cache.size > this.capacity) {
            // First key in Map iterator is the oldest / least recently used
            const oldestKey = this.cache.keys().next().value;
            this.cache.delete(oldestKey);
        }
    }
}

const cache = new LRUCache(2);
cache.put(1, 1);
cache.put(2, 2);
console.log("get(1):", cache.get(1)); // 1
cache.put(3, 3);                      // evicts key 2
console.log("get(2):", cache.get(2)); // -1"""
        },
        "simplified": """from collections import OrderedDict


class SimpleLRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)"""
    },
    "graph_traversal": {
        "title": "Graph Traversal (BFS and DFS)",
        "approach": "Represent the graph as an adjacency list dictionary. BFS uses a FIFO queue (collections.deque) to traverse nodes level by level, ideal for shortest paths on unweighted graphs. DFS uses recursion or a LIFO stack to explore as deep as possible down each branch before backtracking. A visited set prevents infinite loops in cyclic graphs.",
        "time": "O(V + E) where V is vertices and E is edges",
        "space": "O(V) for the visited set and queue/call stack",
        "in": "graph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['E'], 'D': [], 'E': []}; bfs(graph, 'A'), dfs(graph, 'A')",
        "out": "BFS: ['A', 'B', 'C', 'D', 'E'], DFS: ['A', 'B', 'D', 'C', 'E']",
        "code": {
            "python": """from collections import deque


def bfs(graph, start):
    visited = {start}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def dfs(graph, start, visited=None, order=None):
    if visited is None:
        visited = set()
    if order is None:
        order = []
    visited.add(start)
    order.append(start)
    for neighbor in graph.get(start, []):
        if neighbor not in visited:
            dfs(graph, neighbor, visited, order)
    return order


if __name__ == "__main__":
    adj_graph = {
        "A": ["B", "C"],
        "B": ["D"],
        "C": ["E"],
        "D": [],
        "E": []
    }
    print("BFS Order:", bfs(adj_graph, "A"))  # ['A', 'B', 'C', 'D', 'E']
    print("DFS Order:", dfs(adj_graph, "A"))  # ['A', 'B', 'D', 'C', 'E']""",
            "javascript": """function bfs(graph, start) {
    const visited = new Set([start]);
    const queue = [start];
    const order = [];
    while (queue.length > 0) {
        const node = queue.shift();
        order.push(node);
        for (const neighbor of (graph[node] || [])) {
            if (!visited.has(neighbor)) {
                visited.add(neighbor);
                queue.push(neighbor);
            }
        }
    }
    return order;
}

function dfs(graph, start, visited = new Set(), order = []) {
    visited.add(start);
    order.push(start);
    for (const neighbor of (graph[start] || [])) {
        if (!visited.has(neighbor)) {
            dfs(graph, neighbor, visited, order);
        }
    }
    return order;
}

const graph = { A: ["B", "C"], B: ["D"], C: ["E"], D: [], E: [] };
console.log("BFS:", bfs(graph, "A"));
console.log("DFS:", dfs(graph, "A"));"""
        },
        "simplified": """# Simple iterative DFS using a stack
def dfs_iterative(graph, start):
    visited = set()
    stack = [start]
    order = []
    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            order.append(node)
            for neighbor in reversed(graph.get(node, [])):
                if neighbor not in visited:
                    stack.append(neighbor)
    return order"""
    },
    "dijkstra_shortest_path": {
        "title": "Dijkstra's Shortest Path Algorithm",
        "approach": "Compute the shortest path from a starting source node to all other nodes in a weighted graph with non-negative edge weights. Initialize distances to all vertices as infinity, with distance to start as 0. Use a priority queue (min-heap) to greedily extract the unvisited node with the smallest distance, then relax its outgoing neighbor edges.",
        "time": "O((V + E) log V) using a min-heap priority queue",
        "space": "O(V + E) for graph storage and distances table",
        "in": "graph = {'A': [('B', 1), ('C', 4)], 'B': [('C', 2), ('D', 5)], 'C': [('D', 1)], 'D': []}; dijkstra(graph, 'A')",
        "out": "{'A': 0, 'B': 1, 'C': 3, 'D': 4}",
        "code": {
            "python": """import heapq


def dijkstra(graph, start):
    distances = {node: float("inf") for node in graph}
    distances[start] = 0
    # Priority queue stores (cost, vertex)
    pq = [(0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        # Skip if we already found a shorter path to u
        if curr_dist > distances[u]:
            continue

        for v, weight in graph.get(u, []):
            dist = curr_dist + weight
            if dist < distances[v]:
                distances[v] = dist
                heapq.heappush(pq, (dist, v))

    return distances


if __name__ == "__main__":
    graph = {
        "A": [("B", 1), ("C", 4)],
        "B": [("C", 2), ("D", 5)],
        "C": [("D", 1)],
        "D": []
    }
    print("Shortest distances from A:", dijkstra(graph, "A"))
    # {'A': 0, 'B': 1, 'C': 3, 'D': 4}""",
            "javascript": """function dijkstra(graph, start) {
    const dist = {};
    for (const node of Object.keys(graph)) dist[node] = Infinity;
    dist[start] = 0;
    const unvisited = new Set(Object.keys(graph));

    while (unvisited.size > 0) {
        let u = null;
        for (const node of unvisited) {
            if (u === null || dist[node] < dist[u]) u = node;
        }
        if (dist[u] === Infinity) break;
        unvisited.delete(u);

        for (const [v, weight] of (graph[u] || [])) {
            const nextDist = dist[u] + weight;
            if (nextDist < dist[v]) {
                dist[v] = nextDist;
            }
        }
    }
    return dist;
}

const graph = {
    A: [["B", 1], ["C", 4]],
    B: [["C", 2], ["D", 5]],
    C: [["D", 1]],
    D: []
};
console.log(dijkstra(graph, "A")); // { A: 0, B: 1, C: 3, D: 4 }"""
        },
        "simplified": """# Beginner-friendly Dijkstra summary
import heapq

def simple_dijkstra(graph, start):
    dist = {start: 0}
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist.get(u, float('inf')):
            continue
        for v, w in graph.get(u, []):
            if d + w < dist.get(v, float('inf')):
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return dist"""
    },
    "top_k_frequent": {
        "title": "Top K Frequent Elements",
        "approach": "Count element frequencies with a hash map (or collections.Counter). Maintain a min-heap of size k storing (frequency, element) tuples. For each unique element, push it into the heap; if heap size exceeds k, pop the element with lowest frequency. The heap retains the k most frequent elements in O(n log k) time.",
        "time": "O(n log k) using a min-heap of size k",
        "space": "O(n) for the frequency hash map",
        "in": "nums = [1, 1, 1, 2, 2, 3], k = 2",
        "out": "[1, 2] (the 2 most frequent numbers)",
        "code": {
            "python": """import heapq
from collections import Counter


def top_k_frequent(nums, k):
    count = Counter(nums)
    # Min-heap of size k
    heap = []
    for num, freq in count.items():
        heapq.heappush(heap, (freq, num))
        if len(heap) > k:
            heapq.heappop(heap)
    return [num for freq, num in heap]


if __name__ == "__main__":
    nums = [1, 1, 1, 2, 2, 3]
    print("Top 2 frequent:", top_k_frequent(nums, 2))  # [2, 1]""",
            "javascript": """function topKFrequent(nums, k) {
    const freqMap = new Map();
    for (const n of nums) {
        freqMap.set(n, (freqMap.get(n) || 0) + 1);
    }
    return Array.from(freqMap.entries())
        .sort((a, b) => b[1] - a[1]) // Sort by frequency descending
        .slice(0, k)
        .map(entry => entry[0]);
}

console.log(topKFrequent([1, 1, 1, 2, 2, 3], 2)); // [1, 2]"""
        },
        "simplified": """from collections import Counter


def simple_top_k(nums, k):
    # Standard Pythonic one-liner
    return [item for item, count in Counter(nums).most_common(k)]"""
    },
    "rate_limiter": {
        "title": "Token Bucket Rate Limiter",
        "approach": "The token bucket algorithm controls request rates by maintaining a bucket with a fixed capacity of tokens that refills at a constant rate per second. Each incoming request consumes 1 token. If tokens are available, the request is allowed; otherwise, it is rejected with HTTP 429. Compute refilled tokens dynamically based on elapsed time without background timers.",
        "time": "O(1) time per allow_request() check",
        "space": "O(1) auxiliary space per bucket",
        "in": "limiter = TokenBucket(capacity=5, refill_rate=2); limiter.allow_request()",
        "out": "True (allowed) or False (rate limited)",
        "code": {
            "python": """import time


class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float):
        self.capacity = capacity        # Maximum bucket burst size
        self.refill_rate = refill_rate  # Tokens added per second
        self.tokens = capacity          # Initial full bucket
        self.last_refill = time.time()

    def allow_request(self, tokens: float = 1.0) -> bool:
        now = time.time()
        elapsed = now - self.last_refill
        # Add tokens accrued over elapsed time
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill = now

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False


if __name__ == "__main__":
    limiter = TokenBucket(capacity=3, refill_rate=1)
    for i in range(5):
        allowed = limiter.allow_request()
        print(f"Request {i + 1}: {'Allowed' if allowed else 'Blocked (429)'}")
        time.sleep(0.3)""",
            "javascript": """class TokenBucket {
    constructor(capacity, refillRate) {
        this.capacity = capacity;
        this.refillRate = refillRate; // Tokens per second
        this.tokens = capacity;
        this.lastRefill = Date.now();
    }

    allowRequest(cost = 1) {
        const now = Date.now();
        const elapsedSec = (now - this.lastRefill) / 1000;
        this.tokens = Math.min(this.capacity, this.tokens + elapsedSec * this.refillRate);
        this.lastRefill = now;

        if (this.tokens >= cost) {
            this.tokens -= cost;
            return true;
        }
        return false;
    }
}

const limiter = new TokenBucket(3, 1);
console.log(limiter.allowRequest()); // true
console.log(limiter.allowRequest()); // true
console.log(limiter.allowRequest()); // true
console.log(limiter.allowRequest()); // false (rate limited)"""
        },
        "simplified": """import time

class SimpleLimiter:
    def __init__(self, max_requests=5, window=1.0):
        self.max = max_requests
        self.window = window
        self.timestamps = []

    def allow(self):
        now = time.time()
        self.timestamps = [t for t in self.timestamps if now - t < self.window]
        if len(self.timestamps) < self.max:
            self.timestamps.append(now)
            return True
        return False"""
    },
    "producer_consumer": {
        "title": "Thread-Safe Producer-Consumer Queue",
        "approach": "Coordinate producer threads that generate data items and consumer threads that process them via a shared, bounded buffer. Use condition variables or semaphores with a mutex lock to signal when the buffer has space available for producers, and signal when items are available for consumers, preventing race conditions, buffer overflows, and busy waiting.",
        "time": "O(1) for enqueue (put) and dequeue (get) operations",
        "space": "O(N) where N is the maximum capacity of the bounded buffer",
        "in": "buffer = BoundedBuffer(capacity=3); producer writes items, consumer reads items concurrently",
        "out": "Items processed safely in FIFO order without data loss or race conditions",
        "code": {
            "python": """import threading
import time
from collections import deque


class BoundedBuffer:
    def __init__(self, capacity=5):
        self.capacity = capacity
        self.buffer = deque()
        self.lock = threading.Lock()
        self.not_full = threading.Condition(self.lock)
        self.not_empty = threading.Condition(self.lock)

    def produce(self, item):
        with self.not_full:
            while len(self.buffer) >= self.capacity:
                self.not_full.wait()  # Wait until buffer has free space
            self.buffer.append(item)
            self.not_empty.notify()  # Signal waiting consumers

    def consume(self):
        with self.not_empty:
            while not self.buffer:
                self.not_empty.wait()  # Wait until buffer has items
            item = self.buffer.popleft()
            self.not_full.notify()  # Signal waiting producers
            return item


if __name__ == "__main__":
    buf = BoundedBuffer(3)

    def producer():
        for i in range(5):
            buf.produce(f"item-{i}")
            print(f"Produced item-{i}")
            time.sleep(0.05)

    def consumer():
        for _ in range(5):
            val = buf.consume()
            print(f"Consumed {val}")
            time.sleep(0.1)

    t1 = threading.Thread(target=producer)
    t2 = threading.Thread(target=consumer)
    t1.start(); t2.start()
    t1.join(); t2.join()""",
            "javascript": """// Node.js / JS async bounded queue
class AsyncBoundedQueue {
    constructor(capacity = 5) {
        this.capacity = capacity;
        this.queue = [];
        this.waitingProducers = [];
        this.waitingConsumers = [];
    }

    async produce(item) {
        while (this.queue.length >= this.capacity) {
            await new Promise(resolve => this.waitingProducers.push(resolve));
        }
        this.queue.push(item);
        if (this.waitingConsumers.length > 0) {
            const resolve = this.waitingConsumers.shift();
            resolve();
        }
    }

    async consume() {
        while (this.queue.length === 0) {
            await new Promise(resolve => this.waitingConsumers.push(resolve));
        }
        const item = this.queue.shift();
        if (this.waitingProducers.length > 0) {
            const resolve = this.waitingProducers.shift();
            resolve();
        }
        return item;
    }
}

const q = new AsyncBoundedQueue(2);
q.produce("job-1").then(() => console.log("Produced job-1"));
q.consume().then(item => console.log("Consumed:", item));"""
        },
        "simplified": """import queue
import threading

# Python standard library queue is already thread-safe
safe_queue = queue.Queue(maxsize=10)

def producer():
    safe_queue.put("task-1")

def consumer():
    task = safe_queue.get()
    print("Got:", task)
    safe_queue.task_done()"""
    },
    "subsets_backtracking": {
        "title": "Subsets / Power Set (Backtracking)",
        "approach": "Generate all possible subsets (the power set) of a collection using backtracking. At each decision step, we can either include or exclude the current element, recursing down both decision branches. This explores all 2^n possible combinations systematically.",
        "time": "O(2^n) total subsets generated",
        "space": "O(n) auxiliary recursion stack space",
        "in": "nums = [1, 2, 3]",
        "out": "[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]",
        "code": {
            "python": """def subsets(nums):
    result = []

    def backtrack(start, current_subset):
        result.append(list(current_subset))
        for i in range(start, len(nums)):
            current_subset.append(nums[i])
            backtrack(i + 1, current_subset)
            current_subset.pop()

    backtrack(0, [])
    return result


if __name__ == "__main__":
    print("Subsets of [1, 2, 3]:", subsets([1, 2, 3]))""",
            "javascript": """function subsets(nums) {
    const result = [];

    function backtrack(start, currentSubset) {
        result.push([...currentSubset]);
        for (let i = start; i < nums.length; i++) {
            currentSubset.push(nums[i]);
            backtrack(i + 1, currentSubset);
            currentSubset.pop();
        }
    }

    backtrack(0, []);
    return result;
}

console.log(subsets([1, 2, 3]));"""
        },
        "simplified": """# Simple iterative power set generation
def simple_subsets(nums):
    res = [[]]
    for num in nums:
        res += [curr + [num] for curr in res]
    return res"""
    },
    "edit_distance": {
        "title": "Edit Distance (Levenshtein Distance)",
        "approach": "Compute the minimum operations (insert, delete, replace) required to convert word1 to word2 using a 2D dynamic programming table dp[i][j]. If word1[i-1] == word2[j-1], dp[i][j] = dp[i-1][j-1]. Otherwise, dp[i][j] = 1 + min(insert, delete, replace).",
        "time": "O(m * n) where m and n are string lengths",
        "space": "O(m * n) for the DP table",
        "in": "word1 = 'horse', word2 = 'ros'",
        "out": "3 (horse -> rorse -> rose -> ros)",
        "code": {
            "python": """def min_distance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j],      # Deletion
                    dp[i][j - 1],      # Insertion
                    dp[i - 1][j - 1]   # Replacement
                )

    return dp[m][n]


if __name__ == "__main__":
    print("Edit distance 'horse' -> 'ros':", min_distance("horse", "ros"))  # 3""",
            "javascript": """function minDistance(word1, word2) {
    const m = word1.length, n = word2.length;
    const dp = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));

    for (let i = 0; i <= m; i++) dp[i][0] = i;
    for (let j = 0; j <= n; j++) dp[0][j] = j;

    for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
            if (word1[i - 1] === word2[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1];
            } else {
                dp[i][j] = 1 + Math.min(
                    dp[i - 1][j],
                    dp[i][j - 1],
                    dp[i - 1][j - 1]
                );
            }
        }
    }

    return dp[m][n];
}

console.log(minDistance("horse", "ros")); // 3"""
        },
        "simplified": """# Space-optimized Edit Distance using single 1D row
def simple_edit_distance(w1, w2):
    prev = list(range(len(w2) + 1))
    for i, c1 in enumerate(w1):
        curr = [i + 1] + [0] * len(w2)
        for j, c2 in enumerate(w2):
            curr[j + 1] = prev[j] if c1 == c2 else 1 + min(prev[j], prev[j + 1], curr[j])
        prev = curr
    return prev[-1]"""
    },
    "binary_tree_diameter": {
        "title": "Diameter of Binary Tree",
        "approach": "The diameter is the length of the longest path between any two nodes. For each node, the longest path passing through it is the sum of its left subtree height and right subtree height. Use post-order DFS to calculate heights while maintaining a global maximum diameter.",
        "time": "O(N) visiting each tree node once",
        "space": "O(H) recursion stack where H is tree height",
        "in": "root = [1, 2, 3, 4, 5]",
        "out": "3 (path [4, 2, 1, 3] or [5, 2, 1, 3] has 3 edges)",
        "code": {
            "python": """class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def diameter_of_binary_tree(root):
    max_diameter = 0

    def height(node):
        nonlocal max_diameter
        if not node:
            return 0
        left_h = height(node.left)
        right_h = height(node.right)
        max_diameter = max(max_diameter, left_h + right_h)
        return 1 + max(left_h, right_h)

    height(root)
    return max_diameter


if __name__ == "__main__":
    # Tree: 1 -> left 2 (children 4, 5), right 3
    tree = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
    print("Tree diameter:", diameter_of_binary_tree(tree))  # 3""",
            "javascript": """function diameterOfBinaryTree(root) {
    let maxDiameter = 0;

    function height(node) {
        if (!node) return 0;
        const leftH = height(node.left);
        const rightH = height(node.right);
        maxDiameter = Math.max(maxDiameter, leftH + rightH);
        return 1 + Math.max(leftH, rightH);
    }

    height(root);
    return maxDiameter;
}

const tree = {
    val: 1,
    left: { val: 2, left: { val: 4 }, right: { val: 5 } },
    right: { val: 3 }
};
console.log(diameterOfBinaryTree(tree)); // 3"""
        },
        "simplified": """# Simplified helper returning (height, diameter)
def diameter_helper(node):
    if not node: return 0, 0
    lh, ld = diameter_helper(node.left)
    rh, rd = diameter_helper(node.right)
    return 1 + max(lh, rh), max(ld, rd, lh + rh)"""
    },
    "lowest_common_ancestor": {
        "title": "Lowest Common Ancestor (LCA) in Binary Tree",
        "approach": "Traverse recursively from the root. If the current node is null or matches either target node p or q, return the current node. Recurse on left and right subtrees. If both left and right return non-null, the current node is their lowest common ancestor. If only one subtree returns non-null, propagate that result upward.",
        "time": "O(N) where N is the number of nodes in the binary tree",
        "space": "O(H) call stack space where H is tree height",
        "in": "root = [3, 5, 1, 6, 2, 0, 8], p = 5, q = 1",
        "out": "3 (node with value 3 is the ancestor of both 5 and 1)",
        "code": {
            "python": """class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def lowest_common_ancestor(root, p, q):
    # Base cases: null node or matched one of the targets
    if not root or root.val == p or root.val == q:
        return root

    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)

    # If targets are found in both left and right subtrees, root is LCA
    if left and right:
        return root

    # Otherwise return the non-null branch
    return left or right


if __name__ == "__main__":
    # Tree: 3 -> left 5 (children 6, 2), right 1 (children 0, 8)
    tree = TreeNode(3,
        TreeNode(5, TreeNode(6), TreeNode(2)),
        TreeNode(1, TreeNode(0), TreeNode(8))
    )
    ans1 = lowest_common_ancestor(tree, 5, 1)
    print("LCA of 5 and 1:", ans1.val)  # 3
    ans2 = lowest_common_ancestor(tree, 5, 2)
    print("LCA of 5 and 2:", ans2.val)  # 5""",
            "javascript": """function lowestCommonAncestor(root, p, q) {
    if (!root || root.val === p || root.val === q) return root;

    const left = lowestCommonAncestor(root.left, p, q);
    const right = lowestCommonAncestor(root.right, p, q);

    if (left && right) return root;
    return left || right;
}

const tree = {
    val: 3,
    left: { val: 5, left: { val: 6 }, right: { val: 2 } },
    right: { val: 1, left: { val: 0 }, right: { val: 8 } }
};
console.log(lowestCommonAncestor(tree, 5, 1).val); // 3
console.log(lowestCommonAncestor(tree, 5, 2).val); // 5"""
        },
        "simplified": """# LCA for Binary Search Tree (BST) using BST ordering property
def lca_bst(root, p, q):
    curr = root
    while curr:
        if p < curr.val and q < curr.val:
            curr = curr.left
        elif p > curr.val and q > curr.val:
            curr = curr.right
        else:
            return curr"""
    },
    "topological_sort": {
        "title": "Topological Sort (Kahn's BFS Algorithm)",
        "approach": "Compute in-degrees for every node and construct adjacency lists. Enqueue all nodes with in-degree 0 into a FIFO queue. Dequeue each node, append it to the topological order, and decrement in-degrees of its neighbors. When a neighbor's in-degree drops to 0, enqueue it. If the resulting order contains all nodes, a valid DAG topological sort is achieved; otherwise a cycle exists.",
        "time": "O(V + E) where V is vertices and E is directed edges",
        "space": "O(V + E) for adjacency list, in-degree array, and queue",
        "in": "num_courses = 4, prerequisites = [[1, 0], [2, 0], [3, 1], [3, 2]]",
        "out": "[0, 1, 2, 3] (or [0, 2, 1, 3])",
        "code": {
            "python": """from collections import deque, defaultdict


def topological_sort(num_courses, prerequisites):
    adj = defaultdict(list)
    indegree = [0] * num_courses

    # Build graph: [dest, src] means edge src -> dest
    for dest, src in prerequisites:
        adj[src].append(dest)
        indegree[dest] += 1

    # Start with nodes that have no prerequisites
    queue = deque([i for i in range(num_courses) if indegree[i] == 0])
    order = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in adj[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)

    # If processed count != total, there is a cycle
    return order if len(order) == num_courses else []


if __name__ == "__main__":
    prereqs = [[1, 0], [2, 0], [3, 1], [3, 2]]
    print("Course order:", topological_sort(4, prereqs))  # [0, 1, 2, 3]
    cycle = [[1, 0], [0, 1]]
    print("With cycle:", topological_sort(2, cycle))     # [] (impossible)""",
            "javascript": """function topologicalSort(numCourses, prerequisites) {
    const adj = Array.from({ length: numCourses }, () => []);
    const indegree = new Array(numCourses).fill(0);

    for (const [dest, src] of prerequisites) {
        adj[src].push(dest);
        indegree[dest]++;
    }

    const queue = [];
    for (let i = 0; i < numCourses; i++) {
        if (indegree[i] === 0) queue.push(i);
    }

    const order = [];
    while (queue.length > 0) {
        const u = queue.shift();
        order.push(u);
        for (const v of adj[u]) {
            indegree[v]--;
            if (indegree[v] === 0) queue.push(v);
        }
    }

    return order.length === numCourses ? order : [];
}

console.log(topologicalSort(4, [[1, 0], [2, 0], [3, 1], [3, 2]])); // [0, 1, 2, 3]"""
        },
        "simplified": """# DFS topological sort with cycle detection
def topo_sort_dfs(graph):
    visited = {}  # 0=unvisited, 1=visiting, 2=visited
    order = []
    def dfs(node):
        if visited.get(node) == 1: return False  # cycle detected
        if visited.get(node) == 2: return True
        visited[node] = 1
        for nxt in graph.get(node, []):
            if not dfs(nxt): return False
        visited[node] = 2
        order.append(node)
        return True
    for node in graph:
        if node not in visited:
            if not dfs(node): return []
    return order[::-1]"""
    },
    "ttl_cache": {
        "title": "In-Memory TTL (Time-To-Live) Cache",
        "approach": "Store (value, expiration_timestamp) pairs in a hash map. On get(key), check if current timestamp exceeds expiration; if expired, lazily delete the key and return null. On set(key, value, ttl), compute expiration timestamp = current_time + ttl. Periodic or lazy purge prevents memory bloat.",
        "time": "O(1) time for get and set operations",
        "space": "O(N) space where N is the number of active cached items",
        "in": "cache = TTLCache(default_ttl=5); cache.set('auth', 'token123', ttl=1); sleep(1.5); cache.get('auth')",
        "out": "None (key expired and purged)",
        "code": {
            "python": """import time


class TTLCache:
    def __init__(self, default_ttl_sec=60):
        self.cache = {}
        self.default_ttl = default_ttl_sec

    def set(self, key, value, ttl_sec=None):
        ttl = ttl_sec if ttl_sec is not None else self.default_ttl
        expiry = time.time() + ttl
        self.cache[key] = (value, expiry)

    def get(self, key):
        if key not in self.cache:
            return None
        value, expiry = self.cache[key]
        if time.time() > expiry:
            del self.cache[key]  # Lazy eviction on read
            return None
        return value

    def purge_expired(self):
        now = time.time()
        expired_keys = [k for k, (_, exp) in self.cache.items() if now > exp]
        for k in expired_keys:
            del self.cache[k]
        return len(expired_keys)


if __name__ == "__main__":
    cache = TTLCache(default_ttl_sec=2)
    cache.set("session_1", "active_user", ttl_sec=0.1)
    print("Immediate get:", cache.get("session_1"))  # active_user
    time.sleep(0.15)
    print("After expiry:", cache.get("session_1"))   # None""",
            "javascript": """class TTLCache {
    constructor(defaultTtlSec = 60) {
        this.cache = new Map();
        this.defaultTtlMs = defaultTtlSec * 1000;
    }

    set(key, value, ttlSec) {
        const ttlMs = ttlSec !== undefined ? ttlSec * 1000 : this.defaultTtlMs;
        const expiry = Date.now() + ttlMs;
        this.cache.set(key, { value, expiry });
    }

    get(key) {
        if (!this.cache.has(key)) return null;
        const entry = this.cache.get(key);
        if (Date.now() > entry.expiry) {
            this.cache.delete(key);
            return null;
        }
        return entry.value;
    }
}

const cache = new TTLCache(2);
cache.set("user", "Ada", 0.1);
console.log(cache.get("user")); // Ada
setTimeout(() => console.log(cache.get("user")), 150); // null"""
        },
        "simplified": """import time

# Minimalist TTL cache in 10 lines
class QuickTTL:
    def __init__(self): self.d = {}
    def set(self, k, v, ttl=60): self.d[k] = (v, time.time() + ttl)
    def get(self, k):
        if k in self.d and time.time() <= self.d[k][1]:
            return self.d[k][0]
        self.d.pop(k, None)
        return None"""
    },
    # ------------------------------------------------------------------
    # Batch 7: Graph, Interval, Backtracking & Tree Data Structures
    # ------------------------------------------------------------------
    "union_find_dsu": {
        "title": "Disjoint Set Union (Union-Find with Path Compression)",
        "approach": "Track connected components using parent pointers, compressing paths on find and attaching the shorter tree under the taller tree by rank.",
        "time": "O(alpha(N)) amortized per operation",
        "space": "O(N)",
        "in": "n = 5, edges = [[0, 1], [1, 2], [3, 4]]",
        "out": "connected(0, 2) = True, connected(0, 4) = False",
        "code": {
            "python": """class DisjointSet:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # Path compression
        return self.parent[x]

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


dsu = DisjointSet(5)
dsu.union(0, 1)
dsu.union(1, 2)
print(dsu.find(0) == dsu.find(2))  # True
print(dsu.find(0) == dsu.find(4))  # False""",
            "javascript": """class DisjointSet {
    constructor(n) {
        this.parent = Array.from({ length: n }, (_, i) => i);
        this.rank = new Array(n).fill(0);
    }
    find(x) {
        if (this.parent[x] !== x) {
            this.parent[x] = this.find(this.parent[x]);
        }
        return this.parent[x];
    }
    union(a, b) {
        let ra = this.find(a), rb = this.find(b);
        if (ra === rb) return false;
        if (this.rank[ra] < this.rank[rb]) [ra, rb] = [rb, ra];
        this.parent[rb] = ra;
        if (this.rank[ra] === this.rank[rb]) this.rank[ra]++;
        return true;
    }
}

const dsu = new DisjointSet(5);
dsu.union(0, 1);
dsu.union(1, 2);
console.log(dsu.find(0) === dsu.find(2));"""
        },
        "simplified": """# Simple Union-Find without rank (still fast for small graphs)
parent = list(range(5))

def find(x):
    while parent[x] != x:
        x = parent[x]
    return x

def union(a, b):
    parent[find(a)] = find(b)"""
    },
    "n_queens": {
        "title": "N-Queens Backtracking Solver",
        "approach": "Place one queen per row while tracking occupied columns, main diagonals (r - c), and anti-diagonals (r + c) in sets for O(1) conflict checks.",
        "time": "O(N!)",
        "space": "O(N)",
        "in": "n = 4",
        "out": "2 valid board configurations",
        "code": {
            "python": """def solve_n_queens(n):
    results = []
    cols = set()
    pos_diag = set()  # r + c
    neg_diag = set()  # r - c
    board = [["."] * n for _ in range(n)]

    def backtrack(r):
        if r == n:
            results.append(["".join(row) for row in board])
            return
        for c in range(n):
            if c in cols or (r + c) in pos_diag or (r - c) in neg_diag:
                continue
            cols.add(c)
            pos_diag.add(r + c)
            neg_diag.add(r - c)
            board[r][c] = "Q"
            backtrack(r + 1)
            board[r][c] = "."
            cols.remove(c)
            pos_diag.remove(r + c)
            neg_diag.remove(r - c)

    backtrack(0)
    return results


print(len(solve_n_queens(4)))  # 2""",
            "javascript": """function solveNQueens(n) {
    const res = [], cols = new Set(), pos = new Set(), neg = new Set();
    const board = Array.from({ length: n }, () => new Array(n).fill("."));

    function backtrack(r) {
        if (r === n) {
            res.push(board.map((row) => row.join("")));
            return;
        }
        for (let c = 0; c < n; c++) {
            if (cols.has(c) || pos.has(r + c) || neg.has(r - c)) continue;
            cols.add(c); pos.add(r + c); neg.add(r - c);
            board[r][c] = "Q";
            backtrack(r + 1);
            board[r][c] = ".";
            cols.delete(c); pos.delete(r + c); neg.delete(r - c);
        }
    }
    backtrack(0);
    return res;
}

console.log(solveNQueens(4).length); // 2"""
        },
        "simplified": """# Place 1 queen per row safely by checking earlier rows
def can_place(queens, row, col):
    for r, c in enumerate(queens):
        if c == col or abs(r - row) == abs(c - col):
            return False
    return True"""
    },
    "merge_intervals": {
        "title": "Merge Overlapping Intervals",
        "approach": "Sort intervals by start time, then sweep linearly: extend the last merged interval's end if overlapping, otherwise append a new interval.",
        "time": "O(N log N)",
        "space": "O(N)",
        "in": "intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]",
        "out": "[[1, 6], [8, 10], [15, 18]]",
        "code": {
            "python": """def merge_intervals(intervals):
    if not intervals:
        return []
    intervals.sort(key=lambda pair: pair[0])
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


print(merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]))""",
            "javascript": """function mergeIntervals(intervals) {
    if (!intervals.length) return [];
    intervals.sort((a, b) => a[0] - b[0]);
    const merged = [[...intervals[0]]];
    for (let i = 1; i < intervals.length; i++) {
        const [start, end] = intervals[i];
        const last = merged[merged.length - 1];
        if (start <= last[1]) last[1] = Math.max(last[1], end);
        else merged.push([start, end]);
    }
    return merged;
}

console.log(mergeIntervals([[1, 3], [2, 6], [8, 10], [15, 18]]));"""
        },
        "simplified": """# Step 1: Sort ranges by start. Step 2: Merge whenever next_start <= prev_end."""
    },
    "course_schedule_cycle": {
        "title": "Directed Graph Cycle Detection (3-Color DFS)",
        "approach": "Track each vertex state as 0 (unvisited), 1 (visiting in current DFS stack), or 2 (fully verified safe). Seeing state 1 confirms a back-edge cycle.",
        "time": "O(V + E)",
        "space": "O(V + E)",
        "in": "numCourses = 2, prerequisites = [[1, 0], [0, 1]]",
        "out": "False (cycle detected)",
        "code": {
            "python": """def can_finish(num_courses, prerequisites):
    adj = [[] for _ in range(num_courses)]
    for dest, src in prerequisites:
        adj[src].append(dest)

    state = [0] * num_courses  # 0=unvisited, 1=visiting, 2=safe

    def has_cycle(node):
        if state[node] == 1:
            return True
        if state[node] == 2:
            return False
        state[node] = 1
        for nxt in adj[node]:
            if has_cycle(nxt):
                return True
        state[node] = 2
        return False

    return not any(has_cycle(i) for i in range(num_courses))


print(can_finish(2, [[1, 0]]))          # True
print(can_finish(2, [[1, 0], [0, 1]]))  # False""",
            "javascript": """function canFinish(numCourses, prerequisites) {
    const adj = Array.from({ length: numCourses }, () => []);
    for (const [d, s] of prerequisites) adj[s].push(d);
    const state = new Array(numCourses).fill(0);

    function hasCycle(u) {
        if (state[u] === 1) return true;
        if (state[u] === 2) return false;
        state[u] = 1;
        for (const v of adj[u]) if (hasCycle(v)) return true;
        state[u] = 2;
        return false;
    }
    for (let i = 0; i < numCourses; i++) if (hasCycle(i)) return false;
    return true;
}

console.log(canFinish(2, [[1, 0]]));"""
        },
        "simplified": """# 3 colors: 0 = fresh, 1 = on active path, 2 = finished safe. Re-entering 1 means cycle."""
    },
    "segment_tree": {
        "title": "Segment Tree (Range Sum Query & Point Update)",
        "approach": "Store subtree sums in a flat 2N binary tree array so both range sum queries and single-element updates execute iteratively in O(log N).",
        "time": "O(N) build, O(log N) query/update",
        "space": "O(N)",
        "in": "nums = [2, 5, 1, 4, 9, 3], query(1, 5)",
        "out": "19 (5 + 1 + 4 + 9)",
        "code": {
            "python": """class SegmentTree:
    def __init__(self, nums):
        self.n = len(nums)
        self.tree = [0] * (2 * self.n)
        for i in range(self.n):
            self.tree[self.n + i] = nums[i]
        for i in range(self.n - 1, 0, -1):
            self.tree[i] = self.tree[2 * i] + self.tree[2 * i + 1]

    def update(self, index, value):
        pos = self.n + index
        self.tree[pos] = value
        while pos > 1:
            pos //= 2
            self.tree[pos] = self.tree[2 * pos] + self.tree[2 * pos + 1]

    def query_sum(self, left, right):  # Sum of [left, right)
        res = 0
        left += self.n
        right += self.n
        while left < right:
            if left & 1:
                res += self.tree[left]
                left += 1
            if right & 1:
                right -= 1
                res += self.tree[right]
            left //= 2
            right //= 2
        return res


st = SegmentTree([2, 5, 1, 4, 9, 3])
print(st.query_sum(1, 5))  # 19""",
            "javascript": """class SegmentTree {
    constructor(nums) {
        this.n = nums.length;
        this.tree = new Array(2 * this.n).fill(0);
        for (let i = 0; i < this.n; i++) this.tree[this.n + i] = nums[i];
        for (let i = this.n - 1; i > 0; i--) this.tree[i] = this.tree[2 * i] + this.tree[2 * i + 1];
    }
    update(idx, val) {
        let p = this.n + idx;
        this.tree[p] = val;
        while (p > 1) { p >>= 1; this.tree[p] = this.tree[2 * p] + this.tree[2 * p + 1]; }
    }
    querySum(l, r) {
        let res = 0;
        for (l += this.n, r += this.n; l < r; l >>= 1, r >>= 1) {
            if (l & 1) res += this.tree[l++];
            if (r & 1) res += this.tree[--r];
        }
        return res;
    }
}"""
        },
        "simplified": """# Store leaf array at indices n..2n-1, parents at i // 2 holding sum of children."""
    },
    "floyd_warshall": {
        "title": "Floyd-Warshall All-Pairs Shortest Paths",
        "approach": "Iteratively allow each vertex k as an intermediate stop and relax dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j]).",
        "time": "O(V^3)",
        "space": "O(V^2)",
        "in": "4 vertices weighted directed graph",
        "out": "All-pairs shortest distance matrix",
        "code": {
            "python": """def floyd_warshall(n, edges):
    INF = float("inf")
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)

    for k in range(n):
        for i in range(n):
            if dist[i][k] == INF:
                continue
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return dist


print(floyd_warshall(3, [(0, 1, 4), (1, 2, 2), (0, 2, 9)])[0][2])  # 6""",
            "javascript": """function floydWarshall(n, edges) {
    const INF = Infinity;
    const dist = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? 0 : INF)));
    for (const [u, v, w] of edges) dist[u][v] = Math.min(dist[u][v], w);
    for (let k = 0; k < n; k++) {
        for (let i = 0; i < n; i++) {
            for (let j = 0; j < n; j++) {
                dist[i][j] = Math.min(dist[i][j], dist[i][k] + dist[k][j]);
            }
        }
    }
    return dist;
}

console.log(floydWarshall(3, [[0, 1, 4], [1, 2, 2], [0, 2, 9]])[0][2]); // 6"""
        },
        "simplified": """# Try every midpoint k between i and j: if i->k->j beats i->j, update."""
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
    },
    "bst_implementation": {
        "approach": "Recursive BST: insert and search call themselves on the left or right child, and inorder traversal recurses left, visits the node, then recurses right.",
        "time": "O(h) per insert/search, O(n) inorder",
        "space": "O(h) recursion stack",
        "code": {
            "python": """class TreeNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


def insert(root, key):
    if root is None:
        return TreeNode(key)
    if key < root.key:
        root.left = insert(root.left, key)
    elif key > root.key:
        root.right = insert(root.right, key)
    return root


def search(root, key):
    if root is None:
        return False
    if key == root.key:
        return True
    return search(root.left, key) if key < root.key else search(root.right, key)


def inorder(root, out=None):
    if out is None:
        out = []
    if root is not None:
        inorder(root.left, out)
        out.append(root.key)
        inorder(root.right, out)
    return out


root = None
for value in [50, 30, 70, 20, 40, 60, 80]:
    root = insert(root, value)
print(inorder(root))     # [20, 30, 40, 50, 60, 70, 80]
print(search(root, 60))  # True""",
            "javascript": """class TreeNode {
    constructor(key) {
        this.key = key;
        this.left = null;
        this.right = null;
    }
}

function insert(root, key) {
    if (root === null) return new TreeNode(key);
    if (key < root.key) root.left = insert(root.left, key);
    else if (key > root.key) root.right = insert(root.right, key);
    return root;
}

function search(root, key) {
    if (root === null) return false;
    if (key === root.key) return true;
    return key < root.key ? search(root.left, key) : search(root.right, key);
}

function inorder(root, out = []) {
    if (root !== null) {
        inorder(root.left, out);
        out.push(root.key);
        inorder(root.right, out);
    }
    return out;
}

let root = null;
[50, 30, 70, 20, 40, 60, 80].forEach((value) => { root = insert(root, value); });
console.log(inorder(root));    // [20, 30, 40, 50, 60, 70, 80]
console.log(search(root, 60)); // true"""
        },
        "simplified": """# Ultra-simple beginner binary search tree
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None   # smaller values go here
        self.right = None  # bigger values go here


def add(node, value):
    # Step 1: Empty spot found, put the new value here
    if node is None:
        return Node(value)
    # Step 2: Smaller values go left, bigger values go right
    if value < node.value:
        node.left = add(node.left, value)
    else:
        node.right = add(node.right, value)
    return node


def find(node, value):
    # Step 3: Walk down the tree until we hit the value or an empty spot
    while node is not None:
        if value == node.value:
            return True
        if value < node.value:
            node = node.left
        else:
            node = node.right
    return False


def print_sorted(node):
    # Step 4: Left side first, then this node, then the right side
    if node is not None:
        print_sorted(node.left)
        print(node.value)
        print_sorted(node.right)


root = None
for number in [50, 30, 70, 20, 40]:
    root = add(root, number)
print_sorted(root)     # 20 30 40 50 70
print(find(root, 40))  # True"""
    },

    "height_of_tree": {
        "approach": "Iterative BFS: process the tree one level at a time with a queue and count how many levels there are.",
        "time": "O(n)",
        "space": "O(w) where w is the widest level",
        "code": {
            "python": """from collections import deque


class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def max_depth_bfs(root):
    if root is None:
        return 0
    queue = deque([root])
    depth = 0
    while queue:
        depth += 1
        for _ in range(len(queue)):  # everything currently queued is one level
            node = queue.popleft()
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
    return depth


root = TreeNode(3, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))
print(max_depth_bfs(root))  # 3""",
            "javascript": """class TreeNode {
    constructor(val, left = null, right = null) {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}

function maxDepthBfs(root) {
    if (root === null) return 0;
    let level = [root];
    let depth = 0;
    while (level.length > 0) {
        depth++;
        const next = [];
        for (const node of level) {
            if (node.left) next.push(node.left);
            if (node.right) next.push(node.right);
        }
        level = next;
    }
    return depth;
}

const root = new TreeNode(3, new TreeNode(9), new TreeNode(20, new TreeNode(15), new TreeNode(7)));
console.log(maxDepthBfs(root)); // 3"""
        },
        "simplified": """# Ultra-simple beginner tree height
class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def height(node):
    # Step 1: An empty tree has height 0
    if node is None:
        return 0
    # Step 2: Measure the left side and the right side
    left_height = height(node.left)
    right_height = height(node.right)
    # Step 3: Take the taller side and add 1 for this node
    if left_height > right_height:
        return left_height + 1
    return right_height + 1


root = Node(3, Node(9), Node(20, Node(15), Node(7)))
print(height(root))  # 3"""
    },

    "infix_to_postfix": {
        "approach": "Recursive descent: parse expressions and terms by precedence level (expression = term {+|- term}, term = factor {*|/ factor}, factor = operand or (expression)) and emit each operator after its operands.",
        "time": "O(n)",
        "space": "O(n) for the output and recursion depth",
        "code": {
            "python": """import re


def infix_to_postfix_rd(expression):
    tokens = re.findall(r"[A-Za-z0-9]+|[-+*/()]", expression)
    pos = 0
    output = []

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def factor():
        token = take()
        if token == "(":
            parse_expression()
            if peek() != ")":
                raise ValueError("Missing closing parenthesis")
            take()
        else:
            output.append(token)

    def term():
        factor()
        while peek() in ("*", "/"):
            op = take()
            factor()
            output.append(op)

    def parse_expression():
        term()
        while peek() in ("+", "-"):
            op = take()
            term()
            output.append(op)

    parse_expression()
    return " ".join(output)


print(infix_to_postfix_rd("A + B * (C - D) / E"))  # A B C D - * E / +""",
            "javascript": """function infixToPostfixRd(expression) {
    const tokens = expression.match(/[A-Za-z0-9]+|[-+*/()]/g) || [];
    let pos = 0;
    const output = [];
    const peek = () => (pos < tokens.length ? tokens[pos] : null);
    const take = () => tokens[pos++];

    function factor() {
        const token = take();
        if (token === "(") {
            parseExpression();
            if (peek() !== ")") throw new Error("Missing closing parenthesis");
            take();
        } else {
            output.push(token);
        }
    }

    function term() {
        factor();
        while (peek() === "*" || peek() === "/") {
            const op = take();
            factor();
            output.push(op);
        }
    }

    function parseExpression() {
        term();
        while (peek() === "+" || peek() === "-") {
            const op = take();
            term();
            output.push(op);
        }
    }

    parseExpression();
    return output.join(" ");
}

console.log(infixToPostfixRd("A + B * (C - D) / E")); // A B C D - * E / +"""
        },
        "simplified": """# Ultra-simple beginner infix to postfix (single letters, + - * / and brackets)
def simple_infix_to_postfix(expression):
    priority = {"+": 1, "-": 1, "*": 2, "/": 2}
    result = ""
    stack = []
    for ch in expression.replace(" ", ""):
        if ch.isalnum():
            # Step 1: Letters and digits go straight to the answer
            result += ch
        elif ch == "(":
            # Step 2: Remember where a bracket starts
            stack.append(ch)
        elif ch == ")":
            # Step 3: Pop operators until we reach the opening bracket
            while stack[-1] != "(":
                result += stack.pop()
            stack.pop()
        else:
            # Step 4: Pop operators that are at least as important as this one
            while stack and stack[-1] != "(" and priority[stack[-1]] >= priority[ch]:
                result += stack.pop()
            stack.append(ch)
    # Step 5: Whatever is left on the stack goes to the end
    while stack:
        result += stack.pop()
    return result


print(simple_infix_to_postfix("A+B*(C-D)"))  # ABCD-*+"""
    },

    "evaluate_postfix": {
        "approach": "Recursive evaluation from the right: the last token is the root operator, so evaluate its right operand subtree first, then its left operand subtree, consuming tokens backwards.",
        "time": "O(n)",
        "space": "O(n) recursion depth in the worst case",
        "code": {
            "python": """def evaluate_postfix_recursive(expression):
    tokens = expression.split()

    def evaluate():
        if not tokens:
            raise ValueError("Malformed expression: not enough operands")
        token = tokens.pop()
        if token in "+-*/" and len(token) == 1:
            right = evaluate()
            left = evaluate()
            if token == "+":
                return left + right
            if token == "-":
                return left - right
            if token == "*":
                return left * right
            if right == 0:
                raise ZeroDivisionError("Division by zero")
            return left / right
        return float(token)

    result = evaluate()
    if tokens:
        raise ValueError("Malformed expression: leftover operands")
    return int(result) if result.is_integer() else result


print(evaluate_postfix_recursive("2 3 1 * + 9 -"))  # -4""",
            "javascript": """function evaluatePostfixRecursive(expression) {
    const tokens = expression.trim().split(/ +/);

    function evaluate() {
        if (tokens.length === 0) throw new Error("Malformed expression: not enough operands");
        const token = tokens.pop();
        if (["+", "-", "*", "/"].includes(token)) {
            const right = evaluate();
            const left = evaluate();
            if (token === "+") return left + right;
            if (token === "-") return left - right;
            if (token === "*") return left * right;
            if (right === 0) throw new Error("Division by zero");
            return left / right;
        }
        return Number(token);
    }

    const result = evaluate();
    if (tokens.length > 0) throw new Error("Malformed expression: leftover operands");
    return result;
}

console.log(evaluatePostfixRecursive("2 3 1 * + 9 -")); // -4"""
        },
        "simplified": """# Ultra-simple beginner postfix evaluation
def simple_evaluate_postfix(expression):
    stack = []
    for token in expression.split():
        if token in ["+", "-", "*", "/"]:
            # Step 1: Take the two most recent numbers (the right one comes off first)
            right = stack.pop()
            left = stack.pop()
            # Step 2: Do the maths and put the answer back
            if token == "+":
                stack.append(left + right)
            elif token == "-":
                stack.append(left - right)
            elif token == "*":
                stack.append(left * right)
            else:
                stack.append(left / right)
        else:
            # Step 3: Numbers simply go on the stack
            stack.append(int(token))
    # Step 4: The last number left is the answer
    return stack[0]


print(simple_evaluate_postfix("2 3 1 * + 9 -"))  # -4"""
    },

    "doubly_linked_list": {
        "approach": "Sentinel nodes: a dummy head and a dummy tail are always present, so every insert and delete is the same four-pointer splice with no special cases for an empty list or the ends.",
        "time": "O(1) insert/delete at a known node, O(n) search",
        "space": "O(n)",
        "code": {
            "python": """class Node:
    def __init__(self, data=None):
        self.data = data
        self.prev = None
        self.next = None


class SentinelDLL:
    def __init__(self):
        self.head = Node()  # dummy head
        self.tail = Node()  # dummy tail
        self.head.next = self.tail
        self.tail.prev = self.head

    def _insert_between(self, data, before, after):
        node = Node(data)
        node.prev, node.next = before, after
        before.next = node
        after.prev = node
        return node

    def append(self, data):
        return self._insert_between(data, self.tail.prev, self.tail)

    def prepend(self, data):
        return self._insert_between(data, self.head, self.head.next)

    def delete(self, data):
        node = self.head.next
        while node is not self.tail:
            if node.data == data:
                node.prev.next = node.next
                node.next.prev = node.prev
                return True
            node = node.next
        return False

    def to_list(self):
        items, node = [], self.head.next
        while node is not self.tail:
            items.append(node.data)
            node = node.next
        return items


dll = SentinelDLL()
for value in [10, 20, 30]:
    dll.append(value)
dll.prepend(5)
dll.delete(20)
print(dll.to_list())  # [5, 10, 30]""",
            "javascript": """class Node {
    constructor(data = null) {
        this.data = data;
        this.prev = null;
        this.next = null;
    }
}

class SentinelDLL {
    constructor() {
        this.head = new Node(); // dummy head
        this.tail = new Node(); // dummy tail
        this.head.next = this.tail;
        this.tail.prev = this.head;
    }

    insertBetween(data, before, after) {
        const node = new Node(data);
        node.prev = before;
        node.next = after;
        before.next = node;
        after.prev = node;
        return node;
    }

    append(data) { return this.insertBetween(data, this.tail.prev, this.tail); }
    prepend(data) { return this.insertBetween(data, this.head, this.head.next); }

    delete(data) {
        for (let node = this.head.next; node !== this.tail; node = node.next) {
            if (node.data === data) {
                node.prev.next = node.next;
                node.next.prev = node.prev;
                return true;
            }
        }
        return false;
    }

    toList() {
        const items = [];
        for (let node = this.head.next; node !== this.tail; node = node.next) items.push(node.data);
        return items;
    }
}

const dll = new SentinelDLL();
[10, 20, 30].forEach((value) => dll.append(value));
dll.prepend(5);
dll.delete(20);
console.log(dll.toList()); // [5, 10, 30]"""
        },
        "simplified": """# Ultra-simple beginner doubly linked list
class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None  # arrow to the node before
        self.next = None  # arrow to the node after


# Step 1: Make three nodes
first = Node(10)
second = Node(20)
third = Node(30)

# Step 2: Link them both ways
first.next = second
second.prev = first
second.next = third
third.prev = second

# Step 3: Delete the middle node by connecting its neighbours to each other
second.prev.next = second.next
second.next.prev = second.prev

# Step 4: Walk forward from the first node
node = first
while node is not None:
    print(node.value)  # 10 then 30
    node = node.next"""
    },

    "circular_queue": {
        "approach": "Front and rear pointers with one spare slot: allocate capacity + 1 cells, treat front == rear as empty and (rear + 1) % size == front as full, so no separate count is needed.",
        "time": "O(1) enqueue and dequeue",
        "space": "O(capacity)",
        "code": {
            "python": """class CircularQueueTwoPointers:
    def __init__(self, capacity):
        self.size = capacity + 1  # one slot stays empty to tell full from empty
        self.items = [None] * self.size
        self.front = 0
        self.rear = 0

    def is_empty(self):
        return self.front == self.rear

    def is_full(self):
        return (self.rear + 1) % self.size == self.front

    def enqueue(self, value):
        if self.is_full():
            return False
        self.items[self.rear] = value
        self.rear = (self.rear + 1) % self.size
        return True

    def dequeue(self):
        if self.is_empty():
            return None
        value = self.items[self.front]
        self.front = (self.front + 1) % self.size
        return value


q = CircularQueueTwoPointers(3)
print([q.enqueue(v) for v in [1, 2, 3, 4]])  # [True, True, True, False]
print(q.dequeue(), q.enqueue(4))             # 1 True""",
            "javascript": """class CircularQueueTwoPointers {
    constructor(capacity) {
        this.size = capacity + 1; // one slot stays empty to tell full from empty
        this.items = new Array(this.size).fill(null);
        this.front = 0;
        this.rear = 0;
    }

    isEmpty() { return this.front === this.rear; }
    isFull() { return (this.rear + 1) % this.size === this.front; }

    enqueue(value) {
        if (this.isFull()) return false;
        this.items[this.rear] = value;
        this.rear = (this.rear + 1) % this.size;
        return true;
    }

    dequeue() {
        if (this.isEmpty()) return null;
        const value = this.items[this.front];
        this.front = (this.front + 1) % this.size;
        return value;
    }
}

const q = new CircularQueueTwoPointers(3);
console.log([1, 2, 3, 4].map((v) => q.enqueue(v))); // [true, true, true, false]
console.log(q.dequeue(), q.enqueue(4));             // 1 true"""
        },
        "simplified": """# Ultra-simple beginner circular queue
size = 3
slots = [None, None, None]
front = 0   # where we take items out
count = 0   # how many items are inside


def add(value):
    global count
    if count == size:
        print("Queue is full")
        return
    # Step 1: The next free slot wraps around with %
    rear = (front + count) % size
    slots[rear] = value
    count += 1


def remove():
    global front, count
    if count == 0:
        print("Queue is empty")
        return None
    # Step 2: Take the front item and move front forward (wrapping around)
    value = slots[front]
    front = (front + 1) % size
    count -= 1
    return value


add(1)
add(2)
add(3)
add(4)          # Queue is full
print(remove()) # 1
add(4)          # fits in the slot that 1 left behind"""
    },

    "kth_smallest_largest": {
        "approach": "Heap: heapq.nsmallest/nlargest (or a size-k heap) keeps only k candidates, so the k-th smallest is the largest of the k smallest and the k-th largest is the smallest of the k largest.",
        "time": "O(n log k)",
        "space": "O(k)",
        "code": {
            "python": """import heapq


def kth_smallest_heap(nums, k):
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    return heapq.nsmallest(k, nums)[-1]


def kth_largest_heap(nums, k):
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    heap = []
    for value in nums:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)  # drop the smallest, keep the k largest
    return heap[0]


nums = [7, 10, 4, 3, 20, 15]
print(kth_smallest_heap(nums, 3))  # 7
print(kth_largest_heap(nums, 3))   # 10""",
            "javascript": """// Minimal binary min-heap (no external packages)
class MinHeap {
    constructor() { this.data = []; }
    size() { return this.data.length; }
    peek() { return this.data[0]; }
    push(value) {
        const a = this.data;
        a.push(value);
        let i = a.length - 1;
        while (i > 0) {
            const parent = (i - 1) >> 1;
            if (a[parent] <= a[i]) break;
            [a[parent], a[i]] = [a[i], a[parent]];
            i = parent;
        }
    }
    pop() {
        const a = this.data;
        const top = a[0];
        const last = a.pop();
        if (a.length > 0) {
            a[0] = last;
            let i = 0;
            while (true) {
                const l = 2 * i + 1;
                const r = l + 1;
                let smallest = i;
                if (l < a.length && a[l] < a[smallest]) smallest = l;
                if (r < a.length && a[r] < a[smallest]) smallest = r;
                if (smallest === i) break;
                [a[smallest], a[i]] = [a[i], a[smallest]];
                i = smallest;
            }
        }
        return top;
    }
}

function kthLargestHeap(nums, k) {
    if (k < 1 || k > nums.length) throw new Error("k must be between 1 and nums.length");
    const heap = new MinHeap();
    for (const value of nums) {
        heap.push(value);
        if (heap.size() > k) heap.pop(); // drop the smallest, keep the k largest
    }
    return heap.peek();
}

function kthSmallestHeap(nums, k) {
    // The k-th smallest is the k-th largest of the negated values
    return -kthLargestHeap(nums.map((v) => -v), k);
}

const nums = [7, 10, 4, 3, 20, 15];
console.log(kthSmallestHeap(nums, 3)); // 7
console.log(kthLargestHeap(nums, 3));  // 10"""
        },
        "simplified": """# Ultra-simple beginner k-th smallest and largest
def simple_kth(numbers, k):
    # Step 1: Sort a copy from smallest to largest
    ordered = sorted(numbers)
    # Step 2: k-th smallest is at position k - 1 (lists start at 0)
    kth_smallest = ordered[k - 1]
    # Step 3: k-th largest is k places from the end
    kth_largest = ordered[-k]
    return kth_smallest, kth_largest


print(simple_kth([7, 10, 4, 3, 20, 15], 3))  # (7, 10)"""
    },

    "longest_common_subsequence": {
        "approach": "Space-optimized DP: row i only depends on row i - 1, so keep two rows of length n + 1 and swap them, which cuts the extra memory to O(min(m, n)).",
        "time": "O(m * n)",
        "space": "O(n)",
        "code": {
            "python": """def lcs_length(text1, text2):
    if len(text2) > len(text1):
        text1, text2 = text2, text1  # keep the shorter string in the row
    previous = [0] * (len(text2) + 1)
    for ch1 in text1:
        current = [0] * (len(text2) + 1)
        for j, ch2 in enumerate(text2, start=1):
            if ch1 == ch2:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(previous[j], current[j - 1])
        previous = current
    return previous[-1]


print(lcs_length("abcde", "ace"))  # 3""",
            "javascript": """function lcsLength(text1, text2) {
    if (text2.length > text1.length) [text1, text2] = [text2, text1]; // shorter string in the row
    let previous = new Array(text2.length + 1).fill(0);
    for (const ch1 of text1) {
        const current = new Array(text2.length + 1).fill(0);
        for (let j = 1; j <= text2.length; j++) {
            if (ch1 === text2[j - 1]) current[j] = previous[j - 1] + 1;
            else current[j] = Math.max(previous[j], current[j - 1]);
        }
        previous = current;
    }
    return previous[text2.length];
}

console.log(lcsLength("abcde", "ace")); // 3"""
        },
        "simplified": """# Ultra-simple beginner longest common subsequence
def simple_lcs(a, b):
    # Step 1: Make a grid of zeros with one extra row and column
    rows = len(a) + 1
    cols = len(b) + 1
    grid = []
    for _ in range(rows):
        grid.append([0] * cols)

    # Step 2: Fill the grid one cell at a time
    for i in range(1, rows):
        for j in range(1, cols):
            if a[i - 1] == b[j - 1]:
                # Same letter: one more than the diagonal cell
                grid[i][j] = grid[i - 1][j - 1] + 1
            else:
                # Different letters: copy the bigger neighbour (above or left)
                grid[i][j] = max(grid[i - 1][j], grid[i][j - 1])

    # Step 3: The bottom-right cell holds the answer
    return grid[rows - 1][cols - 1]


print(simple_lcs("abcde", "ace"))  # 3"""
    },

    "knapsack_01": {
        "approach": "1D DP array: keep a single row dp[w] and loop the capacity from high to low for each item, so every item is counted at most once.",
        "time": "O(n * W)",
        "space": "O(W)",
        "code": {
            "python": """def knapsack_01_1d(weights, values, capacity):
    dp = [0] * (capacity + 1)
    for weight, value in zip(weights, values):
        for w in range(capacity, weight - 1, -1):  # go backwards so each item is used once
            dp[w] = max(dp[w], dp[w - weight] + value)
    return dp[capacity]


print(knapsack_01_1d([1, 3, 4, 5], [1, 4, 5, 7], 7))  # 9""",
            "javascript": """function knapsack01OneRow(weights, values, capacity) {
    const dp = new Array(capacity + 1).fill(0);
    for (let i = 0; i < weights.length; i++) {
        for (let w = capacity; w >= weights[i]; w--) { // go backwards so each item is used once
            dp[w] = Math.max(dp[w], dp[w - weights[i]] + values[i]);
        }
    }
    return dp[capacity];
}

console.log(knapsack01OneRow([1, 3, 4, 5], [1, 4, 5, 7], 7)); // 9"""
        },
        "simplified": """# Ultra-simple beginner 0/1 knapsack (try every choice with recursion)
def simple_knapsack(weights, values, capacity, index=0):
    # Step 1: No items left or no space left means no more value
    if index == len(weights) or capacity == 0:
        return 0
    # Step 2: Option A, skip this item
    skip = simple_knapsack(weights, values, capacity, index + 1)
    # Step 3: Option B, take this item if it fits
    take = 0
    if weights[index] <= capacity:
        take = values[index] + simple_knapsack(weights, values, capacity - weights[index], index + 1)
    # Step 4: Keep the better option
    return max(skip, take)


print(simple_knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7))  # 9"""
    },

    "matrix_multiplication": {
        "approach": "Transpose and dot product: zip(*B) gives the columns of B, so each result cell is the sum of a row of A multiplied element-wise with a column of B.",
        "time": "O(R1 * C1 * C2)",
        "space": "O(R1 * C2) plus O(C1 * C2) for the transposed copy",
        "code": {
            "python": """def multiply_matrices_zip(A, B):
    if not A or not B or len(A[0]) != len(B):
        raise ValueError("columns of A must equal rows of B")
    columns = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in columns] for row in A]


print(multiply_matrices_zip([[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 10], [11, 12]]))  # [[58, 64], [139, 154]]""",
            "javascript": """function multiplyMatricesMap(A, B) {
    if (!A.length || !B.length || A[0].length !== B.length) {
        throw new Error("columns of A must equal rows of B");
    }
    const columns = B[0].map((_, j) => B.map((row) => row[j]));
    return A.map((row) => columns.map((col) => row.reduce((sum, a, k) => sum + a * col[k], 0)));
}

console.log(multiplyMatricesMap([[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 10], [11, 12]])); // [[58, 64], [139, 154]]"""
        },
        "simplified": """# Ultra-simple beginner matrix multiplication
def simple_matrix_multiply(a, b):
    # Step 1: Check the sizes fit (columns of a must equal rows of b)
    if len(a[0]) != len(b):
        return "Cannot multiply: columns of the first matrix must equal rows of the second"

    # Step 2: Make an empty answer grid filled with zeros
    answer = []
    for i in range(len(a)):
        answer.append([0] * len(b[0]))

    # Step 3: Each cell = row of a times column of b, added up
    for i in range(len(a)):
        for j in range(len(b[0])):
            for k in range(len(b)):
                answer[i][j] += a[i][k] * b[k][j]
    return answer


print(simple_matrix_multiply([[1, 2], [3, 4]], [[5, 6], [7, 8]]))  # [[19, 22], [43, 50]]"""
    },

    "file_handling": {
        "approach": "JSON structured data persistence using python's built-in json module with indent formatting.",
        "time": "O(n)",
        "space": "O(n)",
        "code": {
            "python": """import json

def json_file_operations(filepath, data_dict):
    # Save structured JSON
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data_dict, f, indent=2)

    # Load structured JSON back
    with open(filepath, "r", encoding="utf-8") as f:
        loaded = json.load(f)

    return loaded"""
        },
        "simplified": """# Ultra-simple beginner file read and write
def simple_write_and_read(filename, text):
    # Step 1: Write text to a file
    with open(filename, "w") as file:
        file.write(text)

    # Step 2: Read it back
    with open(filename, "r") as file:
        content = file.read()

    return content"""
    },

    "sqlite_crud": {
        "approach": "SQLite connection context manager for automatic commit and rollback transaction management.",
        "time": "O(1) lookups",
        "space": "O(1)",
        "code": {
            "python": """import sqlite3

def safe_sqlite_transaction(db_path, user_name, user_email):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (user_name, user_email))
        # Automatically committed on block exit, rolled back on exception
        return cursor.lastrowid"""
        },
        "simplified": """# Ultra-simple beginner SQLite
import sqlite3

# 1. Connect
conn = sqlite3.connect("test.db")
c = conn.cursor()

# 2. Run query
c.execute("CREATE TABLE IF NOT EXISTS notes (text TEXT)")
c.execute("INSERT INTO notes VALUES ('my first note')")
conn.commit()

# 3. Read
c.execute("SELECT * FROM notes")
print(c.fetchall())
conn.close()"""
    },

    "rest_api_endpoint": {
        "approach": "Flask micro-framework REST API implementation with route decorators and jsonify responses.",
        "time": "O(1) dispatch",
        "space": "O(k)",
        "code": {
            "python": """from flask import Flask, request, jsonify

app = Flask(__name__)
todos = {}

@app.route("/todos", methods=["GET"])
def get_todos():
    return jsonify(todos)

@app.route("/todos", methods=["POST"])
def add_todo():
    data = request.get_json() or {}
    new_id = len(todos) + 1
    todos[new_id] = data.get("title", "Untitled")
    return jsonify({"id": new_id, "title": todos[new_id]}), 201"""
        },
        "simplified": """# Ultra-simple beginner REST API concept using Python dictionary
endpoints = {
    "GET /hello": lambda: {"message": "Hello World!"},
    "GET /time": lambda: {"time": "12:00 PM"}
}

def simulate_request(route):
    handler = endpoints.get(route)
    return handler() if handler else {"error": "404 Not Found"}"""
    },

    "regex_validator": {
        "approach": "Granular format validation returning specific diagnostic error messages on failure.",
        "time": "O(n)",
        "space": "O(1)",
        "code": {
            "python": """import re

def validate_email_detailed(email: str):
    if not email or "@" not in email:
        return False, "Missing @ symbol."
    if not re.match(r"^[^@]+@[^@]+\\.[^@]+$", email):
        return False, "Invalid email domain structure."
    return True, "Valid email." """
        },
        "simplified": """# Ultra-simple beginner email check
def simple_is_email(text):
    # Check basic email rules
    return "@" in text and "." in text and not text.startswith("@")"""
    },

    "custom_exception": {
        "approach": "Full try-except-else-finally pattern for comprehensive error recovery and resource cleanup.",
        "time": "O(1)",
        "space": "O(1)",
        "code": {
            "python": """def safe_divide_and_cleanup(a, b):
    result = None
    try:
        result = a / b
    except ZeroDivisionError as err:
        print(f"Handled error: {err}")
    else:
        print("Division completed successfully.")
    finally:
        print("Cleanup operations executed.")
    return result"""
        },
        "simplified": """# Ultra-simple beginner error handling
def simple_safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero!"""
    },
    "web_scraper": {
        "approach": "Use the requests library in Python (pip install requests, free and open source) with a Session, a timeout and raise_for_status(); in Node use the built-in https module with callbacks. Both read the page title with plain string search, which is easier to follow than a parser.",
        "time": "O(n) in the response size",
        "space": "O(n)",
        "code": {
            "python": """import requests  # pip install requests

session = requests.Session()
session.headers["User-Agent"] = "TinyBrainsBot/1.0 (+https://example.com/contact)"


def get_title(url):
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()  # turns 4xx/5xx into an exception
    except requests.RequestException as err:
        return f"Request failed: {err}"
    html = response.text
    start = html.find("<title>")
    end = html.find("</title>")
    if start == -1 or end == -1:
        return "(no title)"
    return html[start + len("<title>"):end].strip()


def post_json(url, data):
    try:
        response = session.post(url, json=data, timeout=10)  # json= sets the Content-Type header
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        return {"error": str(err)}


if __name__ == "__main__":
    print(get_title("https://example.com"))                     # Example Domain
    print(post_json("https://httpbin.org/post", {"name": "Ada"}))""",
            "javascript": """// Node built-in https module (callback style), no packages needed.
const https = require("https");

function getPage(url) {
    return new Promise((resolve, reject) => {
        const request = https.get(url, { headers: { "User-Agent": "TinyBrainsBot/1.0" }, timeout: 10000 }, (res) => {
            if (res.statusCode < 200 || res.statusCode >= 300) {
                res.resume(); // discard the body
                reject(new Error(`HTTP ${res.statusCode}`));
                return;
            }
            let html = "";
            res.setEncoding("utf8");
            res.on("data", (chunk) => { html += chunk; });
            res.on("end", () => resolve(html));
        });
        request.on("timeout", () => request.destroy(new Error("timed out")));
        request.on("error", reject);
    });
}

getPage("https://example.com")
    .then((html) => {
        const start = html.indexOf("<title>");
        const end = html.indexOf("</title>");
        console.log(start === -1 ? "(no title)" : html.slice(start + 7, end).trim()); // Example Domain
    })
    .catch((err) => console.error("Request failed:", err.message));"""
        },
        "simplified": """# Ultra-simple beginner web page download (standard library only)
from urllib.request import urlopen


def get_page_title(url):
    try:
        # Step 1: Download the page (give up after 10 seconds)
        with urlopen(url, timeout=10) as response:
            html = response.read().decode("utf-8", errors="replace")
    except Exception as error:
        # Step 2: Network problems should not crash the program
        return "Could not download: " + str(error)
    # Step 3: Find the text between <title> and </title>
    start = html.find("<title>") + len("<title>")
    end = html.find("</title>")
    return html[start:end].strip()


print(get_page_title("https://example.com"))  # Example Domain"""
    },

    "password_hashing": {
        "approach": "scrypt key derivation (memory-hard, so GPU attacks cost more) from the standard library: hashlib.scrypt in Python and crypto.scrypt in Node, with a random salt and a constant-time compare.",
        "time": "O(N * r) per hash for cost parameter N = 2^14, r = 8",
        "space": "O(N * r), about 16 MB per hash by design",
        "code": {
            "python": """import hashlib
import hmac
import secrets

N, R, P = 2 ** 14, 8, 1  # cost, block size, parallelism


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=N, r=R, p=P, dklen=32)
    return f"scrypt${N}${R}${P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        name, n, r, p, salt_hex, hash_hex = stored.split("$")
        digest = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt_hex),
                                n=int(n), r=int(r), p=int(p), dklen=32)
    except ValueError:
        return False
    return name == "scrypt" and hmac.compare_digest(digest.hex(), hash_hex)


stored = hash_password("correct horse battery staple")
print(verify_password("correct horse battery staple", stored))  # True
print(verify_password("wrong password", stored))                # False""",
            "javascript": """const crypto = require("crypto");
const { promisify } = require("util");
const scrypt = promisify(crypto.scrypt);

const N = 16384, R = 8, P = 1; // cost, block size, parallelism

async function hashPassword(password) {
    const salt = crypto.randomBytes(16);
    const digest = await scrypt(password, salt, 32, { N, r: R, p: P });
    return `scrypt$${N}$${R}$${P}$${salt.toString("hex")}$${digest.toString("hex")}`;
}

async function verifyPassword(password, stored) {
    const [name, n, r, p, saltHex, hashHex] = stored.split("$");
    if (name !== "scrypt" || !hashHex) return false;
    const expected = Buffer.from(hashHex, "hex");
    const digest = await scrypt(password, Buffer.from(saltHex, "hex"), expected.length,
                                { N: Number(n), r: Number(r), p: Number(p) });
    return crypto.timingSafeEqual(digest, expected);
}

(async () => {
    const stored = await hashPassword("correct horse battery staple");
    console.log(await verifyPassword("correct horse battery staple", stored)); // true
    console.log(await verifyPassword("wrong password", stored));               // false
})();"""
        },
        "simplified": """# Ultra-simple beginner password hashing (standard library only)
import hashlib
import hmac
import os


def make_hash(password):
    # Step 1: A random salt makes identical passwords produce different hashes
    salt = os.urandom(16)
    # Step 2: PBKDF2 runs SHA-256 many times on purpose, so guessing is slow
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)
    # Step 3: Save the salt together with the hash
    return salt, hashed


def check_password(password, salt, saved_hash):
    # Step 4: Repeat the same steps with the saved salt and compare safely
    new_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)
    return hmac.compare_digest(new_hash, saved_hash)


salt, saved = make_hash("secret123")
print(check_password("secret123", salt, saved))  # True
print(check_password("guess", salt, saved))      # False
# Never store the plain password or a single plain SHA-256 of it."""
    },

    "async_concurrency": {
        "approach": "Handle results as soon as each task finishes: asyncio.as_completed in Python and Promise.allSettled in JavaScript, which reports every success and failure without needing per-task try/catch.",
        "time": "O(n) tasks; wall-clock about max(delay)",
        "space": "O(n)",
        "code": {
            "python": """import asyncio


async def fetch_data(task_id, delay):
    await asyncio.sleep(delay)
    if task_id == 3:
        raise ValueError(f"task {task_id} failed")
    return f"task {task_id} finished after {delay}s"


async def main():
    jobs = [(1, 0.3), (2, 0.2), (3, 0.1), (4, 0.3)]
    tasks = [asyncio.create_task(fetch_data(t, d)) for t, d in jobs]
    for next_done in asyncio.as_completed(tasks):  # yields in finishing order
        try:
            print("ok:", await next_done)
        except ValueError as err:
            print("error:", err)


asyncio.run(main())  # task 3 error first, then task 2, then tasks 1 and 4""",
            "javascript": """const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function fetchData(taskId, delayMs) {
    await sleep(delayMs);
    if (taskId === 3) throw new Error(`task ${taskId} failed`);
    return `task ${taskId} finished after ${delayMs}ms`;
}

(async () => {
    const jobs = [[1, 300], [2, 200], [3, 100], [4, 300]];
    const results = await Promise.allSettled(jobs.map(([id, ms]) => fetchData(id, ms)));
    for (const r of results) {
        console.log(r.status === "fulfilled" ? `ok: ${r.value}` : `error: ${r.reason.message}`);
    }
})();"""
        },
        "simplified": """# Ultra-simple beginner async example
import asyncio


async def cook(dish, seconds):
    print("Start", dish)
    await asyncio.sleep(seconds)  # waiting here lets other tasks run
    print("Done", dish)
    return dish


async def main():
    # Both dishes cook at the same time, so this takes 2 seconds, not 3
    results = await asyncio.gather(cook("rice", 2), cook("tea", 1))
    print(results)  # ['rice', 'tea']


asyncio.run(main())"""
    },

    "cli_arg_parser": {
        "approach": "Manual parsing of sys.argv / process.argv: walk the list once, treat words starting with '-' as flags, read the next item for flags that take a value, and print your own help text. This shows what argparse does behind the scenes.",
        "time": "O(a)",
        "space": "O(a)",
        "code": {
            "python": """import sys

HELP = '''Usage: python greet.py <name> [--times N] [--upper] [--help]
  --times N   how many times to greet (default: 1)
  --upper     print the greeting in capitals'''


def parse(argv):
    options = {"name": None, "times": 1, "upper": False}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            print(HELP)
            sys.exit(0)
        elif arg in ("-n", "--times"):
            if i + 1 >= len(argv) or not argv[i + 1].isdigit():
                sys.exit("error: --times needs a whole number")
            options["times"] = int(argv[i + 1])
            i += 1  # skip the value we just read
        elif arg in ("-u", "--upper"):
            options["upper"] = True
        elif arg.startswith("-"):
            sys.exit(f"error: unknown option {arg}")
        else:
            options["name"] = arg
        i += 1
    if options["name"] is None:
        sys.exit("error: a name is required")
    return options


if __name__ == "__main__":
    opts = parse(sys.argv[1:])
    message = f"Hello, {opts['name']}!"
    for _ in range(opts["times"]):
        print(message.upper() if opts["upper"] else message)""",
            "javascript": """const HELP = "Usage: node greet.js <name> [--times N] [--upper] [--help]";

function parse(argv) {
    const options = { name: null, times: 1, upper: false };
    for (let i = 0; i < argv.length; i++) {
        const arg = argv[i];
        if (arg === "-h" || arg === "--help") {
            console.log(HELP);
            process.exit(0);
        } else if (arg === "-n" || arg === "--times") {
            const value = Number(argv[++i]); // read the next item as the value
            if (!Number.isInteger(value) || value < 1) throw new Error("--times needs a whole number");
            options.times = value;
        } else if (arg === "-u" || arg === "--upper") {
            options.upper = true;
        } else if (arg.startsWith("-")) {
            throw new Error(`unknown option ${arg}`);
        } else {
            options.name = arg;
        }
    }
    if (!options.name) throw new Error("a name is required");
    return options;
}

try {
    const opts = parse(process.argv.slice(2));
    const message = `Hello, ${opts.name}!`;
    for (let i = 0; i < opts.times; i++) console.log(opts.upper ? message.toUpperCase() : message);
} catch (err) {
    console.error(`error: ${err.message}`);
    console.error(HELP);
    process.exitCode = 2;
}"""
        },
        "simplified": """# Ultra-simple beginner command-line arguments
import sys

# sys.argv is a list: [script name, first argument, second argument, ...]
# Run it like:  python hello.py Ada
if len(sys.argv) < 2:
    print("Please give a name, for example: python hello.py Ada")
else:
    name = sys.argv[1]
    print("Hello,", name)"""
    },

    "singleton_pattern": {
        "approach": "Python: a metaclass that keeps one instance per class behind a lock, so any class can become a singleton by adding metaclass=SingletonMeta. JavaScript: an ES module or closure that creates one frozen object, because modules are evaluated only once and cached.",
        "time": "O(1) per access",
        "space": "O(1) per singleton class",
        "code": {
            "python": """import threading


class SingletonMeta(type):
    _instances = {}
    _lock = threading.Lock()

    def __call__(cls, *args, **kwargs):
        with cls._lock:
            if cls not in cls._instances:
                cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class Database(metaclass=SingletonMeta):
    def __init__(self, url="sqlite:///app.db"):
        self.url = url  # runs only once, on first creation


first = Database()
second = Database("postgres://ignored")
print(first is second)  # True
print(second.url)       # sqlite:///app.db""",
            "javascript": """// config.js -- an ES module is evaluated once and then cached by the runtime,
// so every file that imports it gets this same object.
const config = (() => {
    const settings = { debug: false, theme: "light" };
    return Object.freeze({
        get: (key) => settings[key],
        set: (key, value) => { settings[key] = value; },
    });
})();

// export default config;   // in a real module file

const a = config;
const b = config;
a.set("debug", true);
console.log(a === b, b.get("debug")); // true true"""
        },
        "simplified": """# Ultra-simple beginner singleton
class Settings:
    _only_one = None  # the single shared object lives here

    @staticmethod
    def get():
        # Step 1: Create the object the first time only
        if Settings._only_one is None:
            Settings._only_one = Settings()
            Settings._only_one.theme = "light"
        # Step 2: Every later call returns the same object
        return Settings._only_one


a = Settings.get()
b = Settings.get()
b.theme = "dark"
print(a is b)   # True
print(a.theme)  # dark"""
    },

    "factory_pattern": {
        "approach": "Classic Factory Method (GoF): an abstract creator class declares create_notifier(), each subclass overrides it to build its own product, and shared logic in the base class works with whatever product the subclass returns.",
        "time": "O(1) per creation",
        "space": "O(1)",
        "code": {
            "python": """from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, message): ...


class EmailNotifier(Notifier):
    def send(self, message):
        return f"Email: {message}"


class SmsNotifier(Notifier):
    def send(self, message):
        return f"SMS: {message}"


class AlertService(ABC):
    @abstractmethod
    def create_notifier(self) -> Notifier:  # the factory method
        ...

    def alert(self, message):
        notifier = self.create_notifier()  # base class does not know the concrete type
        return notifier.send(message.upper())


class EmailAlertService(AlertService):
    def create_notifier(self):
        return EmailNotifier()


class SmsAlertService(AlertService):
    def create_notifier(self):
        return SmsNotifier()


for service in [EmailAlertService(), SmsAlertService()]:
    print(service.alert("server down"))
# Email: SERVER DOWN
# SMS: SERVER DOWN""",
            "javascript": """class EmailNotifier { send(message) { return `Email: ${message}`; } }
class SmsNotifier { send(message) { return `SMS: ${message}`; } }

class AlertService {
    createNotifier() { // the factory method
        throw new Error("createNotifier() must be implemented by a subclass");
    }
    alert(message) {
        return this.createNotifier().send(message.toUpperCase());
    }
}

class EmailAlertService extends AlertService { createNotifier() { return new EmailNotifier(); } }
class SmsAlertService extends AlertService { createNotifier() { return new SmsNotifier(); } }

for (const service of [new EmailAlertService(), new SmsAlertService()]) {
    console.log(service.alert("server down"));
}
// Email: SERVER DOWN
// SMS: SERVER DOWN"""
        },
        "simplified": """# Ultra-simple beginner factory
class Dog:
    def speak(self):
        return "Woof"


class Cat:
    def speak(self):
        return "Meow"


def make_animal(kind):
    # The factory decides which class to build, so callers never pick classes themselves
    if kind == "dog":
        return Dog()
    if kind == "cat":
        return Cat()
    raise ValueError("Unknown animal: " + kind)


for kind in ["dog", "cat"]:
    print(make_animal(kind).speak())  # Woof, then Meow"""
    }
}
