"""
generate_dataset.py  (helper script — run once to create the dataset)

Generates the 1000-line Computer Science dataset with intentional:
  1. Exact duplicates
  2. Near-duplicates (slight wording changes)
  3. Semantic equivalents (same meaning, different words)
  4. Related-but-additional-info sentences
  5. Completely different sentences
"""

import os
import random

# Seed for reproducibility
random.seed(42)

# -------------------------------------------------------
# BASE SENTENCES — clean, unique, informative
# -------------------------------------------------------
BASE_SENTENCES = [
    # Computer Basics
    "A computer is an electronic device that processes data.",
    "Computers can store, retrieve, and process data quickly.",
    "The hardware of a computer includes physical components.",
    "Software is a set of instructions that tells the computer what to do.",
    "A computer system consists of hardware and software working together.",
    "Input devices allow users to enter data into a computer.",
    "Output devices display or present processed information to the user.",
    "A keyboard is an input device used to type data into a computer.",
    "A monitor is an output device that displays visual information.",
    "A mouse is a pointing device used to interact with a computer.",

    # CPU
    "The CPU is the central processing unit of a computer.",
    "The CPU performs all arithmetic and logical operations.",
    "A CPU executes instructions stored in memory.",
    "The processor is the brain of a computer system.",
    "Modern CPUs have multiple cores for parallel processing.",
    "CPU clock speed is measured in gigahertz (GHz).",
    "A faster CPU can execute more instructions per second.",
    "The CPU fetches, decodes, and executes instructions in a cycle.",
    "CPU cache is a small, fast memory located inside the processor.",
    "The CPU interacts with RAM to read and write data during execution.",

    # RAM
    "RAM stands for Random Access Memory.",
    "RAM is a type of volatile memory used for temporary data storage.",
    "When a computer is turned off, all data in RAM is lost.",
    "More RAM allows a computer to run more programs simultaneously.",
    "RAM is much faster to access than a hard drive.",
    "The operating system loads programs into RAM before executing them.",
    "RAM stores data that the CPU is currently using.",
    "DDR4 and DDR5 are common types of RAM used in modern computers.",
    "RAM capacity is measured in gigabytes (GB).",

    # ROM
    "ROM stands for Read-Only Memory.",
    "ROM is a type of non-volatile memory.",
    "Data stored in ROM is not lost when the computer is powered off.",
    "The BIOS is stored in ROM on the motherboard.",
    "ROM contains firmware that initializes the computer at startup.",
    "Unlike RAM, ROM cannot be easily modified by the user.",
    "EEPROM is a type of ROM that can be electrically erased and reprogrammed.",

    # Storage
    "A hard disk drive (HDD) uses magnetic platters to store data.",
    "A solid-state drive (SSD) uses flash memory chips for storage.",
    "SSDs are faster than HDDs because they have no moving parts.",
    "Storage devices hold data permanently even without power.",
    "USB drives are portable storage devices that use flash memory.",
    "Cloud storage allows users to store data on remote servers.",
    "Data stored on an HDD is organized in sectors and tracks.",
    "File systems like NTFS and ext4 manage how data is stored on disk.",
    "Backup is the process of copying data to prevent loss.",
    "RAID is a technique that combines multiple drives for redundancy or speed.",

    # Operating Systems
    "An operating system manages computer hardware and software resources.",
    "Windows, Linux, and macOS are popular operating systems.",
    "The OS provides a user interface for interacting with the computer.",
    "Linux is an open-source operating system widely used on servers.",
    "The kernel is the core component of an operating system.",
    "The OS manages memory allocation for running programs.",
    "A process scheduler determines which process runs on the CPU next.",
    "The operating system handles file management and storage.",
    "Device drivers allow the OS to communicate with hardware components.",
    "The OS provides security features to protect user data.",

    # Processes
    "A process is a program that is currently being executed.",
    "Each process has its own memory space allocated by the OS.",
    "The OS can run multiple processes simultaneously using multitasking.",
    "A process can be in running, waiting, or ready state.",
    "Inter-process communication allows processes to exchange data.",
    "A zombie process is one that has finished but still has an entry in the process table.",
    "Process scheduling algorithms include FIFO, round-robin, and priority scheduling.",

    # Threads
    "A thread is the smallest unit of execution within a process.",
    "Multiple threads can exist within a single process.",
    "Threads share the memory space of their parent process.",
    "Multithreading allows a program to perform multiple tasks at once.",
    "A deadlock occurs when two threads wait indefinitely for each other.",
    "Thread synchronization prevents race conditions in shared data.",
    "Context switching is the process of saving and restoring thread state.",

    # Files
    "A file is a collection of data stored on a storage device.",
    "Files are organized in directories (also called folders).",
    "A file extension indicates the type of data the file contains.",
    "Text files contain plain, human-readable characters.",
    "Binary files store data in a format not meant to be read as text.",
    "File permissions control who can read, write, or execute a file.",
    "A path specifies the location of a file in the file system.",

    # Networks
    "A network is a group of computers connected to share resources.",
    "A LAN (Local Area Network) connects computers in a small area.",
    "A WAN (Wide Area Network) spans large geographic areas.",
    "The Internet is a global network of interconnected computers.",
    "Routers direct data packets between different networks.",
    "Switches connect devices within a local network.",
    "Network bandwidth is the maximum data transfer rate of a connection.",
    "A firewall monitors and controls incoming and outgoing network traffic.",
    "A MAC address is a unique hardware identifier for a network interface.",
    "Ethernet is a common wired networking technology.",

    # Internet
    "The World Wide Web is a collection of web pages accessible via the Internet.",
    "A web browser retrieves and displays web pages.",
    "URLs (Uniform Resource Locators) identify the address of web resources.",
    "The Internet uses the TCP/IP protocol suite for communication.",
    "Email is a method of exchanging messages over the Internet.",
    "Streaming services deliver audio and video content over the Internet.",
    "Social media platforms allow users to connect and share content online.",

    # HTTP/HTTPS
    "HTTP stands for HyperText Transfer Protocol.",
    "HTTP is used to transfer web pages from server to client.",
    "HTTPS is the secure version of HTTP.",
    "HTTPS encrypts communication using SSL/TLS.",
    "A web server listens for HTTP requests and sends responses.",
    "HTTP uses methods like GET, POST, PUT, and DELETE.",
    "A GET request retrieves data from a server.",
    "A POST request sends data to a server.",
    "HTTP status codes indicate the result of a request.",
    "Status code 200 means the request was successful.",
    "Status code 404 means the requested resource was not found.",
    "Status code 500 indicates a server error.",

    # IP Addresses
    "An IP address is a unique identifier for a device on a network.",
    "IPv4 addresses are 32-bit numbers written in dotted decimal notation.",
    "IPv6 addresses are 128-bit numbers designed to replace IPv4.",
    "A private IP address is used within a local network.",
    "A public IP address is visible on the Internet.",
    "DHCP automatically assigns IP addresses to devices on a network.",
    "NAT (Network Address Translation) maps private IPs to a public IP.",

    # DNS
    "DNS stands for Domain Name System.",
    "DNS translates domain names into IP addresses.",
    "When you type a URL, DNS resolves it to an IP address.",
    "A DNS server stores records that map domain names to IPs.",
    "DNS caching speeds up web browsing by storing recent lookups.",
    "The root DNS servers are at the top of the DNS hierarchy.",
    "A domain name like www.example.com is called a fully qualified domain name.",

    # Databases
    "A database is an organized collection of structured data.",
    "A DBMS (Database Management System) manages databases.",
    "Relational databases organize data into tables with rows and columns.",
    "A table in a database is also called a relation.",
    "Primary keys uniquely identify each row in a table.",
    "Foreign keys link rows in one table to rows in another table.",
    "Indexes speed up database queries by organizing data for fast lookup.",
    "A query is a request for data from a database.",
    "Transactions ensure that database operations are atomic and consistent.",
    "ACID properties stand for Atomicity, Consistency, Isolation, Durability.",

    # SQL
    "SQL stands for Structured Query Language.",
    "SQL is used to interact with relational databases.",
    "The SELECT statement retrieves data from a database.",
    "The INSERT statement adds new rows to a table.",
    "The UPDATE statement modifies existing rows in a table.",
    "The DELETE statement removes rows from a table.",
    "JOIN combines rows from two or more tables based on a related column.",
    "WHERE filters rows based on a condition.",
    "GROUP BY groups rows sharing a property for aggregate functions.",
    "ORDER BY sorts query results in ascending or descending order.",

    # NoSQL
    "NoSQL databases are non-relational databases.",
    "NoSQL databases are designed for flexibility and scalability.",
    "MongoDB is a popular document-oriented NoSQL database.",
    "Redis is an in-memory key-value store used for caching.",
    "Cassandra is a wide-column NoSQL database for large-scale data.",
    "NoSQL databases can handle unstructured or semi-structured data.",
    "CAP theorem states that distributed systems can guarantee only two of: Consistency, Availability, Partition tolerance.",

    # Programming Languages
    "A programming language is a formal language for writing instructions.",
    "Python is a high-level, interpreted programming language.",
    "Java is a compiled, object-oriented programming language.",
    "C is a low-level language close to hardware operations.",
    "C++ extends C with object-oriented features.",
    "JavaScript is widely used for web development.",
    "Rust is a systems programming language focused on memory safety.",
    "Go is a language developed by Google for efficient concurrent programming.",
    "TypeScript adds static typing to JavaScript.",
    "Ruby is known for its clean syntax and is used in web development.",

    # Variables
    "A variable is a named storage location in memory.",
    "Variables store values that can change during program execution.",
    "Each variable has a data type that defines what kind of data it holds.",
    "An integer variable stores whole numbers.",
    "A string variable stores a sequence of characters.",
    "A boolean variable stores either true or false.",
    "Variable scope determines where in code a variable is accessible.",
    "Local variables are accessible only within the function they are defined in.",
    "Global variables are accessible throughout the entire program.",

    # Functions
    "A function is a reusable block of code that performs a specific task.",
    "Functions take inputs called parameters and return outputs.",
    "Calling a function executes the code inside it.",
    "A function that calls itself is called a recursive function.",
    "Pure functions always return the same output for the same input.",
    "A return statement sends a value back from a function to the caller.",
    "Functions help organize code into logical, manageable units.",
    "Default parameters allow functions to be called without some arguments.",

    # Classes and OOP
    "A class is a blueprint for creating objects.",
    "An object is an instance of a class.",
    "OOP stands for Object-Oriented Programming.",
    "Encapsulation bundles data and methods together in a class.",
    "Inheritance allows a class to inherit properties from another class.",
    "Polymorphism allows different objects to respond differently to the same method.",
    "Abstraction hides complex implementation details from the user.",
    "A constructor is a special method that initializes an object.",
    "A destructor is a method called when an object is destroyed.",
    "Access modifiers like public, private, and protected control visibility.",

    # Algorithms
    "An algorithm is a step-by-step procedure for solving a problem.",
    "Algorithms must be correct, efficient, and unambiguous.",
    "Time complexity measures how an algorithm's runtime grows with input size.",
    "Space complexity measures how much memory an algorithm uses.",
    "Big O notation describes the worst-case complexity of an algorithm.",
    "O(1) means constant time — the algorithm takes the same time regardless of input size.",
    "O(n) means linear time — runtime grows proportionally with input size.",
    "O(n²) means quadratic time — runtime grows with the square of input size.",
    "O(log n) means logarithmic time — common in binary search.",
    "Divide and conquer breaks a problem into smaller subproblems.",

    # Data Structures
    "A data structure is a way of organizing data for efficient use.",
    "Choosing the right data structure can greatly improve performance.",
    "Arrays, linked lists, stacks, queues, trees, and graphs are common data structures.",

    # Arrays
    "An array is a collection of elements stored at contiguous memory locations.",
    "Array elements are accessed using their index, starting at 0.",
    "Arrays have a fixed size in most languages.",
    "Dynamic arrays can grow in size as elements are added.",
    "Accessing an array element by index takes O(1) time.",
    "Inserting an element in the middle of an array takes O(n) time.",

    # Linked Lists
    "A linked list is a sequence of nodes where each node points to the next.",
    "Each node in a linked list contains data and a pointer to the next node.",
    "Linked lists allow efficient insertion and deletion at any position.",
    "A singly linked list has nodes that point only to the next node.",
    "A doubly linked list has nodes that point to both the next and previous nodes.",
    "Traversing a linked list from the beginning takes O(n) time.",

    # Stacks
    "A stack is a LIFO (Last In, First Out) data structure.",
    "Elements are pushed onto and popped from the top of a stack.",
    "Stacks are used for function call management and expression evaluation.",
    "A stack overflow occurs when too many items are pushed onto the stack.",
    "The call stack keeps track of function calls during program execution.",

    # Queues
    "A queue is a FIFO (First In, First Out) data structure.",
    "Elements are added to the rear and removed from the front of a queue.",
    "Queues are used in scheduling and breadth-first search algorithms.",
    "A priority queue processes elements based on their priority, not arrival order.",
    "A double-ended queue (deque) allows insertion and removal from both ends.",

    # Trees
    "A tree is a hierarchical data structure with a root and subtrees.",
    "Each node in a tree has at most one parent.",
    "A binary tree is a tree where each node has at most two children.",
    "A binary search tree keeps elements sorted for fast lookup.",
    "In-order traversal of a BST gives elements in sorted order.",
    "A balanced tree has height O(log n), ensuring efficient operations.",
    "AVL trees and Red-Black trees are self-balancing binary search trees.",
    "A heap is a tree-based structure used to implement priority queues.",

    # Graphs
    "A graph consists of vertices (nodes) and edges (connections).",
    "A directed graph has edges with a defined direction.",
    "An undirected graph has edges without a direction.",
    "A weighted graph assigns a weight or cost to each edge.",
    "Depth-first search (DFS) explores as far as possible before backtracking.",
    "Breadth-first search (BFS) explores neighbors level by level.",
    "Dijkstra's algorithm finds the shortest path in a weighted graph.",
    "A cycle in a graph is a path that starts and ends at the same vertex.",
    "An acyclic graph has no cycles.",

    # Sorting
    "Sorting arranges elements in a specific order.",
    "Bubble sort repeatedly swaps adjacent elements if they are in the wrong order.",
    "Selection sort finds the minimum element and places it in the correct position.",
    "Insertion sort builds a sorted array one element at a time.",
    "Merge sort divides the array, sorts halves, and merges them.",
    "Quick sort picks a pivot and partitions elements around it.",
    "Heap sort uses a heap data structure to sort elements.",
    "Merge sort and heap sort both have O(n log n) time complexity.",
    "Bubble sort has O(n²) time complexity and is inefficient for large datasets.",

    # Searching
    "Linear search checks each element one by one until the target is found.",
    "Binary search divides the sorted array in half at each step.",
    "Binary search requires the array to be sorted.",
    "Linear search has O(n) time complexity.",
    "Binary search has O(log n) time complexity.",
    "Hashing allows O(1) average-time search using a hash table.",
    "A hash table stores key-value pairs using a hash function.",
    "Hash collisions occur when two keys map to the same hash value.",

    # Git
    "Git is a distributed version control system.",
    "Git tracks changes in source code during software development.",
    "A repository (repo) is a storage location for a project's files and history.",
    "A commit records a snapshot of changes to the repository.",
    "Branching allows developers to work on features independently.",
    "Merging combines changes from different branches.",
    "A pull request is a request to merge changes into the main branch.",
    "Git clone downloads a copy of a repository to your local machine.",
    "Git push uploads local commits to a remote repository.",
    "Git pull downloads and integrates remote changes into your local branch.",

    # APIs
    "An API (Application Programming Interface) defines how software components interact.",
    "APIs allow different applications to communicate with each other.",
    "A REST API uses HTTP methods to perform CRUD operations.",
    "CRUD stands for Create, Read, Update, Delete.",
    "An API endpoint is a URL that accepts API requests.",
    "JSON is a common format for data exchange in APIs.",
    "API authentication ensures only authorized users can access the API.",
    "Rate limiting controls how many API requests a client can make.",

    # Web Development
    "Web development involves building websites and web applications.",
    "Frontend development focuses on what users see in the browser.",
    "Backend development manages the server, database, and application logic.",
    "HTML provides the structure of a web page.",
    "CSS styles the appearance of HTML elements.",
    "JavaScript adds interactivity to web pages.",
    "Responsive design ensures websites work on different screen sizes.",
    "A framework provides pre-written code to speed up development.",
    "React is a popular JavaScript library for building user interfaces.",
    "Node.js allows JavaScript to run on the server side.",

    # Servers
    "A server is a computer that provides services to other computers.",
    "A web server responds to HTTP requests from clients.",
    "Apache and Nginx are popular web server software.",
    "A database server manages and provides access to a database.",
    "Client-server architecture separates the client (user) from the server.",
    "A load balancer distributes incoming traffic across multiple servers.",
    "Containerization packages an application and its dependencies together.",
    "Docker is a popular containerization platform.",
    "Kubernetes orchestrates containers across a cluster of machines.",

    # Cloud Computing
    "Cloud computing delivers computing services over the Internet.",
    "IaaS (Infrastructure as a Service) provides virtualized computing resources.",
    "PaaS (Platform as a Service) provides a platform for building applications.",
    "SaaS (Software as a Service) delivers software applications over the Internet.",
    "AWS, Google Cloud, and Microsoft Azure are major cloud providers.",
    "Scalability allows cloud systems to handle increasing demand.",
    "Pay-as-you-go pricing means you pay only for resources you use.",
    "Cloud storage allows data to be accessed from anywhere.",

    # Cybersecurity
    "Cybersecurity protects computer systems from digital attacks.",
    "Encryption converts data into a coded format to prevent unauthorized access.",
    "A firewall blocks unauthorized access to a network.",
    "Phishing is an attack that tricks users into revealing sensitive information.",
    "A password manager stores and generates strong passwords.",
    "Two-factor authentication adds an extra layer of security.",
    "A vulnerability is a weakness in a system that can be exploited.",
    "A patch is an update that fixes a security vulnerability.",
    "Malware is malicious software designed to harm a computer.",
    "A VPN (Virtual Private Network) encrypts internet traffic for privacy.",

    # AI Basics
    "Artificial Intelligence (AI) is the simulation of human intelligence by machines.",
    "AI systems can learn, reason, and solve problems.",
    "Machine learning is a subset of AI that enables systems to learn from data.",
    "Deep learning uses neural networks with many layers.",
    "A neural network is inspired by the structure of the human brain.",
    "Natural language processing (NLP) enables computers to understand human language.",
    "Computer vision allows machines to interpret visual information.",
    "AI is used in recommendation systems, healthcare, and autonomous vehicles.",

    # Machine Learning
    "Machine learning (ML) allows computers to learn without being explicitly programmed.",
    "Supervised learning trains models using labeled data.",
    "Unsupervised learning finds patterns in unlabeled data.",
    "Reinforcement learning trains agents by rewarding correct actions.",
    "A training dataset is used to teach a machine learning model.",
    "A test dataset evaluates how well a model performs on new data.",
    "Overfitting occurs when a model learns the training data too well.",
    "Underfitting occurs when a model is too simple to capture the data patterns.",
    "Accuracy measures the percentage of correct predictions made by a model.",
    "A model is an algorithm trained on data to make predictions.",
]

