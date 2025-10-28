"""
30-Day Python Learning Curriculum
Structured progression from beginner to intermediate Python developer
"""

CURRICULUM_30_DAYS = {
    "week_1_fundamentals": {
        "title": "Week 1: Python Fundamentals",
        "days": [
            {
                "day": 1,
                "topic": "Python Basics & Environment Setup",
                "objectives": [
                    "Understand Python syntax and basic concepts",
                    "Set up development environment",
                    "Write first Python program"
                ],
                "content": "Introduction to Python, variables, data types, basic operations",
                "exercise": "Write a program that asks for your name and age, then prints a greeting",
                "prerequisites": []
            },
            {
                "day": 2,
                "topic": "Variables and Data Types",
                "objectives": [
                    "Master Python data types",
                    "Understand variable assignment",
                    "Practice type conversion"
                ],
                "content": "Strings, integers, floats, booleans, type conversion, input/output",
                "exercise": "Create a calculator that performs basic arithmetic operations",
                "prerequisites": ["Python Basics & Environment Setup"]
            },
            {
                "day": 3,
                "topic": "Control Flow - Conditionals",
                "objectives": [
                    "Understand if/elif/else statements",
                    "Learn comparison operators",
                    "Practice logical operators"
                ],
                "content": "if statements, comparison operators, logical operators, nested conditions",
                "exercise": "Create a grade calculator that assigns letter grades based on score",
                "prerequisites": ["Variables and Data Types"]
            },
            {
                "day": 4,
                "topic": "Control Flow - Loops",
                "objectives": [
                    "Master for and while loops",
                    "Understand loop control",
                    "Practice iteration patterns"
                ],
                "content": "for loops, while loops, break, continue, range(), iteration patterns",
                "exercise": "Create a number guessing game with limited attempts",
                "prerequisites": ["Control Flow - Conditionals"]
            },
            {
                "day": 5,
                "topic": "Functions and Scope",
                "objectives": [
                    "Define and call functions",
                    "Understand parameters and return values",
                    "Learn about scope and local/global variables"
                ],
                "content": "Function definition, parameters, return values, scope, lambda functions",
                "exercise": "Create a function library with mathematical operations",
                "prerequisites": ["Control Flow - Loops"]
            },
            {
                "day": 6,
                "topic": "Data Structures - Lists",
                "objectives": [
                    "Master list operations",
                    "Understand list methods",
                    "Practice list comprehensions"
                ],
                "content": "Creating lists, indexing, slicing, list methods, list comprehensions",
                "exercise": "Build a to-do list manager with add, remove, and display functions",
                "prerequisites": ["Functions and Scope"]
            },
            {
                "day": 7,
                "topic": "Data Structures - Tuples and Sets",
                "objectives": [
                    "Understand immutable data structures",
                    "Learn set operations",
                    "Compare different data structures"
                ],
                "content": "Tuples, sets, set operations, when to use each data structure",
                "exercise": "Create a program to find common elements between two lists",
                "prerequisites": ["Data Structures - Lists"]
            }
        ]
    },
    "week_2_intermediate": {
        "title": "Week 2: Intermediate Python",
        "days": [
            {
                "day": 8,
                "topic": "Dictionaries and Data Manipulation",
                "objectives": [
                    "Master dictionary operations",
                    "Understand key-value pairs",
                    "Practice data manipulation"
                ],
                "content": "Dictionary creation, accessing values, methods, nested dictionaries",
                "exercise": "Create a student grade book using dictionaries",
                "prerequisites": ["Data Structures - Tuples and Sets"]
            },
            {
                "day": 9,
                "topic": "String Manipulation and Formatting",
                "objectives": [
                    "Master string methods",
                    "Understand string formatting",
                    "Practice text processing"
                ],
                "content": "String methods, formatting, regular expressions basics, text processing",
                "exercise": "Build a text analyzer that counts words, characters, and sentences",
                "prerequisites": ["Dictionaries and Data Manipulation"]
            },
            {
                "day": 10,
                "topic": "File Handling and I/O",
                "objectives": [
                    "Read and write files",
                    "Understand file modes",
                    "Practice data persistence"
                ],
                "content": "File operations, reading/writing files, CSV handling, JSON basics",
                "exercise": "Create a simple file-based database for storing user information",
                "prerequisites": ["String Manipulation and Formatting"]
            },
            {
                "day": 11,
                "topic": "Error Handling and Debugging",
                "objectives": [
                    "Understand exception handling",
                    "Learn debugging techniques",
                    "Practice defensive programming"
                ],
                "content": "try/except blocks, exception types, debugging strategies, logging",
                "exercise": "Create a robust calculator with error handling",
                "prerequisites": ["File Handling and I/O"]
            },
            {
                "day": 12,
                "topic": "Modules and Packages",
                "objectives": [
                    "Understand Python modules",
                    "Learn to create and import modules",
                    "Practice package organization"
                ],
                "content": "Import statements, creating modules, packages, standard library overview",
                "exercise": "Create a personal utility module with common functions",
                "prerequisites": ["Error Handling and Debugging"]
            },
            {
                "day": 13,
                "topic": "Object-Oriented Programming - Classes",
                "objectives": [
                    "Understand classes and objects",
                    "Learn about attributes and methods",
                    "Practice encapsulation"
                ],
                "content": "Class definition, objects, attributes, methods, self, constructors",
                "exercise": "Create a Bank Account class with deposit, withdraw, and balance methods",
                "prerequisites": ["Modules and Packages"]
            },
            {
                "day": 14,
                "topic": "Object-Oriented Programming - Inheritance",
                "objectives": [
                    "Understand inheritance",
                    "Learn about method overriding",
                    "Practice polymorphism"
                ],
                "content": "Inheritance, super(), method overriding, polymorphism, abstract classes",
                "exercise": "Create a vehicle hierarchy with cars, trucks, and motorcycles",
                "prerequisites": ["Object-Oriented Programming - Classes"]
            }
        ]
    },
    "week_3_data_structures": {
        "title": "Week 3: Advanced Data Structures",
        "days": [
            {
                "day": 15,
                "topic": "Advanced List Operations",
                "objectives": [
                    "Master advanced list techniques",
                    "Understand sorting and searching",
                    "Practice algorithm implementation"
                ],
                "content": "Sorting algorithms, searching, advanced list operations, performance",
                "exercise": "Implement bubble sort and binary search algorithms",
                "prerequisites": ["Object-Oriented Programming - Inheritance"]
            },
            {
                "day": 16,
                "topic": "Stacks and Queues",
                "objectives": [
                    "Understand stack and queue data structures",
                    "Learn implementation techniques",
                    "Practice real-world applications"
                ],
                "content": "Stack operations, queue operations, implementation, applications",
                "exercise": "Create a stack-based calculator and a queue-based task scheduler",
                "prerequisites": ["Advanced List Operations"]
            },
            {
                "day": 17,
                "topic": "Recursion and Recursive Algorithms",
                "objectives": [
                    "Understand recursion concepts",
                    "Learn recursive problem solving",
                    "Practice recursive algorithms"
                ],
                "content": "Recursion basics, base cases, recursive thinking, common patterns",
                "exercise": "Implement factorial, Fibonacci, and binary tree traversal recursively",
                "prerequisites": ["Stacks and Queues"]
            },
            {
                "day": 18,
                "topic": "Searching and Sorting Algorithms",
                "objectives": [
                    "Master common algorithms",
                    "Understand time complexity",
                    "Practice algorithm implementation"
                ],
                "content": "Linear search, binary search, quicksort, mergesort, complexity analysis",
                "exercise": "Compare performance of different sorting algorithms",
                "prerequisites": ["Recursion and Recursive Algorithms"]
            },
            {
                "day": 19,
                "topic": "Hash Tables and Dictionaries",
                "objectives": [
                    "Understand hash functions",
                    "Learn collision handling",
                    "Practice hash table implementation"
                ],
                "content": "Hash functions, collision resolution, hash table implementation",
                "exercise": "Implement a simple hash table with collision handling",
                "prerequisites": ["Searching and Sorting Algorithms"]
            },
            {
                "day": 20,
                "topic": "Trees and Binary Trees",
                "objectives": [
                    "Understand tree data structures",
                    "Learn tree traversal methods",
                    "Practice tree operations"
                ],
                "content": "Tree concepts, binary trees, traversal methods, tree operations",
                "exercise": "Implement a binary search tree with insert, search, and delete",
                "prerequisites": ["Hash Tables and Dictionaries"]
            },
            {
                "day": 21,
                "topic": "Graphs and Graph Algorithms",
                "objectives": [
                    "Understand graph data structures",
                    "Learn graph traversal",
                    "Practice graph algorithms"
                ],
                "content": "Graph representation, BFS, DFS, shortest path algorithms",
                "exercise": "Implement a graph and find shortest path between nodes",
                "prerequisites": ["Trees and Binary Trees"]
            }
        ]
    },
    "week_4_data_science": {
        "title": "Week 4: Data Science with Python",
        "days": [
            {
                "day": 22,
                "topic": "NumPy Fundamentals",
                "objectives": [
                    "Understand NumPy arrays",
                    "Learn array operations",
                    "Practice numerical computing"
                ],
                "content": "NumPy arrays, array creation, mathematical operations, broadcasting",
                "exercise": "Create a matrix calculator using NumPy",
                "prerequisites": ["Graphs and Graph Algorithms"]
            },
            {
                "day": 23,
                "topic": "Pandas DataFrames",
                "objectives": [
                    "Master DataFrame operations",
                    "Learn data manipulation",
                    "Practice data analysis"
                ],
                "content": "DataFrame creation, indexing, filtering, grouping, aggregation",
                "exercise": "Analyze a dataset of student grades using Pandas",
                "prerequisites": ["NumPy Fundamentals"]
            },
            {
                "day": 24,
                "topic": "Data Visualization with Matplotlib",
                "objectives": [
                    "Create various plot types",
                    "Customize visualizations",
                    "Practice data storytelling"
                ],
                "content": "Line plots, bar charts, histograms, scatter plots, customization",
                "exercise": "Create a comprehensive data visualization dashboard",
                "prerequisites": ["Pandas DataFrames"]
            },
            {
                "day": 25,
                "topic": "Data Cleaning and Preprocessing",
                "objectives": [
                    "Handle missing data",
                    "Clean and transform data",
                    "Prepare data for analysis"
                ],
                "content": "Missing data handling, data cleaning, transformation, normalization",
                "exercise": "Clean a messy dataset and prepare it for analysis",
                "prerequisites": ["Data Visualization with Matplotlib"]
            },
            {
                "day": 26,
                "topic": "Statistical Analysis",
                "objectives": [
                    "Perform descriptive statistics",
                    "Understand probability distributions",
                    "Practice hypothesis testing"
                ],
                "content": "Descriptive statistics, probability distributions, correlation analysis",
                "exercise": "Perform statistical analysis on a real dataset",
                "prerequisites": ["Data Cleaning and Preprocessing"]
            },
            {
                "day": 27,
                "topic": "Machine Learning Basics",
                "objectives": [
                    "Understand ML concepts",
                    "Learn supervised learning",
                    "Practice model training"
                ],
                "content": "ML concepts, supervised learning, train/test split, model evaluation",
                "exercise": "Build a simple linear regression model",
                "prerequisites": ["Statistical Analysis"]
            },
            {
                "day": 28,
                "topic": "Web Scraping and APIs",
                "objectives": [
                    "Scrape web data",
                    "Work with APIs",
                    "Practice data collection"
                ],
                "content": "Web scraping with BeautifulSoup, API requests, JSON handling",
                "exercise": "Scrape data from a website and analyze it",
                "prerequisites": ["Machine Learning Basics"]
            },
            {
                "day": 29,
                "topic": "Project Development",
                "objectives": [
                    "Plan and structure projects",
                    "Apply all learned concepts",
                    "Practice project management"
                ],
                "content": "Project planning, code organization, documentation, testing",
                "exercise": "Plan and start a comprehensive data science project",
                "prerequisites": ["Web Scraping and APIs"]
            },
            {
                "day": 30,
                "topic": "Final Project and Portfolio",
                "objectives": [
                    "Complete a comprehensive project",
                    "Create a portfolio",
                    "Plan next learning steps"
                ],
                "content": "Project completion, portfolio creation, next steps, career guidance",
                "exercise": "Complete your final project and create a portfolio",
                "prerequisites": ["Project Development"]
            }
        ]
    }
}

def get_curriculum():
    """Get the complete 30-day curriculum"""
    return CURRICULUM_30_DAYS

def get_day_lesson(day: int):
    """Get lesson for a specific day"""
    for week_data in CURRICULUM_30_DAYS.values():
        for lesson in week_data["days"]:
            if lesson["day"] == day:
                return lesson
    return None

def get_next_lesson(current_day: int):
    """Get the next lesson after current day"""
    return get_day_lesson(current_day + 1)

def get_lesson_by_topic(topic: str):
    """Get lesson by topic name"""
    for week_data in CURRICULUM_30_DAYS.values():
        for lesson in week_data["days"]:
            if lesson["topic"].lower() == topic.lower():
                return lesson
    return None
