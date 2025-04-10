# **Single-Agent and Multi-Agent Search in Maze Games**  
*A Python/Pygame project implementing search algorithms for maze navigation, item collection, and adversarial scenarios.*

---

## **Table of Contents**  
1. [Project Overview](#project-overview)  
2. [Features](#features)  
3. [Algorithms Implemented](#algorithms-implemented)  
4. [Installation](#installation)  
5. [Usage](#usage)  
6. [File Structure](#file-structure)  
7. [Experiments & Results](#experiments--results)  
8. [Contributing](#contributing)  
9. [License](#license)  
10. [Acknowledgments](#acknowledgments)  

---

## **Project Overview**  
This project models maze navigation as a search problem, implementing algorithms for:  
- **Single-agent tasks**: DFS, BFS, UCS, A* (with heuristics), Greedy Search.  
- **Multi-agent tasks**: Reflex Agents, Minimax, Alpha-Beta Pruning, Expectimax.  
- **Visualization**: Pygame-based GUI for maze generation, agent movement, and experiments.  

**Key Goals**:  
- Solve pathfinding, item collection, and adversarial scenarios in procedurally generated mazes.  
- Compare algorithm performance (time, path length) across small/medium/large mazes.  

---

## **Features**  
- **Maze Generation**:  
  - Procedural DFS with backtracking and random wall removal.  
  - Three sizes: Small (10x10), Medium (17x17), Large (27x27).  
- **Search Algorithms**:  
  - Early Deliverables: DFS, BFS, UCS with dynamic cost based on enemy proximity.  
  - Final Deliverables: A* for corners, item collection, adversarial agents.  
- **Adversarial AI**:  
  - Reflex Agent (penalty-based movement).  
  - Minimax, Alpha-Beta, Expectimax with evaluation functions.  
- **Visualization**:  
  - Real-time Pygame rendering of agents, items, and paths.  
  - Graph visualizations (Matplotlib/Seaborn) for experiment results.  

---

## **Algorithms Implemented**  
| **Category**         | **Algorithms**                                                                 |  
|-----------------------|-------------------------------------------------------------------------------|  
| **Uninformed Search** | DFS, BFS                                                                      |  
| **Informed Search**   | UCS, A* (Manhattan/Euclidean heuristics), Greedy                              |  
| **Adversarial Search**| Reflex Agent, Minimax (1-3 opponents), Alpha-Beta Pruning, Expectimax         |  
| **Pathfinding**       | Four Corners A*, Item Collection (A*/Greedy)                                  |  

---

## **Installation**  
1. **Clone the Repository**:  
   ```bash  
   git clone https://gitlab.cim.rhul.ac.uk/zlac336/PROJECT.git  
   cd product
   ```  
2. **Install Dependencies**:  
   ```bash  
   pip install pygame matplotlib seaborn numpy  
   ```  

---

## **Usage**  
### **Running the Project**  
1. **Run Experiments**:  
     ```python  
     python3 visualisation.py 
     ```  
2. **Visualize Results**:  
   - Experiment logs (JSON) and graphs are saved in `./experiments/`.  

---

## **File Structure**  
```  
product
├── appendix_figures/      # Graph storage
├── visualisation.py       # Main script (maze generation, algorithms, GUI)  
├── experiments/           # JSON logs and graphs for experiments  
├── Graphics/              # Sprites for player, enemies, items (strawberries)  
└── README.md  
```  

---

## **Experiments & Results**  
- **Metrics Tracked**:  
  - Time to solve maze.  
  - Path length.  
  - Success rate (e.g., item collection). 
- **Graphs**: See `./appendix_figures/` for comparisons.  

---

## **Contributing**  
Contributions welcome!  
1. Fork the repository.  
2. Create a branch: `git checkout -b new-algorithm`.  
3. Commit changes: `git commit -m "Add A* optimization"`.  
4. Push to the branch: `git push origin new-algorithm`.  
5. Submit a pull request.  

---

## **Acknowledgments**  
- Algorithm information from [Stuart Russell, Peter Norvig - "Artificial Intelligence A Modern Approach Third Edition"](https://api.pageplace.de/preview/DT0400.9781292401171_A41586057/preview-9781292401171_A41586057.pdf).
- Maze generation adapted from [Coder Space](https://www.youtube.com/watch?v=Ez7U6jU0q5k).  
- Pygame tutorials by [C. Code](https://www.youtube.com/watch?v=AY9MnQ4x3zk).  
- Player images by [Pixel Frog](https://pixelfrog-assets.itch.io/pixel-adventure-1).
- Enemy images from [Pixel Frog](https://pixelfrog-assets.itch.io/pixel-adventure-2).

---

**Demo Video**: [Link to video here]  
**Report**: [Link to detailed PDF report here]  