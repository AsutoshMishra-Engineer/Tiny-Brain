# Tiny Brains analytical reasoning engine.
# - REASONING_TOPICS: algorithmic, logical and distributed-systems reasoning topics. They use the
#   same shape as src/theory.py topics (detailed + simple answer) plus a "why" proof, and are merged
#   into THEORY_TOPICS there, so detection and the "explain simpler" follow-up work unchanged.
# - THEORY_WHY and CODE_WHY: the invariant or logical argument behind every theory answer and
#   every generated code solution, served by the "why?" / "explain why this works" follow-up.
# This module imports nothing from the rest of src, so theory.py and inference.py can both use it.
import re

REASONING_TOPICS = {
    "master_theorem": {
        "title": "Master Theorem for Recurrence Relations",
        "category": "Algorithm Analysis",
        "patterns": [r"\bmaster\s+(?:theorem|method)\b", r"\brecurrence\s+relations?\b",
                     r"\bsolv\w*\s+(?:the\s+|a\s+|this\s+)?recurrences?\b", r"\bt n = \d*\s*t n\b"],
        "detailed": """The Master Theorem gives the running time of divide-and-conquer recurrences of the form **T(n) = a T(n/b) + f(n)**, where a >= 1 subproblems of size n/b are solved and f(n) is the work to split and combine.

#### The Critical Exponent
- Compute **c* = log_b(a)**. The term n^c* is the total cost of the leaves of the recursion tree (there are a^(log_b n) = n^c* leaves).
- The answer depends on whether f(n) grows slower than, at the same rate as, or faster than n^c*.

#### Case 1: The leaves dominate
- If f(n) = O(n^c) for some c < c*, then **T(n) = Theta(n^c*)**.
- Example: Karatsuba multiplication, T(n) = 3T(n/2) + n. Here c* = log_2 3 = 1.585 and f(n) = n, so T(n) = **Theta(n^1.585)**.
- Example: Strassen, T(n) = 7T(n/2) + n^2 gives **Theta(n^2.807)**.

#### Case 2: Every level costs the same
- If f(n) = Theta(n^c* log^k n) with k >= 0, then **T(n) = Theta(n^c* log^(k+1) n)**.
- Example: merge sort, T(n) = 2T(n/2) + n. Here c* = 1 and f(n) = n, so T(n) = **Theta(n log n)**.
- Example: binary search, T(n) = T(n/2) + 1. Here c* = 0 and f(n) = 1, so T(n) = **Theta(log n)**.

#### Case 3: The root dominates
- If f(n) = Omega(n^c) for some c > c*, and the regularity condition a f(n/b) <= k f(n) holds for some k < 1, then **T(n) = Theta(f(n))**.
- Example: T(n) = 2T(n/2) + n^2. Here c* = 1 and f(n) = n^2, so T(n) = **Theta(n^2)**.

#### When It Does Not Apply
- Subproblems of unequal size, such as T(n) = T(n/3) + T(2n/3) + n (use a recursion tree or Akra-Bazzi).
- Subtract-and-conquer forms such as T(n) = T(n - 1) + n, which is Theta(n^2).
- Gaps between the cases, such as T(n) = 2T(n/2) + n / log n, which is Theta(n log log n).""",
        "simple": """Picture the recursion as a tree. The top does f(n) work, each level splits into a smaller pieces, and the bottom is full of tiny leaves.

The Master Theorem only asks one question: **where is most of the work?**

- **Mostly at the bottom** (many leaves, cheap splitting): the answer is the number of leaves, n^(log_b a). Karatsuba: Theta(n^1.585).
- **Spread evenly over every level**: the work per level times the number of levels, which adds a log n. Merge sort: Theta(n log n).
- **Mostly at the top** (expensive splitting): the top level wins, so the answer is f(n). 2T(n/2) + n^2 is Theta(n^2).

**In one line:** compare f(n) with n^(log_b a); whichever is bigger decides the answer, and a tie adds a log n.""",
        "why": """The theorem comes from summing the recursion tree level by level.

- **Level j** has a^j subproblems of size n / b^j, so it costs **a^j f(n / b^j)**. There are log_b n levels, and the last one has n^(log_b a) leaves.
- Write f(n) = n^c. Then level j costs n^c (a / b^c)^j, a **geometric series** with ratio r = a / b^c.
- **r > 1** (that is, c < log_b a): the series grows toward the leaves, and the last term dominates. That term is n^(log_b a), which is Case 1.
- **r = 1** (c = log_b a): all log_b n terms are equal, so the total is n^c log n, which is Case 2.
- **r < 1** (c > log_b a): the series shrinks, so the first term f(n) dominates, which is Case 3. The regularity condition a f(n/b) <= k f(n) is exactly the statement that the ratio stays below 1 for general f, not just powers of n.
- **Key fact used**: a geometric series is within a constant factor of its largest term whenever the ratio is not 1, and equals (number of terms) x (term) when the ratio is 1.""",
    },
    "byzantine_generals": {
        "title": "Byzantine Generals Problem and Byzantine Fault Tolerance",
        "category": "Distributed Systems",
        "patterns": [r"\bbyzantine\b", r"\bpbft\b", r"\bbft\s+consensus\b"],
        "detailed": """The Byzantine Generals Problem (Lamport, Shostak and Pease, 1982) asks how a group can agree on one plan when some members are traitors who may lie, send different messages to different peers, or stay silent.

#### The Requirements
- **Agreement**: all loyal generals decide the same plan.
- **Validity**: if the commander is loyal, every loyal general follows the commander's order.
- Faults are *arbitrary* (Byzantine): a faulty node can do anything, including colluding with other faulty nodes.

#### The Central Result
- With plain (unsigned, oral) messages, agreement is possible **only if n >= 3f + 1**, where n is the number of generals and f the number of traitors.
- **Three generals with one traitor cannot agree.** A loyal lieutenant who hears "attack" from the commander and "the commander told me retreat" from the other lieutenant cannot tell which of the two is lying.
- The Oral Messages algorithm OM(f) solves it for n >= 3f + 1 in f + 1 rounds of message exchange.
- With **signed messages** (forgery is impossible), agreement is possible for any number of traitors, because a traitor can no longer misquote a loyal general.

#### Practical Byzantine Fault Tolerance
- Protocols such as PBFT tolerate f faulty replicas out of 3f + 1 and commit a request once **2f + 1** replicas confirm it.
- Used where nodes cannot trust each other: blockchains, aircraft and spacecraft control, and multi-party financial systems.
- Ordinary databases usually assume **crash faults** only (nodes stop but never lie). Raft and Paxos handle those with just 2f + 1 nodes.""",
        "simple": """Imagine several army generals around a city. They must all attack together or all retreat; a half attack is a disaster. They can only send messengers, and some generals are traitors who lie.

- With **3 generals and 1 traitor**, a loyal general hears two different stories and cannot know who is lying, so agreement is impossible.
- You need **more than three times as many generals as traitors** (4 generals for 1 traitor, 7 for 2) for the honest ones to outvote the lies.
- If messages are **signed** so nobody can fake what someone else said, the problem becomes much easier.

**In one line:** to agree despite f liars, you need at least 3f + 1 participants.""",
        "why": """The bound n >= 3f + 1 comes from a quorum intersection argument.

- A node can only wait for **n - f** replies, because f nodes may never answer.
- Two decisions made from two different quorums of size n - f must share members. Two such sets overlap in at least **2(n - f) - n = n - 2f** nodes.
- Up to f of the shared nodes may be traitors who told each side something different, so the overlap must contain at least one honest node: **n - 2f >= f + 1**, which gives **n >= 3f + 1**.
- **Three generals, one traitor** (the impossibility case): from lieutenant L1's view, "commander is a traitor who sent different orders" and "L2 is a traitor who misreported the order" produce identical messages. L1 must act the same in both worlds, yet validity forces different actions in them. That contradiction is the proof.
- **Signatures help** because a traitor can no longer claim a loyal node said something it did not say, which removes the indistinguishable worlds.""",
    },
    "cap_theorem": {
        "title": "CAP Theorem",
        "category": "Distributed Systems",
        "patterns": [r"\bcap\s+theorem\b", r"\bbrewers?\s+theorem\b",
                     r"\bconsistency\s+(?:and|vs|versus)\s+availability\b"],
        # Questions about how specific databases are classified keep their curated answers.
        "exclude": [r"\bclassif\w*\b"],
        "detailed": """The CAP theorem (conjectured by Eric Brewer in 2000, proved by Gilbert and Lynch in 2002) says that when a network partition happens, a distributed data store must choose between **consistency** and **availability**.

#### The Three Properties (precise meanings)
- **Consistency (C)**: linearizability. Every read returns the most recent completed write, as if there were one copy of the data.
- **Availability (A)**: every request to a non-failing node receives a non-error response, without waiting forever.
- **Partition tolerance (P)**: the system keeps working even if the network drops or delays any number of messages between nodes.

#### The Proof Sketch
- Take two nodes, G1 and G2, that store the same value v0, and cut the network between them.
- A client writes v1 to G1. Availability forces G1 to accept it.
- Another client reads from G2. Availability forces G2 to answer, but G2 cannot have heard about v1, so it returns v0.
- The read missed a completed write, which violates consistency. So **C and A cannot both hold during a partition**.

#### What It Means in Practice
- Partitions are not optional in real networks, so the real choice is **CP or AP during a partition**.
- **CP**: refuse or delay some requests to stay consistent. Examples: ZooKeeper, etcd, and other systems built on Raft or Paxos majorities.
- **AP**: keep answering and reconcile later (eventual consistency). Examples: Dynamo-style stores such as Cassandra with low consistency levels, and DNS.
- **PACELC** adds the normal case: if Partitioned, choose A or C; Else choose Latency or Consistency.
- It is not a permanent three-way choice: without a partition, a system can be both consistent and available.""",
        "simple": """Imagine two bank branches that share account records over a phone line. One day the line goes dead (a partition).

A customer deposits money at branch 1. Another customer checks the same account at branch 2. Branch 2 has two choices:
- **Refuse to answer** until the line is fixed. That keeps the data correct but stops being available (consistency over availability).
- **Answer with the old balance**. That keeps serving customers but shows stale data (availability over consistency).

There is no third option while the line is down. That is the CAP theorem.

**In one line:** when the network splits, you choose correct answers or always answering, not both.""",
        "why": """The impossibility is a two-world argument.

- **Setup**: nodes G1 and G2 both hold v0, and every message between them is lost (the partition).
- **World A**: a client writes v1 to G1, then another client reads from G2.
- **World B**: no write happens, and a client reads from G2.
- G2 receives **exactly the same messages** in both worlds (none from G1), so a deterministic G2 gives the same reply in both.
- **Availability** forces G2 to reply rather than wait. **Consistency** forces the reply to be v1 in World A and v0 in World B.
- One reply cannot be both, so no algorithm can guarantee C and A once messages can be lost. The proof never depends on clever engineering; it only uses the fact that **a node cannot know what it was never told**.""",
    },
    "two_generals": {
        "title": "Two Generals Problem",
        "category": "Distributed Systems",
        "patterns": [r"\btwo\s+generals?\b", r"\b2\s+generals?\b", r"\bcoordinated\s+attack\s+problem\b"],
        "detailed": """The Two Generals Problem shows that two parties **cannot be certain they agree** when they communicate over a link that can lose messages.

#### The Story
- Two armies sit on hills on either side of a valley and win only if they attack at the same time.
- Their only link is a messenger crossing the valley, who may be captured.
- General A sends "attack at dawn". A cannot attack safely without knowing B received it, so B sends an acknowledgement. Now B cannot attack safely without knowing the acknowledgement arrived, so A acknowledges the acknowledgement, and so on forever.

#### The Result
- **No protocol with a finite number of messages guarantees agreement** if any message can be lost.
- This differs from the Byzantine Generals Problem: here nobody lies; the only problem is an unreliable link.

#### What Real Systems Do
- **Accept probability instead of certainty**: send many messengers, so the chance that all are lost becomes tiny.
- **TCP's three-way handshake** makes both sides confident a connection exists, but it does not solve the problem; the last packet can still be lost.
- **Idempotent retries**: design operations so repeating them is idempotent and harmless (an idempotency key on a payment), then retry until acknowledged.
- **Timeouts plus a fixed rule**: for example "if no acknowledgement within 30 seconds, cancel". Both sides then reason about the same rule.
- Distributed commit protocols (two-phase commit) inherit this limit, which is why they can block when the coordinator disappears.""",
        "simple": """Two friends plan to meet, but they can only text over a bad network where messages sometimes vanish.

- Friend A texts "Meet at 6". A is not sure it arrived.
- Friend B replies "OK". Now B is not sure the "OK" arrived.
- A replies "Got your OK". Now A is not sure that arrived... it never ends.

However many messages they send, the **last one** might be lost, so someone is always left unsure.

Real apps live with this by retrying, using timeouts, and making repeated requests harmless.

**In one line:** over a link that can lose messages, 100% certain agreement is impossible.""",
        "why": """The proof is by contradiction using the shortest protocol.

- Suppose some protocol always reaches agreement, and take the one that uses the **fewest messages**, say k.
- Look at the **last message**. It might be lost, and the protocol must still work in that case.
- The sender of the last message cannot tell whether it arrived, so its decision cannot depend on it. The receiver must also decide correctly when it does not arrive.
- So the protocol works without the last message, giving a correct protocol with **k - 1 messages**. That contradicts k being the minimum.
- Repeating the argument would reach a protocol with **zero messages**, where the generals agree without communicating, which is clearly impossible when the attack time must be chosen. So no finite protocol exists.""",
    },
    "amortized_analysis": {
        "title": "Amortized Analysis (Dynamic Array Append)",
        "category": "Algorithm Analysis",
        "patterns": [r"\bamorti[sz]ed\b", r"\b(?:dynamic\s+arrays?|arraylist|vectors?)\s+(?:append|push(?:\s+back)?|resiz\w*|doubling|growth)\b",
                     r"\bappend\s+(?:is\s+)?o 1\b", r"\barray\s+doubling\b"],
        "detailed": """Amortized analysis bounds the **total cost of a sequence of operations**, then divides by the number of operations. A single operation can be expensive as long as expensive ones are rare enough.

#### The Dynamic Array Example
- A dynamic array (Python list, Java ArrayList, C++ vector) keeps spare capacity. Most appends just write into the next free slot: **O(1)**.
- When it is full, it allocates an array of **double the size** and copies every element: **O(n)** for that one append.
- Claim: n appends cost O(n) in total, so each append is **O(1) amortized**.

#### Method 1: Aggregate
- Starting from capacity 1, copies happen at sizes 1, 2, 4, 8, ..., up to n.
- Total copies = 1 + 2 + 4 + ... + n < **2n**. Plus n plain writes, the total is under **3n**.
- Average per append: under 3, which is O(1).

#### Method 2: Accounting (banker's method)
- Charge every append **3 units**: 1 pays for its own write, and 2 are saved as credit.
- When the array doubles from size m to 2m, the m/2 elements added since the last resize have saved m credits, exactly enough to pay for copying all m elements.
- The credit never goes negative, so 3 units per append always covers the real cost.

#### Method 3: Potential
- Define a potential **Phi = 2 x size - capacity** (stored energy).
- A cheap append raises Phi by 2: amortized cost 1 + 2 = 3.
- A resizing append copies m elements but Phi drops from m to 2, so its amortized cost is also about 3.

#### Important Distinctions
- **Amortized is not average-case**: it is a guarantee over every possible sequence, with no probability involved.
- A single append can still take O(n), which matters for hard real-time systems.
- Growing by a **constant** (for example +10 slots) breaks the bound: total copying becomes O(n^2), so each append is O(n) amortized. Any constant **factor** (1.5x, 2x) keeps it O(1).""",
        "simple": """Think of a growing family that moves house. Most days nothing happens, but whenever the house gets full they move to a house **twice as big**, which is a lot of work.

Because each new house is twice as big, moves get rarer and rarer. Add up all the moving work over the years and it is less than twice the number of people. Spread over every day, the cost per day is small and constant.

That is why adding to a Python list is called O(1) "amortized": an occasional append is slow, but the average over many appends is constant.

**In one line:** rare expensive steps, paid for by many cheap ones, average out to a constant cost.""",
        "why": """The guarantee rests on the geometric growth of the capacity.

- After n appends with doubling, the resizes copied 1 + 2 + 4 + ... + 2^k elements, where 2^k < n. That sum is 2^(k+1) - 1 < **2n**.
- The total work is therefore at most n (plain writes) + 2n (copies) = **3n**, for **every** sequence of n appends, so each costs at most 3 on average.
- **Invariant used in the accounting proof**: the stored credit always equals 2 x (elements added since the last resize), which is never negative and reaches exactly the copy cost m at the moment of a resize.
- **Why a constant increment fails**: growing by c copies c + 2c + 3c + ... up to n elements, which is about n^2 / (2c). The copies form an **arithmetic** series, not a geometric one, so they cannot be bounded by a constant times n.""",
    },
    "p_vs_np": {
        "title": "P vs NP",
        "category": "Computational Complexity",
        "patterns": [r"\bp (?:vs|versus|=|equals|and) np\b", r"\bnp (?:complete|completeness|hard|hardness|problems?|class)\b",
                     r"\bnondeterministic\s+polynomial\b", r"\bpolynomial\s+time\s+verif\w*\b", r"\bcook\s+levin\b"],
        "detailed": """P vs NP asks whether every problem whose solution can be **checked** quickly can also be **solved** quickly. It is the most famous open problem in computer science and one of the Clay Institute's seven Millennium Prize Problems, with a 1 million dollar prize.

#### The Classes
- **P**: decision problems solvable in polynomial time, O(n^k) for some fixed k. Examples: sorting, shortest paths, checking if a number is prime.
- **NP**: decision problems where a proposed solution (a *certificate*) can be **verified** in polynomial time. Equivalently, solvable in polynomial time by a nondeterministic machine that guesses the certificate.
- Every problem in P is in NP (just solve it and ignore the certificate), so **P is a subset of NP**. The open question is whether they are equal.

#### Verification Example: Subset Sum
- Question: does some subset of {3, 34, 4, 12, 5, 2} add up to 9?
- **Checking** a proposed answer {4, 5} takes one addition: 4 + 5 = 9. That is fast.
- **Finding** it by trying every subset takes 2^n checks, which explodes as n grows. No polynomial algorithm is known.

#### NP-Complete and NP-Hard
- **NP-hard**: at least as hard as every NP problem (every NP problem reduces to it in polynomial time).
- **NP-complete**: NP-hard and also in NP. The Cook-Levin theorem (1971) proved that **SAT** (Boolean satisfiability) is NP-complete.
- Others: travelling salesman (decision version), graph colouring, 3-SAT, knapsack (decision version), Sudoku on n x n boards.
- A polynomial algorithm for **any one** NP-complete problem would give one for all of NP, proving P = NP.

#### Why It Matters
- Most experts believe P != NP.
- If P = NP, much of modern cryptography would break, because finding a secret key would be as easy as checking it.
- In practice, NP-hard problems are tackled with approximation algorithms, heuristics, special-case structure, or solvers that are fast on typical inputs.""",
        "simple": """Think of a jigsaw puzzle. **Checking** a finished puzzle is easy: you look at it and see it fits. **Solving** it from a pile of pieces is much harder.

- **P** problems are the ones that are easy to solve, like sorting a list.
- **NP** problems are the ones that are easy to check once someone hands you an answer, like a filled-in Sudoku.

The big unsolved question is: **if an answer is easy to check, is it always easy to find too?** Nobody has proved yes or no. Most experts think no, and online security depends on that, because breaking a password should be hard even though checking one is easy.

**In one line:** P vs NP asks whether easy-to-check always means easy-to-solve.""",
        "why": """The reasoning rests on two definitions and one closure argument.

- **P is inside NP**: if a problem can be solved in polynomial time, a verifier can ignore the certificate and solve it directly, still in polynomial time.
- **Why verification is cheap for NP**: the certificate has polynomial length, and the checker does polynomial work on it, for example adding the chosen numbers in subset sum (O(k)) or checking every clause of a SAT formula (O(size of the formula)).
- **Why one NP-complete problem settles everything**: every NP problem X reduces to an NP-complete problem Y by a polynomial-time translation. If Y had a polynomial algorithm, solving X would mean translating (polynomial) then solving Y (polynomial), and a polynomial of a polynomial is still polynomial.
- **Why brute force is not polynomial**: there are 2^n possible subsets or truth assignments, and 2^n grows faster than n^k for every fixed k. Showing that no cleverer algorithm exists is exactly the part nobody has proved.""",
    },
    "horse_race_puzzle": {
        "title": "25 Horses, 5 Tracks Puzzle",
        "category": "Logical Reasoning",
        "patterns": [r"\b25 horses\b", r"\btwenty five horses\b", r"\bhorses?\s+(?:race|racing)\s+puzzle\b",
                     r"\bhorse\s+puzzle\b", r"\bfastest\s+(?:3|three)\s+horses\b"],
        "detailed": """You have 25 horses and a track that races 5 at a time. There is no stopwatch; a race only tells you the order of the horses in it. What is the minimum number of races needed to find the 3 fastest horses? Answer: **7 races**.

#### Races 1 to 5: Group Races
- Split the horses into 5 groups of 5 (A, B, C, D, E) and race each group.
- Label each horse by group and finishing place: A1 is the winner of group A, A2 second, and so on.

#### Race 6: Race of the Winners
- Race A1, B1, C1, D1 and E1. Rename the groups so the result is A1 > B1 > C1 > D1 > E1.
- **A1 is the fastest horse overall**: it beat every other group winner, and each group winner beat its own group.

#### Eliminate Horses That Cannot Be 2nd or 3rd
- **D and E groups**: D1 is beaten by A1, B1 and C1, so every horse in D and E has at least 3 faster horses. All 10 are out.
- **Group C**: C1 is beaten by A1 and B1, so C2 and C3 have at least 3 faster horses. Only C1 stays.
- **Group B**: B1 and B2 stay. B3 is beaten by A1, B1 and B2, so it is out.
- **Group A**: A2 and A3 stay. A4 and A5 are out.
- Remaining candidates for 2nd and 3rd place: **A2, A3, B1, B2, C1**. That is exactly 5 horses.

#### Race 7: Final
- Race A2, A3, B1, B2 and C1. The top two finishers are the **2nd and 3rd fastest** overall.

#### Why Not 6?
- Every horse must race at least once, or it could be the fastest, so at least 5 races are needed just to see all 25.
- After any 5 races covering all horses, five different group winners each remain possibly fastest, so a 6th race between them is required.
- After 6 races, several horses (such as A2 and B1) can still be 2nd, so at least one more race is required. Hence **7 is the minimum**.""",
        "simple": """1. **Five races**: split the 25 horses into 5 groups of 5 and race each group.
2. **Race 6**: race the five group winners. The winner of this race is the fastest horse overall.
3. Now throw out every horse that already has 3 or more horses known to be faster. Only 5 horses can still be 2nd or 3rd: the 2nd and 3rd of the fastest group, the 1st and 2nd of the second group, and the winner of the third group.
4. **Race 7**: race those 5. The top two are 2nd and 3rd overall.

**In one line:** 5 group races, 1 race of winners, 1 final race among the only possible runners-up: 7 races.""",
        "why": """Correctness rests on one counting rule: **a horse with 3 or more horses known to be faster cannot be in the top 3**.

- **A1 is first**: every horse lost to its own group winner, and every group winner lost to A1 (or is A1). So A1 beats everyone through a chain of results, and "faster than" is transitive.
- **Every eliminated horse has 3 known faster horses**: D1 trails A1, B1, C1; C2 trails C1, B1, A1; B3 trails B2, B1, A1; A4 trails A3, A2, A1. Every horse below these in its group trails them too.
- **Every kept horse could really be 2nd or 3rd**: for each of A2, A3, B1, B2 and C1 there is an ordering of true speeds, consistent with all 6 results, that puts it in the top 3. So none can be removed without racing.
- **Race 7 decides it**: the true 2nd and 3rd are both among the 5 survivors, and racing all 5 together ranks them directly.
- **Lower bound of 7**: after 6 races at least two survivors are unranked against each other and could each be 2nd, so a 7th comparison is unavoidable.""",
    },
    "river_crossing": {
        "title": "River Crossing Puzzle (Wolf, Goat and Cabbage)",
        "category": "Logical Reasoning",
        "patterns": [r"\briver\s+crossing\b", r"\bwolf\b.*\bgoat\b", r"\bgoat\b.*\bcabbage\b",
                     r"\bfarmer\b.*\b(?:wolf|goat|fox|cabbage)\b", r"\bfox\b.*\b(?:goose|chicken)\b.*\b(?:beans|grain|corn)\b"],
        "detailed": """A farmer must take a wolf, a goat and a cabbage across a river. The boat holds the farmer and at most one passenger. Left alone, the **wolf eats the goat**, and the **goat eats the cabbage**. Find a safe plan.

#### The Solution (7 crossings)
- 1. Take the **goat** across. (Wolf and cabbage are safe together.)
- 2. Return alone.
- 3. Take the **wolf** across.
- 4. **Bring the goat back.** This is the key move.
- 5. Take the **cabbage** across. (Wolf and cabbage wait together safely.)
- 6. Return alone.
- 7. Take the **goat** across. Everyone is on the far side.
- A second solution swaps steps 3 and 5: take the cabbage first, then the wolf.

#### State-Space Search View
- A **state** records which bank each of the 4 items is on: 2^4 = **16 states**.
- A state is **unsafe** if the goat is with the wolf or the cabbage without the farmer. 6 of the 16 states are unsafe, leaving **10 safe states**.
- A **move** is the farmer crossing alone or with one item on his side.
- **Breadth-first search** from (all on start bank) to (all on far bank) explores states in order of the number of crossings, so the first path it finds, 7 crossings, is the shortest possible.

#### Why Bring the Goat Back?
- The goat conflicts with both others, so it can never be left with either one.
- After the goat is across, any second item cannot stay with it, so the goat must return. People miss this because it feels like moving backwards.

#### The Same Technique Elsewhere
- Missionaries and cannibals, the water jug puzzle, and the 8-puzzle are all solved by defining states, legal moves and unsafe states, then running BFS.""",
        "simple": """The goat is the troublemaker: it fights with both the wolf and the cabbage, so it can never be left alone with either.

1. Take the goat over first.
2. Go back and bring the wolf.
3. **Take the goat back with you**, so it is not left with the wolf.
4. Leave the goat, take the cabbage over (wolf and cabbage are fine together).
5. Go back and bring the goat.

Seven boat trips in total, and nobody gets eaten.

**In one line:** move the troublemaker first, and bring it back once so it is never left with something it eats.""",
        "why": """The plan is correct and optimal because of how the state graph is shaped.

- **Safety invariant**: after every crossing, the bank without the farmer never holds {wolf, goat} or {goat, cabbage}. Each of the 7 steps can be checked against this rule.
- **The goat must move first**: moving the wolf first leaves goat with cabbage, moving the cabbage first leaves wolf with goat, and crossing alone changes nothing. So the only safe first move is the goat.
- **The goat must come back once**: when the second item (wolf or cabbage) arrives, it cannot be left with the goat, and the farmer cannot take two passengers, so the goat returns.
- **Optimality**: BFS visits all states reachable in k crossings before any reachable in k + 1. The goal first appears at depth 7, so no 5-crossing or fewer plan exists (and every plan uses an odd number of crossings, since the farmer must end on the far bank).""",
    },
    "twelve_coins": {
        "title": "12 Coins Weighing Puzzle",
        "category": "Logical Reasoning",
        "patterns": [r"\b(?:12|twelve) (?:coins?|balls?)\b", r"\b12 coin\b", r"\btwelve coin\b"],
        "detailed": """You have 12 coins that look identical. One is counterfeit and is either **heavier or lighter** (you do not know which). With a balance scale and only **3 weighings**, find the fake coin and say whether it is heavy or light.

#### Weighing 1: coins 1, 2, 3, 4 against 5, 6, 7, 8
- **Case A: balance.** Coins 1 to 8 are genuine; the fake is among 9 to 12.
- **Case B: left side heavier.** Either one of 1 to 4 is heavy, or one of 5 to 8 is light. Coins 9 to 12 are genuine.
- **Case C: right side heavier.** The mirror image of case B (swap the roles of 1-4 and 5-8).

#### Case A (fake among 9 to 12)
- **Weighing 2**: 9, 10, 11 against 1, 2, 3 (known genuine).
- Balance: coin **12** is fake. **Weighing 3**: 12 against 1 shows heavy or light.
- 9, 10, 11 heavier: one of them is heavy. **Weighing 3**: 9 against 10. The heavier one is fake; if they balance, it is 11.
- 9, 10, 11 lighter: the same, looking for the lighter coin.

#### Case B (1 to 4 possibly heavy, 5 to 8 possibly light)
- **Weighing 2**: 1, 2, 5 against 3, 6, 9 (9 is genuine).
- **Balance**: the fake is 4 (heavy), 7 (light) or 8 (light). **Weighing 3**: 7 against 8. The lighter one is fake; if they balance, **4 is heavy**.
- **Left heavier**: the fake is 1 (heavy), 2 (heavy) or 6 (light). **Weighing 3**: 1 against 2. The heavier one is fake; if they balance, **6 is light**.
- **Right heavier**: the fake is 3 (heavy) or 5 (light). **Weighing 3**: 3 against 9. If 3 is heavier, **3 is heavy**; if they balance, **5 is light**.

#### Why 3 Weighings Are Enough (and Needed)
- There are 12 x 2 = **24 possible answers** (which coin, heavy or light).
- Each weighing has **3 outcomes** (left, right, balance), so 3 weighings give 3^3 = **27** distinguishable results. 27 >= 24, so it can work; 2 weighings give only 9, which is too few.
- The design keeps every weighing as close as possible to a three-way split of the remaining possibilities: 24 becomes 8 + 8 + 8, then 8 becomes 3 + 3 + 2.""",
        "simple": """Think of it as a game of "20 questions" where the scale can give three answers: left heavier, right heavier, or equal.

1. Weigh 4 coins against 4 coins. If equal, the fake is in the 4 you did not weigh. If not, the fake is in the 8 on the scale, and you know which side went down.
2. Mix coins around in the second weighing (move some across, swap in coins you know are real) so that each possible outcome points to just 2 or 3 suspects.
3. The third weighing compares two suspects, and the result tells you the fake coin and whether it is heavy or light.

**In one line:** use all three answers of the scale each time, so 24 possibilities shrink to 8, then 3, then 1.""",
        "why": """This is a ternary decision tree, and the argument is information-theoretic.

- **Count the answers**: 12 coins x 2 (heavy or light) = 24 possibilities. A procedure must end in a different leaf for each one.
- **Count the leaves**: every weighing has 3 outcomes, so a tree of depth 3 has at most 27 leaves. 27 >= 24 makes 3 weighings possible; depth 2 has only 9 leaves, so 2 weighings can never work.
- **Every weighing splits the suspects into three groups**:
  - Weighing 1 sends 8 possibilities to each outcome: balance keeps 9-12 heavy or light (8); left-heavy keeps 1-4 heavy or 5-8 light (8); right-heavy is the mirror (8).
  - In case B, weighing 2 (1, 2, 5 vs 3, 6, 9) splits the 8 into 3 + 3 + 2: {4H, 7L, 8L}, {1H, 2H, 6L} and {3H, 5L}.
- **Moving coins between pans is what makes it work**: a coin that switches sides reverses its effect on the scale, so its outcome differs from a coin that stays put. That lets one weighing tell "heavy on the left" apart from "light on the right".
- **Genuine reference coins** (such as 9 in weighing 2) fill the pans so each side has equal numbers without adding new suspects.""",
    },
    "deadlock_coffman": {
        "title": "Deadlock and the Coffman Conditions",
        "category": "Operating Systems",
        "patterns": [r"\bcoffman\b", r"\bconditions?\s+(?:for|of)\s+(?:a\s+)?deadlocks?\b",
                     r"\bdeadlock\s+(?:prevention|conditions?|avoidance|detection|handling)\b",
                     r"\bprevent(?:ing)?\s+(?:a\s+)?deadlocks?\b", r"\bbankers?\s+algorithm\b",
                     r"\bwhat\s+(?:is|causes)\s+(?:a\s+)?deadlocks?\b"],
        # Deadlocks in a specific setting (databases, distributed transactions, one language's mutexes)
        # keep their curated, setting-specific answers.
        "exclude": [r"\b(?:databases?|sql|distributed|transactions?|mutex(?:es)?|java|golang|rust|python)\b", r"\bc\+\+"],
        "detailed": """A deadlock is a state where a set of threads or processes wait forever, each holding a resource that another one in the set needs.

#### The Four Coffman Conditions (1971)
A deadlock can happen only if **all four** hold at the same time:
- **Mutual exclusion**: a resource can be held by only one thread at a time.
- **Hold and wait**: a thread holds at least one resource while waiting for another.
- **No preemption**: a resource cannot be forcibly taken away; the holder must release it.
- **Circular wait**: there is a cycle T1 -> T2 -> ... -> T1, where each thread waits for a resource held by the next.

#### Classic Example
- Thread 1 locks A and then tries to lock B. Thread 2 locks B and then tries to lock A. Each waits for the other forever.

#### Prevention: Break One Condition
- **Circular wait (most practical)**: give every lock a global order and always acquire locks in that order. Thread 1 and thread 2 both lock A before B, so the cycle cannot form.
- **Hold and wait**: request every needed resource at once, or use tryLock with a timeout and release everything held if it fails, then retry.
- **No preemption**: allow the system to take resources back (roll back a database transaction, kill a query).
- **Mutual exclusion**: use sharable resources where possible: read-only data, lock-free structures, or message passing instead of shared state.

#### Avoidance and Detection
- **Avoidance (Banker's algorithm)**: before granting a request, check that the system stays in a *safe state*, where some order exists in which every process can finish.
- **Detection**: build a wait-for graph and look for a cycle; databases do this and abort one transaction (the victim) to break it.
- **Ignore it (the ostrich approach)**: many general-purpose operating systems leave deadlock handling to applications because prevention costs performance.

#### Lock Ordering in Code
```python\nimport threading\n\nlock_a = threading.Lock()\nlock_b = threading.Lock()\nLOCK_ORDER = {id(lock_a): 1, id(lock_b): 2}\n\ndef acquire_in_order(*locks):\n    ordered = sorted(locks, key=lambda lk: LOCK_ORDER[id(lk)])\n    for lk in ordered:\n        lk.acquire()\n    return ordered\n\ndef release_all(locks):\n    for lk in reversed(locks):\n        lk.release()\n```""",
        "simple": """Two cars meet on a one-lane bridge from opposite sides. Neither can move forward, and neither will back up. That is a deadlock.

It needs four things at once:
- Only one car fits in a spot (**mutual exclusion**).
- Each car keeps its spot while waiting for more road (**hold and wait**).
- Nobody can force a car to back up (**no preemption**).
- Each car waits for the other in a circle (**circular wait**).

Remove any one and the deadlock cannot happen. The easiest fix in code: always take locks in the **same order**, like a rule that cars from the north always cross first.

**In one line:** deadlock needs all four conditions, so breaking just one prevents it.""",
        "why": """The conditions are necessary, so breaking one is sufficient for prevention.

- **Why all four are needed**: a deadlock is a cycle in the wait-for graph (circular wait). Each edge exists only because a thread holds something (hold and wait) that cannot be shared (mutual exclusion) or taken away (no preemption). Remove any of these and an edge, and therefore the cycle, cannot persist.
- **Why lock ordering prevents deadlock**: number the locks 1..m and require every thread to acquire in increasing order. Suppose a cycle T1 -> T2 -> ... -> Tk -> T1 existed, with Ti holding lock Li and waiting for L(i+1). Ordering forces L1 < L2 < ... < Lk < L1, which is impossible. So no cycle can form.
- **Why all-at-once acquisition works**: a thread that holds nothing while waiting cannot be part of a cycle, because a waiting thread with no held resources has no incoming edges.
- **Why the Banker's algorithm is safe**: it grants a request only if, afterwards, some ordering lets every process obtain its maximum need and finish. By induction along that ordering, every process eventually releases its resources, so the system can never reach a state where all remaining processes are stuck.""",
    },
    "consistent_hashing": {
        "title": "Consistent Hashing",
        "category": "System Design",
        "patterns": [r"\bconsistent\s+hash(?:ing)?\b", r"\bhash\s+ring\b"],
        "detailed": """Consistent hashing spreads keys across servers so that adding or removing a server moves only a small share of the keys, instead of reshuffling almost all of them.

#### The Problem With Modulo Hashing
- The naive rule is **server = hash(key) mod N**.
- When N changes from 4 to 5, a key keeps its server only if hash mod 4 equals hash mod 5, which is true for about 1 key in 5. So **about 80% of keys move**.
- For a cache cluster, that means a sudden flood of cache misses hitting the database.

#### How It Works
- Treat the hash space (for example 0 to 2^32 - 1) as a **ring** whose end wraps back to the start.
- Place each server on the ring at **hash(server_id)**.
- A key belongs to the **first server clockwise** from hash(key).
- Adding a server only takes the keys between it and the previous server on the ring. Removing a server hands its keys to the next one. On average only **K / N keys move** (K keys, N servers).

#### Virtual Nodes
- With one point per server, the arcs between servers are uneven, so some servers get far more keys than others.
- Give each physical server **100 to 200 virtual nodes** (points on the ring). Each server's share becomes the sum of many small arcs, which evens out the load.
- A more powerful server can get more virtual nodes, and a failed server's keys spread over many neighbours instead of one.

#### Worked Example
- Ring positions 0 to 99. Server A sits at 10, B at 40 and C at 70.
- A key hashing to 25 goes to **B** (next clockwise). A key hashing to 75 passes the end of the ring and wraps to **A**.
- Add server D at 55: only keys hashing from 41 to 55 move, from C to D. Every other key stays where it was.

#### In Practice
- Amazon Dynamo, Cassandra, Riak, memcached clients (ketama), CDNs and load balancers with sticky routing.
- Redis Cluster uses a related idea: 16384 fixed hash slots assigned to nodes, so resharding moves whole slots.
- Alternatives with the same goal: rendezvous (highest random weight) hashing and jump consistent hash.""",
        "simple": """Imagine a round table with chairs numbered around the edge. Each server sits in one chair, and each piece of data walks clockwise from its own number until it reaches the first server.

- With plain "number mod servers" math, adding one server changes the answer for almost every piece of data, so nearly everything has to move.
- With the round table, a new server only takes the data sitting just before it. Everyone else keeps their server.
- Giving each server many seats around the table (virtual nodes) makes the work split evenly.

**In one line:** consistent hashing puts servers and keys on a circle, so a change in servers moves only about 1/N of the keys.""",
        "why": """The guarantee comes from the "first server clockwise" rule.

- **Only one arc changes owner**: when server S joins, a key changes owner only if S is now the first server clockwise from it. Those keys are exactly the arc between S and its predecessor. Every other key still meets the same server first.
- **Expected movement**: with random positions, N + 1 servers split the ring into arcs of expected length 1 / (N + 1), so about **K / (N + 1) keys move**. That is the minimum possible, because the new server must receive its fair share somehow.
- **Why modulo is so bad**: a key stays put only when h mod N = h mod (N + 1), which holds for h mod N(N + 1) < N, a fraction of **1 / (N + 1)**. So N / (N + 1) of all keys move.
- **Why virtual nodes balance load**: one random point per server gives arcs whose largest is about (ln N) / N of the ring, several times the fair share. With v points per server, each share is a sum of v independent arcs, and the spread around 1 / N shrinks roughly like 1 / sqrt(v).""",
    },
    "bloom_filter": {
        "title": "Bloom Filter",
        "category": "Data Structures",
        "patterns": [r"\bbloom\s+filters?\b"],
        "detailed": """A Bloom filter is a compact, probabilistic set. It answers **"definitely not in the set"** or **"probably in the set"**, using far less memory than storing the items themselves.

#### How It Works
- Start with a **bit array of m bits**, all 0, and choose **k independent hash functions**.
- **Add an item**: hash it k times and set those k bit positions to 1.
- **Check an item**: hash it k times. If **any** of those bits is 0, the item was never added. If all are 1, it was **probably** added.
- **No false negatives, but false positives are possible**: other items may have set all k bits by chance.
- A plain Bloom filter cannot delete items, because clearing a bit might remove other items too. A **counting Bloom filter** stores small counters instead of bits to allow deletes.

#### Formula
- False positive rate after n insertions: **p = (1 - e^(-k n / m))^k**.
- Best number of hash functions: **k = (m / n) ln 2**.
- Bits needed for a target rate p: **m = -n ln(p) / (ln 2)^2**, about **9.6 bits per item for 1%** and 14.4 bits per item for 0.1%.

#### Worked Example
- Store 1 million URLs with a 1% false positive rate.
- m = 1,000,000 x 9.59 = about 9.6 million bits, which is **about 1.2 MB**, and k = 9.59 x 0.693 = about **7 hash functions**.
- Storing the URLs themselves could take 50 MB or more.

#### In Practice
- **LSM databases** (RocksDB, Cassandra, HBase) keep one per SSTable, so a lookup skips files that cannot contain the key.
- **Caches and CDNs** avoid caching "one hit wonders" by caching an item only on its second request.
- **Spell checkers, weak password lists and crawlers** ("have I visited this URL?") use them for cheap membership tests.
- In code, two hash functions h1 and h2 are enough: use h1 + i x h2 for i = 0 to k - 1 (Kirsch and Mitzenmacher).""",
        "simple": """Picture a wall of light switches, all off. To remember a word, you run it through a few "hash" machines, each pointing at one switch, and you turn those switches on.

To ask "have I seen this word?", you check its switches:
- If **any switch is off**, you have definitely never seen it.
- If **all are on**, you have probably seen it, but other words might have turned those switches on by chance.

It uses tiny memory: about 10 switches per word for a 1% chance of a wrong "yes".

**In one line:** a Bloom filter never misses something you added, but it sometimes says "yes" to something you did not.""",
        "why": """Every property follows from bits only ever being turned on.

- **No false negatives**: adding an item sets its k bits, and nothing ever clears a bit. So a later check of that item finds all k bits still set.
- **Chance a bit is still 0**: each of the k n bit settings misses a given bit with probability (1 - 1/m), so the bit stays 0 with probability (1 - 1/m)^(k n), which is about **e^(-k n / m)**.
- **False positive rate**: a new item is a false positive when all k of its bits are already 1, which happens with probability **(1 - e^(-k n / m))^k**.
- **Why k = (m / n) ln 2 is best**: too few hashes give weak evidence per check, too many fill the array with 1s. Minimising the rate gives the point where each bit is 1 with probability exactly 1/2, so the filter carries the most information. Then p = (1/2)^k = 0.6185^(m / n), which falls exponentially as you add bits per item.""",
    },
    "btree_vs_lsm": {
        "title": "B-Tree vs LSM-Tree Storage Engines",
        "category": "Databases",
        "patterns": [r"\bb\s*\+?\s*trees?\s+(?:vs|versus|or|and)\s+lsm\b", r"\blsm\s+trees?\s+(?:vs|versus|or|and)\s+b\s*\+?\s*trees?\b",
                     r"\blsm\s+trees?\b", r"\blog\s+structured\s+merge\b"],
        # Narrow LSM internals (compaction, tombstones, amplification, ...) keep their curated answers.
        "exclude": [r"\b(?:amplification|compaction|tombstones?|memtables?|sstables?|bloom)\b"],
        "detailed": """B-trees and LSM-trees are the two main ways databases store sorted data on disk. B-trees favour fast, predictable reads; LSM-trees favour fast writes.

#### How a B-Tree Works
- Data lives in fixed-size **pages** (4 to 16 KB) arranged as a balanced tree. Each page holds hundreds of keys, so **3 or 4 levels** cover billions of rows.
- A lookup follows one path from the root to a leaf: **O(log N)** page reads, usually with the top levels cached in memory.
- Writes **update pages in place**, with a write ahead log for crash safety. Changing one 100-byte row rewrites a whole page.

#### How an LSM-Tree Works
- Writes go to a log and an in-memory sorted table (the **memtable**), so they cost almost nothing.
- When the memtable fills, it is flushed to disk as an immutable sorted file (an **SSTable**), written sequentially.
- **Compaction** merges SSTables in the background, dropping overwritten values and deleted keys.
- A read checks the memtable, then SSTables from newest to oldest, using **Bloom filters** to skip files that cannot hold the key.

#### Comparison
- **Write throughput**: LSM wins. It turns many random writes into large sequential ones.
- **Point reads**: B-tree wins slightly. One path, no merging, very predictable latency.
- **Range scans**: B-tree is usually better, because an LSM scan must merge results from every level.
- **Space**: LSM files compress well and have no half-empty pages, but hold stale versions until compaction. B-tree pages are often only about 70% full.
- **Latency spikes**: LSM compaction can compete with foreground traffic if it falls behind.

#### How to Choose
- **B-tree**: read-heavy transactional workloads, many range queries. PostgreSQL, MySQL InnoDB, SQLite, SQL Server.
- **LSM-tree**: write-heavy workloads such as logs, metrics, events, messaging and time series. RocksDB, LevelDB, Cassandra, ScyllaDB, HBase.""",
        "simple": """Think of two ways to keep a phone book up to date.

- **B-tree**: one neat, sorted book. To add a name you find the right page and write it in. Finding a name is quick, but each change means opening the book to the exact page.
- **LSM-tree**: you jot new names on sticky notes, and when you have a stack you file them as a new small sorted booklet. Now and then you merge the booklets. Adding names is very fast, but looking one up may mean checking several booklets.

**In one line:** B-trees are best when you read a lot, LSM-trees are best when you write a lot.""",
        "why": """The trade-off comes from how disks handle random versus sequential writes.

- **Sequential beats random**: disks and SSDs write long sequential runs much faster than scattered small writes, and SSDs wear out by rewriting blocks.
- **B-tree write cost**: each insert dirties one leaf page, so a 100-byte change can cost an 8 KB page write. With random keys, those writes land all over the disk.
- **LSM write cost**: thousands of inserts are batched in memory and written once as a sorted file. Each entry is rewritten again only when compaction merges it into a lower level, so the cost per entry is a few sequential rewrites instead of one random page write per insert.
- **B-tree read cost**: the height is log base B of N, where the fanout B is in the hundreds, so a billion keys need only about 4 page reads, and the top levels sit in cache.
- **LSM read cost**: a key may live in any level, so a lookup checks one structure per level. Bloom filters cut point lookups to about one disk read, but a range scan cannot use them and must merge every level.
- **No free lunch**: you can make reads, writes or memory cheap, but improving two of them costs the third (the RUM conjecture).""",
    },
    "raft_consensus": {
        "title": "Raft Consensus Algorithm",
        "category": "Distributed Systems",
        "patterns": [r"\braft\s+(?:consensus|algorithm|protocol|leader|election|log|replication)\b",
                     r"^(?:what\s+is|explain|how\s+does|how\s+do)\s+(?:the\s+)?raft\b"],
        # Comparisons with Paxos keep their curated answers.
        "exclude": [r"\bpaxos\b"],
        "detailed": """Raft (Ongaro and Ousterhout, 2014) lets a cluster of servers agree on one ordered log of commands, so every server applies the same commands in the same order even when some servers crash. It was designed to be easier to understand than Paxos.

#### Roles and Terms
- Every server is a **leader**, **follower** or **candidate**. In normal operation there is one leader and the rest are followers.
- Time is split into numbered **terms**. Each term has at most one leader, and a higher term number always wins.

#### Leader Election
- The leader sends regular **heartbeats**. A follower that hears nothing for a random timeout (for example 150 to 300 ms) becomes a candidate.
- The candidate increases the term, votes for itself and asks the others for votes.
- Each server grants **one vote per term**, and only to a candidate whose log is **at least as up to date** as its own.
- A candidate with votes from a **majority** becomes leader. Random timeouts make split votes rare.

#### Log Replication
- Clients send commands to the leader, which appends them to its log and sends **AppendEntries** messages to the followers.
- An entry is **committed** once it is stored on a majority of servers. Then every server applies it to its state machine.
- Each message carries the index and term of the previous entry. A follower whose log disagrees rejects it, and the leader steps back until the logs match, then overwrites the follower's conflicting entries.

#### In Practice
- **2f + 1 servers tolerate f failures**: 3 servers survive 1 crash, 5 survive 2.
- Used in etcd (the store behind Kubernetes), Consul, CockroachDB, TiKV and Kafka's KRaft mode.
- Raft handles crashed or slow nodes, not lying ones. Byzantine faults need protocols such as PBFT with 3f + 1 nodes.""",
        "simple": """Think of a group project where one person keeps the official notebook.

- One member is the **leader** and writes every decision into the notebook, then reads it out to everyone else.
- A decision counts as final once **more than half** the group has copied it down.
- If the leader goes quiet, someone waits a random short time, then asks "can I be leader?". Whoever gets more than half the votes takes over.
- People only vote for someone whose notebook is at least as complete as their own, so no final decision is ever lost.

**In one line:** Raft elects one leader by majority vote and treats a log entry as final once a majority has stored it.""",
        "why": """Raft's safety rests on one fact: **any two majorities of the same cluster share at least one server**.

- **One leader per term**: each server votes once per term, and a leader needs a majority. Two candidates in the same term would need two majorities, which would share a server that voted twice. That is impossible.
- **Committed entries survive leader changes**: a committed entry sits on a majority. A new leader also needs votes from a majority, so at least one voter holds the entry. That voter refuses any candidate with a less up to date log, so the winner must already have the entry (the Leader Completeness property).
- **Logs stay consistent**: a follower accepts an entry only if its previous entry matches by index and term. By induction, two logs that agree on one entry agree on everything before it.
- **Why the random timeout**: no deterministic algorithm can guarantee agreement finishes in a fully asynchronous network (the FLP result). Raft never breaks safety, and random timeouts make it very likely that one candidate wins quickly, which gives progress in practice.""",
    },
    "oauth_vs_jwt": {
        "title": "OAuth 2.0 vs JWT",
        "category": "Security",
        "patterns": [r"\boauth(?:\s*2(?:\s+0)?)?\s+(?:vs|versus|or|and)\s+jwts?\b", r"\bjwts?\s+(?:vs|versus|or|and)\s+oauth\b",
                     r"\bdifference\s+between\s+(?:an?\s+)?(?:oauth|jwts?)\b.*\b(?:oauth|jwts?)\b",
                     r"^(?:what\s+is|explain|how\s+does)\s+oauth(?:\s*2(?:\s+0)?)?(?:\s+work)?$",
                     r"\boauth(?:\s*2(?:\s+0)?)?\s+(?:flow|authorization\s+code\s+flow)\b"],
        # Framework-specific how-tos keep their curated, code-level answers.
        "exclude": [r"\b(?:express|node|nodejs|fastapi|django|flask|spring|nextjs|react)\b"],
        "detailed": """OAuth 2.0 and JWT are not alternatives. **OAuth 2.0 is a protocol** for granting an app limited access to a user's resources, while **a JWT is a token format**. OAuth can hand out JWTs, or it can hand out opaque random tokens.

#### What OAuth 2.0 Does
- Four roles: the **resource owner** (the user), the **client** (the app), the **authorization server** (issues tokens) and the **resource server** (the API).
- **Authorization code flow with PKCE** (for web and mobile apps): the app redirects the user to log in and consent, receives a short-lived code, then exchanges the code for an **access token** and often a **refresh token**.
- **Client credentials flow**: a backend service gets a token for itself, with no user involved.
- OAuth is about **authorization** (what the app may do). **OpenID Connect** adds login on top by issuing an **ID token**, which is a JWT describing who the user is.

#### What a JWT Is
- Three base64url parts joined by dots: header, payload and signature.
- The payload holds **claims** such as iss (issuer), sub (user), aud (audience) and exp (expiry).
- It is **signed, not encrypted**: anyone can read the payload, but nobody can change it without breaking the signature. Signing uses HS256 (shared secret) or RS256 / ES256 (key pair).

#### How They Fit Together
- **JWT access token**: the API checks the signature and claims locally, with no database call. Fast, but hard to revoke before it expires.
- **Opaque access token**: the API asks the authorization server if the token is valid (introspection). Easy to revoke, but every check is a network call.

#### Security Practices
- Keep access tokens short-lived (5 to 15 minutes) and use refresh tokens with rotation.
- Always verify the signature, issuer, audience and expiry; reject the "none" algorithm and pin the expected one.
- Never put secrets or personal data in a JWT payload.
- In browsers, prefer HttpOnly, Secure cookies over localStorage, which any XSS script can read.""",
        "simple": """Think of a hotel.

- **OAuth** is the check-in process. You show ID at the front desk, and they decide which rooms you may enter.
- A **JWT** is like the key card they give you. It carries your room number and an expiry date, and the door can check it by itself without calling the desk.

So you do not choose "OAuth or JWT". OAuth is how you get the key, and a JWT is one kind of key it can give you.

**In one line:** OAuth 2.0 is the process for getting access, and a JWT is a self-checking token that the process can issue.""",
        "why": """Each design choice follows from where trust is checked.

- **Why a JWT can be checked without a database**: the signature is computed over the exact header and payload bytes with a key only the issuer holds. Changing even one character makes the signature invalid, so a valid signature proves the claims came from the issuer unchanged.
- **Why JWTs are hard to revoke**: the API decides validity locally from the signature and exp claim, so it never learns that a token was cancelled. Short lifetimes, or a denylist checked on each request, are the only fixes.
- **Why OAuth sends a code first, not a token**: the redirect passes through the browser, where URLs can leak through history, logs or other apps. A code alone is useless, because exchanging it for a token happens on a direct back-channel request.
- **Why PKCE stops stolen codes**: the app first sends a hash of a random secret (the code verifier), then must reveal the secret itself when exchanging the code. An attacker who steals the code cannot produce a secret matching the hash.
- **Why access tokens are short-lived**: a leaked token is a key that works for anyone. Limiting its life to minutes limits the damage, while the refresh token, kept more safely, renews access.""",
    },
    "tls_handshake": {
        "title": "TLS Handshake",
        "category": "Networking and Security",
        "patterns": [r"\b(?:tls|ssl|https)\s+handshakes?\b", r"\bhandshake\s+(?:in|of|for)\s+(?:tls|ssl|https)\b",
                     r"^how\s+does\s+(?:tls|ssl|https)\s+work$", r"\btls\s+1\s+3\b.*\bhandshake\b"],
        "detailed": """The TLS handshake is how a client and a server, such as a browser and a website, prove the server's identity and agree on secret keys before sending any application data over HTTPS.

#### What It Achieves
- **Authentication**: the client knows it is talking to the real server for that domain.
- **Key agreement**: both sides derive the same secret keys without ever sending them.
- **Confidentiality and integrity**: all later data is encrypted, and any tampering is detected.

#### TLS 1.3 Handshake Steps
- **ClientHello**: the client sends the versions and cipher suites it supports, a random value, the server name (SNI), and a **key share** (an ephemeral Diffie-Hellman public key, usually X25519).
- **ServerHello**: the server picks a cipher suite and sends its own key share. Both sides now compute the same shared secret and derive encryption keys from it.
- **Certificate, CertificateVerify, Finished** (already encrypted): the server sends its certificate chain, a signature over the handshake so far made with its private key, and a MAC over the whole transcript.
- **Client checks**: the certificate must chain to a trusted CA, match the hostname and be unexpired, and the signature must verify. The client then sends its own Finished.
- Application data flows after **one round trip**. Resumed sessions can even send data in the first flight (0-RTT), at the risk of replay.

#### TLS 1.2 Differences
- Needs **two round trips** before data flows.
- Allowed static RSA key exchange, which has no forward secrecy: a stolen server key could decrypt recorded past traffic. TLS 1.3 removed it along with old ciphers such as RC4 and CBC modes.

#### Common Failures
- Expired certificate, hostname mismatch, or a missing intermediate certificate on the server.
- Wrong system clock on the client, so a valid certificate looks expired or not yet valid.
- Version or cipher mismatch with very old clients or servers.""",
        "simple": """Imagine meeting a stranger who says they are your bank, and you want to talk privately.

1. You both mix a secret colour in public, in a way that lets you each end up with the same final colour while onlookers cannot work it out. That is the key agreement.
2. The bank shows an ID card (the certificate) signed by an authority you trust, and signs the conversation so far to prove the ID is really theirs.
3. From then on, everything you say is locked with the shared secret.

In TLS 1.3 this takes just one back-and-forth before your real data is sent.

**In one line:** the TLS handshake checks the server's ID and creates a shared secret key so the rest of the connection is private.""",
        "why": """Each step closes a specific attack.

- **Why Diffie-Hellman gives a shared secret**: the client sends g^a and the server sends g^b. Both can compute g^(ab), but an eavesdropper who sees only g^a and g^b would have to solve the discrete logarithm problem, which is infeasible for proper parameters.
- **Why that is not enough on its own**: a man in the middle could run one key exchange with each side. The certificate and CertificateVerify signature stop this, because the signature covers the key shares, and only the holder of the private key for a CA-vouched certificate can produce it.
- **Why the Finished messages matter**: each is a MAC over the entire handshake transcript. If an attacker altered anything, such as forcing a weaker cipher, the two transcripts would differ and the MACs would not match.
- **Why forward secrecy holds**: the Diffie-Hellman keys are ephemeral and thrown away after the session. Stealing the server's long-term key later reveals nothing about past session keys, because that key was only used to sign, not to encrypt them.""",
    },
    "two_phase_commit": {
        "title": "Two-Phase Commit (2PC)",
        "category": "Distributed Systems",
        "patterns": [r"\b(?:two|2)\s*phase\s+commit(?:\s+protocol)?\b", r"\b2pc\b"],
        # Comparisons with sagas keep their curated answers.
        "exclude": [r"\bsagas?\b"],
        "detailed": """Two-phase commit is a protocol that makes a transaction spanning several databases or services **atomic**: either every participant commits, or every participant aborts.

#### Roles
- A **coordinator** (often the service that started the transaction) and several **participants** (the databases holding the data).

#### Phase 1: Prepare (Voting)
- The coordinator asks every participant to **prepare**.
- Each participant does the work, writes it and a prepare record **durably** to its log, keeps its locks, and votes **YES** or **NO**.
- A YES vote is a **promise**: the participant must be able to commit later, even after a crash and restart.

#### Phase 2: Commit or Abort
- If **every** vote is YES, the coordinator durably logs **COMMIT** and tells everyone to commit.
- If **any** vote is NO, or a participant does not answer in time, it logs **ABORT** and tells everyone to roll back.
- Participants apply the decision, release their locks and acknowledge.

#### The Blocking Problem
- If the coordinator crashes **after** participants voted YES but **before** they hear the decision, they are stuck "in doubt".
- They cannot commit (someone else may have voted NO) and cannot abort (the coordinator may have already told others to commit), so they hold their locks until the coordinator recovers.
- This is why 2PC is called a **blocking** protocol and why coordinator availability matters.

#### In Practice
- XA transactions, PostgreSQL PREPARE TRANSACTION, and Google Spanner, which runs 2PC across Paxos-replicated groups so the coordinator itself does not fail as one machine.
- Microservices usually avoid 2PC and use **sagas** (local steps with compensating actions) or the **outbox pattern**, trading strict atomicity for availability.
- **Three-phase commit** adds a pre-commit step to avoid blocking, but only works if network delays are bounded.""",
        "simple": """Think of a wedding ceremony.

1. **Prepare**: the officiant asks each person, "Do you?" Each one answers "I do" or "I don't". Saying "I do" is a promise you cannot take back.
2. **Commit**: only if **both** said "I do" does the officiant announce the marriage. If anyone said no, it is all called off.

The weak spot: if the officiant faints after both said "I do" but before the announcement, everyone just waits, unsure, until the officiant wakes up.

**In one line:** 2PC first collects a yes from everyone, then tells everyone to commit, so all of them commit or none do.""",
        "why": """Atomicity follows from two durable promises; blocking follows from what an in-doubt participant cannot know.

- **Why all or nothing holds**: the coordinator decides COMMIT only when every participant voted YES. Each YES is backed by a durable prepare record, so every participant can still commit even if it crashed in between. Any NO or timeout leads to ABORT for everyone.
- **Why the decision survives crashes**: the coordinator writes its decision to its own log before sending it. After a restart it reads the log and resends the same decision, so it never tells one participant COMMIT and another ABORT.
- **Why it blocks**: an in-doubt participant has voted YES and has no decision. Committing would be wrong if another participant voted NO; aborting would be wrong if the coordinator already told someone COMMIT. Both worlds look identical from its position, so the only safe move is to wait.
- **Why the fix needs more replicas**: removing the wait requires the decision to be stored where it survives one machine failing, which is exactly what running the coordinator on a consensus group (Paxos or Raft), as Spanner does, provides.""",
    },
    "isolation_levels": {
        "title": "Transaction Isolation Levels",
        "category": "Databases",
        "patterns": [r"\b(?:transaction|database|db|sql|acid)\s+isolation(?:\s+levels?)?\b", r"\bisolation\s+levels?\b",
                     r"\b(?:dirty|non\s+repeatable|nonrepeatable|phantom)\s+reads?\b",
                     r"\bread\s+committed\s+(?:vs|versus|and|or)\s+(?:repeatable\s+read|serializable)\b"],
        # Questions about one engine's defaults or behaviour keep their curated answers.
        "exclude": [r"\b(?:postgres\w*|mysql|innodb|oracle|sql\s+server|sqlite|mongo\w*|default)\b"],
        "detailed": """Isolation levels set how much one running transaction can see of other transactions that run at the same time. Stronger levels prevent more anomalies but allow less concurrency.

#### The Anomalies
- **Dirty read**: reading another transaction's change before it commits (it may still roll back).
- **Non-repeatable read**: reading the same row twice and getting different values, because someone committed an update in between.
- **Phantom read**: running the same query twice and getting new or missing rows, because someone inserted or deleted matching rows.
- **Lost update**: two transactions read a value, both change it, and one overwrites the other.
- **Write skew**: two transactions read overlapping data, then update different rows, and together break a rule that each alone respected.

#### The Four SQL Standard Levels
- **Read Uncommitted**: allows dirty reads. Rarely used.
- **Read Committed**: each statement sees only committed data. Prevents dirty reads, still allows non-repeatable reads and phantoms. The default in PostgreSQL, Oracle and SQL Server.
- **Repeatable Read**: rows you have read do not change under you. The standard still allows phantoms, though MySQL InnoDB (its default level) blocks most with gap locks, and PostgreSQL implements it as snapshot isolation.
- **Serializable**: the result is the same as if the transactions ran one after another. Prevents every anomaly above.

#### Worked Example: Write Skew
- Rule: at least one doctor must be on call. Alice and Bob are both on call.
- Both open a transaction at the same moment, see "2 doctors on call", and each removes themselves.
- Under snapshot isolation both commits succeed, because they updated **different rows**. Now nobody is on call.
- Under Serializable, the database detects the conflict and aborts one of them.

#### How to Choose
- Read Committed plus **SELECT ... FOR UPDATE** on the rows you are about to change covers most web apps.
- Use **Serializable** when a rule spans several rows, and retry transactions that fail with a serialization error.
- Avoid Read Uncommitted except for rough analytics where wrong numbers are acceptable.""",
        "simple": """Imagine several people editing the same shared spreadsheet at once.

- **Read Uncommitted**: you can see someone's half-typed edit, even if they then press undo.
- **Read Committed**: you only see edits after people press save.
- **Repeatable Read**: once you look at a cell, it will not change for you until you finish.
- **Serializable**: it behaves as if everyone took turns, one person at a time.

Higher levels are safer but make people wait for each other more.

**In one line:** isolation levels choose between safety and speed when many transactions touch the same data at once.""",
        "why": """Each level is defined by which interleavings of transactions it forbids.

- **Why Serializable keeps every rule true**: if each transaction, run alone, keeps a rule true, then running them one after another keeps it true too. Serializable promises the outcome equals some such one-at-a-time order, so every rule still holds.
- **Why weaker levels are faster**: forbidding fewer interleavings means fewer locks to hold, or fewer conflicts to check, so more transactions run at once without waiting or retrying.
- **Why snapshot isolation repeats reads**: each transaction reads from a consistent snapshot taken when it started, so later commits by others are invisible to it.
- **Why snapshot isolation still allows write skew**: it only aborts when two transactions write the **same row**. In the doctors example they write different rows, so no conflict is seen, even though each one's decision depended on data the other changed.
- **How Serializable catches it**: locking versions hold read locks until commit, so the second writer must wait. PostgreSQL's serializable snapshot isolation instead tracks read and write dependencies and aborts a transaction when they form a dangerous cycle.""",
    },
}