# -------------------------------------------------------
# INTENTIONAL REDUNDANCIES (exact + near + semantic)
# -------------------------------------------------------

EXACT_DUPLICATES = [
    # These are exact copies of sentences already in BASE_SENTENCES
    "The CPU is the central processing unit of a computer.",
    "RAM stands for Random Access Memory.",
    "Python is a high-level, interpreted programming language.",
    "An array is a collection of elements stored at contiguous memory locations.",
    "Git is a distributed version control system.",
    "A function is a reusable block of code that performs a specific task.",
    "SQL stands for Structured Query Language.",
    "A database is an organized collection of structured data.",
    "HTTP stands for HyperText Transfer Protocol.",
    "A stack is a LIFO (Last In, First Out) data structure.",
    "DNS stands for Domain Name System.",
    "An IP address is a unique identifier for a device on a network.",
    "OOP stands for Object-Oriented Programming.",
    "A tree is a hierarchical data structure with a root and subtrees.",
    "Sorting arranges elements in a specific order.",
    "A class is a blueprint for creating objects.",
    "Cloud computing delivers computing services over the Internet.",
    "Cybersecurity protects computer systems from digital attacks.",
    "Machine learning (ML) allows computers to learn without being explicitly programmed.",
    "A variable is a named storage location in memory.",
    "An operating system manages computer hardware and software resources.",
    "A process is a program that is currently being executed.",
    "A thread is the smallest unit of execution within a process.",
    "An algorithm is a step-by-step procedure for solving a problem.",
    "A graph consists of vertices (nodes) and edges (connections).",
    "Binary search divides the sorted array in half at each step.",
    "Encryption converts data into a coded format to prevent unauthorized access.",
    "Artificial Intelligence (AI) is the simulation of human intelligence by machines.",
    "A queue is a FIFO (First In, First Out) data structure.",
    "A linked list is a sequence of nodes where each node points to the next.",
]

