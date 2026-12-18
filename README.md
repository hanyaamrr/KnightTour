# Knight's Tour Problem Solver

A Python-based Artificial Intelligence project that solves the Knight's Tour problem using Backtracking Search, Genetic Algorithm (GA), and Memetic Algorithm (MA).

The project allows users to select different chessboard sizes and starting positions, run different solving algorithms, visualize the generated tours, and compare algorithm performance through a graphical user interface.

## About the Project

The Knight's Tour is a chess problem in which a knight must visit every square on a chessboard exactly once, following its legal L-shaped movements.

Finding a complete tour involves exploring a large search space of possible moves. This project implements and compares different AI approaches to solving the problem, demonstrating the differences between systematic search, evolutionary computation, and hybrid optimization techniques.

## Algorithms

### 1. Backtracking Search

A recursive search technique that explores possible knight moves and backtracks whenever it reaches a dead end.

Two implementations are included:

- **Basic Backtracking:** Explores available moves without using a heuristic to determine their order.
- **Heuristic Backtracking:** Uses Warnsdorff's heuristic to prioritize moves with the fewest onward legal moves, reducing unnecessary exploration.

### 2. Genetic Algorithm (GA)

An evolutionary algorithm inspired by natural selection. It maintains a population of candidate solutions and evolves them over multiple generations to improve their fitness.

The implementation includes:
- Chromosome representation and decoding.
- Fitness evaluation based on visited-square coverage and connectivity.
- Tournament selection.
- Single-point crossover.
- Mutation.
- Elitism.
- Stagnation handling and population restarts.

### 3. Memetic Algorithm (MA)

A hybrid optimization algorithm that combines Genetic Algorithm operations with local search techniques to improve candidate solutions.

It combines global exploration through population evolution with local refinement of individual candidates.

The implementation includes:
- Population initialization and evolution.
- Fitness evaluation.
- Selection, crossover, and mutation.
- Hill-climbing local search.
- Warnsdorff-guided suffix repair.
- Elitism and diversity handling.

## Features

- User-selected chessboard size.
- Custom or randomized starting position.
- Interactive graphical user interface.
- Four algorithm options: Basic Backtracking, Heuristic Backtracking, GA, and MA.
- Configurable Genetic and Memetic Algorithm parameters.
- Visualization of the Knight's Tour with numbered squares and movement paths.
- Fitness history plots showing best, average, and worst fitness.
- GA vs. MA performance comparison.
- Execution time and solution results.

## Technologies Used

- **Python** – Main programming language.
- **Tkinter** – Graphical user interface.
- **Matplotlib** – Fitness plots and visualization.

## Project Structure

```text
KnightTour/
├── algorithms/
│   ├── basic_backtracking.py
│   ├── genetic_algorithm.py
│   ├── heuristic_backtracking.py
│   └── memetic_algorithm.py
├── board/
│   └── board.py
├── interface/
│   ├── ui.py
│   └── visualization.py
└── main.py
```

## Installation and Setup

### Prerequisites

- Python 3
- Matplotlib
- Tkinter

### 1. Clone the Repository

```bash
git clone <https://github.com/hanyaamrr/KnightTour>
```

### 2. Navigate to the Project Directory

```bash
cd KnightTour
```

### 3. Install Dependencies

```bash
pip install matplotlib
```

### 4. Run the Application

```bash
python main.py
```

## Experiments and Results

The implemented algorithms were tested across different chessboard sizes and starting positions to evaluate their performance.

The experiments examine:

- Execution time.
- Success rate in finding a complete Knight's Tour.
- The effect of board size and starting position on performance.
- GA and MA fitness progression.
- Basic vs. Heuristic Backtracking performance.
- Genetic Algorithm vs. Memetic Algorithm performance.

The experimental results demonstrate the impact of heuristic guidance and local search on solving the Knight's Tour problem. In particular, Heuristic Backtracking significantly reduces execution time compared with Basic Backtracking, while the Memetic Algorithm combines evolutionary search with local refinement to improve solution performance.

## Documentation

The project report provides detailed information about the problem, state-space representation, algorithm design, implementation, experiments, and results.

## Team Members

This project was developed collaboratively as part of the Artificial Intelligence course.