# Why each existing theory answer (src/theory.py) is true.
THEORY_WHY = {
    "ohms_law": """- In a metal, the drift velocity of electrons is proportional to the electric field E, and E = V / L for a wire of length L.
- Current is charge per second: I = n q A v, where n is the electron density, q the charge, A the area and v the drift velocity. Since v is proportional to V, **I is proportional to V**.
- The constant of proportionality collects the material and shape: R = rho L / A. So **V = I R**, with resistance growing with length and shrinking with area.
- It fails when the proportionality breaks: a heated filament changes rho, and in a diode the current depends exponentially on voltage.""",
    "kirchhoff_laws": """- **KCL is conservation of charge**: charge cannot build up at a junction (a junction has no capacity to store it), so the charge flowing in each second must equal the charge flowing out.
- **KVL is conservation of energy**: voltage is energy per unit charge. A charge carried once around a closed loop returns to the same point, so the electric potential it ends with equals the one it started with, and the rises and drops must sum to zero.
- Both hold for any circuit built from lumped components, because they only use conservation laws, not the details of the parts.""",
    "series_parallel_resistors": """- **Series**: one path means the same current I flows through each resistor. The voltages add (KVL): V = I R1 + I R2 = I (R1 + R2), so R_total = R1 + R2.
- **Parallel**: every resistor has the same voltage V across it. The currents add (KCL): I = V / R1 + V / R2, so 1 / R_total = 1 / R1 + 1 / R2.
- **Why parallel is smaller than the smallest**: 1 / R_total = 1 / R1 + (positive terms) > 1 / R1, so R_total < R1. Every extra path can only make it easier for current to flow.""",
    "ac_vs_dc": """- A transformer works by **electromagnetic induction**, which needs a changing magnetic flux. AC changes direction continuously, so it always induces a voltage; steady DC produces constant flux and induces nothing after switch-on.
- **Why high-voltage transmission saves energy**: for the same delivered power P = V I, raising V by a factor k lowers I by k. The wire loss I^2 R then falls by k^2. Doubling the voltage cuts the loss to one quarter.
- So AC wins for the grid because its voltage can be raised for transmission and lowered for use with simple, efficient transformers.""",
    "electric_power_energy": """- Voltage is energy per charge (joules per coulomb) and current is charge per second (coulombs per second). Multiplying them gives joules per second, which is power: **P = V I**.
- Substituting Ohm's law V = I R gives P = I^2 R and P = V^2 / R, so all three forms are the same law.
- Energy is power accumulated over time: E = P t. A kilowatt-hour is 1000 J/s for 3600 s, which is 3.6 million joules.""",
    "capacitor": """- Charge on the plates is proportional to the voltage between them (the field between the plates grows with the charge), so **Q = C V**.
- **Energy**: moving each small charge dq against the current voltage V = q / C takes (q / C) dq. Adding these up from 0 to Q gives Q^2 / (2C) = **1/2 C V^2**. The 1/2 appears because the voltage grows from zero while charging.
- **Time constant**: in an RC circuit the charging current is (V_source - V_c) / R, so the capacitor voltage changes at a rate proportional to the remaining gap. That gives exponential approach with time constant R C; after 1 tau the gap is e^-1 (63% charged), after 5 tau it is under 1%.
- **Blocks DC, passes AC**: once full, no more charge flows (DC stops), but an alternating voltage keeps charging and discharging it, so current keeps flowing.""",
    "transformer": """- Both coils link the same changing magnetic flux in the core. Faraday's law says each turn produces a voltage equal to the rate of change of that flux.
- So the voltage of each coil is (number of turns) x (voltage per turn), which gives **Vs / Vp = Ns / Np**.
- An ideal transformer loses no energy, so power in equals power out: Vp Ip = Vs Is. That forces **Is / Ip = Np / Ns**: stepping voltage up steps current down by the same factor.
- No changing flux means no induced voltage, which is why it does not work on steady DC.""",
    "diode": """- At the PN junction, electrons diffuse from N to P and holes from P to N, leaving fixed charged ions behind. These ions create an electric field (the **built-in potential**, about 0.7 V in silicon) that stops further diffusion.
- **Forward bias** applies an opposing voltage. Once it exceeds the built-in potential, the barrier collapses and carriers cross freely, so current rises sharply.
- **Reverse bias** adds to the built-in field, widening the depletion region. Only a tiny leakage current flows from the few minority carriers.
- That asymmetry, a barrier that one polarity removes and the other strengthens, is what makes the diode one-way.""",
    "transistor": """- In an NPN BJT, the base-emitter junction is forward biased, so the emitter injects electrons into a very thin, lightly doped base.
- Because the base is thin, almost all of those electrons reach the collector before they can recombine; only a small fraction leave through the base terminal.
- The ratio between the electrons reaching the collector and those lost in the base is roughly constant, which is the current gain **beta = Ic / Ib**.
- So a small base current controls a collector current about beta times larger. In a MOSFET the same control comes from the gate voltage creating a conducting channel, with almost no gate current.""",
    "logic_gates": """- Every gate is a truth function: its output depends only on its inputs. AND is true only when all inputs are true, OR when at least one is, NOT inverts.
- **Why NAND is universal**: NOT A = A NAND A. A AND B = NOT (A NAND B). A OR B = (NOT A) NAND (NOT B), which is De Morgan's law. With NOT, AND and OR, any truth table can be built (write it as an OR of AND terms, the sum-of-products form).
- **Half adder**: for one-bit A + B, the sum bit is 1 exactly when one input is 1 (XOR) and the carry is 1 only when both are 1 (AND). That matches the four rows 0+0, 0+1, 1+0, 1+1.""",
    "what_is_iot": """- An IoT system works because each stage turns one form of information into the next: the sensor turns a physical quantity into a signal, the network moves the signal, the processing layer turns data into a decision, and the actuator or app turns the decision into an action.
- Value comes from closing that loop without a person in the middle: measure, decide and act automatically, at a scale and speed people cannot match.
- The challenges follow from the same structure: every connected device is a new point that must be powered, updated and secured.""",
    "iot_architecture": """- Layering works because each layer has one job and a clear interface to the next, so a layer can be replaced without changing the others. For example, Wi-Fi can be swapped for LoRaWAN without changing the sensors or the app.
- Data always flows sense -> transport -> process -> present, and commands flow back the other way, so every IoT system fits the same skeleton regardless of its use.""",
    "iot_protocols_connectivity": """- Radio physics forces a trade-off. Received signal power falls with distance, and the receiver needs enough energy per bit to decode it.
- To reach further at the same transmit power, a link must send each bit more slowly (more energy per bit). That is why LoRaWAN reaches kilometres but only at very low data rates.
- To send fast, a link needs more power or shorter range, which is why Wi-Fi is fast but power hungry and short range.
- Low-power links such as BLE and Zigbee save energy by keeping the radio asleep most of the time and waking briefly to send small messages.""",
    "mqtt": """- **Decoupling**: publishers and subscribers only know the broker and a topic name, never each other. So devices can join, leave or move without reconfiguring anyone else.
- **Small overhead**: the fixed header can be 2 bytes and the connection stays open, so each reading costs a few bytes instead of a full HTTP request with headers.
- **Reliability levels**: QoS 1 retries until acknowledged, so a message arrives at least once (possibly twice). QoS 2 adds a second handshake that removes duplicates, so it arrives exactly once.
- **Retained messages and Last Will** make new subscribers immediately see the latest state and let everyone learn when a device disappears unexpectedly.""",
    "microcontroller_boards": """- A microcontroller puts CPU, memory and input/output on one chip and runs a single program with no operating system, so it starts instantly, responds with predictable timing, and can sleep at microamp currents.
- A microprocessor board such as a Raspberry Pi runs a full operating system that schedules many programs and manages memory, which gives flexibility but costs power, boot time and timing predictability.
- So the choice follows the job: precise, low-power control favours a microcontroller; running general software favours a microprocessor.""",
    "sensors_actuators": """- A sensor is a transducer from a physical quantity to an electrical one: an LDR's resistance falls as light rises, a thermistor's resistance changes with temperature, and an ultrasonic sensor measures echo time, which is proportional to distance.
- An actuator is a transducer the other way: a motor turns current into motion through magnetic force, and a relay uses an electromagnet to close a switch.
- A microcontroller pin supplies only milliamps, which is why actuators are driven through a transistor, driver or relay: the small control signal switches a larger current.""",
    "edge_fog_cloud": """- Latency has a physical floor: a signal needs time to travel to a distant data centre and back, plus queuing on the way. Processing on the device removes that round trip, which is why edge computing reacts in milliseconds.
- Bandwidth is limited and costly: sending a summary ("person detected") instead of raw video can cut the data by thousands of times.
- The cloud wins when a task needs far more computing or data than a device has, such as training a model on months of history. So each task goes to the closest place that has enough resources.""",
    "iot_security": """- Attackers scan the whole internet automatically, so a device with a default password is found within minutes. Mirai succeeded simply by trying a short list of factory passwords on every device it found.
- Each defence removes one step of an attack: unique credentials stop the login, TLS stops eavesdropping and tampering, signed updates and secure boot stop malicious firmware, and network segmentation stops one compromised device from reaching others.
- Because devices stay in service for years, the update path matters most: a flaw that cannot be patched stays open forever.""",
    "iot_applications": """- IoT pays off wherever three things are true: the quantity changes over time, measuring it by hand is slow or expensive, and acting on it quickly saves money, resources or lives.
- Smart irrigation, predictive maintenance and remote patient monitoring all fit that pattern: continuous measurement replaces occasional manual checks, and automatic action replaces delayed human reaction.""",
    "adc_pwm": """- **ADC resolution**: an n-bit ADC splits the reference voltage into 2^n - 1 steps, so the voltage is reading x V_ref / (2^n - 1). For 10 bits and 5 V, each step is 5 / 1023, about 4.9 mV.
- **PWM average**: the output is V for a fraction D of each period and 0 for the rest. The average over one period is D x V + (1 - D) x 0 = **D x V**.
- LEDs and motors respond to that average because the switching is faster than they can follow: the eye integrates the light, and a motor's inertia and inductance smooth the current.""",
    "number_series": """- A series is defined by a rule f(n). Taking differences removes one layer of the rule: if the second differences are constant, the series is quadratic, a n^2 + b n + c, so extending the difference pattern by one step gives the next term exactly.
- For 2, 6, 12, 20, 30 the differences 4, 6, 8, 10 rise by a constant 2, which confirms a quadratic: n (n + 1). The next term is 6 x 7 = 42, and the difference method gives 30 + 12 = 42, the same answer.
- Ratios test for geometric series, where the next term is the last one times the common ratio.""",
    "syllogism": """- A conclusion follows only if it is true in **every** arrangement consistent with the statements. Venn diagrams make this checkable: draw all possible arrangements of the sets.
- "All A are B" means set A is inside set B. Inclusion is transitive: A inside B and B inside C means A inside C, so "All A are C" is certain.
- "Some B are C" only says the sets overlap somewhere. A can sit inside B in the part that does not overlap C, so "Some A are C" can be false. One counterexample diagram is enough to reject a conclusion.""",
    "blood_relations": """- Each relation word is a fixed combination of a few basic links: parent, child, sibling and spouse, plus gender. For example, aunt = parent's sister, and nephew = sibling's son.
- Translating a sentence into those basic links turns it into a path in a family tree, and following the path step by step gives one unambiguous answer.
- Starting from the innermost phrase ("my mother's only daughter") works because each step resolves one person before the next phrase uses them.""",
    "clock_angle": """- The minute hand turns 360 degrees in 60 minutes, so its angle from 12 is **6M**.
- The hour hand turns 360 degrees in 12 hours, which is 30 degrees per hour plus 0.5 degrees per minute, so its angle is **30H + 0.5M**.
- The angle between them is the difference: |30H + 0.5M - 6M| = **|30H - 5.5M|**. Two hands always form two angles that add to 360, so the smaller one is that value or 360 minus it.
- **Overlaps**: the minute hand gains 5.5 degrees per minute on the hour hand and must gain a full 360 to catch up again, which takes 360 / 5.5 = 65 5/11 minutes, so 11 overlaps in 12 hours.""",
    "direction_sense": """- Directions form a coordinate grid: North and South change y, East and West change x. Every walk is a sum of these moves, so the final position is (total East minus West, total North minus South).
- A right turn is a 90 degree clockwise rotation of the facing direction; a left turn is anticlockwise. Tracking the facing direction separately from the position keeps the two from getting mixed up.
- The straight-line distance comes from Pythagoras because the East-West and North-South displacements are perpendicular.""",
    "coding_decoding": """- A coding rule is a function from letters to letters (or numbers). If the same rule applies to every position, comparing the code with the original word letter by letter reveals it.
- For a shift code, every letter moves by the same amount k, so one pair (A to B) gives k = +1 and the rest only confirm it.
- For the reverse alphabet, position p maps to 27 - p, because A (1) maps to Z (26) and 1 + 26 = 27; the pairs always sum to 27.""",
    "knights_and_knaves": """- A knight's statement must be true and a knave's must be false. So each statement becomes a logical equation: "A is a knight" is equivalent to "the statement is true".
- For "We are both knaves": if A were a knight, the statement would be true, making A a knave, a contradiction. So A is a knave and the statement is false, which means not both are knaves; since A is, B must be a knight.
- **Two guards**: asking "what would the other guard say?" routes the answer through both guards, exactly one of whom lies. A lie combined with the truth gives a lie, so the answer always names the wrong door, and you take the other one.""",
    "water_jug": """- Every pour, fill or empty changes the amounts by whole multiples of the jug sizes, so any measurable amount can be written as 3x + 5y for integers x and y.
- By Bezout's identity, the values of 3x + 5y are exactly the multiples of gcd(3, 5) = 1, so every whole amount up to 5 litres is reachable. For 4: 4 = 5 x 2 - 3 x 2.
- With 4 and 6 litre jugs, gcd is 2, so only even amounts can ever appear, which is why 3 litres is impossible with them.""",
    "odd_ball_weighing": """- A balance scale has three outcomes (left heavy, right heavy, equal), so each weighing can at best divide the suspects into three equal groups.
- With 9 balls, weighing 3 against 3 sends each outcome to a group of 3; weighing 1 against 1 then sends each outcome to a single ball. 9 -> 3 -> 1 in two weighings.
- **Lower bound**: k weighings have at most 3^k different outcome sequences, and each ball needs its own, so 3^k >= n. For 9 balls, k = 2 is the minimum.""",
    "calendar_problems": """- Weekdays repeat every 7 days, so the weekday after d days depends only on d mod 7, the number of odd days.
- 365 = 52 x 7 + 1, so an ordinary year shifts the weekday by 1; 366 = 52 x 7 + 2, so a leap year shifts it by 2.
- The leap year rule (divisible by 4, but centuries only if divisible by 400) keeps the calendar year close to the solar year of about 365.2425 days: 365 + 1/4 - 1/100 + 1/400 = 365.2425.""",
}