NEAR_DUPLICATES = [
    # Slight wording changes — same meaning
    "CPU stands for Central Processing Unit.",
    "RAM is short for Random Access Memory.",
    "Python is a high-level interpreted programming language.",
    "An array stores elements at contiguous memory locations.",
    "Git is a distributed version control tool.",
    "A function is a block of reusable code that performs a task.",
    "SQL is the Structured Query Language.",
    "A database is an organized collection of data.",
    "HTTP is the HyperText Transfer Protocol.",
    "A stack follows the Last In, First Out principle.",
    "DNS is the Domain Name System.",
    "An IP address uniquely identifies a device on a network.",
    "OOP is Object-Oriented Programming.",
    "A tree is a hierarchical structure with a root and branches.",
    "Sorting puts elements in a defined order.",
    "A class serves as a blueprint for creating objects in OOP.",
    "Cloud computing provides computing services through the Internet.",
    "Cybersecurity is the practice of protecting systems from digital attacks.",
    "Machine learning allows computers to improve by learning from data.",
    "A variable holds a value in memory during program execution.",
    "The operating system manages hardware and software on a computer.",
    "A process is an executing instance of a program.",
    "A thread is the smallest sequence of instructions managed by the OS.",
    "An algorithm is a defined set of steps to solve a computational problem.",
    "A graph is made up of vertices connected by edges.",
    "Binary search repeatedly halves the search space to find a target.",
    "Encryption scrambles data so only authorized users can read it.",
    "AI is the ability of machines to simulate human intelligence.",
    "A queue is a FIFO data structure used in scheduling.",
    "A linked list stores data in nodes connected by pointers.",
]

