"""Role-based technical interview question bank with concepts and evaluation metadata."""

import random
import re
from typing import Any, Optional

CAREER_STATUSES: list[dict[str, str]] = [
    {
        "name": "Student",
        "description": "Currently pursuing education.",
        "icon": "student",
    },
    {
        "name": "Fresher",
        "description": "Recently graduated or entering the professional world.",
        "icon": "fresher",
    },
    {
        "name": "Job Seeker",
        "description": "Actively looking for job opportunities.",
        "icon": "job_seeker",
    },
    {
        "name": "Working Professional",
        "description": "Currently employed and preparing for career growth or a job change.",
        "icon": "working_pro",
    },
]

CAREER_STATUS_NAMES: list[str] = [item["name"] for item in CAREER_STATUSES]

JOB_ROLES: list[str] = [
    "Software Developer",
    "Web Developer",
    "Python Developer",
    "Java Developer",
    "Data Analyst",
    "Data Scientist",
    "AI/ML Engineer",
    "Cloud Engineer",
    "Cybersecurity Engineer",
    "Database Administrator",
    "Other",
]

PROFESSIONS: list[dict[str, str]] = [
    {"name": "Software Developer", "summary": "Data structures, algorithms, architecture, and system design."},
    {"name": "Web Developer", "summary": "Frontend, HTTP/REST APIs, security, and browser performance."},
    {"name": "Python Developer", "summary": "Python internals, async I/O, generators, and backend engineering."},
    {"name": "Java Developer", "summary": "JVM memory, concurrency, collections, and enterprise OOP."},
    {"name": "Data Analyst", "summary": "SQL analytics, KPI diagnostics, statistics, and visualization."},
    {"name": "Data Scientist", "summary": "Statistical modeling, experimentation, feature engineering, and validation."},
    {"name": "AI/ML Engineer", "summary": "Model training, neural architectures, LLM systems, and MLOps."},
    {"name": "Cloud Engineer", "summary": "Containers, networking, IaC, observability, and high availability."},
    {"name": "Cybersecurity Engineer", "summary": "Threat modeling, OWASP defenses, IAM, and incident response."},
    {"name": "Database Administrator", "summary": "Indexing, transactions, replication, backup, and query tuning."},
    {"name": "Other", "summary": "Core engineering fundamentals, problem-solving, and collaboration."},
]

DIFFICULTY_LEVELS: list[str] = [
    "Beginner",
    "Intermediate",
    "Advanced",
]

QUESTION_COUNTS: list[int] = [3, 5, 7, 10]


def _q(
    qid: str,
    role: str,
    difficulty: str,
    text: str,
    topic_keywords: list[str],
    concepts: list[tuple[str, list[str]]],
    ideal_hint: str,
) -> dict[str, Any]:
    """Build a structured interview question record."""
    return {
        "id": qid,
        "role": role,
        "difficulty": difficulty,
        "text": text,
        "topic_keywords": topic_keywords,
        "concepts": [
            {"label": label, "terms": terms}
            for label, terms in concepts
        ],
        "ideal_hint": ideal_hint,
    }