# Why each generated code solution (src/synthesizer.py SOLUTIONS) is correct and has its complexity.
CODE_WHY = {
    # ---------------- Searching and sorting ----------------
    "binary_search": """- **Invariant**: if the target is in the array, it lies in nums[left..right]. It holds at the start (the whole array).
- **Maintenance**: if nums[mid] < target, every index <= mid holds a value <= nums[mid] < target (the array is sorted), so left = mid + 1 keeps the invariant. The other side is symmetric.
- **Termination**: right - left shrinks every step, so the loop ends. If it ends with left > right, the range is empty and the invariant says the target is absent.
- **Complexity**: the range halves each step, so at most log2(n) + 1 steps: O(log n). Writing mid as left + (right - left) // 2 avoids overflow in fixed-width integers.""",
    "linear_search": """- **Invariant**: before checking index i, the target is not in nums[0..i-1].
- Each step either finds the target or extends the checked prefix by one, so if the loop reaches the end, no index matched.
- **Complexity**: every element may need checking (the target could be last or absent), so O(n), and no sorted structure is assumed.""",
    "bubble_sort": """- **Invariant**: after pass i, the largest i elements are in their final positions at the end of the array. Each pass carries the largest unsorted element to the right, like a bubble rising, because every comparison moves the bigger value one step right.
- **Early exit**: a pass with no swaps means every adjacent pair is in order, and an array whose adjacent pairs are all ordered is sorted.
- **Complexity**: up to n - 1 passes of up to n - 1 comparisons, O(n^2); a single O(n) pass when the input is already sorted.""",
    "merge_sort": """- **Merge invariant**: the output holds the smallest elements of both halves in sorted order. Taking the smaller of the two front elements keeps it, because both halves are sorted, so the smaller front is the smallest remaining element overall.
- **Correctness by induction**: arrays of length 0 or 1 are sorted; if both halves are sorted by the recursive calls, merging gives a sorted whole.
- **Complexity**: T(n) = 2T(n/2) + n, which is Theta(n log n) by the Master Theorem (case 2). Each of the log n levels does O(n) merge work. Taking from the left half on ties keeps the sort stable.""",
    "quick_sort": """- **Partition invariant**: after partitioning, everything left of the pivot is smaller and everything right is greater or equal, so the pivot is in its final sorted position.
- **Correctness by induction**: sorting the two sides independently sorts the whole array, because no element needs to cross the pivot.
- **Complexity**: balanced splits give T(n) = 2T(n/2) + n = O(n log n). An already sorted input with a first-element pivot gives splits of 0 and n - 1, so T(n) = T(n - 1) + n = O(n^2). A random pivot makes the expected time O(n log n) for every input.""",
    "kth_smallest_largest": """- **Invariant**: the element with sorted index `index` lies in arr[left..right]. Partitioning puts the pivot at its final sorted position `store`.
- If store == index, the pivot is the answer. If store < index, the answer is right of the pivot, so left = store + 1; otherwise right = store - 1. Unlike quicksort, only one side is kept.
- **Complexity**: with random pivots the kept side shrinks by a constant fraction on average, so the work is n + n/2 + n/4 + ... = O(n) expected. A bad pivot every time gives O(n^2). The k-th largest is the element at sorted index n - k.""",
    # ---------------- Arrays and hashing ----------------
    "two_sum": """- **Invariant**: before processing index i, the map holds every value in nums[0..i-1] with its index.
- If a valid pair (j, i) with j < i exists, then when the loop reaches i, nums[j] = target - nums[i] is already in the map, so the pair is found the first time it can be.
- **Complexity**: each element costs one O(1) average hash lookup and one insert, so O(n) time and O(n) space, compared with O(n^2) for checking every pair.""",
    "three_sum": """- **Sorting enables two pointers**: with nums sorted and nums[i] fixed, moving left right only increases the sum and moving right left only decreases it.
- **Invariant**: no pair outside [left, right] can complete a triple with nums[i]. If the sum is too small, nums[left] cannot pair with anything at or before right, so it is dropped; if too big, nums[right] is dropped.
- **Duplicates**: skipping equal values for i, left and right means each distinct triple is reported once.
- **Complexity**: O(n log n) to sort, plus n outer steps of an O(n) two-pointer scan: O(n^2).""",
    "kadane": """- **Invariant**: current is the largest sum of a subarray ending exactly at the current index, and best is the largest sum seen anywhere so far.
- **Recurrence**: the best subarray ending at i either extends the best one ending at i - 1 or starts fresh at i, so current = max(nums[i], current + nums[i]). A negative running sum can only lower any extension, so restarting is never worse.
- **Complexity**: one pass with O(1) state, O(n) time and O(1) space.""",
    "sliding_window": """- **Invariant**: the window s[left..right] contains no repeated character.
- When s[right] was already seen inside the window at index j, every window starting at or before j would contain the repeat, so jumping left to j + 1 skips only windows that cannot be valid.
- Every valid window ending at right is considered at the moment right reaches it, so the maximum length is found.
- **Complexity**: right moves n times and left never moves backwards, so O(n) time, with O(k) space for the alphabet.""",
    "trapping_rain_water": """- Water above index i equals min(max_left(i), max_right(i)) - height[i]: the lower of the two tallest walls on each side decides the level.
- **Two-pointer invariant**: if max_left <= max_right, the lower wall for the left pointer is max_left, because there is already a wall at least as tall somewhere on the right. So the water at left can be finalized as max_left - height[left] without knowing the exact right maximum.
- The symmetric argument handles the right pointer, so each index is finalized exactly once: O(n) time and O(1) space.""",
    "missing_number": """- The numbers 0..n sum to n (n + 1) / 2 (Gauss: pairing the first and last terms gives (n + 1) per pair, over n/2 pairs).
- The array holds all of them except one, so its sum is the full sum minus the missing value. Subtracting gives that value directly.
- **Complexity**: one pass to sum, O(n) time and O(1) space. In languages with fixed-width integers, XOR of 0..n with every element gives the same answer without overflow, because x XOR x = 0.""",
    "second_largest": """- **Invariant**: after each element, first is the largest value seen and second is the largest value strictly smaller than first.
- A new value bigger than first demotes first to second; a value between them replaces second; anything else changes nothing. Each case keeps the invariant.
- **Complexity**: one pass, O(n) time and O(1) space, cheaper than sorting at O(n log n).""",
    "remove_duplicates_array": """- **Invariant**: nums[0..slow] holds every distinct value seen so far, each once, in order.
- Because the array is sorted, duplicates are adjacent. So nums[fast] is new exactly when it differs from nums[slow], the last value kept. Copying it to slow + 1 extends the unique prefix.
- **Complexity**: fast visits each element once, O(n) time and O(1) extra space, done in place.""",
    "rotate_array": """- Rotating right by k moves the last k elements to the front while keeping the order inside each block.
- Write the array as A + B, where B is the last k elements. Reversing the whole array gives reverse(B) + reverse(A): both blocks are in the right place but each is backwards. Reversing the first k elements turns reverse(B) back into B, and reversing the rest turns reverse(A) back into A, giving B + A.
- k is reduced with k % n first, because rotating by n leaves the array unchanged.
- **Complexity**: each element is swapped a constant number of times, O(n) time and O(1) extra space.""",
    "merge_sorted_arrays": """- **Invariant**: the filled tail of the output holds the largest elements seen so far in sorted order.
- Comparing the last unplaced element of each array and writing the larger one to the end works because both inputs are sorted, so the larger of the two last elements is the largest remaining overall.
- Filling from the back means writes never overwrite elements of the first array that have not been read yet.
- **Complexity**: each element is placed once, O(m + n).""",
    "anagram": """- Two strings are anagrams exactly when every character appears the same number of times in both, because rearranging changes order but never counts.
- Incrementing for the first string and decrementing for the second leaves every counter at zero if and only if all counts match.
- **Complexity**: one pass over each string, O(n) time, and O(1) space for a fixed alphabet (O(k) for k distinct characters).""",
    "top_k_frequent": """- **Heap invariant**: after processing some elements, the min-heap holds the k most frequent among them, with the least frequent of those at the top.
- A new element enters, and if the heap exceeds k, the smallest frequency is removed. The removed one cannot be in the final top k, because k elements with frequency at least as high are kept.
- **Complexity**: counting is O(n); each of the u unique elements costs O(log k) heap work, so O(n + u log k), which beats sorting all u elements when k is small.""",
    # ---------------- Math ----------------
    "fibonacci": """- **Invariant**: at step i, a = F(i - 1) and b = F(i).
- The update (a, b) = (b, a + b) produces (F(i), F(i - 1) + F(i)) = (F(i), F(i + 1)), keeping the invariant, which is the definition F(i + 1) = F(i) + F(i - 1).
- **Complexity**: one addition per step, O(n) time and O(1) space. Naive recursion recomputes the same values and takes about 1.6^n calls.""",
    "factorial": """- **Invariant**: after multiplying by i, the accumulator equals i!.
- Starting from 1 = 0! and multiplying by 1, 2, ..., n follows the definition n! = n x (n - 1)!.
- **Complexity**: n multiplications, O(n) time and O(1) space for fixed-size numbers. Python integers grow, so very large n also pays for big-number arithmetic.""",
    "prime_checker": """- If n = a x b with 1 < a <= b, then a x a <= a x b = n, so a <= sqrt(n). So **every composite number has a divisor no larger than its square root**.
- Checking all candidates up to sqrt(n) is therefore enough: if none divides n, n has no divisor other than 1 and itself.
- **Complexity**: O(sqrt n) divisions. Skipping even numbers after 2 halves the work.""",
    "gcd_lcm": """- **Key identity**: gcd(a, b) = gcd(b, a mod b). Any number dividing a and b also divides a - q b = a mod b, and any number dividing b and a mod b also divides a = q b + (a mod b). So both pairs have exactly the same common divisors.
- **Termination**: the second argument strictly decreases and stays non-negative, so it reaches 0, and gcd(g, 0) = g.
- **Complexity**: the remainder at least halves every two steps, so O(log min(a, b)).
- **LCM**: a x b = gcd(a, b) x lcm(a, b), because each prime's exponents satisfy min + max = sum.""",
    "fast_power": """- **Identity**: x^n = (x^2)^(n/2) when n is even, and x^n = x x x^(n - 1) when n is odd.
- **Invariant** in the loop form: result x base^exp always equals the original x^n. Squaring base while halving exp, or moving one factor into result, keeps the product unchanged.
- **Termination and complexity**: exp loses at least one binary digit every two steps, so O(log n) multiplications instead of n. Negative n is handled as 1 / x^(-n).""",
    "armstrong_number": """- The check follows the definition directly: a number with d digits is an Armstrong number when the sum of each digit raised to the power d equals the number.
- **Digit extraction is correct**: n % 10 is the last digit and n // 10 removes it, so the loop visits every digit exactly once.
- **Complexity**: a number n has about log10(n) + 1 digits, so O(log n) digit operations.""",
    "perfect_number": """- Divisors come in pairs (d, n / d) with d <= sqrt(n). Scanning d up to sqrt(n) and adding both members of each pair finds every divisor once.
- When d x d = n, the pair is the same number, so it is added only once.
- Starting the sum at 1 and skipping n itself counts only the proper divisors, which is what the definition requires.
- **Complexity**: O(sqrt n) instead of O(n).""",
    "sum_of_digits": """- **Invariant**: total equals the sum of the digits already removed from the right, and n holds the digits not yet processed.
- n % 10 is the current last digit and n // 10 removes it, so each digit is added exactly once and the loop stops when n becomes 0.
- **Complexity**: one step per digit, O(log10 n).""",
    "matrix_multiplication": """- By definition, C[i][j] is the dot product of row i of A with column j of B, which needs the row length of A (its columns) to equal the column length of B (its rows). Hence the C1 == R2 check.
- The triple loop accumulates each product A[i][k] x B[k][j] into C[i][j] exactly once for every k, which is the sum in the definition.
- Looping i, k, j (instead of i, j, k) reads B row by row, which is friendlier to the CPU cache without changing the result.
- **Complexity**: R1 x C2 cells, each a sum of C1 products: O(R1 x C1 x C2).""",
    "palindrome": """- **Invariant**: before each comparison, s[0..left-1] mirrors s[right+1..n-1].
- If the two characters at left and right differ, the string is not a palindrome. If they match, moving both pointers inward extends the mirrored part.
- When the pointers meet or cross, every character has been matched with its mirror, so the string is a palindrome.
- **Complexity**: about n/2 comparisons, O(n) time and O(1) space.""",
    "reverse_string": """- **Invariant**: after swapping positions left and right, the outer parts s[0..left] and s[right..n-1] hold their final reversed characters.
- Each swap places two characters correctly and moves both pointers inward, so after about n/2 swaps every character is in its mirrored position.
- **Complexity**: O(n) time and O(1) extra space when swapping in place.""",
    "simple_calculator": """- Each operator maps to exactly one arithmetic operation, so dispatching on the operator symbol gives the correct result for valid input.
- Division by zero is checked before dividing because it is undefined, and unknown operators are rejected instead of guessed.
- **Complexity**: O(1) per calculation; input validation is the part that makes it correct, not the arithmetic.""",
    # ---------------- Linked lists, stacks and queues ----------------
    "reverse_linked_list": """- **Invariant**: prev points to the head of the already reversed part, and curr points to the rest of the original list, still unchanged.
- Each step saves curr.next, points curr back to prev, then advances both. The reversed part grows by one node and nothing is lost because next was saved first.
- **Termination**: when curr is None, every node is in the reversed part and prev is the new head.
- **Complexity**: one pass, O(n) time and O(1) space.""",
    "linked_list_cycle": """- **No cycle**: fast reaches the end first, so the loop stops and reports no cycle.
- **Cycle**: once both pointers are inside the cycle of length c, fast gains exactly one node on slow every step. The gap shrinks by one each step, so it reaches 0 within c steps and they meet; fast can never jump over slow.
- **Finding the start** (if needed): if the meeting point is distance m into the cycle, the distance from the head to the cycle start equals the distance from the meeting point to the start, so restarting one pointer at the head and moving both by one finds the entry.
- **Complexity**: O(n) time and O(1) space.""",
    "singly_linked_list": """- **Invariant**: head is the first node, and following next pointers from head visits every element exactly once and ends at None.
- Inserting at the head creates a node whose next is the old head, which keeps the chain intact in O(1).
- Deleting a value links the previous node directly to the node after it, so the chain skips the removed node without breaking.
- **Complexity**: O(1) head insert; O(n) append, search or delete, because nodes must be reached by walking from the head.""",
    "doubly_linked_list": """- **Invariant**: for every node x, x.next.prev == x and x.prev.next == x (where those neighbours exist), and head and tail are the two ends.
- Insert and delete update exactly the four pointers around the change, so the invariant holds afterwards. Updating head or tail when a node is at an end keeps both ends correct.
- With sentinel (dummy) head and tail nodes, every real node always has both neighbours, so the same four-pointer update works with no special cases.
- **Complexity**: O(1) to insert or delete at a known node; O(n) to find a node by value.""",
    "stack_implementation": """- A stack only ever adds and removes at one end, the top. Using the end of a dynamic array as the top means push is an append and pop removes the last element.
- **LIFO holds** because the last element appended is always the last element in the array, so it is the first one removed.
- **Complexity**: O(1) pop and peek, and O(1) amortized push (array growth is amortized; see amortized analysis).""",
    "queue_implementation": """- A queue adds at the back and removes at the front. A deque (double-ended queue) supports O(1) operations at both ends.
- **FIFO holds** because elements leave from the front in the same order they were added at the back.
- A plain Python list would make dequeue O(n), because removing index 0 shifts every remaining element; the deque avoids that.""",
    "circular_queue": """- **Invariant**: the queue's elements occupy count consecutive slots starting at front, wrapping around the array end, so element i is at (front + i) % capacity.
- Enqueue writes at (front + count) % capacity, the first slot after the last element; dequeue reads at front and advances it with (front + 1) % capacity.
- The modulo makes the index wrap from capacity - 1 back to 0, so slots freed at the start are reused and no elements ever shift.
- Tracking count separately distinguishes full (count == capacity) from empty (count == 0), which look the same when only front and rear are stored.""",
    "min_stack": """- **Invariant**: the top of min_stack is always the minimum of all elements currently in the main stack.
- Pushing x pushes min(x, current minimum) onto min_stack, so the minimum after the push is correct. Popping removes the matching entry from both stacks, restoring the minimum from before that push.
- Each level of the stack remembers its own minimum, so no search is ever needed: O(1) for every operation, using O(n) extra space.""",
    "valid_parentheses": """- **Invariant**: the stack holds the opening brackets that are still unmatched, in the order they were opened.
- Brackets must close in reverse order of opening (the most recently opened closes first), which is exactly what the top of a stack gives.
- A closing bracket that does not match the top, or arrives when the stack is empty, can never be fixed later, so it fails immediately. A non-empty stack at the end means some bracket was never closed.
- **Complexity**: O(n) time and O(n) space in the worst case.""",
    "infix_to_postfix": """- **Invariant**: the operator stack holds operators in strictly increasing precedence from bottom to top (between parentheses), and the output is a valid postfix form of everything already completed.
- An operator must be output after both of its operands. Popping every stacked operator with higher precedence (or equal and left-associative) before pushing the new one outputs operators that bind tighter first, which matches how the expression is grouped.
- Parentheses act as a barrier: '(' blocks popping, and ')' flushes everything back to its '(' because a parenthesised group must be complete before anything outside it.
- **Complexity**: each token is pushed and popped at most once, O(n).""",
    "evaluate_postfix": """- **Invariant**: the stack holds the values of the sub-expressions read so far that have not yet been used as operands.
- In postfix, an operator appears right after its two operands are complete, so its operands are the top two values. The top is the right operand because it was pushed last; order matters for - and /.
- A valid expression leaves exactly one value. Fewer than two values when an operator arrives, or extra values at the end, means the expression was malformed.
- **Complexity**: each token is handled once, O(n).""",
    # ---------------- Trees and graphs ----------------
    "bst_implementation": """- **BST invariant**: for every node, all keys in its left subtree are smaller and all keys in its right subtree are larger.
- **Search**: comparing with a node rules out a whole subtree, because the target can only be on one side, so a single root-to-leaf path is enough.
- **Insert** follows the same path and adds the new key where the search fell off the tree, which keeps the invariant.
- **Inorder is sorted**: visiting left subtree, node, right subtree outputs every smaller key before the node and every larger key after it, by induction on the subtree size.
- **Complexity**: O(h) per operation, where h is O(log n) for a balanced tree and O(n) for a skewed one.""",
    "height_of_tree": """- **Recursive definition**: an empty tree has height 0, and a node's height is 1 plus the taller of its two subtrees, because the longest path from the node goes through one of them.
- **Correctness by induction** on the number of nodes: if both subtree heights are correct, the node's height is correct.
- **BFS version**: each loop iteration removes exactly one full level from the queue, so the number of iterations equals the number of levels.
- **Complexity**: every node is visited once, O(n) time; O(h) recursion stack or O(w) queue for the widest level.""",
    "invert_tree": """- **Mirror definition**: the mirror of a tree swaps the left and right subtrees, and each of those subtrees is itself mirrored.
- Swapping the children at every node applies the definition at every level; by induction on height, the whole tree becomes its mirror.
- **Complexity**: each node is visited once, O(n) time, with O(h) recursion stack.""",
    "level_order": """- **Invariant**: at the start of each loop iteration, the queue holds exactly the nodes of one level, from left to right.
- Removing exactly len(queue) nodes processes that level only, while their children (the next level) are added behind them in left-to-right order.
- FIFO order guarantees that a node at depth d is processed before any node at depth d + 1.
- **Complexity**: each node enters and leaves the queue once, O(n).""",
    "bfs_graph": """- **Invariant**: nodes leave the queue in non-decreasing order of their distance (number of edges) from the source.
- The source has distance 0; each node adds its unvisited neighbours at distance + 1 to the back of the queue, so all nodes at distance d come out before any at d + 1. That is why BFS finds shortest paths in unweighted graphs.
- Marking a node visited when it is enqueued ensures it is added once, which prevents infinite loops in cyclic graphs.
- **Complexity**: each vertex is enqueued once and each edge examined once (twice if undirected), O(V + E).""",
    "dfs_graph": """- **Invariant**: a node is marked visited the first time it is reached, and is never expanded again.
- DFS follows one branch as deep as possible, then backtracks to the most recent node with unvisited neighbours (the call stack or explicit stack remembers it), so every node reachable from the start is eventually reached.
- The visited set guarantees termination on cyclic graphs.
- **Complexity**: O(V + E), each vertex expanded once and each edge examined once.""",
    "graph_traversal": """- **BFS** uses a FIFO queue, so nodes are expanded in order of distance from the start: every node at distance d before any at d + 1. That is why it gives shortest paths in unweighted graphs.
- **DFS** uses a stack (or recursion), so it always expands the most recently discovered node, going deep before wide.
- In both, the visited set ensures each node is expanded once, which guarantees termination on cyclic graphs and gives O(V + E) time.""",
    "number_of_islands": """- **Invariant**: every land cell that belongs to an island already counted has been sunk (marked as water or visited).
- When the scan finds unsunk land, it must belong to a new island; the flood fill (BFS or DFS) then sinks every cell connected to it, so that island is never counted again.
- So the count increases exactly once per connected component of land.
- **Complexity**: each cell is visited a constant number of times, O(M x N).""",
    "dijkstra": """- **Invariant**: when a vertex is removed from the min-heap with distance d, d is its true shortest distance.
- **Why**: any other path to that vertex must leave the set of already-final vertices through some vertex still in the heap with distance at least d. With **non-negative edge weights**, the rest of that path can only add to it, so it cannot be shorter than d.
- Relaxing edges (dist[v] = min(dist[v], dist[u] + w)) keeps every tentative distance an upper bound that becomes exact by the time v is removed.
- **Complexity**: O((V + E) log V) with a binary heap. Negative weights break the invariant, which is why Bellman-Ford is used for them.""",
    "dijkstra_shortest_path": """- **Invariant**: when a vertex is removed from the min-heap with distance d, d is its true shortest distance.
- **Why**: any alternative path must leave the set of finalized vertices through a vertex still in the heap whose distance is at least d, and **non-negative edge weights** mean the rest of the path cannot reduce the total.
- Stale heap entries (an older, larger distance for a vertex already finalized) are skipped, which keeps the result correct with a plain heap that has no decrease-key operation.
- **Complexity**: O((V + E) log V) with a binary heap.""",
    "trie": """- **Invariant**: the path from the root following the characters of a word ends at a node marked as the end of that word, and every prefix of every stored word is a path from the root.
- Insert walks or creates one node per character; search walks the same path, so it succeeds exactly when the word was inserted. A prefix search only needs the path to exist, not the end marker.
- **Complexity**: O(L) per operation for a word of length L, independent of how many words are stored, because each step follows one child pointer.""",
    # ---------------- Dynamic programming ----------------
    "coin_change": """- **Subproblem**: dp[a] is the fewest coins that make amount a, with dp[0] = 0.
- **Optimal substructure**: the last coin c of an optimal solution for a leaves amount a - c, which must itself be made optimally (otherwise a better total would exist). So dp[a] = 1 + min over coins of dp[a - c].
- Computing amounts in increasing order guarantees every dp[a - c] is already final when dp[a] needs it. An amount that stays at infinity is unreachable, so the answer is -1.
- **Complexity**: O(amount x number of coins) time and O(amount) space. Greedy choice fails in general: coins {1, 3, 4} and amount 6 give 4 + 1 + 1 greedily but 3 + 3 optimally.""",
    "longest_increasing_subsequence": """- **Invariant**: tails[i] is the smallest possible last element of an increasing subsequence of length i + 1 among the elements seen so far. tails is always strictly increasing.
- For a new value x, binary search finds the first tail >= x. Replacing it with x keeps the same length but with a smaller ending, which can only help future extensions; if x is larger than every tail, it extends the longest subsequence by one.
- The length of tails is therefore the LIS length. (tails itself is not necessarily a valid subsequence; it only tracks the best endings.)
- **Complexity**: n binary searches, O(n log n).""",
    "longest_common_subsequence": """- **Subproblem**: dp[i][j] is the LCS length of text1[0..i) and text2[0..j).
- If the last characters match, some LCS uses them both, so dp[i][j] = dp[i-1][j-1] + 1. If they differ, at least one of them is not in the LCS, so dp[i][j] = max(dp[i-1][j], dp[i][j-1]).
- Filling the table row by row guarantees the three cells each entry needs are already computed. Walking back from dp[m][n] along the choices rebuilds one LCS.
- **Complexity**: O(m x n) time; O(m x n) space for the full table, or O(min(m, n)) keeping only two rows when only the length is needed.""",
    "knapsack_01": """- **Subproblem**: dp[i][w] is the best value using only the first i items within capacity w.
- Item i is either left out, giving dp[i-1][w], or taken once, giving value_i + dp[i-1][w - weight_i]. The best solution is one of the two, so dp[i][w] is their maximum.
- Using row i - 1 in both options is what limits each item to **once**. In the one-row version, looping w from high to low keeps dp[w - weight] at its old (previous item) value for the same reason.
- **Complexity**: O(n x W), pseudo-polynomial because W is a number, not an input length; greedy by value-to-weight ratio is not optimal for 0/1 items.""",
    # ---------------- Systems and design ----------------
    "lru_cache": """- **Invariant**: the linked list orders keys from most recently used (head) to least recently used (tail), and the hash map points every key to its node.
- get and put move the touched node to the head, which keeps the order correct; eviction removes the tail, which is by definition the least recently used key.
- The hash map finds a node in O(1), and the doubly linked list removes and inserts a known node in O(1), so both operations are O(1).
- A plain list would need O(n) to find or move a key, which is why the two structures are combined.""",
    "rate_limiter": """- **Invariant**: tokens never exceed capacity and never go below zero, and tokens are added at exactly rate per second of elapsed time.
- Refilling lazily (adding elapsed x rate on each check, capped at capacity) gives the same token count as a background timer, without needing one.
- So over any interval of length t, at most capacity + rate x t requests are allowed: bursts up to the capacity, and a long-run average equal to the rate.
- **Complexity**: O(1) per check, with a lock or atomic update so concurrent requests cannot spend the same token twice.""",
    "producer_consumer": """- **Invariant**: 0 <= items in the buffer <= capacity, and only one thread changes the buffer at a time (the mutex).
- A producer waits while the buffer is full, and a consumer waits while it is empty. Each condition is rechecked in a while loop after waking, because another thread may have taken the slot first or the wake-up may be spurious.
- After a put, the producer signals "not empty"; after a get, the consumer signals "not full", so a waiting thread wakes exactly when its condition can be true.
- No item is lost or read twice, because every change happens under the lock.""",
    "async_concurrency": """- Awaiting an I/O operation suspends only that coroutine, and the event loop runs other tasks during the wait. So n independent waits overlap and the total time is about the longest one, not their sum.
- gather (or Promise.all) starts every task before waiting on any, which is what creates the overlap. Awaiting them one by one in a loop would run them in sequence.
- A semaphore caps concurrency at limit by making extra tasks wait for a permit, so the time becomes about max(delay) x ceil(n / limit).
- This speeds up I/O-bound work only; CPU-bound work still runs one task at a time on a single event loop thread.""",
    "singleton_pattern": """- **Goal**: exactly one instance exists, even when many threads ask for it at the same moment.
- **Double-checked locking**: the first check skips the lock once the instance exists (fast path). The second check, inside the lock, is needed because two threads can both pass the first check before either creates the instance; only the first to take the lock creates it, and the second sees it already exists.
- The lock makes creation atomic, so no thread can observe a half-built instance or create a second one.""",
    "factory_pattern": """- Callers depend only on the shared interface (Notifier), so any registered class can be returned without changing caller code. This is the open-closed principle: open for extension, closed for modification.
- The registry maps a name to a class, so adding a new type is one registration instead of editing an if/elif chain in every place objects are created.
- Unknown names fail loudly with the list of valid ones, instead of silently returning a wrong type.""",
    "password_hashing": """- A hash is one-way: from the stored digest an attacker can only guess passwords and hash each guess to compare.
- A **random salt per user** makes identical passwords hash differently, so precomputed tables are useless and each user must be attacked separately.
- **Many iterations** (PBKDF2 with 600,000 rounds) multiply the cost of every guess by the same factor: negligible for one login, enormous for billions of guesses.
- **Constant-time comparison** takes the same time whether the first or last byte differs, so response timing does not reveal how close a guess is.""",
    "web_scraper": """- **Timeouts** guarantee that a slow or unresponsive server cannot hang the program forever.
- **Retries with exponential backoff** fix temporary failures (network errors and 5xx server errors) while spacing attempts so they do not overload a struggling server. 4xx errors mean the request itself is wrong, so retrying would never help and the code fails fast.
- Allowing only http and https blocks file:// and other schemes that could read local files.
- Parsing with a real HTML parser handles attributes, nesting and odd spacing that string searching would misread.""",
    "cli_arg_parser": """- Declaring each argument once with its type, default and choices lets the parser validate every input in one place, so the program body only ever sees valid values.
- Invalid input exits with a usage message and status code 2, the Unix convention for command-line errors, so scripts calling the tool can detect the failure.
- Taking argv as a parameter means the same parsing code runs under tests without a real terminal.""",
    "custom_exception": """- A custom exception class names the failure precisely, so callers can catch exactly that case (except InsufficientFundsError) without also catching unrelated errors.
- A hierarchy (a base AppError with specific subclasses) lets callers choose the level: catch one specific error, or every error from the application at once.
- Extra fields such as an error code carry context to the handler, and re-raising with "from" keeps the original cause in the traceback.""",
    "file_handling": """- The with statement guarantees the file is closed when the block ends, even if an exception is raised, because the file object's exit method always runs.
- Opening with an explicit encoding (UTF-8) makes the result the same on every operating system instead of depending on the system default.
- Mode "a" appends without truncating, while "w" replaces the file, so choosing the mode decides whether existing data survives.""",
    "sqlite_crud": """- **Parameterized queries** (? placeholders) send values separately from the SQL text, so input is always treated as data and can never change the query. That is what prevents SQL injection.
- A transaction groups statements so they all commit or none do (atomicity); a failure midway rolls back instead of leaving half-written data.
- Indexed lookups by primary key are O(log n) in the B-tree, while filtering on a column without an index scans every row, O(n).""",
    "rest_api_endpoint": """- Each HTTP method has a fixed meaning: GET reads without side effects, POST creates, PUT replaces, DELETE removes. Clients and caches rely on these meanings, for example GET responses can be cached and PUT and DELETE can be retried safely because they are idempotent.
- Status codes report the outcome in a standard way: 201 created, 404 not found, 422 invalid input, so clients can react without parsing messages.
- Validating the request body at the boundary means the handler only ever works with well-formed data.""",
    "regex_validator": """- A regular expression with ^ and $ anchors must match the entire string, not just a part of it, so extra text before or after makes validation fail.
- Character classes and quantifiers describe exactly which characters may appear and how many times, so each part of the pattern checks one rule of the format.
- Compiling the pattern once and reusing it avoids re-parsing it on every call. Regular expressions check format only; a well-formed email address may still not exist, so real verification needs a confirmation message.""",
    "sql_window_functions": """- A window function computes a value for each row from a set of related rows (the window) without collapsing them like GROUP BY does.
- DENSE_RANK() orders rows within each partition and gives equal values the same rank with no gaps (1, 1, 2), so "rank = N" selects the N-th highest distinct value even with ties. ROW_NUMBER() always gives distinct numbers, which is what makes it suitable for removing duplicates.
- Sorting each partition is O(n log n), or less when an index already provides the order.""",
    "lowest_common_ancestor": """- **What each call returns**: lca(node) returns p or q if one of them is in node's subtree, the LCA if both are, and None if neither is.
- If p and q are found in different subtrees of a node (left and right both non-null), neither subtree contains both, so this node is the deepest node with both below it: the LCA.
- If only one side is non-null, both targets (or the one found so far) are on that side, so its result is passed up unchanged. A node equal to p or q is returned immediately, which also covers the case where one target is an ancestor of the other.
- **Complexity**: each node is visited once, O(N) time, with O(h) recursion stack. (It assumes both targets exist in the tree.)""",
    "topological_sort": """- **Invariant**: a node enters the queue only when its in-degree has dropped to 0, which means every node with an edge into it is already in the output.
- So every edge u -> v has u placed before v, which is exactly the definition of a topological order.
- **Cycle detection**: nodes on a cycle each keep an incoming edge from another cycle node, so their in-degree never reaches 0 and they are never output. If the order is shorter than the number of nodes, a cycle exists.
- **Complexity**: each node is enqueued once and each edge decrements one in-degree once, O(V + E).""",
    "edit_distance": """- **Subproblem**: dp[i][j] is the minimum edits turning word1[0..i) into word2[0..j). Base cases: dp[i][0] = i (delete everything) and dp[0][j] = j (insert everything).
- If the last characters match, they need no edit, so dp[i][j] = dp[i-1][j-1].
- Otherwise the last operation in an optimal edit is one of three: delete word1[i-1] (dp[i-1][j]), insert word2[j-1] (dp[i][j-1]), or replace one with the other (dp[i-1][j-1]), each costing 1. Taking the minimum covers every possibility.
- **Complexity**: O(m x n) time and space; two rows are enough if only the distance is needed.""",
    "binary_tree_diameter": """- The longest path in a tree has a highest node; the path goes down from it into the left subtree and the right subtree. Its length in edges is height(left) + height(right) at that node.
- A post-order DFS computes each node's height from its children's heights, and at the same time checks left_h + right_h as a candidate. Every node is considered as the highest point, so the global maximum is the diameter.
- **Complexity**: one visit per node, O(N) time, instead of O(N^2) from recomputing heights separately for every node.""",
    "ttl_cache": """- **Invariant**: get never returns a value whose expiry time has passed. Each entry stores its absolute expiry (now + ttl), and get compares it with the current time before returning.
- **Lazy expiry**: an expired entry is deleted the first time it is read, so no background timer is needed for correctness. A periodic purge only reclaims memory for keys that are never read again.
- **Complexity**: get and set are O(1) average hash operations; a purge is O(n). Using a monotonic clock instead of wall-clock time avoids errors when the system clock is changed.""",
    "subsets_backtracking": """- **Invariant**: backtrack(start, current) records current, then extends it only with elements at index >= start, so the elements in every subset appear in increasing index order.
- Every subset has exactly one increasing-index order, so each subset is produced **exactly once**: no duplicates and none missing.
- Appending before recursing and popping after restores current to its previous state, so sibling branches start from the same prefix.
- **Complexity**: there are 2^n subsets and copying each costs up to O(n), so O(n x 2^n) time, with O(n) recursion depth.""",
    "bash_automation": """- **set -euo pipefail** stops the script at the first failing command (-e), on any unset variable (-u), and when any command in a pipeline fails (pipefail), so errors cannot silently continue and damage data.
- Quoting every variable ("$var") prevents word splitting and glob expansion, so file names with spaces or special characters are handled correctly.
- Running cleanup in a trap on EXIT guarantees it happens however the script ends.""",
    "subsets_backtracking": """- **Invariant**: at recursion depth i, current contains a choice for every element in nums[0..i-1].
- Each element has two mutually exclusive branches: included or excluded. Exploring both generates all 2^n combinations without duplicates.
- Backtracking (popping the element) restores the state before exploring the exclude branch, requiring only O(n) auxiliary stack space.
- **Complexity**: 2^n subsets of average length n/2, so O(n * 2^n) time to copy subsets and O(n) recursion depth.""",
    "edit_distance": """- **Optimal substructure**: let dp[i][j] be the minimum operations to convert word1[0..i-1] to word2[0..j-1].
- If characters match (word1[i-1] == word2[j-1]), cost is dp[i-1][j-1]. If they differ, we take 1 + min of insert (dp[i][j-1]), delete (dp[i-1][j]), and replace (dp[i-1][j-1]).
- Base cases: converting to an empty string requires i deletions (dp[i][0] = i) and converting from an empty string requires j insertions (dp[0][j] = j).
- **Complexity**: filling the m x n table takes O(m * n) time and O(m * n) space, optimizable to O(min(m, n)) space.""",
    "binary_tree_diameter": """- **Invariant**: the longest path passing through node u as its highest point has length left_height(u) + right_height(u).
- The global diameter is the maximum such path over all nodes in the tree.
- A single bottom-up post-order DFS computes subtree height (1 + max(left, right)) while simultaneously updating the diameter tracker at each node.
- **Complexity**: each node is visited once, giving O(N) time and O(H) recursion stack space for tree height H.""",
    "lowest_common_ancestor": """- **Recursive invariant**: post-order search returns root if root is p or q or None.
- If both left and right recursive calls return non-null, p and q lie in separate subtrees of root, making root the lowest common ancestor.
- If only one child returns non-null, both targets lie within that subtree (or only one was found), so that non-null node is propagated up.
- **Complexity**: O(N) time visiting each node at most once, and O(H) recursion stack space.""",
    "topological_sort": """- **Kahn's invariant**: vertices with in-degree 0 have no unresolved prerequisites and can safely appear next in the topological order.
- Removing an in-degree 0 vertex reduces the in-degrees of its outgoing neighbors; any neighbor whose in-degree drops to 0 is enqueued.
- If the final list contains all V vertices, a valid topological ordering is found. If fewer than V vertices are processed, a directed cycle exists because cyclic nodes never reach in-degree 0.
- **Complexity**: each vertex and edge is processed once, giving O(V + E) time and O(V + E) space.""",
    "ttl_cache": """- **Lazy eviction invariant**: every cache entry stores its value along with an absolute expiry timestamp (current_time + ttl).
- On get(key), if current_time > expiry, the entry is lazily deleted and treated as a cache miss, ensuring stale data is never returned.
- On put(key, val, ttl), existing entries are overwritten with the refreshed expiry.
- **Complexity**: dictionary lookups, inserts, and lazy deletions run in O(1) average time and O(N) space.""",
    "union_find_dsu": """- **Representative invariant**: every element follows parent pointers up to the unique root representative of its connected component (parent[root] == root).
- **Path compression**: linking every visited node along find(x) directly to the root flattens tree depth near 1.
- **Union by rank**: always attaching the shorter tree under the taller root keeps maximum height logarithmic before compression.
- **Complexity**: combined path compression and union by rank give O(alpha(N)) amortized time per operation (practically O(1)) and O(N) space.""",
    "n_queens": """- **Backtracking invariant**: row r always receives exactly one queen, so row conflicts are structurally impossible.
- Every diagonal has constant (r + c) for anti-diagonals and constant (r - c) for main diagonals, allowing O(1) set checks for columns and both diagonals before placement.
- Removing the queen and set entries after recursion restores exact state cleanly for the next column candidate.
- **Complexity**: worst-case O(N!) pruning invalid branches early, with O(N) auxiliary set and stack space.""",
    "merge_intervals": """- **Sorting invariant**: once sorted by start coordinate, any interval that can merge with the active merged block MUST immediately follow it with next_start <= current_end.
- No later interval with start > current_end can ever overlap the current block because all subsequent intervals have even larger start times.
- Extending current_end = max(current_end, next_end) absorbs enclosed or overlapping spans in one sweep.
- **Complexity**: O(N log N) dominated by sorting, followed by an O(N) linear merge pass.""",
    "course_schedule_cycle": """- **3-color DFS invariant**: state 1 marks nodes currently on the active recursion call stack (ancestors of the current node), while state 2 marks nodes whose entire reachable subgraph has been proven cycle-free.
- Reaching a node in state 1 proves a back-edge to an ancestor on the current DFS path, which exists if and only if a directed cycle exists.
- Skipping state 2 nodes avoids redundant work across converging paths.
- **Complexity**: each vertex and directed edge is explored at most once, giving O(V + E) time and O(V + E) space.""",
    "segment_tree": """- **Binary tree invariant**: placing leaves at indices n..2n-1 makes parent i hold the exact sum of children 2*i and 2*i + 1 recursively up to root 1.
- Any contiguous range [left, right) partitions into at most 2 * log2(N) disjoint tree nodes: when left is odd or right is odd, only that boundary node's value is added before stepping inward and halving pointers up a level.
- **Complexity**: O(N) build time and space, with O(log N) iterative point updates and range queries.""",
    "floyd_warshall": """- **DP invariant**: after outer iteration k, dist[i][j] equals the minimum weight path from i to j using ONLY intermediate vertices from {0, 1, ..., k}.
- Either the shortest path from i to j using {0..k} avoids vertex k (already dist[i][j]) or visits k (splitting into two subpaths i->k and k->j over {0..k-1}).
- Taking min(dist[i][j], dist[i][k] + dist[k][j]) covers both choices.
- **Complexity**: three nested loops over V vertices take O(V^3) time and O(V^2) space.""",
}