SEMANTIC_EQUIVALENTS = [
    # Same meaning, completely different wording
    "The processor is responsible for performing computations in a computer.",
    "Temporary memory that loses its contents when power is removed is called RAM.",
    "Python is an easy-to-learn, high-level language popular with beginners.",
    "In arrays, every element is stored right next to each other in memory.",
    "Git helps teams track and manage changes to their code over time.",
    "A procedure or subroutine that can be reused across a program is called a function.",
    "The language used to query relational databases is SQL.",
    "Organized collections of information that can be queried are called databases.",
    "The protocol that powers data exchange on the web is called HTTP.",
    "In a stack, the last element added is the first one removed.",
    "DNS allows humans to use memorable names instead of numeric IP addresses.",
    "Every device connected to a network is assigned a unique IP address.",
    "Object-Oriented Programming structures code around objects that contain data and behavior.",
    "Trees organize data in a parent-child hierarchy, useful for representing hierarchical data.",
    "Arranging data items in order from smallest to largest or vice versa is called sorting.",
    "In OOP, a class is a template from which individual objects are created.",
    "The delivery of IT resources over the internet on demand is called cloud computing.",
    "Protecting digital systems from theft, damage, and unauthorized access is cybersecurity.",
    "The branch of AI where computers improve through experience is called machine learning.",
    "Named containers for storing values in a computer program are called variables.",
]