QUESTION_BANK: list[dict[str, Any]] = [
    # =========================================================================
    # PYTHON DEVELOPER (12 questions: 4 Beginner, 4 Intermediate, 4 Advanced)
    # =========================================================================
    _q(
        "py_beg_1",
        "Python Developer",
        "Beginner",
        "What is the difference between a list and a tuple in Python? When would you use one instead of the other?",
        ["list", "tuple", "python", "mutable", "immutable", "sequence", "data structure"],
        [
            ("Mutability difference", ["mutable", "immutable", "modify", "change", "cannot change", "fixed"]),
            ("Syntax difference", ["square bracket", "parentheses", "[]", "()"]),
            ("Performance or memory aspect", ["faster", "memory", "overhead", "lightweight", "hashable"]),
            ("Practical use case", ["dictionary key", "constant", "coordinates", "dynamic", "append", "use case", "example"]),
        ],
        "Explain that lists are mutable using square brackets while tuples are immutable using parentheses, making tuples slightly lighter, hashable for dictionary keys, and ideal for fixed data.",
    ),
    _q(
        "py_beg_2",
        "Python Developer",
        "Beginner",
        "How does a Python dictionary store data? Why is finding a value by its key usually so fast?",
        ["dictionary", "dict", "key", "value", "hash", "lookup", "mapping"],
        [
            ("Key-value mapping", ["key", "value", "pair", "mapping"]),
            ("Hash table mechanism", ["hash", "hash table", "hashing", "hashable"]),
            ("Time complexity O(1)", ["o(1)", "constant time", "fast", "direct"]),
            ("Key uniqueness or immutability", ["unique", "immutable", "string", "tuple"]),
        ],
        "Mention that dictionaries store unique hashable keys mapped to values using a hash table, enabling average O(1) constant-time lookups.",
    ),
    _q(
        "py_beg_3",
        "Python Developer",
        "Beginner",
        "What is a list comprehension in Python? Why might you choose it over a regular for loop?",
        ["list comprehension", "loop", "python", "concise", "iterable", "expression"],
        [
            ("Concise syntax", ["concise", "single line", "one line", "shorter", "readable"]),
            ("Filtering or transformation", ["condition", "filter", "if", "transform", "expression", "iterable"]),
            ("Performance benefit", ["faster", "performance", "speed", "optimized"]),
            ("Readability caveat or example", ["example", "nested", "complex", "readability"]),
        ],
        "Describe list comprehensions as a compact syntax to transform and filter iterables in one line, often running faster than manual append loops while staying readable for simple logic.",
    ),
    _q(
        "py_beg_4",
        "Python Developer",
        "Beginner",
        "In Python, what is the difference between the equality operator (==) and the 'is' operator?",
        ["==", "is", "equality", "identity", "object", "memory", "reference"],
        [
            ("Value equality (==)", ["value", "equality", "equal", "content"]),
            ("Object identity (is)", ["identity", "memory", "same object", "reference", "address", "id"]),
            ("Common use with None", ["none", "singleton", "is none"]),
            ("Concrete example", ["example", "list", "integer", "two lists"]),
        ],
        "Clarify that '==' compares values for equality whereas 'is' checks whether two variables reference the exact same object in memory, such as checking 'x is None'.",
    ),
    _q(
        "py_int_1",
        "Python Developer",
        "Intermediate",
        "What is a decorator in Python, which wraps another function to add extra behavior? How would you use one in a real backend application?",
        ["decorator", "function", "wrapper", "python", "higher-order", "syntax"],
        [
            ("Higher-order function concept", ["function", "argument", "returns", "higher-order", "callable"]),
            ("Wrapper / modifying behavior", ["wrap", "wrapper", "extend", "modify", "without changing"]),
            ("@ syntax usage", ["@", "at symbol", "syntactic sugar"]),
            ("Real-world example", ["logging", "authentication", "login", "caching", "timing", "flask", "route", "permission"]),
        ],
        "Explain that decorators wrap a function or class to extend behavior without altering its source code, commonly applied using '@' for logging, authentication, caching, or Flask routes.",
    ),
    _q(
        "py_int_2",
        "Python Developer",
        "Intermediate",
        "How is a generator different from a regular function in Python? What does the yield keyword do?",
        ["generator", "yield", "iterator", "memory", "lazy", "function", "return"],
        [
            ("Yield vs return", ["yield", "pause", "resume", "state", "return"]),
            ("Lazy evaluation", ["lazy", "on demand", "one at a time", "next"]),
            ("Memory efficiency", ["memory", "large file", "stream", "efficient", "without storing"]),
            ("Iterator protocol", ["iterator", "iterable", "stopiteration", "for loop"]),
        ],
        "State that generators use 'yield' to produce values lazily one at a time while preserving execution state, saving memory on large streams or files.",
    ),
    _q(
        "py_int_3",
        "Python Developer",
        "Intermediate",
        "How do context managers and the 'with' statement work in Python? Why are they useful for managing resources like files or connections?",
        ["context manager", "with", "resource", "enter", "exit", "file", "cleanup"],
        [
            ("Automatic resource management", ["resource", "cleanup", "close", "automatically", "leak"]),
            ("__enter__ and __exit__", ["enter", "exit", "dunder", "protocol", "contextlib"]),
            ("Exception safety", ["exception", "error", "finally", "safe", "guaranteed"]),
            ("Practical example", ["file", "open", "database", "connection", "lock"]),
        ],
        "Explain that 'with' uses __enter__ and __exit__ methods to acquire and reliably release resources like files, locks, or database connections even if exceptions occur.",
    ),
    _q(
        "py_int_4",
        "Python Developer",
        "Intermediate",
        "What do *args and **kwargs mean in a Python function? When should you use them?",
        ["args", "kwargs", "arguments", "positional", "keyword", "function", "unpacking"],
        [
            ("*args positional tuple", ["positional", "tuple", "variable number", "args"]),
            ("**kwargs keyword dictionary", ["keyword", "dictionary", "dict", "named", "kwargs"]),
            ("Unpacking or forwarding", ["unpack", "forward", "wrapper", "decorator", "inheritance", "super"]),
            ("Clear example", ["example", "function", "flexible", "pass"]),
        ],
        "Cover that *args collects extra positional arguments as a tuple and **kwargs collects extra keyword arguments as a dictionary, useful in wrappers, decorators, and flexible APIs.",
    ),
    _q(
        "py_adv_1",
        "Python Developer",
        "Advanced",
        "What is the Global Interpreter Lock, or GIL, in Python? How does it affect multithreading compared to multiprocessing?",
        ["gil", "global interpreter lock", "cpython", "thread", "multiprocessing", "concurrency", "cpu"],
        [
            ("Single thread bytecode execution", ["one thread", "mutex", "lock", "bytecode", "cpython"]),
            ("Impact on CPU-bound tasks", ["cpu", "cpu-bound", "parallel", "bottleneck", "slow"]),
            ("I/O-bound suitability", ["i/o", "io-bound", "network", "disk", "releases"]),
            ("Multiprocessing or asyncio alternative", ["multiprocessing", "process", "asyncio", "separate memory", "core"]),
        ],
        "Explain that CPython's GIL allows only one thread to execute Python bytecode at a time, limiting CPU-bound threads while still benefiting I/O-bound workloads; use multiprocessing for CPU parallelism.",
    ),
    _q(
        "py_adv_2",
        "Python Developer",
        "Advanced",
        "How does Python manage memory behind the scenes? Please include how reference counting and cyclic garbage collection work together.",
        ["memory", "garbage collection", "reference counting", "cycle", "heap", "allocation"],
        [
            ("Reference counting", ["reference count", "refcount", "zero", "deallocate"]),
            ("Cyclic garbage collector", ["cycle", "circular", "cyclic", "generational", "gc"]),
            ("Private heap and allocator", ["heap", "pymalloc", "private heap", "object"]),
            ("Practical awareness", ["memory leak", "del", "weakref", "generation"]),
        ],
        "Describe Python's primary reference counting mechanism paired with a generational cyclic garbage collector to reclaim circular references inside its private object heap.",
    ),
    _q(
        "py_adv_3",
        "Python Developer",
        "Advanced",
        "What is asyncio in Python? When is asynchronous programming better than using traditional threads?",
        ["asyncio", "async", "await", "event loop", "coroutine", "concurrency", "i/o"],
        [
            ("Event loop and coroutines", ["event loop", "coroutine", "async", "await"]),
            ("Cooperative multitasking", ["cooperative", "non-blocking", "single thread", "suspend", "yield"]),
            ("High-concurrency I/O use cases", ["i/o", "network", "api", "websocket", "thousands", "socket"]),
            ("Comparison with threads", ["thread", "overhead", "context switch", "race condition", "blocking"]),
        ],
        "Explain that asyncio runs coroutines on a single-threaded event loop via async/await, excelling at high-concurrency non-blocking I/O with lower overhead than OS threads.",
    ),
    _q(
        "py_adv_4",
        "Python Developer",
        "Advanced",
        "What is the difference between a shallow copy and a deep copy in Python? What bugs can happen if you do not handle them carefully?",
        ["shallow copy", "deep copy", "reference", "nested", "mutable", "copy"],
        [
            ("Shallow copy behavior", ["shallow", "outer", "reference", "nested", "same inner"]),
            ("Deep copy behavior", ["deep", "recursive", "independent", "new objects", "deepcopy"]),
            ("Mutation side-effect bug", ["mutate", "modify", "side effect", "shared", "unexpected", "bug"]),
            ("Module or syntax example", ["copy module", "slice", "list()", "dict.copy", "example"]),
        ],
        "Clarify that shallow copies duplicate only the top-level container while sharing nested mutable objects, whereas copy.deepcopy recursively clones all nested structures to prevent unintended mutations.",
    ),

    # =========================================================================
    # JAVA DEVELOPER (12 questions: 4 Beginner, 4 Intermediate, 4 Advanced)
    # =========================================================================
    _q(
        "java_beg_1",
        "Java Developer",
        "Beginner",
        "What are the four main principles of Object-Oriented Programming in Java? Please share a short example for each.",
        ["oop", "encapsulation", "inheritance", "polymorphism", "abstraction", "java", "class"],
        [
            ("Encapsulation", ["encapsulation", "private", "getter", "setter", "data hiding"]),
            ("Inheritance", ["inheritance", "extends", "parent", "child", "subclass", "reuse"]),
            ("Polymorphism", ["polymorphism", "overload", "override", "many forms", "runtime"]),
            ("Abstraction", ["abstraction", "abstract", "interface", "hide implementation"]),
        ],
        "Cover Encapsulation (hiding state via private fields/getters), Inheritance (reusing behavior via extends), Polymorphism (overloading/overriding), and Abstraction (interfaces/abstract classes).",
    ),
    _q(
        "java_beg_2",
        "Java Developer",
        "Beginner",
        "In Java, what is the difference between the JDK, the JRE, and the JVM?",
        ["jdk", "jre", "jvm", "bytecode", "compiler", "java", "runtime"],
        [
            ("JVM role", ["jvm", "virtual machine", "bytecode", "execute", "platform independent"]),
            ("JRE role", ["jre", "runtime", "libraries", "run"]),
            ("JDK role", ["jdk", "development kit", "compiler", "javac", "tools", "develop"]),
            ("Relationship hierarchy", ["contains", "includes", "inside", "superset"]),
        ],
        "Explain that JVM executes bytecode, JRE bundles the JVM plus standard libraries to run apps, and JDK includes the JRE plus development tools like javac for building apps.",
    ),
    _q(
        "java_beg_3",
        "Java Developer",
        "Beginner",
        "Why are String objects immutable in Java, meaning they cannot be changed once created? When should you use StringBuilder instead?",
        ["string", "immutable", "stringbuilder", "stringbuffer", "memory", "pool"],
        [
            ("Immutability meaning", ["immutable", "cannot be changed", "new object"]),
            ("String pool and security/thread safety", ["string pool", "cache", "security", "thread safe", "hashcode"]),
            ("Concatenation performance issue", ["loop", "concatenation", "memory", "garbage"]),
            ("StringBuilder use case", ["stringbuilder", "mutable", "append", "efficient", "single thread"]),
        ],
        "Mention that String immutability enables the string constant pool, caching, and security, while StringBuilder provides a mutable buffer to avoid creating excessive objects during repeated concatenation.",
    ),
    _q(
        "java_beg_4",
        "Java Developer",
        "Beginner",
        "In Java, what is the difference between method overloading and method overriding?",
        ["overloading", "overriding", "polymorphism", "parameters", "inheritance", "java"],
        [
            ("Overloading definition", ["overloading", "same class", "different parameters", "signature", "compile time"]),
            ("Overriding definition", ["overriding", "subclass", "parent", "inheritance", "same signature", "runtime"]),
            ("@Override or return type rule", ["@override", "annotation", "return type", "access modifier"]),
            ("Clear example", ["example", "class", "method"]),
        ],
        "Distinguish compile-time overloading (same method name, different parameter lists in the same class) from runtime overriding (redefining a superclass method with the same signature in a subclass).",
    ),
    _q(
        "java_int_1",
        "Java Developer",
        "Intermediate",
        "How is an abstract class different from an interface in Java? When would you choose one over the other?",
        ["abstract class", "interface", "java", "implements", "extends", "design"],
        [
            ("Multiple inheritance of interfaces", ["multiple", "implements", "single inheritance", "extends"]),
            ("State and constructors", ["constructor", "instance variable", "field", "state", "constant"]),
            ("Default/static methods vs abstract methods", ["default", "static", "method body", "java 8"]),
            ("Design decision (is-a vs capability)", ["is-a", "capability", "contract", "shared code", "example"]),
        ],
        "Explain that classes can implement multiple interfaces (defining capabilities/contracts) but extend only one abstract class (sharing common state, constructors, and base behavior).",
    ),
    _q(
        "java_int_2",
        "Java Developer",
        "Intermediate",
        "How does HashMap store and look up keys internally in Java? Why are the equals and hashCode methods important?",
        ["hashmap", "hashcode", "equals", "bucket", "collision", "java"],
        [
            ("Bucket array & hashing", ["bucket", "array", "hashcode", "index"]),
            ("Collision handling", ["collision", "linked list", "red-black tree", "tree", "java 8"]),
            ("equals() and hashCode() contract", ["equals", "hashcode", "contract", "same hash", "key"]),
            ("Time complexity / resizing", ["o(1)", "load factor", "resize", "rehash", "o(log n)"]),
        ],
        "Describe how HashMap hashes keys into buckets, resolves collisions with linked lists or balanced trees (Java 8+), and relies on consistent hashCode() and equals() implementations for key lookup.",
    ),
    _q(
        "java_int_3",
        "Java Developer",
        "Intermediate",
        "In Java, what is the difference between checked and unchecked exceptions? How should you handle each type?",
        ["exception", "checked", "unchecked", "runtimeexception", "try", "catch", "throws"],
        [
            ("Checked exceptions (compile time)", ["checked", "compile time", "throws", "try", "catch", "ioexception"]),
            ("Unchecked exceptions (runtime)", ["unchecked", "runtime", "runtimeexception", "nullpointer", "indexoutofbounds"]),
            ("Recovery vs programming bug", ["recover", "external", "bug", "validation", "logic error"]),
            ("Best practice (try-with-resources / logging)", ["try-with-resources", "finally", "log", "swallow", "custom"]),
        ],
        "Contrast compile-time checked exceptions (recoverable external issues like IOException) with unchecked RuntimeExceptions (often programming errors), and mention proper handling with try-with-resources.",
    ),
    _q(
        "java_int_4",
        "Java Developer",
        "Intermediate",
        "What is the difference between ArrayList and LinkedList in Java? When is each one a better choice?",
        ["arraylist", "linkedlist", "list", "performance", "memory", "java"],
        [
            ("Underlying data structure", ["dynamic array", "doubly linked", "node", "pointer", "contiguous"]),
            ("Random access speed", ["o(1)", "random access", "get", "index", "cache"]),
            ("Insertions and deletions", ["insert", "delete", "shift", "middle", "o(n)", "head"]),
            ("Memory overhead & recommendation", ["memory", "overhead", "arraylist", "default", "queue"]),
        ],
        "Compare ArrayList's dynamic array (O(1) random access, better cache locality) with LinkedList's doubly-linked nodes (higher memory overhead, faster head/tail edits, rarely faster in practice for random access).",
    ),
    _q(
        "java_adv_1",
        "Java Developer",
        "Advanced",
        "How does Java Garbage Collection clean up unused memory? What are the main memory areas inside the JVM?",
        ["jvm", "garbage collection", "heap", "stack", "metaspace", "young generation"],
        [
            ("Heap vs Stack vs Metaspace", ["heap", "stack", "metaspace", "method area"]),
            ("Generational hypothesis (Young/Old)", ["young", "eden", "survivor", "old", "tenured", "generational"]),
            ("Mark-sweep-compact / GC roots", ["mark", "sweep", "compact", "gc root", "reachable"]),
            ("Modern collectors or tuning", ["g1", "zgc", "stop the world", "pause", "latency"]),
        ],
        "Cover JVM stack, metaspace, and generational heap (Eden, Survivor, Old), explaining how collectors trace from GC roots to reclaim unreachable objects and minimize stop-the-world pauses (e.g., G1GC).",
    ),
    _q(
        "java_adv_2",
        "Java Developer",
        "Advanced",
        "In Java multithreading, how do synchronized, volatile, and ConcurrentHashMap work to keep shared data safe?",
        ["concurrency", "synchronized", "volatile", "concurrenthashmap", "thread", "lock"],
        [
            ("volatile visibility", ["volatile", "visibility", "main memory", "cache", "happens-before", "not atomic"]),
            ("synchronized mutual exclusion", ["synchronized", "monitor", "lock", "atomic", "mutual exclusion"]),
            ("ConcurrentHashMap design", ["concurrenthashmap", "bucket", "cas", "fine-grained", "lock-free", "segment"]),
            ("Deadlock or race condition awareness", ["race condition", "deadlock", "thread safe"]),
        ],
        "Distinguish volatile (guarantees cross-thread visibility, not atomicity) from synchronized (mutual exclusion + visibility) and ConcurrentHashMap (fine-grained CAS/bucket locking for scalable reads and writes).",
    ),
    _q(
        "java_adv_3",
        "Java Developer",
        "Advanced",
        "How do Java Streams and Lambda expressions process data? When should you avoid using parallel streams?",
        ["stream", "lambda", "functional", "parallel", "java 8", "lazy"],
        [
            ("Functional interfaces & lambdas", ["lambda", "functional interface", "concise", "behavior"]),
            ("Lazy intermediate vs terminal operations", ["lazy", "intermediate", "terminal", "filter", "map", "collect"]),
            ("Parallel stream overhead", ["parallel", "forkjoin", "overhead", "small data", "splitting"]),
            ("Shared mutable state or blocking I/O risk", ["mutable", "side effect", "blocking", "i/o", "thread pool"]),
        ],
        "Explain that Streams process data declaratively via lazy intermediate and terminal operations, and warn against parallel streams on small datasets, blocking I/O, or shared mutable state.",
    ),
    _q(
        "java_adv_4",
        "Java Developer",
        "Advanced",
        "What is Dependency Injection in Spring and Java applications? Why is constructor injection usually recommended?",
        ["dependency injection", "spring", "ioc", "constructor", "coupling", "testing"],
        [
            ("Inversion of Control / DI concept", ["inversion of control", "ioc", "inject", "container", "bean"]),
            ("Loose coupling and testability", ["loose coupling", "decouple", "unit test", "mock"]),
            ("Constructor injection benefits", ["constructor", "immutable", "final", "required", "null"]),
            ("Comparison with field injection", ["field injection", "autowired", "hidden dependency", "circular"]),
        ],
        "Explain that DI decouples components by letting an IoC container supply dependencies, and constructor injection is preferred because it enables final immutable fields, clear requirements, and easy unit testing.",
    ),

    # =========================================================================
    # WEB DEVELOPER (12 questions: 4 Beginner, 4 Intermediate, 4 Advanced)
    # =========================================================================
    _q(
        "web_beg_1",
        "Web Developer",
        "Beginner",
        "What is semantic HTML, meaning HTML tags that describe their meaning? Why does it matter for accessibility and search engines?",
        ["semantic", "html", "accessibility", "seo", "screen reader", "tags"],
        [
            ("Meaningful tags definition", ["meaning", "header", "nav", "main", "article", "section", "footer"]),
            ("Accessibility benefits", ["accessibility", "screen reader", "assistive", "keyboard", "landmark"]),
            ("SEO benefits", ["seo", "search engine", "crawler", "ranking", "structure"]),
            ("Maintainability comparison with div", ["div", "readable", "maintainable", "clean"]),
        ],
        "Explain that semantic elements like header, nav, main, and article convey meaning rather than just layout, helping screen readers navigate, search engines index content, and developers maintain code.",
    ),
    _q(
        "web_beg_2",
        "Web Developer",
        "Beginner",
        "What is the CSS Box Model? How does setting box-sizing to border-box change how an element's size is calculated?",
        ["css", "box model", "margin", "padding", "border", "content", "border-box"],
        [
            ("Four box layers", ["content", "padding", "border", "margin"]),
            ("Default content-box behavior", ["content-box", "adds", "width", "overflow"]),
            ("border-box behavior", ["border-box", "includes", "predictable", "total width"]),
            ("Layout example", ["responsive", "grid", "card", "example"]),
        ],
        "List the four layers (content, padding, border, margin) and explain that border-box includes padding and border inside the declared width/height, making responsive sizing predictable.",
    ),
    _q(
        "web_beg_3",
        "Web Developer",
        "Beginner",
        "In web development, what is the difference between an HTTP GET request and a POST request?",
        ["http", "get", "post", "request", "body", "url", "idempotent"],
        [
            ("Data placement (URL vs body)", ["url", "query string", "body", "payload"]),
            ("Purpose (retrieve vs submit/create)", ["retrieve", "read", "fetch", "submit", "create", "modify"]),
            ("Idempotency and caching", ["idempotent", "cache", "bookmark", "history"]),
            ("Security note", ["password", "sensitive", "https", "visible"]),
        ],
        "Explain that GET retrieves data using URL parameters and is cacheable/idempotent, while POST sends data in the request body to create or modify server state and avoids exposing form data in URLs.",
    ),
    _q(
        "web_beg_4",
        "Web Developer",
        "Beginner",
        "What is the DOM, or Document Object Model, in web development? How does JavaScript use it to update a web page?",
        ["dom", "document object model", "javascript", "html", "element", "event"],
        [
            ("Tree representation", ["tree", "node", "object", "representation", "html"]),
            ("Selecting and updating elements", ["queryselector", "getelementbyid", "textcontent", "modify", "classlist"]),
            ("Event handling", ["event", "addeventlistener", "click", "submit"]),
            ("Dynamic UI updates", ["dynamic", "reload", "interactive", "update"]),
        ],
        "Define the DOM as the browser's tree-structured object representation of HTML that JavaScript reads and mutates dynamically via selectors and event listeners without reloading the page.",
    ),
    _q(
        "web_int_1",
        "Web Developer",
        "Intermediate",
        "How are CSS Flexbox and CSS Grid different? When should you use each one for a layout?",
        ["flexbox", "css grid", "layout", "responsive", "axis", "css"],
        [
            ("One-dimensional vs two-dimensional", ["one-dimensional", "1d", "two-dimensional", "2d", "row", "column"]),
            ("Flexbox use cases", ["navbar", "toolbar", "align", "button", "content-first"]),
            ("Grid use cases", ["page layout", "dashboard", "card grid", "template", "layout-first"]),
            ("Combining both", ["together", "combine", "inside"]),
        ],
        "Explain that Flexbox excels at 1D row-or-column alignment (navbars, toolbars), whereas CSS Grid excels at 2D layouts controlling rows and columns simultaneously (dashboards, page structures).",
    ),
    _q(
        "web_int_2",
        "Web Developer",
        "Intermediate",
        "How do JavaScript Promises and async or await handle tasks that take time, compared to traditional callback functions?",
        ["promise", "async", "await", "callback", "asynchronous", "fetch"],
        [
            ("Callback hell problem", ["callback hell", "nested", "pyramid", "hard to read"]),
            ("Promise states", ["pending", "fulfilled", "rejected", "then", "catch"]),
            ("async/await readability", ["async", "await", "try", "catch", "synchronous-looking"]),
            ("Practical API example", ["fetch", "api", "http", "json"]),
        ],
        "Describe how Promises replace deeply nested callbacks with chainable states (pending, fulfilled, rejected), and async/await builds on Promises with clean try/catch error handling for tasks like fetch calls.",
    ),
    _q(
        "web_int_3",
        "Web Developer",
        "Intermediate",
        "What is RESTful API design? Also, what do common HTTP status codes like 200, 201, 400, 401, 403, and 404 mean?",
        ["rest", "api", "http", "status code", "json", "stateless"],
        [
            ("Stateless resource-based principles", ["stateless", "resource", "endpoint", "noun", "http method"]),
            ("2xx success codes (200/201)", ["200", "201", "ok", "created"]),
            ("4xx client error codes (400/401/403/404)", ["400", "401", "403", "404", "bad request", "unauthorized", "forbidden", "not found"]),
            ("5xx or representation awareness", ["json", "500", "server error"]),
        ],
        "Explain REST's stateless resource URLs paired with HTTP methods and status codes: 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, and 404 Not Found.",
    ),
    _q(
        "web_int_4",
        "Web Developer",
        "Intermediate",
        "What is the difference between localStorage, sessionStorage, and HTTP cookies for storing data in the user's browser?",
        ["localstorage", "sessionstorage", "cookie", "storage", "browser", "session"],
        [
            ("Lifetime & scope differences", ["persist", "tab", "close", "expire", "expiration"]),
            ("Server transmission (cookies sent with requests)", ["header", "server", "every request", "automatic"]),
            ("Capacity & security flags", ["httponly", "secure", "samesite", "xss", "csrf", "5mb", "4kb"]),
            ("Appropriate use case for each", ["auth", "session", "theme", "preference", "token"]),
        ],
        "Contrast localStorage (persistent per origin), sessionStorage (per tab), and cookies (small, automatically sent to server, supporting HttpOnly/SameSite for secure authentication sessions).",
    ),
    _q(
        "web_adv_1",
        "Web Developer",
        "Advanced",
        "What is CORS, or Cross-Origin Resource Sharing? Why do browsers enforce it, and how does a preflight request work?",
        ["cors", "same-origin policy", "browser", "preflight", "options", "header"],
        [
            ("Same-Origin Policy protection", ["same-origin", "scheme", "host", "port", "security"]),
            ("Server response headers", ["access-control-allow-origin", "header", "server", "whitelist"]),
            ("Preflight OPTIONS request", ["preflight", "options", "custom header", "put", "delete"]),
            ("Credentials or misconfiguration note", ["credentials", "wildcard", "cookie"]),
        ],
        "Explain that CORS relaxes the browser's Same-Origin Policy via server headers like Access-Control-Allow-Origin, and non-simple requests trigger an OPTIONS preflight check before sending the actual request.",
    ),
    _q(
        "web_adv_2",
        "Web Developer",
        "Advanced",
        "What are XSS, or Cross-Site Scripting, and CSRF, or Cross-Site Request Forgery, attacks? How do developers prevent them?",
        ["xss", "csrf", "security", "sanitize", "token", "samesite", "vulnerability"],
        [
            ("XSS mechanism (injecting scripts)", ["xss", "cross-site scripting", "script", "inject", "malicious"]),
            ("XSS defenses", ["escape", "encode", "csp", "content security policy", "httponly", "sanitize"]),
            ("CSRF mechanism (forged authenticated request)", ["csrf", "cross-site request forgery", "forged", "cookie"]),
            ("CSRF defenses", ["csrf token", "samesite", "origin", "verify"]),
        ],
        "Contrast XSS (injecting malicious JS prevented by escaping output, CSP, and HttpOnly cookies) with CSRF (tricking an authenticated browser into sending unwanted requests, prevented by CSRF tokens and SameSite cookies).",
    ),
    _q(
        "web_adv_3",
        "Web Developer",
        "Advanced",
        "How does the browser Event Loop manage JavaScript execution using the call stack, microtask queue, and macrotask queue?",
        ["event loop", "call stack", "microtask", "macrotask", "promise", "javascript"],
        [
            ("Single-threaded call stack", ["call stack", "single thread", "synchronous"]),
            ("Microtask queue priority", ["microtask", "promise", "queue", "higher priority", "before"]),
            ("Macrotask / callback queue", ["macrotask", "task queue", "settimeout", "setinterval", "i/o"]),
            ("Execution order example", ["order", "example", "render", "empty"]),
        ],
        "Explain that the event loop executes synchronous stack frames first, drains the entire microtask queue (e.g., Promise callbacks) after each task, and then picks the next macrotask (e.g., setTimeout).",
    ),
    _q(
        "web_adv_4",
        "Web Developer",
        "Advanced",
        "What steps do you take to make a web page load faster and improve Core Web Vitals, which measure speed and visual stability?",
        ["performance", "optimization", "caching", "lcp", "cls", "bundle", "lazy loading"],
        [
            ("Asset & bundle optimization", ["minify", "compress", "gzip", "brotli", "tree shaking", "code splitting"]),
            ("Image and media optimization", ["lazy load", "webp", "avif", "responsive image", "dimensions"]),
            ("Caching and CDN", ["cache", "cdn", "cache-control", "etag"]),
            ("Core Web Vitals / rendering", ["lcp", "cls", "inp", "critical css", "defer", "async"]),
        ],
        "Cover minimizing/splitting assets, compressing payloads, optimizing and lazy-loading images with explicit dimensions (helping LCP/CLS), deferring non-critical JS, and leveraging CDNs with Cache-Control headers.",
    ),

    # =========================================================================
    # DATA ANALYST (12 questions: 4 Beginner, 4 Intermediate, 4 Advanced)
    # =========================================================================
    _q(
        "da_beg_1",
        "Data Analyst",
        "Beginner",
        "In SQL, what is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN?",
        ["sql", "join", "inner join", "left join", "right join", "table", "null"],
        [
            ("INNER JOIN matching rows only", ["inner", "matching", "both tables", "intersection"]),
            ("LEFT JOIN keeps all left rows", ["left", "all rows", "null", "unmatched"]),
            ("RIGHT JOIN keeps all right rows", ["right", "all rows", "right table"]),
            ("Practical example", ["customer", "order", "example", "table"]),
        ],
        "Explain that INNER JOIN returns only matching rows across both tables, LEFT JOIN preserves all left-table rows with NULLs for unmatched right columns, and RIGHT JOIN preserves all right-table rows.",
    ),
    _q(
        "da_beg_2",
        "Data Analyst",
        "Beginner",
        "In SQL, how is the WHERE clause different from the HAVING clause?",
        ["sql", "where", "having", "group by", "aggregate", "filter"],
        [
            ("WHERE filters individual rows", ["where", "row", "before", "individual"]),
            ("HAVING filters grouped aggregates", ["having", "group", "group by", "after", "aggregate"]),
            ("Aggregate function usage", ["count", "sum", "avg", "max", "min"]),
            ("Query example", ["example", "select", "sales", "department"]),
        ],
        "State that WHERE filters raw rows before grouping (and cannot reference aggregate functions), whereas HAVING filters groups created by GROUP BY using aggregate conditions like SUM or COUNT.",
    ),
    _q(
        "da_beg_3",
        "Data Analyst",
        "Beginner",
        "When is it better to use the median instead of the mean to summarize a dataset?",
        ["mean", "median", "average", "outlier", "skewed", "statistics"],
        [
            ("Sensitivity to outliers", ["outlier", "extreme", "sensitive", "pull", "distort"]),
            ("Skewed distribution", ["skew", "skewed", "asymmetric", "distribution"]),
            ("Definition comparison", ["middle", "sum", "divided", "50th percentile"]),
            ("Real-world example", ["salary", "income", "house price", "example"]),
        ],
        "Explain that the mean is pulled toward extreme outliers in skewed distributions (such as salaries or housing prices), making the median a more representative measure of central tendency.",
    ),
    _q(
        "da_beg_4",
        "Data Analyst",
        "Beginner",
        "What steps do you follow when cleaning messy raw data before starting an analysis?",
        ["data cleaning", "missing values", "duplicates", "outliers", "types", "preprocessing"],
        [
            ("Handling missing values", ["missing", "null", "impute", "drop", "nan"]),
            ("Removing duplicates", ["duplicate", "deduplicate", "unique"]),
            ("Data types and formatting", ["type", "date", "format", "whitespace", "consistent", "standardize"]),
            ("Outliers and validation", ["outlier", "sanity", "validate", "range", "error"]),
        ],
        "Walk through inspecting schema/types, deduplicating rows, standardizing formats (dates, casing), deciding whether to impute or drop missing values, and validating outliers or impossible entries.",
    ),
    _q(
        "da_int_1",
        "Data Analyst",
        "Intermediate",
        "What are SQL window functions? Also, how do ROW_NUMBER, RANK, and DENSE_RANK handle ties differently?",
        ["window function", "over", "partition by", "row_number", "rank", "dense_rank", "sql"],
        [
            ("Window function preservation of rows", ["over", "partition by", "collapse", "row", "group by"]),
            ("ROW_NUMBER unique sequence", ["row_number", "unique", "consecutive", "tie"]),
            ("RANK skips numbers on ties", ["rank", "gap", "skip", "same rank", "tie"]),
            ("DENSE_RANK no gaps", ["dense_rank", "no gap", "consecutive", "without skipping"]),
        ],
        "Explain that window functions compute across partitions without collapsing rows, and on tied values ROW_NUMBER gives unique numbers, RANK leaves gaps (1,1,3), and DENSE_RANK leaves no gaps (1,1,2).",
    ),
    _q(
        "da_int_2",
        "Data Analyst",
        "Intermediate",
        "How do you design a clear dashboard and choose the right chart type for business stakeholders?",
        ["visualization", "chart", "dashboard", "stakeholder", "bar", "line", "kpi"],
        [
            ("Matching chart to data relationship", ["line", "trend", "time", "bar", "compare", "scatter", "correlation"]),
            ("Clarity and avoiding clutter", ["clutter", "pie chart", "3d", "clean", "label", "scale", "zero"]),
            ("Audience and KPI focus", ["audience", "stakeholder", "kpi", "decision", "question", "context"]),
            ("Color and accessibility", ["color", "contrast", "highlight", "accessible"]),
        ],
        "Discuss matching visuals to intent (line charts for trends, bar charts for category comparisons, scatter plots for correlations), prioritizing key KPIs for the audience, and avoiding visual clutter.",
    ),
    _q(
        "da_int_3",
        "Data Analyst",
        "Intermediate",
        "What is the difference between correlation and causation? How do you avoid drawing the wrong conclusion from correlated data?",
        ["correlation", "causation", "confounding", "experiment", "a/b test", "statistics"],
        [
            ("Correlation vs causation meaning", ["correlation", "relationship", "cause", "causation", "imply"]),
            ("Confounding variables or coincidence", ["confounding", "lurking", "third variable", "spurious", "reverse"]),
            ("Establishing causality (experiments/A-B)", ["experiment", "a/b", "randomized", "control group"]),
            ("Concrete example", ["example", "ice cream", "shark", "umbrella"]),
        ],
        "State that correlation measures statistical association while causation requires controlled evidence (like randomized A/B tests), warning against spurious links and hidden confounding variables.",
    ),
    _q(
        "da_int_4",
        "Data Analyst",
        "Intermediate",
        "In Python pandas, how do you handle missing data? How can you make slow DataFrame operations run faster?",
        ["pandas", "dataframe", "missing", "fillna", "dropna", "vectorized", "performance"],
        [
            ("Missing data methods", ["isna", "fillna", "dropna", "interpolate", "impute"]),
            ("Vectorization over row loops", ["vectorized", "iterrows", "apply", "loop", "numpy"]),
            ("Memory/dtype optimization", ["dtype", "category", "downcast", "chunk", "memory"]),
            ("Merge or filter efficiency", ["merge", "index", "filter", "query"]),
        ],
        "Mention inspecting nulls with isna/dropna/fillna thoughtfully, replacing slow Python loops (iterrows) with vectorized NumPy/pandas operations, and using appropriate dtypes like category.",
    ),
    _q(
        "da_adv_1",
        "Data Analyst",
        "Advanced",
        "How would you design and analyze an A/B test to measure whether a new product feature works?",
        ["a/b test", "hypothesis", "p-value", "significance", "sample size", "control"],
        [
            ("Hypothesis and primary metric", ["hypothesis", "null", "metric", "conversion", "guardrail"]),
            ("Randomization and sample size / power", ["random", "control", "treatment", "sample size", "power", "mde"]),
            ("Statistical significance & p-value", ["p-value", "significance", "alpha", "confidence interval", "type i"]),
            ("Avoiding pitfalls (peeking, novelty)", ["peeking", "duration", "seasonality", "bias", "srm"]),
        ],
        "Cover defining clear hypotheses and guardrail metrics, calculating sample size/power beforehand, randomizing users cleanly, running to completion without peeking, and evaluating p-values and confidence intervals.",
    ),
    _q(
        "da_adv_2",
        "Data Analyst",
        "Advanced",
        "What usually makes SQL analytical queries run slowly on large tables? How do you make them faster?",
        ["sql", "optimization", "index", "explain", "partition", "join", "performance"],
        [
            ("Execution plan analysis", ["explain", "execution plan", "full table scan", "scan"]),
            ("Indexing and SARGable predicates", ["index", "where", "function on column", "select *", "filter early"]),
            ("Partitioning / pre-aggregation", ["partition", "materialized view", "cte", "pre-aggregate", "cluster"]),
            ("Join optimization", ["join", "cardinality", "filter before join", "duplicate"]),
        ],
        "Explain inspecting query plans with EXPLAIN, avoiding SELECT * and non-indexed functions in WHERE clauses, indexing/partitioning large tables, and filtering early before expensive joins.",
    ),
    _q(
        "da_adv_3",
        "Data Analyst",
        "Advanced",
        "Imagine a key business metric, like daily active users or conversion rate, drops suddenly. How would you investigate and find the root cause?",
        ["metric", "root cause", "funnel", "segment", "diagnosis", "analytics"],
        [
            ("Verify data pipeline & tracking", ["tracking", "logging", "pipeline", "etl", "bug", "data quality"]),
            ("Segment and slice dimensions", ["segment", "platform", "ios", "android", "region", "browser", "channel"]),
            ("Funnel step decomposition", ["funnel", "step", "drop-off", "checkout", "signup"]),
            ("Internal changes vs external factors", ["release", "deploy", "experiment", "seasonality", "holiday", "competitor"]),
        ],
        "Use a structured framework: first validate tracking/ETL integrity, slice by platform/region/channel, isolate the funnel stage where drop-off occurred, and correlate with recent releases or external events.",
    ),
    _q(
        "da_adv_4",
        "Data Analyst",
        "Advanced",
        "What is cohort analysis, meaning grouping users by when they joined, and how do retention metrics help? What insights can they show that overall averages might hide?",
        ["cohort", "retention", "churn", "lifetime value", "segment", "analytics"],
        [
            ("Cohort definition (shared start event/time)", ["cohort", "signup", "month", "week", "group", "shared"]),
            ("Retention / churn measurement", ["retention", "churn", "repeat", "active", "curve"]),
            ("Why averages mislead", ["average", "blended", "mask", "simpson", "growth hides"]),
            ("Actionable business insight", ["onboarding", "product change", "ltv", "example"]),
        ],
        "Explain grouping users by signup period or behavior into cohorts to track retention curves over time, uncovering onboarding drop-offs or feature impacts that blended overall averages conceal.",
    ),

    # =========================================================================
    # SOFTWARE ENGINEER (12 questions: 4 Beginner, 4 Intermediate, 4 Advanced)
    # =========================================================================
    _q(
        "se_beg_1",
        "Software Developer",
        "Beginner",
        "What is Git? Also, what is the difference between using git merge and git rebase?",
        ["git", "merge", "rebase", "branch", "commit", "history", "version control"],
        [
            ("Version control purpose", ["version control", "track", "collaborate", "branch"]),
            ("git merge behavior", ["merge", "merge commit", "preserve", "history"]),
            ("git rebase behavior", ["rebase", "linear", "replay", "rewrite", "clean"]),
            ("Safety rule for shared branches", ["shared", "public", "force push", "main", "never rebase"]),
        ],
        "Explain that merge preserves branch topology with a merge commit while rebase replays commits onto a target base for linear history, and warn against rebasing shared public branches.",
    ),
    _q(
        "se_beg_2",
        "Software Developer",
        "Beginner",
        "What is Big-O notation, which measures how code scales as input grows? Please compare O(1), O(log n), O(n), and O(n^2) time complexities with simple examples.",
        ["big o", "time complexity", "algorithm", "o(1)", "o(log n)", "o(n)", "o(n^2)"],
        [
            ("Growth rate concept", ["growth", "input size", "worst case", "scale"]),
            ("O(1) and O(log n) examples", ["o(1)", "hash", "array index", "o(log n)", "binary search"]),
            ("O(n) example", ["o(n)", "linear", "loop", "traverse"]),
            ("O(n^2) example", ["o(n^2)", "nested loop", "quadratic", "bubble sort"]),
        ],
        "Define Big-O as describing how runtime/space scales with input size: O(1) hash lookup, O(log n) binary search, O(n) single-pass scan, and O(n^2) nested loops.",
    ),
    _q(
        "se_beg_3",
        "Software Developer",
        "Beginner",
        "What is the difference between a stack and a queue? Where is each data structure used in software systems?",
        ["stack", "queue", "lifo", "fifo", "data structure"],
        [
            ("Stack LIFO behavior", ["stack", "lifo", "last in first out", "push", "pop"]),
            ("Queue FIFO behavior", ["queue", "fifo", "first in first out", "enqueue", "dequeue"]),
            ("Stack use case", ["call stack", "undo", "redo", "dfs", "parentheses", "browser history"]),
            ("Queue use case", ["bfs", "task queue", "print", "message", "scheduler", "buffer"]),
        ],
        "Contrast LIFO stacks (used for function call stacks, undo history, DFS) with FIFO queues (used for job schedulers, message brokers, and BFS).",
    ),
    _q(
        "se_beg_4",
        "Software Developer",
        "Beginner",
        "Why do we write automated unit tests and integration tests? How are they different from each other?",
        ["testing", "unit test", "integration test", "mock", "regression", "quality"],
        [
            ("Unit test scope", ["unit", "isolated", "single function", "class", "fast", "mock"]),
            ("Integration test scope", ["integration", "multiple", "database", "api", "interact", "together"]),
            ("Regression prevention", ["regression", "refactor", "confidence", "bug"]),
            ("Trade-off / test pyramid", ["speed", "pyramid", "cost", "coverage"]),
        ],
        "Explain that unit tests verify isolated components quickly using mocks, while integration tests verify that modules, databases, and APIs work properly together, catching regressions before release.",
    ),
    _q(
        "se_int_1",
        "Software Developer",
        "Intermediate",
        "What are the SOLID principles of object-oriented design? Please pick any two principles and explain them with simple examples.",
        ["solid", "single responsibility", "open closed", "liskov", "interface segregation", "dependency inversion"],
        [
            ("Naming the 5 SOLID principles", ["single responsibility", "open", "liskov", "interface segregation", "dependency inversion"]),
            ("Single Responsibility explanation", ["one reason to change", "single responsibility", "cohesion"]),
            ("Dependency Inversion / Open-Closed", ["abstraction", "extend", "modify", "interface"]),
            ("Concrete code/system example", ["example", "payment", "logger", "notifier", "service"]),
        ],
        "Summarize all five SOLID principles (SRP, OCP, LSP, ISP, DIP) and demonstrate two clearly, such as SRP keeping billing separate from email notifications or DIP depending on interfaces.",
    ),
    _q(
        "se_int_2",
        "Software Developer",
        "Intermediate",
        "How do SQL relational databases compare with NoSQL databases? How do you decide which one to use for a new project?",
        ["sql", "nosql", "relational", "acid", "schema", "scalability", "database"],
        [
            ("Schema and data model", ["schema", "table", "document", "key-value", "flexible", "structured"]),
            ("ACID transactions & joins", ["acid", "transaction", "join", "consistency", "integrity"]),
            ("Scaling trade-offs", ["vertical", "horizontal", "sharding", "scale"]),
            ("Use-case driven choice", ["banking", "e-commerce", "catalog", "log", "analytics", "example"]),
        ],
        "Contrast SQL's structured schemas, joins, and ACID guarantees (ideal for financial or transactional integrity) with NoSQL's flexible schemas and horizontal scaling (ideal for high-volume documents or logs).",
    ),
    _q(
        "se_int_3",
        "Software Developer",
        "Intermediate",
        "What is caching in software systems? What caching methods exist, and how do you make sure old cached data gets updated or cleared?",
        ["cache", "caching", "ttl", "redis", "invalidation", "latency", "write-through"],
        [
            ("Purpose of caching", ["latency", "fast", "memory", "database load", "hit", "miss"]),
            ("Strategies (cache-aside, write-through)", ["cache-aside", "lazy", "write-through", "write-back", "read-through"]),
            ("Invalidation & eviction", ["ttl", "expire", "invalidate", "lru", "stale"]),
            ("Stampede or consistency concern", ["stale data", "consistency", "stampede", "update"]),
        ],
        "Explain storing hot data in fast memory (like Redis) using cache-aside or write-through patterns, and managing freshness via TTLs, explicit invalidation on writes, and LRU eviction.",
    ),
    _q(
        "se_int_4",
        "Software Developer",
        "Intermediate",
        "What is a CI/CD pipeline, meaning Continuous Integration and Continuous Deployment? Why do automated builds, tests, and deployments matter for modern teams?",
        ["ci/cd", "continuous integration", "continuous deployment", "pipeline", "automation", "testing"],
        [
            ("Continuous Integration (CI)", ["continuous integration", "merge", "build", "automated test", "lint"]),
            ("Continuous Delivery / Deployment (CD)", ["continuous delivery", "continuous deployment", "release", "staging", "production"]),
            ("Benefits (faster feedback, fewer bugs)", ["feedback", "human error", "rollback", "reliable", "fast"]),
            ("Pipeline stages or tools", ["github actions", "jenkins", "docker", "stage", "artifact"]),
        ],
        "Explain that CI automatically builds, lints, and tests every commit, while CD automates safe artifact promotion and deployment with quick rollbacks, reducing manual errors and release friction.",
    ),
    _q(
        "se_adv_1",
        "Software Developer",
        "Advanced",
        "How would you design a URL shortener service like TinyURL from start to finish so it can handle heavy traffic?",
        ["system design", "url shortener", "database", "hashing", "cache", "scalability"],
        [
            ("Short code generation (Base62 / counter / hash)", ["base62", "hash", "counter", "unique", "collision"]),
            ("Read-heavy architecture & caching", ["read-heavy", "cache", "redis", "redirect", "301", "302"]),
            ("Database & sharding / scaling", ["database", "nosql", "sql", "shard", "partition", "load balancer"]),
            ("Edge cases (analytics, expiration, rate limit)", ["rate limit", "expiration", "ttl", "analytics", "custom"]),
        ],
        "Walk through API endpoints, generating unique short codes via Base62 or distributed counters, optimizing read-heavy 301/302 redirects with load balancers and Redis caching, and partitioning storage.",
    ),
    _q(
        "se_adv_2",
        "Software Developer",
        "Advanced",
        "What is the CAP theorem in distributed systems? How do real systems balance Consistency, Availability, and Partition Tolerance?",
        ["cap theorem", "consistency", "availability", "partition tolerance", "distributed systems"],
        [
            ("The three properties", ["consistency", "availability", "partition tolerance"]),
            ("Network partitions are unavoidable", ["partition", "network", "unavoidable", "cp", "ap"]),
            ("CP vs AP trade-off", ["cp", "ap", "stale", "error", "reject"]),
            ("Real-world examples & eventual consistency", ["eventual consistency", "quorum", "raft", "dynamodb", "zookeeper", "cassandra"]),
        ],
        "Explain that during a network partition a distributed data store must choose between linearizable Consistency (CP) and Availability (AP), noting systems like DynamoDB/Cassandra tune consistency via quorums.",
    ),
    _q(
        "se_adv_3",
        "Software Developer",
        "Advanced",
        "What is the difference between monolithic and microservices architectures? What extra challenges do microservices create in production?",
        ["monolith", "microservices", "architecture", "distributed", "latency", "deployment"],
        [
            ("Monolith strengths and limits", ["monolith", "simple", "single deployment", "tight coupling", "small team"]),
            ("Microservices benefits", ["independent", "scale", "deploy", "domain", "fault isolation"]),
            ("Distributed challenges", ["network latency", "distributed transaction", "debugging", "tracing", "eventual consistency", "overhead"]),
            ("Pragmatic recommendation", ["modular monolith", "team size", "complexity", "trade-off"]),
        ],
        "Compare the simplicity and transactional ease of a monolith with microservices' independent scaling/deployment, while highlighting network latency, distributed tracing, and data consistency complexity.",
    ),
    _q(
        "se_adv_4",
        "Software Developer",
        "Advanced",
        "How do rate limiters protect backend APIs from too many requests? What common algorithms are used to build them?",
        ["rate limiter", "api", "token bucket", "sliding window", "redis", "ddos"],
        [
            ("Purpose (protect resources, prevent abuse)", ["abuse", "ddos", "overload", "fair", "429", "quota"]),
            ("Algorithms (Token Bucket / Leaky Bucket / Sliding Window)", ["token bucket", "leaky bucket", "sliding window", "fixed window"]),
            ("Distributed state with Redis", ["redis", "atomic", "lua", "distributed", "counter"]),
            ("Client feedback (HTTP 429 & headers)", ["429", "retry-after", "headers", "ip", "user id"]),
        ],
        "Explain protecting APIs using algorithms like Token Bucket or Sliding Window Counter backed by atomic Redis operations in distributed environments, returning HTTP 429 with Retry-After headers.",
    ),

    # =========================================================================
    # DATA SCIENTIST (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "ds_beg_1",
        "Data Scientist",
        "Beginner",
        "What is the bias-variance tradeoff in machine learning? How does it relate to underfitting and overfitting?",
        ["bias", "variance", "tradeoff", "overfitting", "underfitting", "generalization"],
        [
            ("Bias and underfitting", ["bias", "underfit", "simple", "assumption"]),
            ("Variance and overfitting", ["variance", "overfit", "noise", "memorize"]),
            ("Generalization goal", ["generalize", "test", "unseen", "balance"]),
            ("Mitigation techniques", ["regularization", "cross-validation", "more data", "complexity"]),
        ],
        "Explain that high bias causes underfitting by missing patterns while high variance causes overfitting by fitting training noise; balance them using regularization, cross-validation, and proper model complexity.",
    ),
    _q(
        "ds_beg_2",
        "Data Scientist",
        "Beginner",
        "When should you evaluate a model using precision, recall, F1-score, or ROC-AUC instead of plain accuracy?",
        ["precision", "recall", "f1", "accuracy", "imbalanced", "classification", "roc"],
        [
            ("Accuracy failure on imbalanced classes", ["imbalanced", "skewed", "majority", "misleading"]),
            ("Precision vs Recall definitions", ["precision", "false positive", "recall", "false negative"]),
            ("F1-score harmonic mean", ["f1", "harmonic", "balance"]),
            ("Domain example (fraud / medical)", ["fraud", "medical", "cancer", "spam", "example"]),
        ],
        "Clarify that accuracy misleads on imbalanced datasets; prioritize recall when false negatives are costly (medical screening), precision when false positives hurt (spam), and F1/ROC-AUC to balance both.",
    ),
    _q(
        "ds_beg_3",
        "Data Scientist",
        "Beginner",
        "What is k-fold cross-validation in machine learning? Why is it usually better than a single train-test split?",
        ["cross-validation", "k-fold", "train", "test", "validation", "leakage"],
        [
            ("Splitting into k folds", ["k", "fold", "partition", "rotate", "average"]),
            ("Reduced variance in evaluation", ["reliable", "variance", "lucky split", "all data"]),
            ("Stratified variant for classification", ["stratified", "class balance", "imbalanced"]),
            ("Avoiding data leakage", ["leakage", "preprocessing", "scaler", "fit"]),
        ],
        "Describe rotating validation across k folds and averaging scores to reduce split luck, using stratified k-fold for classification while fitting scalers strictly inside each training fold.",
    ),
    _q(
        "ds_beg_4",
        "Data Scientist",
        "Beginner",
        "In linear models, how are L1 Lasso regularization and L2 Ridge regularization different from each other?",
        ["l1", "l2", "lasso", "ridge", "regularization", "weights", "sparsity"],
        [
            ("Penalty terms (absolute vs squared)", ["absolute", "squared", "l1", "l2", "penalty"]),
            ("Sparsity and feature selection", ["zero", "sparse", "feature selection", "lasso"]),
            ("Shrinkage without zeroing", ["shrink", "correlated", "ridge", "small weights"]),
            ("Preventing overfitting", ["overfitting", "generalize", "lambda", "alpha"]),
        ],
        "Contrast L1 Lasso (adds absolute weight penalty, driving redundant coefficients to zero for feature selection) with L2 Ridge (adds squared penalty, shrinking correlated weights smoothly).",
    ),
    _q(
        "ds_int_1",
        "Data Scientist",
        "Intermediate",
        "How do Random Forests, which use bagging, compare to Gradient Boosted Trees, which use boosting, such as XGBoost or LightGBM?",
        ["random forest", "boosting", "bagging", "xgboost", "trees", "ensemble"],
        [
            ("Bagging parallel independent trees", ["bagging", "parallel", "bootstrap", "variance", "average"]),
            ("Boosting sequential error correction", ["sequential", "residual", "gradient", "bias", "error"]),
            ("Overfitting & hyperparameter sensitivity", ["overfit", "learning rate", "tuning", "depth"]),
            ("Use-case trade-off", ["noisy", "tabular", "speed", "accuracy", "example"]),
        ],
        "Explain that Random Forests train deep trees in parallel on bootstrap samples to cut variance, whereas Gradient Boosting trains shallow trees sequentially on residual errors to cut bias and often achieves top tabular accuracy.",
    ),
    _q(
        "ds_int_2",
        "Data Scientist",
        "Intermediate",
        "What is data leakage in machine learning pipelines, where future or test information accidentally sneaks into training? How do you prevent it?",
        ["data leakage", "pipeline", "target", "preprocessing", "time series", "validation"],
        [
            ("Leakage definition", ["future", "test data", "target", "information", "unrealistic"]),
            ("Preprocessing inside CV folds", ["pipeline", "fit_transform", "scaler", "imputer", "fold"]),
            ("Temporal / time-series leakage", ["time", "chronological", "future", "lag"]),
            ("Target leakage example", ["id", "post-event", "example"]),
        ],
        "Define data leakage as training signals unavailable at prediction time entering the model, prevented by wrapping preprocessing in pipelines inside folds and respecting chronological splits for time-series data.",
    ),
    _q(
        "ds_int_3",
        "Data Scientist",
        "Intermediate",
        "When building models on tabular data, how do you handle missing values and categorical features that have many unique values?",
        ["categorical", "encoding", "missing", "imputation", "one-hot", "target encoding"],
        [
            ("One-hot limits & alternatives", ["one-hot", "dimensionality", "target encoding", "frequency", "embedding"]),
            ("Preventing leakage in target encoding", ["out-of-fold", "smoothing", "leakage"]),
            ("Missingness strategies", ["impute", "median", "indicator", "missingness", "tree"]),
            ("Domain reasoning", ["mcar", "mnar", "meaningful", "example"]),
        ],
        "Discuss avoiding one-hot explosion via frequency or out-of-fold target encoding, and handling missing values with missingness indicator flags or domain-aware imputation rather than blindly dropping rows.",
    ),
    _q(
        "ds_adv_1",
        "Data Scientist",
        "Advanced",
        "Once a machine learning model is live in production, how do you detect and handle data drift, where input data changes, and concept drift, where patterns change?",
        ["drift", "concept drift", "data drift", "monitoring", "retraining", "production"],
        [
            ("Data/covariate drift vs concept drift", ["covariate", "feature distribution", "concept drift", "relationship", "p(y|x)"]),
            ("Detection metrics", ["psi", "kl divergence", "ks test", "monitor", "distribution"]),
            ("Delayed ground truth handling", ["label", "delayed", "proxy", "confidence"]),
            ("Remediation strategy", ["retrain", "sliding window", "shadow", "rollback", "alert"]),
        ],
        "Distinguish covariate shift (input distribution changes, tracked via PSI/KS tests) from concept drift (input-to-target relationship changes), and outline automated monitoring, label feedback loops, and scheduled or triggered retraining.",
    ),
    _q(
        "ds_adv_2",
        "Data Scientist",
        "Advanced",
        "When you cannot run an A/B test, how do causal inference methods like propensity score matching or uplift modeling help estimate real impact?",
        ["causal", "propensity score", "observational", "confounding", "uplift", "experiment"],
        [
            ("Selection bias in observational data", ["selection bias", "confounder", "observational", "randomized"]),
            ("Propensity score matching / weighting", ["propensity", "iptw", "match", "balance"]),
            ("Difference-in-differences / instrumental variables", ["difference-in-differences", "instrumental", "parallel trend"]),
            ("Sensitivity & assumptions", ["unobserved", "positivity", "overlap", "assumption"]),
        ],
        "Explain addressing observational confounding using propensity score matching/IPTW or difference-in-differences, while checking covariate balance and acknowledging assumptions around unobserved confounders.",
    ),
    _q(
        "ds_adv_3",
        "Data Scientist",
        "Advanced",
        "How can you explain complex black-box models to business stakeholders using tools like SHAP or permutation importance?",
        ["shap", "explainability", "feature importance", "permutation", "interpretability", "model"],
        [
            ("Global vs local explanations", ["global", "local", "individual", "prediction"]),
            ("SHAP Shapley values foundation", ["shap", "shapley", "game theory", "additive", "contribution"]),
            ("Permutation importance & pitfalls", ["permutation", "shuffle", "correlated features", "drop"]),
            ("Stakeholder communication", ["stakeholder", "trust", "compliance", "actionable"]),
        ],
        "Contrast global feature rankings (permutation importance, mindful of correlated features) with SHAP's game-theoretic local and global attributions to explain individual decisions transparently to stakeholders.",
    ),

    # =========================================================================
    # AI/ML ENGINEER (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "ml_beg_1",
        "AI/ML Engineer",
        "Beginner",
        "What is backpropagation in neural networks? How does gradient descent use it to update weights during training?",
        ["backpropagation", "gradient descent", "loss", "chain rule", "weights", "learning rate"],
        [
            ("Forward pass & loss calculation", ["forward", "loss", "error", "prediction"]),
            ("Chain rule gradient computation", ["chain rule", "gradient", "derivative", "backward"]),
            ("Weight update with learning rate", ["learning rate", "step", "update", "subtract", "optimizer"]),
            ("Vanishing/exploding awareness", ["vanishing", "exploding", "relu", "batch"]),
        ],
        "Explain computing loss in the forward pass, propagating gradients backward via the calculus chain rule, and stepping weights opposite the gradient scaled by the learning rate (e.g., via Adam or SGD).",
    ),
    _q(
        "ml_beg_2",
        "AI/ML Engineer",
        "Beginner",
        "Why do neural networks need non-linear activation functions like ReLU? What problems can the Sigmoid function cause?",
        ["activation", "relu", "sigmoid", "non-linear", "vanishing gradient", "neural network"],
        [
            ("Non-linearity requirement", ["non-linear", "linear", "collapse", "complex"]),
            ("Sigmoid saturation & vanishing gradients", ["sigmoid", "saturate", "vanishing gradient", "0 and 1"]),
            ("ReLU advantages", ["relu", "max(0, x)", "sparse", "faster", "gradient"]),
            ("Dying ReLU or modern variants", ["dying relu", "leaky", "gelu", "softmax"]),
        ],
        "State that without non-linear activations stacked layers collapse into a single linear transform; Sigmoid saturates and causes vanishing gradients in deep nets, whereas ReLU/GELU preserve gradients efficiently.",
    ),
    _q(
        "ml_beg_3",
        "AI/ML Engineer",
        "Beginner",
        "What is the difference between dense embeddings and one-hot encodings when representing words or categories for a model?",
        ["embeddings", "one-hot", "vector", "dense", "sparse", "similarity"],
        [
            ("Sparse high-dimensional one-hot", ["sparse", "high dimensional", "orthogonal", "zero"]),
            ("Dense learned embeddings", ["dense", "low dimensional", "learned", "continuous"]),
            ("Semantic similarity capture", ["semantic", "similarity", "cosine", "distance", "meaning"]),
            ("Practical example", ["word", "sentence", "recommendation", "rag", "search"]),
        ],
        "Contrast sparse orthogonal one-hot vectors with compact dense embeddings that encode semantic relationships so similar words or items lie close together in vector space.",
    ),
    _q(
        "ml_beg_4",
        "AI/ML Engineer",
        "Beginner",
        "When building a machine learning model, what are the different roles of the training, validation, and test datasets?",
        ["training", "validation", "test", "hyperparameter", "overfitting", "split"],
        [
            ("Training set learns parameters", ["training", "weights", "fit", "parameters"]),
            ("Validation set tunes hyperparameters", ["validation", "hyperparameter", "early stopping", "model selection"]),
            ("Test set gives unbiased final estimate", ["test", "unseen", "final", "unbiased", "once"]),
            ("Risk of tuning on test set", ["overfit", "leakage", "bias"]),
        ],
        "Explain using training data to fit weights, validation data to tune hyperparameters and trigger early stopping, and a strictly held-out test set once for an unbiased generalization estimate.",
    ),
    _q(
        "ml_int_1",
        "AI/ML Engineer",
        "Intermediate",
        "How does the self-attention mechanism work in Transformers? Why did Transformers mostly replace RNNs for sequence tasks?",
        ["transformer", "self-attention", "query", "key", "value", "rnn", "parallel"],
        [
            ("Query, Key, Value formulation", ["query", "key", "value", "dot product", "softmax"]),
            ("Parallelization advantage over RNNs", ["parallel", "sequential", "rnn", "gpu", "training speed"]),
            ("Long-range dependency handling", ["long-range", "context", "direct", "vanishing"]),
            ("Positional encoding & scaling cost", ["positional", "o(n^2)", "quadratic", "multi-head"]),
        ],
        "Describe scaled dot-product attention over Query, Key, and Value projections plus positional encodings, enabling parallel GPU training and direct long-range token connections unlike sequential RNNs.",
    ),
    _q(
        "ml_int_2",
        "AI/ML Engineer",
        "Intermediate",
        "How does Retrieval-Augmented Generation, or RAG, work for language models? How can you reduce wrong or made-up answers in a RAG system?",
        ["rag", "retrieval", "embeddings", "vector database", "hallucination", "chunking", "llm"],
        [
            ("Indexing & retrieval flow", ["chunk", "embedding", "vector", "retrieve", "top-k", "context"]),
            ("Grounded generation prompt", ["prompt", "ground", "citation", "context"]),
            ("Improving retrieval quality", ["hybrid search", "rerank", "chunk size", "metadata"]),
            ("Evaluation & guardrails", ["faithfulness", "hallucination", "eval", "fallback", "i don't know"]),
        ],
        "Walk through chunking documents, embedding into a vector store, retrieving top-k relevant passages (with hybrid search/reranking), instructing the LLM to cite only retrieved context, and evaluating faithfulness.",
    ),
    _q(
        "ml_int_3",
        "AI/ML Engineer",
        "Intermediate",
        "When adapting a large AI model, how does full fine-tuning compare with lighter methods like LoRA and QLoRA?",
        ["fine-tuning", "lora", "qlora", "peft", "memory", "weights", "llm"],
        [
            ("Full fine-tuning cost", ["all parameters", "memory", "vram", "catastrophic forgetting", "expensive"]),
            ("LoRA low-rank adapters", ["low-rank", "adapter", "freeze", "trainable", "matrix"]),
            ("QLoRA quantization", ["4-bit", "quantization", "qlora", "gpu"]),
            ("When to choose each", ["domain", "style", "rag", "multi-tenant", "merge"]),
        ],
        "Explain that LoRA freezes base weights and trains tiny low-rank adapter matrices (cutting VRAM and enabling multi-adapter serving), while QLoRA adds 4-bit quantization to fine-tune large models on modest GPUs.",
    ),
    _q(
        "ml_adv_1",
        "AI/ML Engineer",
        "Advanced",
        "How can you speed up large AI model inference in production so it replies quickly and handles many users at once?",
        ["inference", "latency", "quantization", "kv cache", "batching", "throughput", "serving"],
        [
            ("KV caching & attention optimization", ["kv cache", "flashattention", "prefill", "decode"]),
            ("Quantization (INT8 / FP8 / INT4)", ["quantization", "int8", "fp8", "int4", "memory bandwidth"]),
            ("Continuous batching & speculative decoding", ["continuous batching", "dynamic batching", "speculative", "vllm"]),
            ("Hardware/distillation trade-offs", ["distillation", "tensor parallel", "sla", "p99"]),
        ],
        "Cover KV caching, FlashAttention, continuous batching (e.g., vLLM), weight/activation quantization (FP8/INT8/INT4), speculative decoding, and distillation to meet p99 latency and cost SLAs.",
    ),
    _q(
        "ml_adv_2",
        "AI/ML Engineer",
        "Advanced",
        "How would you design an end-to-end MLOps pipeline, from tracking experiments to safely deploying and rolling back models?",
        ["mlops", "pipeline", "registry", "ci/cd", "monitoring", "canary", "rollback"],
        [
            ("Data & experiment versioning", ["version", "experiment tracking", "mlflow", "dvc", "reproducible"]),
            ("Model registry & validation gates", ["registry", "evaluation", "gate", "bias", "latency"]),
            ("Deployment strategies (canary/shadow)", ["canary", "shadow", "blue-green", "container"]),
            ("Production monitoring & rollback", ["drift", "alert", "rollback", "retrain"]),
        ],
        "Outline reproducible data/code/experiment tracking, automated evaluation gates before model registry promotion, canary or shadow rollouts, and continuous drift/latency monitoring with instant rollback.",
    ),
    _q(
        "ml_adv_3",
        "AI/ML Engineer",
        "Advanced",
        "How would you test and measure the quality of an LLM application both before launch and after real users start using it?",
        ["evaluation", "llm", "benchmark", "hallucination", "latency", "guardrails", "dataset"],
        [
            ("Golden test dataset & edge cases", ["golden", "dataset", "edge case", "adversarial", "regression"]),
            ("Offline metrics (deterministic + LLM-as-judge)", ["llm-as-judge", "rubric", "faithfulness", "relevance", "exact match"]),
            ("Safety & prompt injection checks", ["injection", "toxicity", "pii", "guardrail"]),
            ("Online production metrics", ["user feedback", "thumbs", "latency", "cost", "a/b"]),
        ],
        "Describe curating a versioned golden evaluation set, combining deterministic checks with calibrated LLM-as-a-judge rubrics for faithfulness/relevance, testing safety/injection guardrails, and tracking live user metrics.",
    ),

    # =========================================================================
    # CLOUD ENGINEER (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "cloud_beg_1",
        "Cloud Engineer",
        "Beginner",
        "What is the difference between IaaS, PaaS, and SaaS cloud service models? Please give a real example of each.",
        ["iaas", "paas", "saas", "cloud", "aws", "infrastructure", "managed"],
        [
            ("IaaS infrastructure control", ["iaas", "virtual machine", "ec2", "network", "os"]),
            ("PaaS managed runtime", ["paas", "platform", "app engine", "heroku", "code", "managed runtime"]),
            ("SaaS ready-to-use software", ["saas", "end user", "browser", "gmail", "salesforce", "slack"]),
            ("Responsibility trade-off", ["control", "maintenance", "shared responsibility"]),
        ],
        "Contrast IaaS (renting VMs/storage like EC2 with OS control), PaaS (deploying code onto managed runtimes), and SaaS (turnkey applications like workspace tools) along the control-vs-maintenance spectrum.",
    ),
    _q(
        "cloud_beg_2",
        "Cloud Engineer",
        "Beginner",
        "What is the difference between a virtual machine and a container, such as Docker?",
        ["docker", "container", "virtual machine", "vm", "hypervisor", "kernel", "image"],
        [
            ("VM hardware virtualization & guest OS", ["hypervisor", "guest os", "heavy", "gigabytes", "boot"]),
            ("Container shared host kernel", ["kernel", "shared", "namespace", "cgroups", "lightweight"]),
            ("Startup speed and portability", ["seconds", "portable", "consistent", "image"]),
            ("Isolation trade-off", ["isolation", "security", "microservice"]),
        ],
        "Explain that VMs virtualize hardware with full guest operating systems, whereas containers share the host OS kernel using namespaces and cgroups, starting in seconds with minimal footprint and consistent packaging.",
    ),
    _q(
        "cloud_beg_3",
        "Cloud Engineer",
        "Beginner",
        "What does a Load Balancer do in the cloud? Also, how is horizontal scaling different from vertical scaling?",
        ["load balancer", "horizontal scaling", "vertical scaling", "availability", "traffic"],
        [
            ("Load balancer traffic distribution", ["load balancer", "distribute", "health check", "backend"]),
            ("Vertical scaling (scale up)", ["vertical", "cpu", "ram", "bigger", "limit", "downtime"]),
            ("Horizontal scaling (scale out)", ["horizontal", "more instances", "stateless", "elastic", "auto scaling"]),
            ("Resilience benefit", ["single point of failure", "fault tolerance", "zero downtime"]),
        ],
        "Explain that load balancers route traffic across healthy instances; vertical scaling upgrades one machine's CPU/RAM (bounded by hardware), while horizontal scaling adds instances behind a load balancer for resilience.",
    ),
    _q(
        "cloud_beg_4",
        "Cloud Engineer",
        "Beginner",
        "In a cloud network, or VPC, what is the difference between a public subnet and a private subnet? How do NAT gateways and security groups help?",
        ["vpc", "subnet", "public", "private", "nat gateway", "security group", "networking"],
        [
            ("Public vs private subnet routing", ["public", "internet gateway", "private", "database", "isolated"]),
            ("NAT Gateway outbound access", ["nat", "outbound", "patch", "updates", "inbound"]),
            ("Security groups / firewall rules", ["security group", "port", "stateful", "least privilege"]),
            ("Architecture example", ["load balancer", "app server", "database"]),
        ],
        "Describe placing internet-facing load balancers in public subnets (via Internet Gateway) and app/database tiers in private subnets using NAT Gateways for outbound patches and strict security group rules.",
    ),
    _q(
        "cloud_int_1",
        "Cloud Engineer",
        "Intermediate",
        "What is Infrastructure as Code using tools like Terraform? Why is managing the state file so important?",
        ["iac", "terraform", "infrastructure as code", "state", "idempotent", "version control"],
        [
            ("Declarative provisioning & version control", ["declarative", "git", "code review", "reproducible", "drift"]),
            ("State file purpose", ["state", "mapping", "diff", "plan", "apply"]),
            ("Remote state & locking", ["remote", "s3", "lock", "concurrent", "team"]),
            ("Secrets safety", ["secret", "sensitive", "encrypt"]),
        ],
        "Explain managing cloud resources declaratively in Git for repeatability and peer review, and storing Terraform state remotely with locking and encryption to track real resources and prevent concurrent corruption.",
    ),
    _q(
        "cloud_int_2",
        "Cloud Engineer",
        "Intermediate",
        "In Kubernetes, what are the roles of a Pod, a Deployment, a Service, and a ConfigMap or Secret?",
        ["kubernetes", "k8s", "pod", "deployment", "service", "configmap", "secret"],
        [
            ("Pod smallest unit", ["pod", "container", "ephemeral", "network"]),
            ("Deployment self-healing & rollouts", ["deployment", "replica", "rolling update", "rollback", "desired state"]),
            ("Service stable networking", ["service", "clusterip", "loadbalancer", "dns", "discovery"]),
            ("ConfigMap and Secret separation", ["configmap", "secret", "configuration", "environment"]),
        ],
        "Explain Pods (ephemeral container units), Deployments (maintaining replica counts and rolling updates), Services (stable DNS/IP endpoints over dynamic Pods), and ConfigMaps/Secrets separating config from images.",
    ),
    _q(
        "cloud_int_3",
        "Cloud Engineer",
        "Intermediate",
        "What are logs, metrics, and traces, often called the three pillars of observability? How do you use them together during a system outage?",
        ["observability", "logs", "metrics", "traces", "monitoring", "alert", "outage"],
        [
            ("Metrics for detection & SLIs", ["metrics", "cpu", "latency", "error rate", "alert", "prometheus"]),
            ("Logs for detailed event context", ["logs", "structured", "stack trace", "error", "search"]),
            ("Distributed traces across services", ["trace", "span", "correlation id", "bottleneck", "microservice"]),
            ("Incident triage flow", ["dashboard", "pinpoint", "root cause"]),
        ],
        "Describe alerting on Metrics (golden signals like latency/error rate), isolating slow/failing hops with distributed Traces, and inspecting structured Logs via correlation IDs to pinpoint root cause.",
    ),
    _q(
        "cloud_adv_1",
        "Cloud Engineer",
        "Advanced",
        "How do you design a cloud system across multiple regions so it stays online during a failure? Also, what do RPO and RTO mean?",
        ["multi-region", "high availability", "disaster recovery", "rpo", "rto", "failover", "dns"],
        [
            ("RPO and RTO definitions", ["rpo", "data loss", "rto", "recovery time", "downtime"]),
            ("Active-active vs active-passive patterns", ["active-active", "active-passive", "warm standby", "pilot light"]),
            ("Global traffic routing & health checks", ["dns", "route 53", "anycast", "failover", "health check"]),
            ("Data replication consistency trade-offs", ["replication", "latency", "split brain", "cost"]),
        ],
        "Define RPO (max tolerable data loss) and RTO (max recovery time), compare active-passive vs active-active topologies with DNS health-check failover, and address cross-region database replication lag and cost.",
    ),
    _q(
        "cloud_adv_2",
        "Cloud Engineer",
        "Advanced",
        "How do Blue-Green deployments compare with Canary deployments in the cloud? How can you automate safe rollbacks if something breaks?",
        ["blue-green", "canary", "deployment", "rollback", "zero downtime", "release"],
        [
            ("Blue-Green instant traffic switch", ["blue-green", "two environments", "switch", "instant rollback", "cost"]),
            ("Canary progressive traffic shift", ["canary", "percentage", "gradual", "blast radius", "1%", "10%"]),
            ("Automated health gates", ["error rate", "latency", "slo", "automated", "rollback"]),
            ("Database schema backward compatibility", ["database", "migration", "backward compatible", "expand-contract"]),
        ],
        "Contrast Blue-Green (two full environments for instant cutover/rollback) with Canary (shifting small traffic slices while monitoring error/latency SLOs for auto-rollback), highlighting backward-compatible DB migrations.",
    ),
    _q(
        "cloud_adv_3",
        "Cloud Engineer",
        "Advanced",
        "How do you reduce cloud costs and practice FinOps without hurting your application's reliability?",
        ["cost optimization", "finops", "spot", "reserved", "autoscaling", "storage", "cloud"],
        [
            ("Right-sizing & autoscaling", ["right-size", "autoscaling", "utilization", "idle", "schedule"]),
            ("Commitment & compute tiers (Reserved/Savings/Spot)", ["reserved", "savings plan", "spot", "stateless"]),
            ("Storage lifecycle & egress awareness", ["lifecycle", "tiering", "s3", "egress", "snapshot"]),
            ("Tagging, budgets & reliability guardrails", ["tag", "budget", "alert", "slo", "headroom"]),
        ],
        "Combine tagging and visibility with right-sizing, autoscaling, Savings Plans/Reserved capacity for baseline load, Spot instances for fault-tolerant workers, and storage lifecycle policies while preserving reliability headroom.",
    ),

    # =========================================================================
    # CYBERSECURITY ENGINEER (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "sec_beg_1",
        "Cybersecurity Engineer",
        "Beginner",
        "What is the CIA Triad—Confidentiality, Integrity, and Availability—in cybersecurity? Please give one practical security control for each.",
        ["cia triad", "confidentiality", "integrity", "availability", "encryption", "security"],
        [
            ("Confidentiality controls", ["confidentiality", "encryption", "access control", "rbac", "unauthorized"]),
            ("Integrity controls", ["integrity", "hash", "signature", "hmac", "tamper"]),
            ("Availability controls", ["availability", "ddos", "redundancy", "backup", "uptime"]),
            ("Practical example", ["example", "tls", "sha-256", "mfa"]),
        ],
        "Define Confidentiality (protecting secrets via encryption/RBAC/MFA), Integrity (preventing tampering via cryptographic hashes/signatures), and Availability (ensuring uptime via redundancy, backups, and DDoS mitigation).",
    ),
    _q(
        "sec_beg_2",
        "Cybersecurity Engineer",
        "Beginner",
        "What is the difference between authentication and authorization? How does the principle of least privilege, meaning giving only minimum required access, fit in?",
        ["authentication", "authorization", "least privilege", "mfa", "rbac", "access"],
        [
            ("Authentication verifies identity", ["authentication", "identity", "who", "password", "mfa"]),
            ("Authorization checks permissions", ["authorization", "permission", "role", "rbac", "what"]),
            ("Principle of least privilege", ["least privilege", "minimum", "necessary", "blast radius"]),
            ("Real-world example", ["admin", "user", "api", "iam", "example"]),
        ],
        "Clarify that authentication proves who you are (passwords, MFA, OIDC) while authorization enforces what actions you may perform (RBAC/ABAC), granting only the minimum access required by least privilege.",
    ),
    _q(
        "sec_beg_3",
        "Cybersecurity Engineer",
        "Beginner",
        "What is the difference between symmetric encryption, asymmetric encryption, and hashing? When is each one used?",
        ["symmetric", "asymmetric", "hashing", "aes", "rsa", "tls", "password"],
        [
            ("Symmetric single shared key (fast bulk data)", ["symmetric", "same key", "aes", "fast", "bulk"]),
            ("Asymmetric public/private key pair", ["asymmetric", "public key", "private key", "rsa", "key exchange", "signature"]),
            ("Hashing one-way irreversibility", ["hash", "one-way", "irreversible", "password", "bcrypt", "argon2"]),
            ("Combined TLS example", ["tls", "https", "handshake"]),
        ],
        "Contrast symmetric encryption (AES for fast bulk encryption), asymmetric encryption (public/private keys for key exchange and digital signatures in TLS), and one-way salted hashing (Argon2/bcrypt for passwords).",
    ),
    _q(
        "sec_beg_4",
        "Cybersecurity Engineer",
        "Beginner",
        "What is SQL Injection? Why is it dangerous, and how can developers prevent it?",
        ["sql injection", "sqli", "parameterized", "prepared statement", "database", "input"],
        [
            ("Injection mechanism", ["string concatenation", "query", "untrusted input", "manipulate"]),
            ("Impact (data theft, bypass, destruction)", ["exfiltrate", "dump", "bypass", "drop", "modify"]),
            ("Primary defense: parameterized queries", ["parameterized", "prepared statement", "bind", "orm"]),
            ("Defense in depth (least-privilege DB user)", ["least privilege", "validation", "waf"]),
        ],
        "Explain that concatenating user input into SQL alters query structure, risking auth bypass or full data theft; prevent it primarily with parameterized queries/prepared statements plus least-privilege DB accounts.",
    ),
    _q(
        "sec_int_1",
        "Cybersecurity Engineer",
        "Intermediate",
        "When you visit an HTTPS website, how does the TLS handshake set up a safe, encrypted connection between your browser and the server?",
        ["tls", "https", "handshake", "certificate", "ca", "session key", "encryption"],
        [
            ("Server certificate & CA verification", ["certificate", "ca", "certificate authority", "trust", "verify"]),
            ("Asymmetric key exchange (ECDHE)", ["ecdhe", "diffie-hellman", "key exchange", "forward secrecy"]),
            ("Symmetric session key encryption", ["session key", "symmetric", "aes", "gcm"]),
            ("Integrity & MITM prevention", ["mitm", "tamper", "authenticity"]),
        ],
        "Walk through verifying the server's CA-signed certificate, negotiating an ephemeral key exchange (ECDHE for forward secrecy), and deriving fast symmetric session keys (e.g., AES-GCM) to protect confidentiality and integrity.",
    ),
    _q(
        "sec_int_2",
        "Cybersecurity Engineer",
        "Intermediate",
        "What are OWASP Top 10 risks like Broken Access Control and SSRF, or Server-Side Request Forgery? How do you protect an application against them?",
        ["owasp", "broken access control", "ssrf", "idor", "xss", "authorization"],
        [
            ("Broken Access Control / IDOR", ["access control", "idor", "ownership", "server-side", "deny by default"]),
            ("SSRF (Server-Side Request Forgery)", ["ssrf", "internal", "metadata", "url", "allowlist"]),
            ("Security misconfiguration / dependencies", ["misconfiguration", "dependency", "cve", "patch"]),
            ("Verification via testing", ["audit", "penetration", "automated", "test"]),
        ],
        "Explain enforcing server-side object ownership checks (deny-by-default) to stop IDOR/Broken Access Control, and validating/allowlisting outbound URLs and blocking internal metadata IPs to prevent SSRF.",
    ),
    _q(
        "sec_int_3",
        "Cybersecurity Engineer",
        "Intermediate",
        "What is Zero Trust security architecture? How is it different from traditional network security that relies mainly on a firewall perimeter?",
        ["zero trust", "perimeter", "verify", "microsegmentation", "identity", "least privilege"],
        [
            ("Never trust, always verify", ["never trust", "always verify", "explicit", "implicit trust"]),
            ("Assume breach & microsegmentation", ["assume breach", "microsegmentation", "lateral movement", "mtls"]),
            ("Identity & device posture checks", ["identity", "device", "context", "continuous"]),
            ("Perimeter model limitation", ["vpn", "castle and moat", "remote", "cloud"]),
        ],
        "Contrast trusting everything inside a network perimeter with Zero Trust: authenticating and authorizing every user, device, and workload continuously using identity, device posture, mTLS, and microsegmentation to stop lateral movement.",
    ),
    _q(
        "sec_adv_1",
        "Cybersecurity Engineer",
        "Advanced",
        "If a live production server appears to be hacked or compromised, what steps do you follow during the incident response process?",
        ["incident response", "containment", "eradication", "recovery", "forensics", "nist"],
        [
            ("Preparation & detection/triage", ["detect", "triage", "siem", "scope", "alert"]),
            ("Containment without destroying evidence", ["contain", "isolate", "network", "snapshot", "forensics", "preserve"]),
            ("Eradication & credential rotation", ["eradicate", "root cause", "rotate", "patch", "persistence"]),
            ("Recovery & post-incident lessons", ["recover", "monitor", "post-mortem", "lessons learned"]),
        ],
        "Follow the NIST lifecycle: triage and scope the alert, isolate affected hosts while snapshotting memory/logs for forensics, eradicate persistence and rotate all exposed keys/credentials, recover cleanly, and run a blameless post-mortem.",
    ),
    _q(
        "sec_adv_2",
        "Cybersecurity Engineer",
        "Advanced",
        "How do you do threat modeling, such as using the STRIDE framework, to find security risks early when designing a new API or microservice?",
        ["threat modeling", "stride", "spoofing", "tampering", "data flow", "mitigation"],
        [
            ("System decomposition & trust boundaries", ["data flow", "trust boundary", "assets", "entry point"]),
            ("STRIDE categories", ["spoofing", "tampering", "repudiation", "information disclosure", "denial of service", "elevation of privilege"]),
            ("Risk prioritization", ["likelihood", "impact", "prioritize", "severity"]),
            ("Concrete mitigations & validation", ["mitigation", "control", "design", "review"]),
        ],
        "Describe mapping data flows and trust boundaries, systematically walking through STRIDE categories (Spoofing, Tampering, Repudiation, Information Disclosure, DoS, Elevation of Privilege), prioritizing by risk, and embedding mitigations before coding.",
    ),
    _q(
        "sec_adv_3",
        "Cybersecurity Engineer",
        "Advanced",
        "How do you protect a CI/CD build pipeline against unsafe third-party packages and leaked secret keys?",
        ["supply chain", "ci/cd", "sbom", "secrets", "sca", "sast", "signing"],
        [
            ("Secret scanning & ephemeral credentials", ["secret scanning", "vault", "oidc", "short-lived", "no static key"]),
            ("Dependency & container scanning (SCA/SBOM)", ["sca", "sbom", "lockfile", "vulnerability", "pin"]),
            ("Artifact signing & provenance", ["sign", "sigstore", "provenance", "slsa", "immutable"]),
            ("Least-privilege runners & branch protection", ["branch protection", "code review", "isolated runner"]),
        ],
        "Cover eliminating long-lived secrets via OIDC/vaults and pre-commit secret scanning, pinning lockfiles with SCA/SBOM checks, enforcing signed commits/artifacts (SLSA/Sigstore), and locking down runner permissions.",
    ),

    # =========================================================================
    # DATABASE ADMINISTRATOR (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "dba_beg_1",
        "Database Administrator",
        "Beginner",
        "What are the ACID properties—Atomicity, Consistency, Isolation, and Durability—of a database transaction? Please explain them with a simple example like a bank transfer.",
        ["acid", "atomicity", "consistency", "isolation", "durability", "transaction"],
        [
            ("Atomicity (all or nothing)", ["atomicity", "all or nothing", "rollback", "commit"]),
            ("Consistency (valid state/constraints)", ["consistency", "constraint", "valid", "invariant"]),
            ("Isolation (concurrent transactions)", ["isolation", "concurrent", "interfere", "lock"]),
            ("Durability (persisted on crash)", ["durability", "disk", "wal", "crash", "survive"]),
        ],
        "Define Atomicity (all-or-nothing rollback), Consistency (preserving constraints), Isolation (preventing concurrent interference), and Durability (persisting committed writes via WAL even across crashes), illustrated by a bank transfer.",
    ),
    _q(
        "dba_beg_2",
        "Database Administrator",
        "Beginner",
        "What is database normalization, such as 1NF, 2NF, and 3NF? When might you choose to denormalize tables on purpose?",
        ["normalization", "1nf", "2nf", "3nf", "redundancy", "denormalization", "schema"],
        [
            ("Reducing redundancy & update anomalies", ["redundancy", "anomaly", "update", "delete", "insert"]),
            ("Normal forms progression (1NF/2NF/3NF)", ["1nf", "atomic", "2nf", "3nf", "transitive", "foreign key"]),
            ("Intentional denormalization reasons", ["denormalize", "read performance", "join", "reporting", "analytics"]),
            ("Trade-off awareness", ["write overhead", "consistency", "cache"]),
        ],
        "Explain organizing tables through 1NF (atomic columns), 2NF (full key dependency), and 3NF (no transitive dependencies) to eliminate anomalies, and selectively denormalizing read-heavy analytics paths when join costs hurt latency.",
    ),
    _q(
        "dba_beg_3",
        "Database Administrator",
        "Beginner",
        "In SQL databases, how do primary keys, foreign keys, and unique constraints help keep data accurate and consistent?",
        ["primary key", "foreign key", "unique", "integrity", "constraint", "referential"],
        [
            ("Primary key uniqueness & non-null", ["primary key", "unique", "not null", "identify"]),
            ("Foreign key referential integrity", ["foreign key", "referential", "orphan", "parent", "cascade"]),
            ("Unique constraint vs primary key", ["unique", "null", "email", "multiple"]),
            ("Indexing side effect", ["index", "lookup", "performance"]),
        ],
        "Explain that primary keys uniquely identify rows (non-null), foreign keys enforce referential integrity across parent/child tables preventing orphan records, and unique constraints guard business keys like emails.",
    ),
    _q(
        "dba_beg_4",
        "Database Administrator",
        "Beginner",
        "How do database indexes, like B-Tree indexes, speed up searches? What are the downsides of adding too many indexes to a table?",
        ["index", "b-tree", "lookup", "write overhead", "storage", "sql"],
        [
            ("B-Tree fast lookup mechanism", ["b-tree", "sorted", "o(log n)", "seek", "full table scan"]),
            ("Write performance penalty", ["insert", "update", "delete", "slower", "maintain"]),
            ("Storage & memory footprint", ["disk", "storage", "memory", "buffer"]),
            ("Composite index column order", ["composite", "leftmost", "selectivity"]),
        ],
        "Describe B-Tree indexes accelerating reads by avoiding full table scans, while noting every extra index consumes storage and slows INSERT/UPDATE/DELETE writes, requiring selective indexing based on query patterns.",
    ),
    _q(
        "dba_int_1",
        "Database Administrator",
        "Intermediate",
        "What are SQL transaction isolation levels, like Read Committed, Repeatable Read, and Serializable? What kinds of concurrency problems do they prevent?",
        ["isolation level", "read committed", "repeatable read", "serializable", "dirty read", "phantom"],
        [
            ("Concurrency anomalies", ["dirty read", "non-repeatable read", "phantom read"]),
            ("Read Committed vs Repeatable Read", ["read committed", "repeatable read", "mvcc", "snapshot"]),
            ("Serializable strongest guarantee", ["serializable", "strict", "equivalent", "contention"]),
            ("Throughput vs correctness trade-off", ["lock", "contention", "performance", "deadlock"]),
        ],
        "Compare isolation levels against dirty reads, non-repeatable reads, and phantom reads, noting MVCC implementations like PostgreSQL's Read Committed default versus Serializable where strict financial correctness is required.",
    ),
    _q(
        "dba_int_2",
        "Database Administrator",
        "Intermediate",
        "How do you find out why a SQL query is slow and fix it using EXPLAIN or EXPLAIN ANALYZE?",
        ["explain", "query plan", "sequential scan", "index scan", "join", "tuning"],
        [
            ("Reading execution plan operators", ["seq scan", "index scan", "nested loop", "hash join", "cost"]),
            ("EXPLAIN vs EXPLAIN ANALYZE", ["actual time", "rows", "estimate", "cardinality", "statistics"]),
            ("Common root causes", ["missing index", "stale statistics", "select *", "function", "n+1"]),
            ("Targeted fixes", ["analyze", "composite index", "covering index", "rewrite"]),
        ],
        "Explain checking EXPLAIN ANALYZE for sequential scans, bad row estimates (stale ANALYZE stats), and costly sorts/joins, then fixing via targeted composite/covering indexes, updated statistics, or SARGable query rewrites.",
    ),
    _q(
        "dba_int_3",
        "Database Administrator",
        "Intermediate",
        "In databases, what is the difference between replication and sharding, also known as horizontal partitioning?",
        ["replication", "sharding", "partition", "primary", "replica", "scalability"],
        [
            ("Replication copies full dataset", ["replication", "primary", "replica", "read scaling", "failover"]),
            ("Synchronous vs asynchronous lag", ["lag", "synchronous", "asynchronous", "stale read"]),
            ("Sharding splits data across nodes", ["sharding", "shard key", "write scaling", "subset"]),
            ("Sharding operational complexity", ["cross-shard", "join", "rebalance", "hotspot"]),
        ],
        "Contrast replication (copying data to standbys for read scaling and high availability, mindful of replication lag) with sharding (splitting rows across nodes by shard key for write/storage scaling at the cost of cross-shard complexity).",
    ),
    _q(
        "dba_adv_1",
        "Database Administrator",
        "Advanced",
        "How would you set up a reliable backup and point-in-time recovery plan for a critical production database?",
        ["backup", "pitr", "wal", "recovery", "rpo", "rto", "restore"],
        [
            ("Full, incremental & WAL archiving", ["full backup", "incremental", "wal", "transaction log", "archive"]),
            ("Point-in-time recovery", ["pitr", "timestamp", "replay", "accidental delete"]),
            ("Offsite encryption & immutability", ["offsite", "encrypt", "immutable", "ransomware"]),
            ("Regular restore drills", ["test restore", "drill", "verify", "rto", "rpo"]),
        ],
        "Combine scheduled base backups with continuous WAL/binlog archiving for exact-second PITR, store encrypted copies offsite/immutably, and run automated restore drills regularly to validate RTO and RPO.",
    ),
    _q(
        "dba_adv_2",
        "Database Administrator",
        "Advanced",
        "How do database deadlocks happen when transactions block each other? How does the database detect them, and how can you prevent them?",
        ["deadlock", "lock", "transaction", "wait-for graph", "ordering", "concurrency"],
        [
            ("Circular lock wait condition", ["circular", "two transactions", "lock", "hold", "wait"]),
            ("Engine detection & victim rollback", ["wait-for graph", "detect", "abort", "victim", "retry"]),
            ("Prevention: consistent lock ordering", ["consistent order", "sort", "short transaction"]),
            ("Retry logic & indexing impact", ["retry", "backoff", "index", "lock escalation"]),
        ],
        "Explain deadlocks as circular lock waits detected via wait-for graphs (where the engine aborts one victim transaction), prevented by keeping transactions short, acquiring locks in consistent order, indexing properly, and implementing idempotent retries.",
    ),
    _q(
        "dba_adv_3",
        "Database Administrator",
        "Advanced",
        "How can you change the structure of a huge production database table without taking the application offline?",
        ["schema migration", "zero downtime", "lock", "expand-contract", "backfill", "alter table"],
        [
            ("Locking danger of naive ALTER TABLE", ["table lock", "metadata lock", "rewrite", "outage", "block"]),
            ("Expand-and-contract pattern", ["expand", "contract", "backward compatible", "dual write"]),
            ("Batched online backfill & concurrent indexes", ["batch", "throttle", "concurrently", "online"]),
            ("Safe cleanup after verification", ["verify", "cutover", "drop old"]),
        ],
        "Use the expand-and-contract pattern: add nullable columns or concurrent indexes without blocking traffic, backfill in throttled batches, deploy dual-read/write app code, verify consistency, and drop legacy columns last.",
    ),

    # =========================================================================
    # OTHER (10 questions: 4 Beginner, 3 Intermediate, 3 Advanced)
    # =========================================================================
    _q(
        "oth_beg_1",
        "Other",
        "Beginner",
        "When you face a technical problem you have not seen before, how do you break it down and solve it step by step?",
        ["problem solving", "requirements", "constraints", "debug", "break down", "test"],
        [
            ("Clarifying requirements & constraints", ["clarify", "requirements", "constraints", "edge case", "scope"]),
            ("Decomposing into smaller steps", ["break down", "smaller", "decompose", "step by step"]),
            ("Validating assumptions & testing", ["test", "verify", "prototype", "measure"]),
            ("Communication & iteration", ["communicate", "iterate", "feedback", "example"]),
        ],
        "Explain clarifying goals and constraints first, decomposing the problem into small verifiable pieces, testing hypotheses early, and communicating trade-offs clearly with stakeholders.",
    ),
    _q(
        "oth_beg_2",
        "Other",
        "Beginner",
        "Tell me about a difficult bug or technical problem you fixed recently. How did you find what caused it?",
        ["debugging", "root cause", "reproduce", "logs", "fix", "testing"],
        [
            ("Reproducing the issue reliably", ["reproduce", "steps", "minimal", "isolate"]),
            ("Observing evidence (logs/metrics/debugger)", ["logs", "error", "debugger", "inspect", "binary search"]),
            ("Root cause & permanent fix", ["root cause", "fix", "why", "prevent"]),
            ("Adding regression tests", ["test", "regression", "verify", "example"]),
        ],
        "Structure your story clearly: describe how you reproduced and isolated the bug, inspected logs or metrics to find the true root cause, implemented the fix, and added tests to prevent recurrence.",
    ),
    _q(
        "oth_beg_3",
        "Other",
        "Beginner",
        "How do you decide which task to work on first when you have several urgent deadlines at the same time?",
        ["prioritize", "deadline", "impact", "urgency", "communication", "stakeholder"],
        [
            ("Assessing impact vs urgency", ["impact", "urgency", "value", "risk", "critical"]),
            ("Proactive stakeholder alignment", ["communicate", "stakeholder", "manager", "trade-off", "expectation"]),
            ("Breaking work into deliverables", ["milestone", "scope", "mvp", "focus"]),
            ("Concrete example", ["example", "project", "deadline"]),
        ],
        "Explain evaluating business impact, dependencies, and risk; aligning early with stakeholders on trade-offs; and executing highest-leverage deliverables sequentially without thrashing.",
    ),
    _q(
        "oth_beg_4",
        "Other",
        "Beginner",
        "What makes a code review or peer review helpful and respectful for a technical team?",
        ["code review", "feedback", "quality", "readability", "testing", "collaboration"],
        [
            ("Focus on correctness, clarity & security", ["correctness", "readability", "edge case", "security", "test"]),
            ("Respectful, actionable tone", ["constructive", "respectful", "why", "suggestion", "nit"]),
            ("Timely & small pull requests", ["small", "timely", "context", "pr"]),
            ("Knowledge sharing", ["learn", "mentor", "standard"]),
        ],
        "Highlight reviewing for correctness, edge cases, and maintainability, giving specific respectful feedback explaining 'why', distinguishing blockers from minor nits, and keeping pull requests focused.",
    ),
    _q(
        "oth_int_1",
        "Other",
        "Intermediate",
        "How do you explain a complicated technical choice to someone who does not have a technical background?",
        ["communication", "stakeholder", "trade-off", "business impact", "analogy", "non-technical"],
        [
            ("Translating to business outcomes", ["business", "user", "cost", "time", "risk", "outcome"]),
            ("Avoiding unnecessary jargon", ["jargon", "simple", "analogy", "visual"]),
            ("Presenting clear options", ["option", "pros and cons", "recommendation"]),
            ("Confirming alignment", ["questions", "align", "decision", "example"]),
        ],
        "Describe framing technical choices around customer impact, timeline, cost, and risk using plain language and concrete options with a clear recommendation.",
    ),
    _q(
        "oth_int_2",
        "Other",
        "Intermediate",
        "When building a new feature, how do you balance delivering quickly with keeping the code clean so it does not become hard to maintain?",
        ["technical debt", "trade-off", "shipping", "maintainability", "refactoring", "quality"],
        [
            ("Intentional vs accidental debt", ["intentional", "trade-off", "deadline", "conscious"]),
            ("Protecting critical boundaries & tests", ["test", "interface", "modular", "security", "data"]),
            ("Tracking and paying down debt", ["document", "ticket", "refactor", "cleanup"]),
            ("Real-world example", ["mvp", "example", "scale"]),
        ],
        "Explain taking on deliberate, documented shortcuts only in easily replaceable areas while keeping data models, security, and tests solid, and scheduling time to pay down high-interest debt.",
    ),
    _q(
        "oth_int_3",
        "Other",
        "Intermediate",
        "Tell me about a time you disagreed with a technical decision on your team. How did you and your team work it out?",
        ["conflict", "disagreement", "data", "prototype", "collaboration", "decision"],
        [
            ("Listening & understanding other view", ["listen", "understand", "perspective", "goal"]),
            ("Using data, benchmarks, or prototypes", ["data", "benchmark", "prototype", "evidence", "pros and cons"]),
            ("Disagree and commit / alignment", ["align", "commit", "team", "compromise"]),
            ("Outcome & reflection", ["outcome", "result", "learned"]),
        ],
        "Show maturity: seek first to understand the other perspective, ground the discussion in objective data or a quick spike rather than ego, and commit wholeheartedly once the team decides.",
    ),
    _q(
        "oth_adv_1",
        "Other",
        "Advanced",
        "How do you design a system so that you can easily monitor it, keep it reliable, and handle failures smoothly when things go wrong?",
        ["reliability", "observability", "failure", "graceful degradation", "retry", "monitoring"],
        [
            ("Anticipating failure modes", ["failure mode", "timeout", "retry", "circuit breaker", "backoff"]),
            ("Graceful degradation & fallbacks", ["fallback", "degrade", "partial", "user experience"]),
            ("Monitoring, alerts & SLAs", ["monitor", "log", "metric", "alert", "slo"]),
            ("Post-incident learning", ["post-mortem", "runbook", "automate"]),
        ],
        "Discuss designing with timeouts, bounded retries, circuit breakers, and user-safe fallbacks, backed by actionable metrics/logs/alerts and blameless post-incident reviews.",
    ),
    _q(
        "oth_adv_2",
        "Other",
        "Advanced",
        "When you are given a large, unclear engineering project, how do you plan the scope, estimate the time, and reduce risks early?",
        ["estimation", "scope", "risk", "milestone", "spike", "architecture"],
        [
            ("Clarifying goals & success metrics", ["goal", "success metric", "stakeholder", "scope"]),
            ("De-risking unknowns with spikes", ["spike", "prototype", "unknown", "dependency", "risk"]),
            ("Incremental milestones & MVP", ["milestone", "incremental", "phase", "ship early"]),
            ("Transparent communication on changes", ["buffer", "re-estimate", "communicate", "early"]),
        ],
        "Explain defining measurable success criteria, running short spikes on high-risk unknowns first, slicing delivery into incremental milestones, and communicating scope changes early.",
    ),
    _q(
        "oth_adv_3",
        "Other",
        "Advanced",
        "How do you help mentor teammates and improve engineering quality across a team over time?",
        ["mentorship", "engineering quality", "documentation", "standards", "automation", "culture"],
        [
            ("Constructive pairing & feedback", ["pair", "mentor", "feedback", "guide", "questions"]),
            ("Automating quality gates", ["ci", "lint", "test", "template", "automation"]),
            ("Documentation & shared learnings", ["documentation", "rfc", "tech talk", "runbook"]),
            ("Psychological safety", ["psychological safety", "blameless", "growth"]),
        ],
        "Combine 1:1 pairing and thoughtful reviews that teach underlying principles with scalable levers like RFCs, automated CI checks, shared runbooks, and a blameless learning culture.",
    ),
    # =========================================================================
    # EXPANDED ROLE COVERAGE (60 unique questions across 10 active roles)
    # =========================================================================
    # --- Python Developer (+6) ---
    _q(
        "py_beg_5",
        "Python Developer",
        "Beginner",
        "What is a set in Python, and how is it different from a list when checking if an item exists?",
        ["set", "list", "unique", "hash", "membership", "o(1)"],
        [
            ("Unique unordered items", ["unique", "duplicate", "unordered"]),
            ("Fast hash lookup O(1)", ["hash", "fast", "o(1)", "lookup", "membership"]),
            ("Contrast with list linear scan", ["list", "o(n)", "scan", "index", "ordered"]),
        ],
        "Explain that a Python set stores unique elements using hashing for fast O(1) membership checks, unlike a list which scans items one by one.",
    ),
    _q(
        "py_beg_6",
        "Python Developer",
        "Beginner",
        "How does exception handling with try, except, and finally work in Python? Why is catching broad bare exceptions risky?",
        ["exception", "try", "except", "finally", "error handling", "traceback"],
        [
            ("Try and except error catching", ["try", "except", "catch", "error", "exception"]),
            ("Finally cleanup execution", ["finally", "cleanup", "always", "close"]),
            ("Specific vs broad except risks", ["specific", "bare", "hide", "bug", "mask"]),
        ],
        "Describe wrapping risky code in try, handling expected errors in except, running cleanup in finally, and catching specific exceptions so real bugs are not hidden.",
    ),
    _q(
        "py_int_5",
        "Python Developer",
        "Intermediate",
        "Why do Python modules use the if __name__ equals '__main__' check, and how do packages organize larger projects?",
        ["module", "package", "__name__", "__main__", "import", "reusable"],
        [
            ("Direct run vs import behavior", ["__name__", "__main__", "direct", "import", "execute"]),
            ("Packages and module organization", ["package", "module", "folder", "organize", "structure"]),
            ("Preventing unintended side effects", ["side effect", "test", "reuse", "entry point"]),
        ],
        "Explain that __name__ equals '__main__' only when a file is run directly, preventing setup or test code from running automatically when imported as a module.",
    ),
    _q(
        "py_int_6",
        "Python Developer",
        "Intermediate",
        "In Python, how does a closure remember variables from an outer function, and when would you write a lambda function?",
        ["closure", "lambda", "scope", "enclosing", "anonymous", "callback"],
        [
            ("Closure retaining enclosing state", ["closure", "outer", "enclosing", "remember", "state"]),
            ("Lambda inline single-expression function", ["lambda", "anonymous", "short", "inline", "expression"]),
            ("Practical callback or sorting use", ["sort", "key", "callback", "map", "filter"]),
        ],
        "Cover how a nested function keeps access to its enclosing function's variables after it returns, while lambda defines short one-expression functions for callbacks or sorting.",
    ),
    _q(
        "py_adv_5",
        "Python Developer",
        "Advanced",
        "What are WSGI and ASGI in Python web frameworks? Why is ASGI needed for WebSockets or async Flask and FastAPI apps?",
        ["wsgi", "asgi", "async", "websocket", "server", "concurrency"],
        [
            ("WSGI synchronous request model", ["wsgi", "synchronous", "sync", "request", "blocking"]),
            ("ASGI asynchronous event support", ["asgi", "asynchronous", "async", "concurrent", "fast"]),
            ("Long-lived connections like WebSockets", ["websocket", "streaming", "long-lived", "sse"]),
        ],
        "Contrast WSGI's synchronous request-response design with ASGI's asynchronous interface that supports concurrent I/O, streaming, and WebSockets.",
    ),
    _q(
        "py_adv_6",
        "Python Developer",
        "Advanced",
        "How can dataclasses and type hints improve Python backend code quality? What are the limits of Python type hints at runtime?",
        ["dataclass", "type hint", "mypy", "runtime", "boilerplate", "validation"],
        [
            ("Dataclasses reduce boilerplate", ["dataclass", "boilerplate", "init", "repr", "clean"]),
            ("Static type checking tools", ["type hint", "mypy", "static", "ide", "readability"]),
            ("No automatic runtime enforcement", ["runtime", "enforce", "ignored", "pydantic", "validation"]),
        ],
        "Explain that dataclasses cut boilerplate and type hints catch bugs statically in IDEs or mypy, though Python ignores type hints at runtime unless a tool like Pydantic validates them.",
    ),
    # --- Java Developer (+6) ---
    _q(
        "java_beg_5",
        "Java Developer",
        "Beginner",
        "In Java, what is the difference between String, StringBuilder, and StringBuffer when building text inside a loop?",
        ["string", "stringbuilder", "stringbuffer", "immutable", "mutable", "thread-safe"],
        [
            ("String immutability overhead", ["immutable", "new object", "memory", "loop"]),
            ("StringBuilder fast mutable buffer", ["stringbuilder", "mutable", "fast", "single thread"]),
            ("StringBuffer synchronization difference", ["stringbuffer", "synchronized", "thread-safe"]),
        ],
        "Explain that concatenating String in a loop allocates many objects, while StringBuilder mutates a single buffer quickly and StringBuffer adds thread synchronization.",
    ),
    _q(
        "java_beg_6",
        "Java Developer",
        "Beginner",
        "What do the static and final keywords mean in Java when used on variables, methods, or classes?",
        ["static", "final", "class", "constant", "override", "inherit"],
        [
            ("Static belongs to the class", ["static", "class-level", "shared", "object", "instance"]),
            ("Final prevents reassignment or override", ["final", "constant", "reassign", "override"]),
            ("Final class stops inheritance", ["inherit", "extend", "subclass", "cannot extend"]),
        ],
        "Clarify that static ties members to the class rather than instances, whereas final prevents changing variable references, overriding methods, or extending classes.",
    ),
    _q(
        "java_int_5",
        "Java Developer",
        "Intermediate",
        "How does Optional help prevent NullPointerException in Java, and when should you avoid returning null?",
        ["optional", "nullpointerexception", "null", "orelse", "api", "safe"],
        [
            ("Explicit absence with Optional", ["optional", "missing", "absent", "explicit", "null"]),
            ("Safe unwrapping methods", ["orelse", "orelseget", "ispresent", "map", "throw"]),
            ("Avoiding overuse in fields", ["return type", "field", "parameter", "boilerplate"]),
        ],
        "Explain that Optional clearly signals a return value may be absent and guides callers with orElse methods instead of causing unexpected NullPointerExceptions.",
    ),
    _q(
        "java_int_6",
        "Java Developer",
        "Intermediate",
        "In Java, how do Comparable and Comparator differ when you need to sort custom objects in different ways?",
        ["comparable", "comparator", "sort", "compareto", "compare", "natural order"],
        [
            ("Comparable defines natural order", ["comparable", "compareto", "natural order", "inside"]),
            ("Comparator defines external sort rules", ["comparator", "compare", "external", "multiple"]),
            ("Sorting by different fields", ["field", "age", "name", "flexible", "lambda"]),
        ],
        "State that Comparable defines one natural order inside the class via compareTo, whereas Comparator creates multiple external sorting strategies without modifying the class.",
    ),
    _q(
        "java_adv_5",
        "Java Developer",
        "Advanced",
        "In Java concurrency, how does ExecutorService manage thread pools better than manually creating new Thread objects?",
        ["executorservice", "thread pool", "concurrency", "runnable", "callable", "shutdown"],
        [
            ("Thread reuse and bounded pools", ["pool", "reuse", "overhead", "limit", "bounded"]),
            ("Task queues and Future results", ["queue", "future", "callable", "submit"]),
            ("Clean resource shutdown", ["shutdown", "memory leak", "oom", "reject"]),
        ],
        "Explain that ExecutorService reuses worker threads, bounds concurrency with task queues to prevent out-of-memory crashes, and returns Futures while supporting orderly shutdown.",
    ),
    _q(
        "java_adv_6",
        "Java Developer",
        "Advanced",
        "What is the Java ClassLoader system, and how can connection pooling prevent database bottlenecks in Spring Boot apps?",
        ["classloader", "connection pool", "hikaricp", "jvm", "latency", "spring boot"],
        [
            ("ClassLoader dynamic bytecode loading", ["classloader", "bootstrap", "load", "bytecode"]),
            ("Connection pool reusing DB sockets", ["connection pool", "hikaricp", "reuse", "handshake"]),
            ("Tuning max pool size", ["max", "timeout", "bottleneck", "exhaustion"]),
        ],
        "Describe how ClassLoaders load classes dynamically into the JVM, and how pools like HikariCP reuse costly database connections with bounded limits to avoid thread stalls.",
    ),
    # --- Web Developer (+6) ---
    _q(
        "web_beg_5",
        "Web Developer",
        "Beginner",
        "How do CSS media queries and mobile-first styling help build responsive websites that work on phones and desktops?",
        ["responsive", "media query", "mobile-first", "breakpoint", "viewport", "css"],
        [
            ("Media queries adapt layouts", ["media query", "breakpoint", "width", "screen size"]),
            ("Mobile-first base styling", ["mobile-first", "min-width", "small screen", "progressive"]),
            ("Viewport meta tag and relative units", ["viewport", "rem", "percent", "flex"]),
        ],
        "Explain starting styles for small mobile screens first and adding min-width media queries with relative units and the viewport meta tag for larger viewports.",
    ),
    _q(
        "web_beg_6",
        "Web Developer",
        "Beginner",
        "What is event bubbling in JavaScript, and how does event delegation help handle clicks on many list items?",
        ["event bubbling", "delegation", "dom", "listener", "target", "propagation"],
        [
            ("Event propagation upward", ["bubble", "bubbling", "parent", "propagation", "ancestor"]),
            ("Single listener on parent container", ["delegation", "single", "parent", "memory"]),
            ("Dynamic elements and stopPropagation", ["target", "dynamic", "stoppropagation"]),
        ],
        "Explain that click events bubble up from child to parent elements, so attaching one listener to a parent container uses less memory and works for dynamically added items.",
    ),
    _q(
        "web_int_5",
        "Web Developer",
        "Intermediate",
        "How does cookie-based session authentication compare with JWT tokens for logging users into a web application?",
        ["session", "cookie", "jwt", "authentication", "stateless", "httponly"],
        [
            ("Stateful server session IDs", ["session", "stateful", "server", "revoke", "httponly"]),
            ("Stateless signed JWT tokens", ["jwt", "stateless", "signature", "payload", "scale"]),
            ("Security trade-offs and storage", ["csrf", "xss", "expiration", "refresh"]),
        ],
        "Contrast server-stored session cookies that are easy to revoke immediately with self-contained JWT tokens that simplify stateless scaling across services.",
    ),
    _q(
        "web_int_6",
        "Web Developer",
        "Intermediate",
        "What is the difference between client-side rendering and server-side rendering? How do both affect SEO and initial load speed?",
        ["csr", "ssr", "rendering", "seo", "html", "hydration"],
        [
            ("SSR renders HTML on server", ["server-side", "ssr", "html", "first paint", "seo"]),
            ("CSR builds UI in browser", ["client-side", "csr", "javascript", "bundle", "spa"]),
            ("SEO crawlers and hydration cost", ["crawler", "hydration", "latency", "hybrid"]),
        ],
        "Explain that SSR sends ready HTML for faster first content and reliable SEO, while CSR renders via JavaScript in the browser for rich interactivity.",
    ),
    _q(
        "web_adv_5",
        "Web Developer",
        "Advanced",
        "When should a web application use WebSockets instead of regular HTTP polling or Server-Sent Events?",
        ["websocket", "polling", "sse", "real-time", "bidirectional", "http"],
        [
            ("Full-duplex two-way communication", ["bidirectional", "two-way", "full-duplex", "websocket"]),
            ("Comparison with SSE and polling", ["sse", "one-way", "polling", "overhead", "latency"]),
            ("Practical chat or live dashboard cases", ["chat", "collaborative", "live", "game"]),
        ],
        "Compare two-way low-latency WebSockets for chat or multiplayer features with one-way Server-Sent Events for live notifications and simple polling.",
    ),
    _q(
        "web_adv_6",
        "Web Developer",
        "Advanced",
        "How do Content Security Policy headers and browser caching headers improve both web security and repeat-visit speed?",
        ["csp", "cache-control", "security", "xss", "etag", "headers"],
        [
            ("CSP restricts script and asset sources", ["csp", "content security policy", "script", "xss"]),
            ("Cache-Control and ETag reuse", ["cache-control", "etag", "304", "immutable", "browser cache"]),
            ("Balancing freshness with static hashing", ["hash", "stale", "invalidate", "cdn"]),
        ],
        "Explain how CSP blocks unauthorized scripts to mitigate XSS and how Cache-Control with ETag and filename hashing lets browsers reuse static assets safely.",
    ),
    # --- Data Analyst (+6) ---
    _q(
        "da_beg_5",
        "Data Analyst",
        "Beginner",
        "In SQL, what is the difference between GROUP BY and ORDER BY, and how do aggregate functions work with them?",
        ["sql", "group by", "order by", "aggregate", "count", "sum"],
        [
            ("GROUP BY summarizes rows into buckets", ["group by", "bucket", "category", "summarize"]),
            ("Aggregate functions compute per group", ["count", "sum", "avg", "min", "max"]),
            ("ORDER BY sorts final output", ["order by", "sort", "asc", "desc", "end"]),
        ],
        "Explain that GROUP BY collapses rows with shared values so aggregates like COUNT or SUM can run per group, while ORDER BY sorts the result rows.",
    ),
    _q(
        "da_beg_6",
        "Data Analyst",
        "Beginner",
        "Why do NULL values behave differently from zero or an empty string in SQL, and how does COALESCE help handle them?",
        ["null", "coalesce", "sql", "zero", "missing", "is null"],
        [
            ("NULL represents unknown or missing", ["unknown", "missing", "zero", "empty"]),
            ("IS NULL instead of equals sign", ["is null", "equals", "comparison", "ignore"]),
            ("COALESCE replaces NULL with defaults", ["coalesce", "default", "fallback", "clean"]),
        ],
        "Clarify that NULL means unknown rather than zero, requires IS NULL for filtering, and can be safely substituted with a default value using COALESCE.",
    ),
    _q(
        "da_int_5",
        "Data Analyst",
        "Intermediate",
        "How do you detect outliers in a dataset using IQR or z-scores, and when should you keep them instead of deleting them?",
        ["outlier", "iqr", "z-score", "quartile", "anomaly", "distribution"],
        [
            ("Statistical detection with IQR or z-score", ["iqr", "quartile", "z-score", "standard deviation"]),
            ("Distinguishing errors from real signals", ["data error", "typo", "fraud", "whale", "valid"]),
            ("Handling options like capping or median", ["keep", "cap", "winsorize", "median", "separate"]),
        ],
        "Explain finding outliers via IQR fences or z-scores, verifying whether they are entry bugs or high-value real events, and reporting or transforming thoughtfully rather than deleting blindly.",
    ),
    _q(
        "da_int_6",
        "Data Analyst",
        "Intermediate",
        "What is the difference between a SQL subquery and a Common Table Expression, or CTE? When is each clearer to read?",
        ["cte", "subquery", "with", "sql", "readability", "reuse"],
        [
            ("CTE named step with WITH clause", ["cte", "with", "named", "step", "readable"]),
            ("Nested inline subquery structure", ["subquery", "nested", "inline", "inner"]),
            ("Reusability and multi-step pipelines", ["reuse", "step by step", "debug", "maintain"]),
        ],
        "Explain that CTEs break multi-step SQL queries into named readable stages via WITH, whereas short inline subqueries suffice for simple single-use filters.",
    ),
    _q(
        "da_adv_5",
        "Data Analyst",
        "Advanced",
        "What is the difference between ETL and ELT pipelines in modern analytics warehouses? Why do cloud warehouses favor ELT?",
        ["etl", "elt", "data warehouse", "transform", "pipeline", "staging"],
        [
            ("Order of transform vs load", ["etl", "elt", "before", "after", "load", "transform"]),
            ("Raw data preservation in cloud storage", ["raw", "warehouse", "preserve", "reprocess"]),
            ("Compute scaling and dbt workflows", ["compute", "scale", "sql", "dbt", "snowflake"]),
        ],
        "Contrast transforming data before loading in traditional ETL with loading raw data into a scalable warehouse first and transforming via SQL in ELT.",
    ),
    _q(
        "da_adv_6",
        "Data Analyst",
        "Advanced",
        "What is Simpson's Paradox in data analysis, and how can aggregating segments lead stakeholders to the wrong decision?",
        ["simpson", "paradox", "segmentation", "confounding", "aggregation", "bias"],
        [
            ("Trend reversing across combined vs split data", ["reverse", "trend", "combined", "aggregate", "subgroup"]),
            ("Imbalanced subgroup weights", ["weight", "sample size", "mix", "confound"]),
            ("Checking segmented cohorts before deciding", ["segment", "cohort", "slice", "stakeholder"]),
        ],
        "Explain that a trend present inside every subgroup can reverse when combined due to unequal group sizes, so analysts must inspect key segments before concluding.",
    ),
    # --- Software Developer (+6) ---
    _q(
        "se_beg_5",
        "Software Developer",
        "Beginner",
        "What is the difference between recursion and iteration, and what causes a stack overflow error?",
        ["recursion", "iteration", "base case", "call stack", "stack overflow", "loop"],
        [
            ("Self-calling function vs loop", ["recursion", "calls itself", "iteration", "loop"]),
            ("Base case stops recursion", ["base case", "stop", "termination"]),
            ("Call stack depth and overflow risk", ["call stack", "memory", "stack overflow"]),
        ],
        "Contrast iteration using loops with recursion where a function calls itself until a base case, warning that missing base cases or huge depth cause stack overflow.",
    ),
    _q(
        "se_beg_6",
        "Software Developer",
        "Beginner",
        "How does a hash table work internally, and how are collisions handled when two keys map to the same bucket?",
        ["hash table", "collision", "hash function", "chaining", "o(1)", "bucket"],
        [
            ("Hash function maps key to bucket", ["hash function", "bucket", "index", "array"]),
            ("Collision handling strategies", ["collision", "chaining", "linked list", "open addressing", "probing"]),
            ("Average O(1) vs worst-case O(n)", ["o(1)", "o(n)", "load factor", "resize"]),
        ],
        "Explain mapping keys through a hash function into array buckets for O(1) average lookup and resolving collisions via separate chaining or open addressing.",
    ),
    _q(
        "se_int_5",
        "Software Developer",
        "Intermediate",
        "What are common software design patterns like Singleton, Factory, and Observer, and when should you avoid overusing patterns?",
        ["design pattern", "factory", "observer", "singleton", "coupling", "maintainability"],
        [
            ("Factory creates objects flexibly", ["factory", "create", "decouple", "interface"]),
            ("Observer notifies subscribers on events", ["observer", "subscribe", "notify", "event"]),
            ("Singleton caveats and over-engineering", ["singleton", "global state", "test", "over-engineer", "simple"]),
        ],
        "Explain Factory and Observer concisely with real examples, note Singleton's testing drawbacks, and emphasize keeping solutions simple unless complexity warrants a pattern.",
    ),
    _q(
        "se_int_6",
        "Software Developer",
        "Intermediate",
        "Why do backend services use message queues like RabbitMQ or Kafka instead of handling everything synchronously?",
        ["message queue", "kafka", "rabbitmq", "async", "decouple", "retry"],
        [
            ("Async offloading of heavy work", ["async", "slow", "background", "latency", "user"]),
            ("Service decoupling and load buffering", ["decouple", "buffer", "spike", "backpressure"]),
            ("Retries and dead-letter handling", ["retry", "dead letter", "durable", "consumer"]),
        ],
        "Discuss absorbing traffic spikes, decoupling producers from consumers, keeping API responses fast, and retrying failed tasks safely using queues.",
    ),
    _q(
        "se_adv_5",
        "Software Developer",
        "Advanced",
        "What does idempotency mean in distributed APIs, and how would you prevent charging a customer twice if a payment request retries?",
        ["idempotency", "retry", "payment", "idempotency key", "distributed", "atomic"],
        [
            ("Same outcome on repeated calls", ["idempotent", "repeated", "same result", "duplicate"]),
            ("Idempotency keys stored atomically", ["idempotency key", "unique", "database", "lock", "transaction"]),
            ("Returning cached first response", ["cached", "original response", "safe retry"]),
        ],
        "Define idempotency and explain storing client-generated idempotency keys in an atomic database transaction so retried payment calls return the original outcome.",
    ),
    _q(
        "se_adv_6",
        "Software Developer",
        "Advanced",
        "How would you design a distributed cache or notification system so spikes in traffic do not overload the primary database?",
        ["distributed cache", "cache stampede", "ttl", "thundering herd", "database", "scale"],
        [
            ("Read caching and write strategy", ["read-through", "cache-aside", "ttl", "redis"]),
            ("Preventing cache stampede on expiry", ["stampede", "thundering herd", "jitter", "lock", "coalesce"]),
            ("Backpressure and circuit breakers", ["circuit breaker", "queue", "degrade", "protect"]),
        ],
        "Cover cache-aside with TTL jitter, request coalescing or locks to stop cache stampedes, and queues or circuit breakers to protect database capacity.",
    ),
    # --- Data Scientist (+6) ---
    _q(
        "ds_beg_5",
        "Data Scientist",
        "Beginner",
        "Why do we scale features using standardization or normalization before training models like k-NN, SVM, or logistic regression?",
        ["feature scaling", "standardization", "normalization", "gradient", "distance", "regression"],
        [
            ("Distance-based algorithm sensitivity", ["distance", "euclidean", "knn", "svm", "magnitude"]),
            ("Faster gradient descent convergence", ["gradient descent", "converge", "speed"]),
            ("StandardScaler vs MinMaxScaler", ["standard", "z-score", "min-max", "0 to 1", "fit on train"]),
        ],
        "Explain that distance- and gradient-based models get skewed by large-scale features, and remember to fit the scaler only on training data to avoid leakage.",
    ),
    _q(
        "ds_beg_6",
        "Data Scientist",
        "Beginner",
        "What is gradient descent in machine learning, and what happens if the learning rate is set too high or too low?",
        ["gradient descent", "learning rate", "loss", "step size", "converge", "overshoot"],
        [
            ("Iterative loss minimization via slope", ["gradient", "slope", "minimize", "loss", "weight"]),
            ("High learning rate overshoots", ["too high", "overshoot", "diverge", "unstable"]),
            ("Low learning rate converges slowly", ["too low", "slow", "local", "epochs"]),
        ],
        "Explain stepping opposite the gradient to minimize loss, where too large a learning rate overshoots the minimum and too small a rate slows convergence.",
    ),
    _q(
        "ds_int_4",
        "Data Scientist",
        "Intermediate",
        "When working with a heavily imbalanced dataset like fraud detection, how do you train and evaluate a reliable classifier?",
        ["imbalanced", "fraud", "resampling", "smote", "class weight", "precision-recall"],
        [
            ("Proper metrics over raw accuracy", ["pr-auc", "precision", "recall", "f1", "accuracy"]),
            ("Class weights or resampling on train", ["class weight", "oversample", "undersample", "smote"]),
            ("Threshold tuning and leakage avoidance", ["threshold", "train only", "validation"]),
        ],
        "Discuss focusing on PR-AUC and recall/precision, adjusting class weights or resampling only inside training folds, and tuning probability thresholds for business cost.",
    ),
    _q(
        "ds_int_5",
        "Data Scientist",
        "Intermediate",
        "How do you choose between Grid Search, Random Search, and Bayesian Optimization when tuning model hyperparameters?",
        ["hyperparameter", "grid search", "random search", "bayesian", "cross-validation", "tuning"],
        [
            ("Grid search tries fixed combinations", ["grid search", "exhaustive", "expensive", "small"]),
            ("Random search explores continuous ranges", ["random search", "sample", "faster", "important"]),
            ("Bayesian uses past trials smartly", ["bayesian", "optuna", "prior", "efficient"]),
        ],
        "Compare Grid Search's exhaustive grid with Random Search's better coverage of important parameters and Bayesian Optimization's adaptive search over expensive models.",
    ),
    _q(
        "ds_adv_4",
        "Data Scientist",
        "Advanced",
        "What is the curse of dimensionality, and how do PCA and feature selection help prevent models from overfitting high-dimensional data?",
        ["dimensionality", "pca", "feature selection", "overfitting", "sparsity", "variance"],
        [
            ("Data sparsity in many dimensions", ["sparse", "distance", "volume", "features"]),
            ("PCA projects orthogonal variance axes", ["pca", "variance", "orthogonal", "compress"]),
            ("Feature selection preserves interpretability", ["feature selection", "lasso", "importance", "interpret"]),
        ],
        "Explain how many features make observations sparse and prone to overfitting, comparing PCA variance compression with interpretable feature selection.",
    ),
    _q(
        "ds_adv_5",
        "Data Scientist",
        "Advanced",
        "When an A/B test runs on a social network where users interact with each other, what is network interference and how do you handle it?",
        ["network interference", "sutva", "cluster randomization", "a/b test", "spillover", "experiment"],
        [
            ("Treatment spilling over to control", ["spillover", "interference", "interact", "sutva", "bias"]),
            ("Cluster or geo-based randomization", ["cluster", "graph", "geo", "market", "community"]),
            ("Measuring switchback or ego clusters", ["switchback", "ego", "variance", "power"]),
        ],
        "Explain how user-level tests break SUTVA when control and treatment users interact, requiring graph-cluster, geo, or switchback randomization instead.",
    ),
    # --- AI/ML Engineer (+6) ---
    _q(
        "ml_beg_5",
        "AI/ML Engineer",
        "Beginner",
        "How do Dropout and Batch Normalization help neural networks train more smoothly and avoid overfitting?",
        ["dropout", "batch normalization", "overfitting", "neural network", "regularization", "stability"],
        [
            ("Dropout disables random neurons", ["dropout", "random", "zero", "co-adaptation", "overfit"]),
            ("Batch norm stabilizes layer inputs", ["batch norm", "mean", "variance", "normalize", "gradient"]),
            ("Training vs inference behavior", ["inference", "eval", "running mean", "scale"]),
        ],
        "Explain that Dropout regularizes by randomly dropping activations during training, while Batch Normalization stabilizes layer distributions so deeper models converge faster.",
    ),
    _q(
        "ml_beg_6",
        "AI/ML Engineer",
        "Beginner",
        "What loss functions do we use for regression versus multi-class classification, and why does cross-entropy work well for probabilities?",
        ["loss function", "cross-entropy", "mse", "mae", "softmax", "probability"],
        [
            ("MSE or MAE for continuous values", ["mse", "mae", "regression", "continuous", "error"]),
            ("Cross-entropy for classification", ["cross-entropy", "softmax", "log loss", "classification"]),
            ("Strong gradient on confident errors", ["confident", "probability", "gradient", "penalty"]),
        ],
        "Contrast MSE/MAE for continuous regression targets with cross-entropy over softmax probabilities, which strongly penalizes confident wrong predictions.",
    ),
    _q(
        "ml_int_4",
        "AI/ML Engineer",
        "Intermediate",
        "How does tokenization work in Large Language Models, and why do token limits affect both context window cost and reasoning?",
        ["tokenization", "bpe", "subword", "context window", "llm", "cost"],
        [
            ("Subword BPE splitting vs whole words", ["subword", "bpe", "vocabulary", "rare word", "split"]),
            ("Context window quadratic/memory budget", ["context window", "kv cache", "memory", "truncate"]),
            ("Latency and API cost per token", ["latency", "cost", "pricing", "prompt length"]),
        ],
        "Explain BPE subword tokenization balancing vocabulary size with unknown words, and how context length increases KV-cache memory, latency, and cost.",
    ),
    _q(
        "ml_int_5",
        "AI/ML Engineer",
        "Intermediate",
        "When building an AI assistant with external tools, how does function calling work and how do you guard against invalid outputs?",
        ["function calling", "tool use", "json schema", "llm", "guardrail", "validation"],
        [
            ("Structured tool schemas in prompts", ["schema", "json", "arguments", "tool"]),
            ("Strict validation and allowlisting", ["validate", "pydantic", "allowlist", "sanitize"]),
            ("Retries, sandboxing, and timeouts", ["retry", "sandbox", "timeout", "fallback"]),
        ],
        "Describe exposing typed tool schemas to the model, validating returned JSON strictly before execution, enforcing permission scopes, and handling malformed tool calls.",
    ),
    _q(
        "ml_adv_4",
        "AI/ML Engineer",
        "Advanced",
        "How can you mitigate prompt injection and hallucination risks in a customer-facing Retrieval-Augmented Generation system?",
        ["prompt injection", "hallucination", "rag", "grounding", "guardrail", "citation"],
        [
            ("Untrusted context isolation from instructions", ["prompt injection", "untrusted", "system prompt", "delimit"]),
            ("Grounded citations and abstain behavior", ["citation", "source", "grounded", "abstain", "unknown"]),
            ("Output filters and access controls", ["acl", "permission", "filter", "eval"]),
        ],
        "Cover separating untrusted retrieved text from system instructions, enforcing document-level ACLs, requiring grounded citations, and letting the model say it does not know.",
    ),
    _q(
        "ml_adv_5",
        "AI/ML Engineer",
        "Advanced",
        "What is vector search indexing, such as HNSW or IVF, and why is exact brute-force similarity too slow at millions of embeddings?",
        ["vector search", "hnsw", "ann", "embedding", "cosine", "latency"],
        [
            ("Brute force scales linearly O(N*d)", ["brute force", "linear", "million", "slow"]),
            ("Approximate nearest neighbor graphs", ["ann", "hnsw", "graph", "ivf", "cluster"]),
            ("Recall vs latency and memory trade-off", ["recall", "latency", "memory", "quantization"]),
        ],
        "Explain why exact scans fail at scale and how ANN indexes like HNSW and IVF trade tiny amounts of recall for millisecond search, tuned alongside memory and quantization.",
    ),
    # --- Cloud Engineer (+6) ---
    _q(
        "cloud_beg_5",
        "Cloud Engineer",
        "Beginner",
        "What roles do DNS and a Content Delivery Network, or CDN, play when a user loads a cloud-hosted application?",
        ["dns", "cdn", "edge", "cache", "latency", "ip address"],
        [
            ("DNS resolves domain names to IPs", ["dns", "domain", "ip", "resolve", "record"]),
            ("CDN serves assets from edge locations", ["cdn", "edge", "cache", "static", "closer"]),
            ("Lower latency and origin protection", ["latency", "origin", "bandwidth", "ddos"]),
        ],
        "Explain that DNS translates readable domain names to server IP addresses while a CDN caches content at nearby edge nodes to cut latency and protect the origin.",
    ),
    _q(
        "cloud_beg_6",
        "Cloud Engineer",
        "Beginner",
        "In cloud security, what is the difference between IAM users, roles, and policies, and why are IAM roles preferred on servers?",
        ["iam", "role", "policy", "temporary credentials", "least privilege", "cloud"],
        [
            ("Policies define permissions JSON", ["policy", "permission", "allow", "deny", "least privilege"]),
            ("IAM roles issue temporary tokens", ["role", "temporary", "token", "rotate", "assume"]),
            ("Avoiding hardcoded static access keys", ["static key", "hardcode", "secret", "leak"]),
        ],
        "Explain policies as permission documents, IAM users as permanent identities, and IAM roles as temporary auto-rotated credentials attached to compute without storing static keys.",
    ),
    _q(
        "cloud_int_4",
        "Cloud Engineer",
        "Intermediate",
        "What are the main benefits and drawbacks of serverless functions like AWS Lambda compared with running containers?",
        ["serverless", "lambda", "container", "cold start", "scaling", "stateless"],
        [
            ("Pay-per-use and zero server management", ["pay per use", "idle", "auto-scale", "no server"]),
            ("Cold starts and timeout/memory caps", ["cold start", "timeout", "limit", "stateless"]),
            ("When containers suit steady workloads", ["steady", "long-running", "container", "predictable"]),
        ],
        "Compare serverless's automatic scaling and zero idle cost with cold-start latency and runtime limits, noting containers are better for steady or long-running jobs.",
    ),
    _q(
        "cloud_int_5",
        "Cloud Engineer",
        "Intermediate",
        "How does Auto Scaling decide when to add or remove cloud servers, and what can go wrong if cooldown settings are misconfigured?",
        ["auto scaling", "cpu", "cooldown", "scale out", "oscillation", "health check"],
        [
            ("Target tracking on metrics", ["metric", "cpu", "queue", "latency", "threshold"]),
            ("Cooldown period prevents thrashing", ["cooldown", "oscillate", "thrashing", "wait"]),
            ("Graceful draining and health checks", ["drain", "health check", "warmup", "terminate"]),
        ],
        "Explain scaling on CPU or queue depth metrics, using cooldowns and warmup periods to avoid rapid scale-out/scale-in thrashing, and draining active connections gracefully.",
    ),
    _q(
        "cloud_adv_4",
        "Cloud Engineer",
        "Advanced",
        "How do you handle secrets management and key rotation cleanly across multiple microservices and Kubernetes clusters?",
        ["secrets manager", "kms", "rotation", "kubernetes", "encryption", "audit"],
        [
            ("Centralized encrypted secret store", ["secrets manager", "vault", "kms", "encrypt"]),
            ("Dynamic or automated key rotation", ["rotate", "automatic", "short-lived", "lease"]),
            ("RBAC access, audit logs, no Git secrets", ["audit", "rbac", "env", "git", "mount"]),
        ],
        "Discuss storing secrets in Vault or cloud Secrets Manager backed by KMS, mounting via CSI/IAM roles without Git commits, rotating keys automatically, and auditing access.",
    ),
    _q(
        "cloud_adv_5",
        "Cloud Engineer",
        "Advanced",
        "When designing a multi-tier cloud platform, how do you prepare for noisy neighbors, zone failures, and chaos testing?",
        ["availability zone", "chaos engineering", "resilience", "quota", "failover", "blast radius"],
        [
            ("Multi-AZ spread and resource quotas", ["multi-az", "zone", "quota", "limit", "isolation"]),
            ("Limiting blast radius per tenant", ["blast radius", "cell", "throttle", "isolate"]),
            ("Controlled chaos experiments in staging", ["chaos", "fault injection", "game day", "verify"]),
        ],
        "Describe deploying across availability zones, bounding tenant resource quotas to limit blast radius, and verifying failover behavior with controlled fault injection.",
    ),
    # --- Cybersecurity Engineer (+6) ---
    _q(
        "sec_beg_5",
        "Cybersecurity Engineer",
        "Beginner",
        "What is phishing or social engineering, and what practical technical controls reduce the risk of stolen employee credentials?",
        ["phishing", "social engineering", "mfa", "fido2", "dmarc", "credential"],
        [
            ("Manipulating human trust for access", ["phishing", "human", "deceive", "fake", "link"]),
            ("Phishing-resistant MFA and SSO", ["mfa", "fido2", "passkey", "hardware key", "sso"]),
            ("Email filtering and least privilege", ["dmarc", "spf", "dkim", "awareness", "least privilege"]),
        ],
        "Define social engineering and explain defending with phishing-resistant MFA such as FIDO2 passkeys, SPF/DKIM/DMARC email checks, and least-privilege accounts.",
    ),
    _q(
        "sec_beg_6",
        "Cybersecurity Engineer",
        "Beginner",
        "How do firewalls, VPNs, and Intrusion Detection Systems differ in how they protect an organization's network?",
        ["firewall", "vpn", "ids", "ips", "traffic", "packet"],
        [
            ("Firewall filters allowed ports and IPs", ["firewall", "rule", "port", "block", "allow"]),
            ("VPN encrypts remote traffic tunnels", ["vpn", "encrypt", "tunnel", "remote"]),
            ("IDS monitors alerts vs IPS blocks", ["ids", "ips", "detect", "alert", "signature"]),
        ],
        "Contrast firewalls filtering traffic by rules, VPNs encrypting remote tunnels, and IDS/IPS inspecting packet patterns to alert on or block suspicious activity.",
    ),
    _q(
        "sec_int_4",
        "Cybersecurity Engineer",
        "Intermediate",
        "What is the difference between Cross-Site Scripting and Cross-Site Request Forgery, and how do teams prevent each attack?",
        ["xss", "csrf", "cookie", "escape", "samesite", "token"],
        [
            ("XSS injects untrusted browser script", ["xss", "script", "escape", "encode", "csp"]),
            ("CSRF tricks authenticated requests", ["csrf", "forged", "cookie", "cross-origin"]),
            ("Output encoding vs CSRF tokens/SameSite", ["csrf token", "samesite", "httponly", "sanitize"]),
        ],
        "Contrast XSS executing malicious JavaScript (stopped via output encoding and CSP) with CSRF forging unintended state-changing requests (stopped via SameSite cookies and CSRF tokens).",
    ),
    _q(
        "sec_int_5",
        "Cybersecurity Engineer",
        "Intermediate",
        "What is Role-Based Access Control compared with Attribute-Based Access Control, and how do you avoid broken access control bugs?",
        ["rbac", "abac", "authorization", "idor", "access control", "server-side"],
        [
            ("RBAC maps permissions to job roles", ["rbac", "role", "admin", "viewer"]),
            ("ABAC uses context attributes", ["abac", "attribute", "department", "owner", "time"]),
            ("Preventing IDOR via server-side checks", ["idor", "ownership", "server-side", "deny by default"]),
        ],
        "Compare role-based RBAC with context-aware ABAC and emphasize enforcing deny-by-default object ownership checks on the server to prevent IDOR flaws.",
    ),
    _q(
        "sec_adv_4",
        "Cybersecurity Engineer",
        "Advanced",
        "How does a SIEM platform collect and correlate security telemetry, and how do you reduce alert fatigue for a security operations team?",
        ["siem", "log", "correlation", "alert fatigue", "soar", "detection"],
        [
            ("Centralized log ingestion and rules", ["siem", "log", "ingest", "correlate", "rule"]),
            ("Tuning false positives and baselining", ["false positive", "tune", "baseline", "threshold"]),
            ("Enrichment and SOAR automation", ["soar", "automate", "triage", "context", "severity"]),
        ],
        "Explain how SIEMs correlate endpoint, cloud, and auth logs, and reduce noise by tuning noisy rules, enriching alerts with context, and automating low-risk triage.",
    ),
    _q(
        "sec_adv_5",
        "Cybersecurity Engineer",
        "Advanced",
        "How do you secure Docker containers and Kubernetes workloads in production to minimize container breakout risks?",
        ["container security", "non-root", "kubernetes", "read-only", "image scan", "capabilities"],
        [
            ("Minimal scanned images without secrets", ["minimal", "distroless", "scan", "cve", "trivy"]),
            ("Non-root user and dropped capabilities", ["non-root", "capabilities", "privileged", "read-only"]),
            ("Network policies and pod isolation", ["network policy", "seccomp", "namespace", "admission"]),
        ],
        "Describe using minimal scanned base images, running containers as non-root with read-only filesystems and dropped Linux capabilities, and enforcing Kubernetes network policies.",
    ),
    # --- Database Administrator (+6) ---
    _q(
        "dba_beg_5",
        "Database Administrator",
        "Beginner",
        "What does ON DELETE CASCADE or RESTRICT do on a foreign key constraint, and why should cascades be used carefully?",
        ["foreign key", "cascade", "restrict", "referential integrity", "delete", "orphan"],
        [
            ("Foreign key preserves parent-child links", ["foreign key", "orphan", "integrity", "reference"]),
            ("CASCADE deletes children automatically", ["cascade", "automatic", "child", "delete"]),
            ("RESTRICT blocks unsafe accidental wipes", ["restrict", "block", "accidental", "data loss"]),
        ],
        "Explain that RESTRICT blocks deleting referenced parents, whereas CASCADE automatically deletes dependent child rows which can silently wipe large amounts of data if misused.",
    ),
    _q(
        "dba_beg_6",
        "Database Administrator",
        "Beginner",
        "What is the difference between SQL DELETE, TRUNCATE, and DROP commands in terms of data, structure, and rollback?",
        ["delete", "truncate", "drop", "rollback", "transaction", "table"],
        [
            ("DELETE removes filtered rows logged", ["delete", "where", "row", "rollback", "logged"]),
            ("TRUNCATE clears all rows quickly", ["truncate", "all rows", "reset", "fast", "ddl"]),
            ("DROP deletes entire table structure", ["drop", "schema", "structure", "gone"]),
        ],
        "Contrast row-by-row transactional DELETE (supports WHERE and rollback), fast table-clearing TRUNCATE, and DROP which removes both rows and table definition.",
    ),
    _q(
        "dba_int_4",
        "Database Administrator",
        "Intermediate",
        "How does a regular SQL View differ from a Materialized View, and what happens if a materialized view goes stale?",
        ["view", "materialized view", "cache", "refresh", "stale", "query"],
        [
            ("Standard view is a saved query", ["view", "virtual", "saved query", "live"]),
            ("Materialized view stores computed rows", ["materialized", "disk", "precomputed", "fast"]),
            ("Refresh schedules and staleness trade-off", ["refresh", "stale", "concurrently", "lag"]),
        ],
        "Explain that standard views re-run their query every time while materialized views cache precomputed results on disk for fast reads at the cost of periodic refreshes.",
    ),
    _q(
        "dba_int_5",
        "Database Administrator",
        "Intermediate",
        "What is database connection pooling, and what problems happen when hundreds of app servers open direct database connections?",
        ["connection pool", "pgbouncer", "memory", "context switch", "concurrency", "latency"],
        [
            ("Cost of creating direct DB processes", ["handshake", "memory", "cpu", "context switch"]),
            ("Pooling multiplexes active requests", ["pool", "reuse", "pgbouncer", "queue", "limit"]),
            ("Preventing max_connections exhaustion", ["max_connections", "exhaust", "timeout"]),
        ],
        "Describe how per-connection memory and CPU context switching degrade databases under load, and how pools like PgBouncer reuse a bounded number of active database connections.",
    ),
    _q(
        "dba_adv_4",
        "Database Administrator",
        "Advanced",
        "When read traffic overwhelms a primary database, how do read replicas help, and how do you handle replication lag bugs?",
        ["read replica", "replication lag", "consistency", "stale read", "primary", "failover"],
        [
            ("Offloading read queries from primary", ["read replica", "offload", "scale read", "async"]),
            ("Stale reads right after writes", ["replication lag", "stale", "read after write", "delay"]),
            ("Routing critical reads back to primary", ["sticky", "primary", "token", "lsn", "consistent"]),
        ],
        "Explain offloading read-heavy traffic to asynchronous replicas while preventing read-your-own-writes bugs by routing fresh post-write reads to the primary or waiting on LSN.",
    ),
    _q(
        "dba_adv_5",
        "Database Administrator",
        "Advanced",
        "What is database table partitioning, and when does range or hash partitioning make maintenance and queries faster than one huge table?",
        ["partitioning", "range", "hash", "partition pruning", "retention", "index"],
        [
            ("Splitting large table into smaller chunks", ["partition", "range", "hash", "chunk", "date"]),
            ("Partition pruning skips unneeded chunks", ["pruning", "scan", "smaller index", "memory"]),
            ("Fast archival by dropping old partitions", ["drop partition", "retention", "vacuum", "archive"]),
        ],
        "Explain splitting billion-row tables by date range or key hash so queries prune irrelevant partitions, indexes fit in RAM, and old partitions can be dropped cleanly.",
    ),
]

