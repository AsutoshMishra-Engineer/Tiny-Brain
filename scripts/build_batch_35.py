"""
Builds data/corpus/35_software_design_oop_and_core_cs.txt
Generates 60 verified Q&A pairs covering OOP, SOLID, Design Patterns, DBMS, OS, Networks, and Web Security.
100% ASCII clean, no emojis, strict sentence structure.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT / "data" / "corpus" / "35_software_design_oop_and_core_cs.txt"

QA_PAIRS = [
    (
        "What are the four pillars of OOP?",
        "The four pillars of Object-Oriented Programming are Encapsulation, Abstraction, Inheritance, and Polymorphism. Encapsulation bundles data with methods and restricts direct internal access. Abstraction hides implementation complexity behind simple interfaces, while inheritance and polymorphism allow code reuse and interchangeable behaviors."
    ),
    (
        "Explain encapsulation in OOP.",
        "Encapsulation is the mechanism of bundling data attributes and the methods that operate on them within a single class while restricting direct external access. It prevents accidental state corruption by exposing controlled public getter and setter methods. This ensures data integrity, modularity, and easy refactoring without breaking callers."
    ),
    (
        "Explain abstraction in OOP.",
        "Abstraction is the process of hiding internal implementation complexity and showing only the essential interface to the user. For example, a driver uses the steering wheel and pedals without needing to know internal engine combustion mechanics. In code, abstraction is enforced using abstract base classes and interfaces."
    ),
    (
        "Explain polymorphism in OOP.",
        "Polymorphism allows objects of different classes to respond to the same method call in their own specific way. Compile-time polymorphism is achieved through method overloading, while runtime polymorphism is achieved through method overriding in subclasses. This enables writing flexible, modular code that operates uniformly across diverse class hierarchies."
    ),
    (
        "Explain inheritance in OOP.",
        "Inheritance allows a subclass to acquire properties, attributes, and methods from an existing superclass. It promotes code reusability and establishes a natural 'is-a' hierarchical relationship between entities, such as a Dog inheriting from Animal. Subclasses can extend parent behavior or override existing methods to provide specialized functionality."
    ),
    (
        "How do the SOLID principles improve software architecture?",
        "The SOLID principles provide five architectural guidelines (Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion) to make codebases flexible and maintainable. They prevent fragile monolithic designs by minimizing component coupling and enforcing modular boundaries. This enables systems to scale gracefully under changing business requirements without regression."
    ),
    (
        "How does the Single Responsibility Principle reduce code coupling?",
        "The Single Responsibility Principle mandates that a class should have only one reason to change, encapsulating a single business concern. By isolating unrelated responsibilities into dedicated modules, changes in database access or reporting logic will not inadvertently break business calculations. This makes unit testing straightforward and minimizes merge conflicts in collaborative teams."
    ),
    (
        "How does the Open Closed Principle protect legacy code?",
        "The Open Closed Principle requires software entities to be open for extension but closed for modification. Rather than altering battle-tested production classes with branching conditionals, developers introduce new behaviors through polymorphism, interfaces, or inheritance. This eliminates regression risks when deploying new features to production systems."
    ),
    (
        "How does the Liskov Substitution Principle prevent inheritance bugs?",
        "The Liskov Substitution Principle dictates that any subclass must be a drop-in replacement for its superclass without breaking client expectations or invariant assumptions. It prohibits subclasses from narrowing accepted input ranges, expanding thrown exceptions, or altering core return types. This prevents subtle runtime defects in polymorphic object hierarchies."
    ),
    (
        "How does the Interface Segregation Principle prevent fat interfaces?",
        "The Interface Segregation Principle advocates designing small, role-specific interfaces rather than large, monolithic contracts. Clients should never be forced to depend on methods they do not invoke, which avoids empty dummy stub implementations in client classes. Fine-grained interfaces ensure decoupled components and easier mock creation during unit testing."
    ),
    (
        "How does Dependency Injection relate to the Dependency Inversion Principle?",
        "The Dependency Inversion Principle requires that high-level business policies and low-level detail modules both depend upon abstract interfaces. Dependency Injection is the practical implementation pattern that provides these abstract dependencies to objects at runtime rather than having classes hard-code direct constructors. This decouples classes from specific database or API drivers and enables painless testing with test doubles."
    ),
    (
        "What is the Singleton design pattern?",
        "The Singleton pattern ensures that a class has only one instance throughout the entire application lifecycle and provides a global access point to it. It is commonly used for shared resources like database connection pools, configuration managers, and thread pools. Implementations must ensure thread safety during instance initialization to prevent race conditions."
    ),
    (
        "What is the Factory Method design pattern?",
        "The Factory Method pattern defines an interface for creating objects while letting subclasses decide which concrete class to instantiate. Instead of instantiating objects directly with the 'new' keyword, client code delegates creation to a factory method. This decouples object creation logic from client code and simplifies adding new product variants."
    ),
    (
        "What is the Observer design pattern?",
        "The Observer pattern establishes a one-to-many dependency where changes in a subject automatically notify and update all subscribed observer objects. It is the core mechanism behind event-driven programming, publish-subscribe queues, and reactive UI frameworks. This decouples the event producer from its diverse downstream consumers."
    ),
    (
        "What is the Strategy design pattern?",
        "The Strategy pattern defines a family of interchangeable algorithms, encapsulates each one inside a separate class, and allows them to be swapped dynamically at runtime. For example, an e-commerce checkout can swap between CreditCard, PayPal, and Crypto payment strategies without modifying the checkout class. This adheres strictly to the Open-Closed Principle."
    ),
    (
        "What is the Adapter design pattern?",
        "The Adapter pattern allows objects with incompatible interfaces to collaborate by wrapping an existing class with a compatible interface. It acts as an impedance matcher between two distinct systems, similar to a physical power outlet adapter for foreign plugs. This enables integrating legacy libraries or third-party SDKs without refactoring core domain code."
    ),
    (
        "What is the Decorator design pattern?",
        "The Decorator pattern allows you to dynamically attach new behaviors and responsibilities to objects without modifying their underlying class or altering other instances. It wraps the target object inside a decorator object that shares the same interface, forwarding calls while executing auxiliary pre- or post-processing logic. Common examples include logging wrappers, encryption streams, and HTTP middleware."
    ),
    (
        "What is database normalization?",
        "Database normalization is the structural process of organizing relational database tables and columns to minimize data redundancy and eliminate insert, update, and delete anomalies. It divides large tables into smaller, well-structured relational tables linked by foreign keys. By enforcing functional dependencies, normalization guarantees database integrity and consistency across transactions."
    ),
    (
        "What is First Normal Form in databases?",
        "A relational table is in First Normal Form (1NF) if all column values are atomic, meaning each field contains a single scalar value rather than an array or nested list. Additionally, each row must be uniquely identifiable by a primary key, and no duplicate rows are permitted. Enforcing 1NF eliminates repeating groups and multi-valued column attributes."
    ),
    (
        "What is Second Normal Form in databases?",
        "A table is in Second Normal Form (2NF) if it satisfies First Normal Form and contains no partial dependencies on composite primary keys. Every non-key attribute must depend fully on the complete primary key rather than a subset of it. If a composite key consists of StudentID and CourseID, teacher office location must move to a separate course table."
    ),
    (
        "What is Third Normal Form in databases?",
        "A table is in Third Normal Form (3NF) if it is in Second Normal Form and contains no transitive dependencies among non-prime attributes. In simple terms, every non-key column must depend solely on the primary key, and not on another non-key column. For example, storing city and state alongside a zip code violates 3NF because city depends transitively on the zip code."
    ),
    (
        "What is Boyce Codd Normal Form in databases?",
        "Boyce Codd Normal Form (BCNF) is a stricter version of Third Normal Form where for every non-trivial functional dependency X -> Y, X must be a superkey. It addresses rare anomalies in tables with multiple overlapping candidate keys that satisfy standard 3NF. BCNF ensures that no candidate key attributes depend functionally on non-superkey columns."
    ),
    (
        "What are the ACID properties in databases?",
        "ACID stands for Atomicity, Consistency, Isolation, and Durability, which collectively guarantee transaction reliability in relational databases. Atomicity ensures all operations succeed or all rollback cleanly. Consistency guarantees state invariants are preserved, Isolation isolates concurrent transactions from interfering, and Durability guarantees committed changes survive crashes."
    ),
    (
        "What is database indexing and how do B-Trees work?",
        "A database index is an auxiliary data structure that accelerates query retrieval speeds at the cost of slower writes and extra storage. Most relational engines use self-balancing B+ Trees where keys are kept sorted and leaves store table row pointers. This reduces disk seek complexity from an expensive `O(N)` full table scan down to fast `O(log N)` logarithmic traversals."
    ),
    (
        "What is the difference between clustered and non-clustered indexes?",
        "A clustered index determines the physical on-disk storage order of the actual table rows, meaning a table can have only one clustered index (usually the primary key). A non-clustered index creates a separate, auxiliary lookup structure storing indexed column values alongside row locators or pointers to the clustered data. Queries using non-clustered indexes perform an extra lookup step unless all requested columns are covered."
    ),
    (
        "What is virtual memory and paging in operating systems?",
        "Virtual memory provides each process with a contiguous, private memory address space while mapping addresses dynamically to physical RAM frames through hardware page tables. Paging splits memory into fixed-size blocks (typically 4 KB) called pages. When physical RAM is exhausted, inactive pages are swapped to disk storage, allowing systems to run programs larger than physical memory."
    ),
    (
        "What is thrashing in operating systems?",
        "Thrashing occurs when an operating system spends significantly more time swapping pages between physical RAM and disk storage than executing actual application instructions. This happens when the cumulative working sets of active processes exceed total physical RAM capacity. As page faults skyrocket, CPU utilization collapses near zero, causing severe system unresponsiveness until processes are suspended."
    ),
    (
        "What is a deadlock and what are the Coffman conditions?",
        "A deadlock is a permanent stall where a set of processes are blocked because each holds a resource while waiting for another held by a peer. Four Coffman conditions must hold simultaneously: Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait. Breaking any one of these four conditions prevents deadlocks from occurring."
    ),
    (
        "Explain the difference between a binary semaphore and a counting semaphore.",
        "A binary semaphore takes only values 0 and 1, functioning similarly to a mutex to enforce mutual exclusion on a single shared resource. A counting semaphore maintains an integer counter up to N, allowing up to N concurrent threads or processes to access a shared resource pool simultaneously. Counting semaphores are widely used in producer-consumer queues and thread pool throttling."
    ),
    (
        "What is Round Robin CPU scheduling?",
        "Round Robin is a preemptive CPU scheduling algorithm designed for time-sharing systems where each process receives a fixed slice of execution time called a quantum. Once the quantum expires, the operating system pauses the process, saves its context, and moves it to the rear of the ready queue. This ensures fair CPU allocation and prevents process starvation."
    ),
    (
        "How do processes and threads handle shared memory and synchronization?",
        "Processes have isolated virtual memory spaces and cannot see each other's data without explicit inter-process communication (IPC) such as pipes, sockets, or shared memory segments. Threads belong to the same parent process and directly share heap memory, global state, and open file descriptors. Because threads share memory implicitly, developers must coordinate concurrent writes using synchronization primitives like mutexes and condition variables."
    ),
    (
        "What is context switching in operating systems?",
        "A context switch is the kernel mechanism of saving the execution state (CPU registers, program counter, and stack pointer) of an active process so it can be resumed later, and loading the saved state of another. Context switching allows a single CPU core to run multiple processes concurrently through time-slicing. However, it incurs performance overhead due to CPU pipeline stalls and cache invalidations."
    ),
    (
        "How does the TCP three way handshake work?",
        "The TCP three-way handshake establishes a reliable, bidirectional connection between client and server using SYN and ACK control flags. First, the client transmits a SYN packet containing an initial sequence number. The server replies with SYN-ACK, acknowledging the client and proposing its own sequence number, after which the client responds with ACK to finalize the connection."
    ),
    (
        "When should you choose UDP over TCP for networked applications?",
        "UDP is the preferred choice when low transmission latency is prioritized over absolute reliability and guaranteed packet order. It avoids TCP handshake latency, acknowledgment round trips, and head-of-line blocking pauses during packet loss. Common use cases include real-time voice and video calls, multiplayer game state synchronization, and DNS lookups."
    ),
    (
        "How does DNS lookup resolution work?",
        "When you request a domain, the operating system checks its local cache and queries a recursive DNS resolver. If uncached, the resolver queries the Root DNS servers, which direct it to the Top-Level Domain (TLD) servers (such as .com). The TLD server directs the resolver to the domain's Authoritative Name Server, which returns the final IP address."
    ),
    (
        "What happens during an HTTPS TLS handshake?",
        "During a TLS handshake, the client sends supported cipher suites in a ClientHello, and the server responds with ServerHello choosing the cipher and presenting its digital certificate. The client verifies the certificate against trusted Certificate Authorities (CAs). Both parties then generate shared ephemeral keys using asymmetric cryptography (such as Diffie-Hellman) to derive symmetric session keys for fast data encryption."
    ),
    (
        "What is Cross Site Scripting and how is it prevented?",
        "Cross-Site Scripting (XSS) is a web vulnerability where attackers inject malicious JavaScript into web applications, which executes inside unsuspecting victims' browsers to steal session cookies or credentials. It is prevented by sanitizing and contextual encoding of all untrusted user inputs before rendering them in HTML. Additionally, setting HttpOnly flags on session cookies and deploying Content Security Policy (CSP) headers blocks unauthorized script execution."
    ),
    (
        "What is Cross Site Request Forgery and how is it prevented?",
        "Cross-Site Request Forgery (CSRF) tricks an authenticated user into executing unwanted actions on a trusted web application where they hold an active session. Because browsers automatically attach session cookies to cross-origin requests, malicious sites can trigger state changes without user consent. CSRF is mitigated using cryptographically secure anti-CSRF tokens, SameSite cookie attributes (`SameSite=Strict` or `Lax`), and custom request headers."
    ),
    (
        "How do prepared statements and parameterized queries prevent SQL injection?",
        "Prepared statements pre-compile the SQL query structure in the database engine before user-supplied parameters are bound into placeholder slots. The database engine treats parameter values strictly as literal data rather than executable SQL syntax commands. Even if malicious SQL syntax is injected inside the input string, the query parser will not execute it, completely eliminating SQL injection risks."
    ),
    (
        "Explain role-based access control and attribute-based access control.",
        "Role-Based Access Control (RBAC) assigns permissions to predefined business roles (such as Admin, Editor, or Viewer) and assigns users to those roles. Attribute-Based Access Control (ABAC) evaluates fine-grained dynamic attributes including user identity, resource status, IP address, and time of day to determine authorization decisions. RBAC provides simple administrative hierarchies, while ABAC allows complex context-aware access policies."
    ),
    (
        "What is a JSON Web Token and how does it work?",
        "A JSON Web Token (JWT) is a compact, URL-safe standard used for securely transmitting claims between parties as a JSON object. A JWT consists of three base64-encoded segments separated by dots: Header, Payload, and Signature. The signature is computed using a secret key or asymmetric key pair, allowing servers to verify token authenticity and permissions statelessly without querying a session database."
    ),
    (
        "What is Cross Origin Resource Sharing in web browsers?",
        "Cross-Origin Resource Sharing (CORS) is an HTTP-header based security mechanism that allows servers to specify which external origins are permitted to access their resources. By default, web browsers enforce the Same-Origin Policy, blocking web scripts from making cross-origin requests. Servers send `Access-Control-Allow-Origin` and handle preflight `OPTIONS` requests to grant explicit access to approved third-party domains."
    ),
    (
        "What is the difference between HTTP 1.1 and HTTP 2?",
        "HTTP/1.1 transmits plaintext headers and suffers from Head-of-Line blocking, where each TCP connection handles one request-response cycle sequentially. HTTP/2 introduces binary framing, bidirectional multiplexing of multiple streams over a single TCP connection, HPACK header compression, and server push. This drastically reduces page load latency by eliminating connection overhead and concurrent connection limits."
    ),
    (
        "What is HTTP 3 and QUIC protocol?",
        "HTTP/3 replaces TCP with the QUIC transport protocol, which runs over UDP in user space to eliminate transport-layer Head-of-Line blocking. Because QUIC implements its own stream-level loss recovery, packet loss on one stream does not pause other concurrent streams. QUIC also integrates TLS 1.3 encryption by default, enabling zero-round-trip time (0-RTT) connection resumptions."
    ),
    (
        "What is a REST API and its architectural constraints?",
        "A REST (Representational State Transfer) API is an architectural style for networked hypermedia applications adhering to six core constraints: Client-Server separation, Statelessness, Cacheability, Layered System, Code-on-Demand (optional), and a Uniform Interface. Resources are identified by URIs and manipulated using standard HTTP verbs (`GET`, `POST`, `PUT`, `DELETE`) with JSON or XML representations."
    ),
    (
        "What is GraphQL and how does it differ from REST?",
        "GraphQL is an open query language and server-side runtime that allows clients to request exactly the data fields they need through a single endpoint. Unlike REST, which often results in over-fetching or multiple round-trip requests across separate endpoints, GraphQL provides a strongly-typed schema and nested queries. This optimizes network payloads for mobile clients and complex data models."
    ),
    (
        "What are WebSockets and when should they be used?",
        "WebSockets provide full-duplex, bidirectional communication channels over a single, persistent TCP connection established via an initial HTTP Upgrade handshake. Unlike HTTP polling, either the client or server can transmit binary and text frames at any time with minimal frame overhead. WebSockets are ideal for real-time applications such as live chat, financial tickers, collaborative editing, and multiplayer games."
    ),
    (
        "What is the difference between Docker containers and Virtual Machines?",
        "Virtual Machines virtualize physical hardware by running complete guest operating systems on top of a hypervisor, consuming significant memory and requiring minutes to boot. Docker containers share the host operating system kernel and isolate application processes using Linux namespaces and cgroups. Consequently, containers are lightweight, consume megabytes rather than gigabytes, and start in milliseconds."
    ),
    (
        "What are the trade-offs between a linear git history and a merge-based git history?",
        "A linear history achieved via rebase or squash-merging provides a clean, easily readable commit log where git bisect operates without encountering parallel merge commit paths. However, rebasing rewrites commit hashes and can discard the exact historical context of when branches diverged. A merge-based history preserves the authentic historical branch topology and parallel feature development at the expense of log clutter."
    ),
    (
        "What is Continuous Integration and Continuous Deployment?",
        "Continuous Integration (CI) is the engineering practice of automating code building and automated testing every time developers commit changes to a shared repository. Continuous Deployment (CD) automatically releases passing builds directly to production staging environments without manual intervention. CI/CD pipelines detect defects early, reduce integration risk, and accelerate software delivery velocity."
    ),
    (
        "What causes stack overflow versus heap out-of-memory errors?",
        "A stack overflow error occurs when function call depth or deeply nested recursive invocations exhaust the thread's fixed-size call stack limit. In contrast, an out-of-memory error occurs when dynamic allocations on the process heap exceed physical RAM and configured swap capacity. Stack overflows are usually solved by converting deep recursion into iteration, while heap exhaustion requires finding and fixing object memory leaks."
    ),
    (
        "How does garbage collection work in programming languages?",
        "Garbage collection is an automatic memory management process that identifies and reclaims memory allocated to objects that are no longer reachable by the running program. Modern runtimes (like the JVM, V8, and Python) use generational tracing collectors based on the weak generational hypothesis, categorizing objects into young and old generations. Reachability is traced from root pointers, sweeping away unreachable objects to prevent memory leaks."
    ),
    (
        "What is a memory leak and how do you detect it?",
        "A memory leak occurs when a computer program retains references to allocated memory that is no longer needed, preventing the operating system or garbage collector from reclaiming it. Over time, memory consumption grows until the system exhausts memory and crashes with out-of-memory errors. Developers detect leaks using profilers (such as Valgrind, heap snapshots, and tracemalloc) to inspect allocation churn."
    ),
    (
        "What is the difference between synchronous and asynchronous execution?",
        "Synchronous execution executes instructions sequentially, blocking subsequent code until the current operation completes its work. Asynchronous execution delegates long-running tasks (like disk I/O or network requests) to background workers and resumes execution immediately without blocking the main thread. When the asynchronous operation finishes, its result is returned through callbacks, promises, or async-await coroutines."
    ),
    (
        "How does an event loop work in JavaScript and Python asyncio?",
        "An event loop is a single-threaded runtime loop that continuously monitors an event queue and dispatches callbacks or coroutines to the call stack when idle. When an asynchronous I/O operation is initiated, it is delegated to the operating system kernel (such as epoll or kqueue). When I/O readiness notifications arrive, the event loop queues corresponding handlers, providing high concurrent I/O throughput on a single thread."
    ),
    (
        "What is the difference between dynamic programming and greedy algorithms?",
        "Greedy algorithms make the locally optimal choice at each step hoping it leads to a global optimum, without re-evaluating previous decisions or exploring all combinations. Dynamic programming solves problems with overlapping subproblems and optimal substructure by evaluating all subproblems and caching intermediate solutions using memoization or tabulation. Greedy algorithms are faster `O(N)`, but dynamic programming guarantees global optimality when greedy choices fail."
    ),
    (
        "What is the difference between Breadth First Search and Depth First Search?",
        "Breadth-First Search (BFS) explores a graph level by level using a FIFO queue, guaranteeing the shortest path in unweighted graphs. Depth-First Search (DFS) explores as deep as possible along each branch before backtracking using a LIFO stack or recursive call stack. BFS requires `O(V)` queue space across wide levels, whereas DFS requires `O(H)` stack space proportional to tree height."
    ),
    (
        "What is Big O notation and time complexity?",
        "Big O notation is a mathematical notation used in computer science to describe the upper bound of an algorithm's runtime growth rate as input size `N` approaches infinity. It characterizes worst-case performance independently of hardware, CPU clock speed, or programming language. Common complexity classes include constant `O(1)`, logarithmic `O(log N)`, linear `O(N)`, linearithmic `O(N log N)`, and quadratic `O(N^2)`."
    ),
    (
        "What is space complexity in computer algorithms?",
        "Space complexity measures the total amount of auxiliary memory an algorithm requires relative to input size `N`, excluding the input data itself. It accounts for auxiliary data structures (such as arrays, hash tables, and queues) and recursive call stack frames. In-place algorithms achieve `O(1)` constant auxiliary space, making them highly efficient on memory-constrained systems."
    ),
    (
        "How should an engineering student prepare for technical coding interviews?",
        "To prepare effectively, master core data structures (arrays, hash maps, trees, heaps, graphs) and fundamental algorithmic patterns (Two Pointers, Sliding Window, BFS/DFS, Binary Search, and Dynamic Programming). Solve problems systematically by verbalizing your thought process, analyzing time and space complexity upfront, and testing edge cases with empty, negative, or large inputs. Regular mock interviews build composure and articulate communication under real-world interview conditions."
    ),
]

def main():
    lines = [
        "# Batch 35: Object-Oriented Design, SOLID Principles, System Architecture & Core CS",
        "# Verified Q&A pairs for Tiny Brain Engine. 1-3 sentences, zero emojis, clean English.\n"
    ]
    for q, a in QA_PAIRS:
        lines.append(f"Human: {q}")
        lines.append(f"Tiny Brain: {a}\n")

    content = "\n".join(lines)
    OUTPUT_FILE.write_text(content, encoding="utf-8")
    print(f"Generated {len(QA_PAIRS)} verified Q&A pairs in {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