ADDITIONAL_INFO_SENTENCES = [
    # Similar to base sentences but contain extra, valuable information
    "The CPU, or Central Processing Unit, performs all arithmetic, logical, and control operations required by a computer program.",
    "RAM, or Random Access Memory, is a volatile form of memory that temporarily stores data currently in use, allowing fast access by the CPU.",
    "Python is a high-level, interpreted programming language known for its simple syntax, strong community, and wide use in data science and AI.",
    "An array is a fundamental data structure that stores elements in contiguous memory, allowing O(1) access by index and O(n) insertion.",
    "Git is a distributed version control system that tracks source code changes, enables collaboration, and allows reverting to any previous state.",
    "A function is a reusable block of code that accepts parameters, performs a task, and optionally returns a result to the caller.",
    "SQL, or Structured Query Language, is a standardized language used to create, read, update, and delete data in relational databases.",
    "A database is an organized collection of structured data managed by a DBMS, supporting efficient storage, retrieval, and manipulation.",
    "HTTP, or HyperText Transfer Protocol, is an application-layer protocol for transmitting hypermedia documents on the web.",
    "A stack is a LIFO data structure where elements are pushed and popped from the top, commonly used for recursion and parsing.",
    "DNS, or Domain Name System, is a hierarchical naming system that translates human-readable domain names into machine-readable IP addresses.",
    "An IP address is a numerical label assigned to each device on a network, used for identification and routing of network traffic.",
    "OOP, or Object-Oriented Programming, is a paradigm that organizes software design around data (objects) rather than functions.",
    "A binary tree is a hierarchical data structure where each node has at most two children, used in search, sorting, and expression parsing.",
    "Sorting algorithms like merge sort and quicksort organize data into a defined order, enabling efficient searching and data processing.",
    "A class is a user-defined blueprint in OOP from which objects are instantiated, defining their properties (attributes) and behaviors (methods).",
    "Cloud computing enables access to shared computing resources — servers, storage, databases — over the internet with pay-as-you-go pricing.",
    "Cybersecurity encompasses the technologies and practices that protect networks, systems, and programs from digital attacks and unauthorized access.",
    "Machine learning is a subset of AI that uses statistical methods to enable systems to improve their performance on a task with experience.",
    "A variable is a symbolic name for a memory location that stores a value; its type, scope, and lifetime depend on how and where it is declared.",
]