# Follow-ups that ask for the reasoning behind the previous answer. Anchored to the whole message,
# so a fresh question such as "why is the sky blue" is not mistaken for a follow-up.
_END = r"\s*[?.!]*\s*$"
_THING = r"(?:this|it|that|the\s+(?:solution|answer|code|algorithm|approach|formula|method|result|logic))"
WHY_REQUEST = re.compile(
    r"^(?:(?:but|and|ok|okay|so|hmm)\s*,?\s*)?(?:why|but\s+why|why\s+so|how\s+come)" + _END + "|"
    r"^(?:please\s+|can\s+you\s+|could\s+you\s+)?(?:explain|tell\s+me|show\s+me)\s+why(?:\s+" + _THING +
    r"\s+(?:works?|is\s+(?:correct|right|true|optimal|valid)|holds?))?" + _END + "|"
    r"^why\s+(?:does|do|did|would|will)\s+" + _THING + r"\s+(?:work|hold|give|produce)\b.*$|"
    r"^why\s+(?:is|was)\s+" + _THING + r"\s+(?:correct|right|true|optimal|valid|so|the\s+case|o\s*\().*$|"
    r"^(?:prove\s+(?:it|this|that)|proof|give\s+(?:me\s+)?(?:the\s+|a\s+)?proof|"
    r"what\s+is\s+the\s+(?:proof|invariant|intuition|reasoning)|what'?s\s+the\s+(?:proof|invariant|intuition|reasoning)|"
    r"show\s+(?:me\s+)?the\s+(?:proof|invariant|reasoning))" + _END,
    re.I,
)


def is_why_request(text: str) -> bool:
    """True when the message asks why the previous answer works ("why?", "explain why", "prove it")."""
    return bool(WHY_REQUEST.search((text or "").strip()))
