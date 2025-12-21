# Primal-Dual Simplex Visualization

A Java application for visualizing the primal-dual interior point method applied to structural optimization problems. Originally based on Robert Vanderbei's applet code from Princeton University.

## Overview

This application demonstrates the primal-dual simplex method for solving linear programming problems, specifically applied to truss structure optimization. The visualization shows how the algorithm iteratively finds the optimal structural design by adjusting member strengths using interior point methods.

The primal-dual method simultaneously optimizes:
- **Primal variables**: Member forces/areas
- **Dual variables**: Node potentials/prices

This approach often converges faster than the standard simplex method for large-scale problems.

## Features

- Animated visualization of primal-dual iterations
- Multiple example structures (house, bridges, trusses)
- Configurable animation frequency
- Adjustable strength parameter
- Results displayed in output panel

## Requirements

- Java 14+ (for running the JAR)
- Java 14+ with `jpackage` (for building macOS app bundle)

## Building

```bash
# Build the JAR file
make jar

# Build macOS .app bundle (unsigned)
make app
```

## Running

```bash
# Run the JAR
make run

# Or run directly
java -jar dist/PrimalDualSimplex.jar
```

## Usage

1. Select a structure file from the dropdown (house, struct, bridge variants)
2. Set the strength parameter
3. Choose animation frequency ("Every Iteration" or "Every 200th Iteration")
4. Click "Solve" to start the optimization
5. Click "Stop" to halt the animation
6. View results (minimum weight, force values) in the output panel

## Data File Format

Structure files (`.data`) define the optimization problem:
```
<number of nodes>
<x1> <y1>        # Node coordinates
<x2> <y2>
...
<number of members>
<node_i> <node_j>  # Member connections (0-indexed)
...
<number of loads>
<node> <fx> <fy>   # Applied forces
```

## Example Structures

- `house.data` - Simple house-shaped truss
- `struct1.data`, `struct6.data`, `struct6a.data`, `struct8.data` - Various truss configurations
- `bridge.data`, `bridge2.data`, `bridge3.data` - Bridge structures

## Project Structure

```
pd-sim/
├── pd_animate/
│   ├── Simplex.java       # Main application and algorithm
│   ├── house.data         # Example structure files
│   ├── struct*.data
│   └── bridge*.data
├── myutil/
│   ├── AppletFrame.java   # Applet-to-Frame wrapper
│   ├── FileIO.java        # File I/O utilities
│   ├── Format.java        # Number formatting
│   ├── GL.java            # Graphics library helpers
│   ├── GridPanel.java     # Grid layout panel
│   ├── Memory.java        # Memory utilities
│   └── SL.java            # String parsing utilities
├── Makefile               # Build configuration
└── .github/workflows/     # CI/CD configuration
```

## Algorithm

The primal-dual interior point method solves the structural optimization LP:
- **Decision variables**: Member cross-sectional areas (strengths)
- **Objective**: Minimize total material (sum of length × area)
- **Constraints**: Equilibrium equations at each node, stress limits

The algorithm maintains both primal and dual feasibility while following a central path toward optimality, typically achieving faster convergence than simplex pivoting.

## License

Based on original work by Robert Vanderbei, Princeton University.