QUESTIONS_BY_ID: dict[str, dict[str, Any]] = {q["id"]: q for q in QUESTION_BANK}


def get_question_by_id(question_id: str) -> Optional[dict[str, Any]]:
    """Return question metadata by ID."""
    return QUESTIONS_BY_ID.get(question_id)


_QUESTION_BOILERPLATE = {
    "what", "is", "are", "the", "a", "an", "in", "of", "to", "for", "on", "with",
    "and", "or", "between", "difference", "different", "differ", "compare",
    "comparison", "how", "does", "do", "why", "when", "where", "which", "would",
    "you", "your", "use", "used", "using", "explain", "describe", "tell", "me",
    "about", "please", "give", "one", "example", "examples", "common", "main",
    "best", "better", "instead", "other", "each", "can", "could", "should",
    "might", "work", "works", "working", "mean", "meaning", "called", "python",
    "java", "sql", "cloud", "web", "software", "data", "system", "systems",
    "database", "security", "application", "applications", "model", "models",
}


def _stem_token(word: str) -> str:
    if len(word) <= 4:
        return word
    for suffix in ("ingly", "edly", "ation", "ment", "ness", "ities", "ity", "ing", "ies", "ied", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            if suffix in ("ies", "ied"):
                return word[:-3] + "y"
            if suffix == "es":
                stem = word[:-2]
                if stem.endswith(("s", "x", "z", "sh", "ch")):
                    return stem
                continue
            return word[: -len(suffix)]
    return word


def normalize_question_tokens(text: str) -> set[str]:
    """Extract normalized meaningful topic stems from a question string."""
    raw = re.findall(r"[a-z0-9_+#*]+", (text or "").lower())
    return {
        _stem_token(tok)
        for tok in raw
        if len(tok) >= 2 and tok not in _QUESTION_BOILERPLATE
    }


def are_questions_similar(
    text_a: str,
    text_b: str,
    keywords_a: Optional[list[str]] = None,
    keywords_b: Optional[list[str]] = None,
) -> bool:
    """
    Detect exact duplicates, paraphrases, and reworded questions testing the same narrow topic.
    """
    norm_a = re.sub(r"[^a-z0-9]+", " ", (text_a or "").lower()).strip()
    norm_b = re.sub(r"[^a-z0-9]+", " ", (text_b or "").lower()).strip()
    if not norm_a or not norm_b:
        return False
    if norm_a == norm_b:
        return True

    tokens_a = normalize_question_tokens(text_a)
    tokens_b = normalize_question_tokens(text_b)
    if not tokens_a or not tokens_b:
        return False

    shared = tokens_a & tokens_b
    union_count = len(tokens_a | tokens_b)
    min_count = min(len(tokens_a), len(tokens_b))
    jaccard = len(shared) / max(union_count, 1)
    containment = len(shared) / max(min_count, 1)

    if len(shared) >= 3 and (jaccard >= 0.48 or containment >= 0.68):
        return True
    if len(shared) == 2 and min_count <= 3 and containment >= 0.66 and jaccard >= 0.50:
        return True

    if keywords_a and keywords_b:
        kw_a = {_stem_token(k.lower()) for k in keywords_a if k and k.lower() not in _QUESTION_BOILERPLATE}
        kw_b = {_stem_token(k.lower()) for k in keywords_b if k and k.lower() not in _QUESTION_BOILERPLATE}
        if kw_a and kw_b:
            kw_shared = kw_a & kw_b
            kw_min = min(len(kw_a), len(kw_b))
            if len(kw_shared) >= 3 and len(kw_shared) / max(kw_min, 1) >= 0.70 and len(shared) >= 2:
                return True

    return False


def is_followup_duplicate(followup_text: str, existing_text: str) -> bool:
    """
    Check whether a contextual follow-up repeats or merely rewords an existing question,
    while allowing valid follow-ups that reference the same subject keywords to probe deeper.
    """
    norm_f = re.sub(r"[^a-z0-9]+", " ", (followup_text or "").lower()).strip()
    norm_e = re.sub(r"[^a-z0-9]+", " ", (existing_text or "").lower()).strip()
    if not norm_f or not norm_e:
        return False
    if norm_f == norm_e:
        return True

    tokens_f = normalize_question_tokens(followup_text)
    tokens_e = normalize_question_tokens(existing_text)
    if not tokens_f or not tokens_e:
        return False

    shared = tokens_f & tokens_e
    if not shared:
        return False

    jaccard = len(shared) / max(len(tokens_f | tokens_e), 1)
    containment = len(shared) / max(min(len(tokens_f), len(tokens_e)), 1)
    novel_tokens = tokens_f - tokens_e

    # Same question asked again with mostly the same words
    if jaccard >= 0.55:
        return True

    # Follow-up is essentially a subset / minor rewording adding at most 1 new concept word
    if len(shared) >= 2 and len(novel_tokens) <= 1 and containment >= 0.75:
        return True

    return False


def _parse_skill_tokens(skills: Any) -> set[str]:
    if not skills:
        return set()
    if isinstance(skills, str):
        parts = re.split(r"[,;/|\n]+", skills)
    elif isinstance(skills, (list, tuple, set)):
        parts = [str(s) for s in skills]
    else:
        return set()
    tokens: set[str] = set()
    for p in parts:
        for tok in re.findall(r"[a-z0-9_+#*]+", p.lower()):
            if len(tok) >= 2 and tok not in _QUESTION_BOILERPLATE:
                tokens.add(_stem_token(tok))
    return tokens


def select_questions_for_interview(
    job_role: str,
    difficulty: str,
    num_questions: int,
    exclude_ids: Optional[set[str] | list[str]] = None,
    exclude_texts: Optional[list[str]] = None,
    skills: Any = None,
) -> list[dict[str, Any]]:
    """
    Select unique, non-repeating, role-relevant questions covering diverse topics.

    Prioritizes unseen questions in the requested difficulty, then nearest difficulty
    tiers of the same role, boosts any user-provided skills, and avoids repeating or
    paraphrasing previously asked questions. Falls back to least-recently-asked items
    only if all unseen questions for the role have been exhausted.
    """
    role_questions = [q for q in QUESTION_BANK if q["role"] == job_role]
    if not role_questions:
        return []

    excluded_id_set = {str(qid) for qid in (exclude_ids or [])}
    excluded_text_list = [t for t in (exclude_texts or []) if t]
    skill_tokens = _parse_skill_tokens(skills)

    # Order difficulties nearest-first starting with the chosen tier
    difficulty_order_map = {
        "Beginner": ["Beginner", "Intermediate", "Advanced"],
        "Intermediate": ["Intermediate", "Beginner", "Advanced"],
        "Advanced": ["Advanced", "Intermediate", "Beginner"],
    }
    tier_order = difficulty_order_map.get(difficulty, DIFFICULTY_LEVELS)

    def _recency_rank(question: dict[str, Any]) -> int:
        # Higher rank = asked more recently; -1 = unseen
        if question["id"] in excluded_id_set:
            for idx, txt in enumerate(excluded_text_list):
                if are_questions_similar(question["text"], txt):
                    return idx
            return len(excluded_text_list)
        for idx, txt in enumerate(excluded_text_list):
            if are_questions_similar(question["text"], txt):
                return idx
        return -1

    def _skill_score(question: dict[str, Any]) -> int:
        if not skill_tokens:
            return 0
        q_tokens = normalize_question_tokens(question["text"])
        for kw in question.get("topic_keywords", []):
            q_tokens.update(normalize_question_tokens(kw))
        return len(q_tokens & skill_tokens)

    unseen_pools: list[list[dict[str, Any]]] = []
    seen_candidates: list[tuple[int, int, dict[str, Any]]] = []

    for tier_idx, tier_name in enumerate(tier_order):
        tier_unseen = []
        for q in role_questions:
            if q["difficulty"] != tier_name:
                continue
            rank = _recency_rank(q)
            if rank == -1:
                tier_unseen.append(q)
            else:
                seen_candidates.append((tier_idx, -rank, q))
        random.shuffle(tier_unseen)
        if skill_tokens:
            tier_unseen.sort(key=_skill_score, reverse=True)
        unseen_pools.append(tier_unseen)

    # Least-recently-asked items come first among previously seen fallback candidates
    random.shuffle(seen_candidates)
    seen_candidates.sort(key=lambda item: (item[0], item[1]))

    selected: list[dict[str, Any]] = []
    used_ids: set[str] = set()

    def _can_pick(candidate: dict[str, Any]) -> bool:
        if candidate["id"] in used_ids:
            return False
        for already in selected:
            if are_questions_similar(
                candidate["text"],
                already["text"],
                candidate.get("topic_keywords"),
                already.get("topic_keywords"),
            ):
                return False
        return True

    def _topic_overlap(candidate: dict[str, Any]) -> int:
        cand_kws = {_stem_token(k.lower()) for k in candidate.get("topic_keywords", [])}
        overlap = 0
        for already in selected:
            al_kws = {_stem_token(k.lower()) for k in already.get("topic_keywords", [])}
            overlap += len((cand_kws & al_kws) - _QUESTION_BOILERPLATE)
        return overlap

    # Pick greedily from unseen pools maximizing topic diversity & skill fit
    for pool in unseen_pools:
        while pool and len(selected) < num_questions:
            # Re-rank remaining pool so least-overlapping topics are chosen first
            valid_indices = [i for i, cand in enumerate(pool) if _can_pick(cand)]
            if not valid_indices:
                break
            best_idx = min(
                valid_indices,
                key=lambda i: (_topic_overlap(pool[i]), -_skill_score(pool[i])),
            )
            chosen = pool.pop(best_idx)
            selected.append(chosen)
            used_ids.add(chosen["id"])
        if len(selected) >= num_questions:
            break

    # Last-resort fallback: least-recently-asked items (only if unseen pool was exhausted)
    if len(selected) < num_questions:
        for _, _, cand in seen_candidates:
            if len(selected) >= num_questions:
                break
            if _can_pick(cand):
                selected.append(cand)
                used_ids.add(cand["id"])

    return selected[:num_questions]
