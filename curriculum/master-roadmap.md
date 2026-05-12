# Master Roadmap

This roadmap is intentionally deep. It is meant for advanced conceptual and practical preparation, not surface learning.

## 1. DSA

- asymptotic analysis
- recursion and recurrence relations
- arrays, strings, linked lists
- stacks, queues, deques
- hashing and collision handling
- trees, BST, AVL, red-black trees
- heaps and priority queues
- graphs, traversals, shortest paths, MST
- union-find
- tries and suffix structures
- dynamic programming
- greedy algorithms
- divide and conquer
- backtracking and branch and bound
- bit manipulation
- advanced data structures
- amortized analysis
- randomized algorithms
- approximation and lower bounds

Practical depth:

- implement core structures from scratch
- trace time and space behavior
- compare library use vs custom implementation
- solve problems under constraints and explain tradeoffs

## 2. OOP And Design

- classes, objects, identity, state
- encapsulation, abstraction, inheritance, polymorphism
- composition vs inheritance
- interfaces and contracts
- coupling and cohesion
- SOLID principles
- common code smells
- design patterns
- immutability
- error handling
- testing and testability
- domain modeling
- refactoring

Practical depth:

- refactor poor designs
- explain pattern misuse
- model a real system cleanly

## 3. OS And Linux

- processes and threads
- scheduling
- context switching
- synchronization primitives
- deadlocks and starvation
- memory management
- virtual memory
- paging, segmentation, TLB
- file systems
- I/O and interrupts
- system calls
- signals
- IPC
- sockets
- containers basics
- Linux process tools and `/proc`

Practical depth:

- use Linux commands to inspect CPU, memory, process, file, and network behavior
- write concurrency examples
- debug deadlock and race conditions

## 4. COA

- digital logic basics
- number systems and arithmetic
- instruction set architecture
- CPU datapath and control
- pipelining
- hazards and forwarding
- caches
- memory hierarchy
- bus and I/O
- branch prediction
- parallelism basics

Practical depth:

- trace instruction execution
- analyze cache behavior
- connect performance observations to machine-level behavior

## 5. DBMS And SQL

- relational model
- keys and constraints
- normalization
- transactions
- ACID
- concurrency control
- locking and isolation levels
- recovery
- indexing
- query processing
- query optimization
- joins
- views and triggers
- storage internals
- distributed database basics

Practical depth:

- write complex SQL
- explain query plans
- compare indexing strategies
- debug transaction anomalies

## 6. Computer Networks

- layered models
- framing and error detection
- switching and routing
- IP addressing and subnetting
- ARP, ICMP, DHCP, DNS
- TCP internals
- UDP tradeoffs
- congestion and flow control
- HTTP and HTTPS
- TLS basics
- sockets and network programming
- load balancing and CDN basics

Practical depth:

- inspect packets and connections
- explain failures across layers
- trace request life cycle end to end

## 7. Compiler Design And TOC

- regular languages and finite automata
- CFG and pushdown automata
- parsing
- lexical analysis
- syntax analysis
- semantic analysis
- symbol tables
- intermediate representations
- optimization basics
- code generation
- decidability
- computability
- complexity classes

Practical depth:

- build a toy lexer or parser
- convert regex to automata
- trace parsing and grammar ambiguity

## 8. AI And ML

- problem formulation
- supervised vs unsupervised learning
- linear models
- logistic regression
- loss functions
- gradient descent
- regularization
- decision trees
- ensembles
- SVM basics
- clustering
- dimensionality reduction
- evaluation metrics
- bias variance
- feature engineering
- model debugging

Practical depth:

- train, evaluate, and interpret models
- explain failure modes and metric tradeoffs
- connect business goals to model choice

## 9. Software Engineering

- requirements and ambiguity handling
- modular design
- version control
- testing pyramid
- CI/CD
- logging and observability
- error budgets and reliability
- code review
- refactoring
- technical debt
- documentation
- maintainability

Practical depth:

- design small systems
- write tests
- reason about failure and maintainability

## Later Additions

- deep learning
- neural networks
- distributed systems
- system design
- security
- data engineering

## Order Suggestion

Start with this order:

1. DSA
2. OOP and design
3. OS and Linux
4. DBMS and SQL
5. Computer Networks
6. COA
7. Compiler design and TOC
8. Software engineering
9. AI and ML

This order works because:

- DSA sharpens reasoning
- OOP helps practical coding structure
- OS, DBMS, and Networks build systems understanding
- COA explains machine-level performance
- Compiler and TOC deepen formal understanding
- SWE strengthens production thinking
- AI and ML fit better once foundations are stronger