def generate_dataset():
    all_sentences = (
        BASE_SENTENCES
        + EXACT_DUPLICATES
        + NEAR_DUPLICATES
        + SEMANTIC_EQUIVALENTS
        + ADDITIONAL_INFO_SENTENCES
    )

    # Shuffle to make the dataset realistic (not grouped by type)
    random.shuffle(all_sentences)

    # Target ~1000 lines; pad with varied sentences if needed
    while len(all_sentences) < 1000:
        extra = random.choice(BASE_SENTENCES)
        all_sentences.append(extra)

    # Trim to exactly 1000
    all_sentences = all_sentences[:1000]

    return all_sentences


def main():
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data", "raw", "computer_science_1000.txt"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    sentences = generate_dataset()

    with open(output_path, "w", encoding="utf-8") as f:
        for s in sentences:
            f.write(s + "\n")

    print(f"Dataset generated: {output_path}")
    print(f"Total lines: {len(sentences)}")
    print(f"Breakdown:")
    print(f"  Base sentences       : {len(BASE_SENTENCES)}")
    print(f"  Exact duplicates     : {len(EXACT_DUPLICATES)}")
    print(f"  Near duplicates      : {len(NEAR_DUPLICATES)}")
    print(f"  Semantic equivalents : {len(SEMANTIC_EQUIVALENTS)}")
    print(f"  Additional info      : {len(ADDITIONAL_INFO_SENTENCES)}")


if __name__ == "__main__":
    main()
