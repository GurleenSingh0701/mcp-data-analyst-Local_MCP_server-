# server.py
from mcp.server.fastmcp import FastMCP
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
import os
import ast
import networkx as nx
import subprocess
import sys
# Initialize the Server
mcp = FastMCP("Data-Science-Assistant")

# Configuration: Use the current directory
DATA_DIR = os.getcwd()

# --- TOOL 1: Discovery ---
@mcp.tool()
def list_datasets() -> str:
    """Lists all CSV files in the current directory."""
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]
    if not files:
        return "No CSV files found."
    return "Available Datasets:\n" + "\n".join(files)

# --- TOOL 2: Inspection ---
@mcp.tool()
def inspect_dataset_schema(filename: str) -> str:
    """
    Reads the first few rows and data types of a CSV file.
    Always run this before plotting or clustering to check column names.
    """
    path = os.path.join(DATA_DIR, filename)
    try:
        df = pd.read_csv(path)
        info = []
        info.append(f"--- Analysis of {filename} ---")
        info.append(f"Columns: {list(df.columns)}")
        info.append(f"Shape: {df.shape}")
        info.append("Sample Data:\n" + df.head(3).to_string())
        return "\n".join(info)
    except Exception as e:
        return f"Error reading file: {str(e)}"

# --- TOOL 3: Visualization ---
@mcp.tool()
def generate_histogram(filename: str, column: str) -> str:
    """
    Generates a histogram for a numerical column.
    """
    path = os.path.join(DATA_DIR, filename)
    try:
        df = pd.read_csv(path)
        if column not in df.columns:
            return f"Error: Column '{column}' not found."

        plt.figure(figsize=(10, 6))
        df[column].hist(bins=10, color='skyblue', edgecolor='black')
        plt.title(f"Distribution of {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")
        plt.grid(False)

        output_file = f"plot_{column}.png"
        output_path = os.path.join(DATA_DIR, output_file)
        plt.savefig(output_path)
        plt.close()

        return f"Success: Plot saved to {output_path}"
    except Exception as e:
        return f"Error generating plot: {str(e)}"

# --- TOOL 4: Machine Learning (Clustering) ---
@mcp.tool()
def run_kmeans_clustering(filename: str, columns: list[str], n_clusters: int = 3) -> str:
    """
    Performs K-Means clustering to find hidden patterns or customer segments.
    Args:
        filename: CSV file name.
        columns: List of numerical columns to cluster (e.g. ['sales', 'units']).
        n_clusters: Number of groups to find (default 3).
    """
    path = os.path.join(DATA_DIR, filename)
    try:
        df = pd.read_csv(path)
        
        # Validation
        missing = [c for c in columns if c not in df.columns]
        if missing:
            return f"Error: Columns {missing} not found."
            
        X = df[columns].dropna()
        if len(X) < n_clusters:
            return f"Error: Not enough data ({len(X)}) for {n_clusters} clusters."

        # ML Logic
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        df['cluster'] = kmeans.fit_predict(X)

        # Visualization
        plt.figure(figsize=(10, 6))
        plt.scatter(df[columns[0]], df[columns[1]], c=df['cluster'], cmap='viridis', s=100, alpha=0.7)
        plt.title(f"K-Means Clustering (k={n_clusters})")
        plt.xlabel(columns[0])
        plt.ylabel(columns[1])
        plt.colorbar(label='Cluster ID')
        
        output_file = f"cluster_{'_'.join(columns)}.png"
        output_path = os.path.join(DATA_DIR, output_file)
        plt.savefig(output_path)
        plt.close()

        # Interpretation (Centroids)
        centroids = df.groupby('cluster')[columns].mean().round(2).to_string()
        
        return f"""
        ✅ Clustering Complete.
        - Scatter plot saved to: {output_path}
        - Cluster Centers (Interpretation):
        {centroids}
        """
    except Exception as e:
        return f"Clustering failed: {str(e)}"
# --- TOOL SET 2: ARCHITECTURE CARTOGRAPHER ---

@mcp.tool()
def analyze_codebase_structure(target_dir: str = "mock_project") -> str:
    """
    Scans a directory of Python files, parses their Abstract Syntax Trees (AST),
    and maps out which files import which other files.
    
    Returns a text summary of dependencies.
    """
    base_path = os.path.join(os.getcwd(), target_dir)
    dependencies = {}
    
    if not os.path.exists(base_path):
        return f"Error: Directory '{target_dir}' not found."

    # 1. Walk through all python files
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                module_name = file.replace(".py", "")
                
                # 2. Parse AST to find imports
                with open(file_path, "r") as f:
                    try:
                        tree = ast.parse(f.read())
                        imports = []
                        for node in ast.walk(tree):
                            # Handle 'import x'
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    imports.append(alias.name)
                            # Handle 'from x import y'
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    imports.append(node.module)
                        
                        dependencies[module_name] = imports
                    except Exception as e:
                        dependencies[module_name] = [f"Error parsing: {str(e)}"]

    return f"Codebase Dependencies Identified:\n{dependencies}"

@mcp.tool()
def visualize_architecture_graph(target_dir: str = "mock_project") -> str:
    """
    Generates a visual Directed Graph of the codebase architecture.
    Nodes are files, Arrows represent 'Import' relationships.
    Saves the map as 'architecture_map.png'.
    """
    # Re-run analysis logic (in production, we'd cache this)
    base_path = os.path.join(os.getcwd(), target_dir)
    G = nx.DiGraph()
    
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith(".py"):
                module_name = file.replace(".py", "")
                G.add_node(module_name)
                
                file_path = os.path.join(root, file)
                with open(file_path, "r") as f:
                    try:
                        tree = ast.parse(f.read())
                        for node in ast.walk(tree):
                            imported_module = None
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    imported_module = alias.name
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    imported_module = node.module
                            
                            if imported_module:
                                # Only graph internal dependencies (ignore os, sys, etc if possible)
                                # Simple heuristic: if the imported name exists as a file in our project
                                if os.path.exists(os.path.join(root, imported_module + ".py")):
                                    G.add_edge(module_name, imported_module)
                    except:
                        pass

    # Draw the Graph
    plt.figure(figsize=(10, 8))
    pos = nx.spring_layout(G, seed=42) # Consistent layout
    
    # Calculate "Centrality" (Architectural Importance)
    # Modules with many incoming edges (everyone relies on them) are critical
    degrees = dict(G.in_degree())
    node_sizes = [v * 500 + 500 for v in degrees.values()]
    node_colors = [v for v in degrees.values()]

    nx.draw(G, pos, with_labels=True, node_size=node_sizes, 
            node_color=node_colors, cmap=plt.cm.get_cmap('Reds'), 
            font_weight='bold', edge_color='gray', arrowstyle='-|>')
    
    plt.title(f"Codebase Architecture Map: {target_dir}")
    output_file = "architecture_map.png"
    plt.savefig(os.path.join(os.getcwd(), output_file))
    plt.close()
    
    return f"✅ Architecture Map generated: {output_file}. (Red nodes = High Coupling/Core dependencies)"

# --- TOOL SET 3: AUTONOMOUS QA ENGINEER ---

@mcp.tool()
def write_test_file(module_name: str, test_code: str) -> str:
    """
    Writes a new Python test file to the mock_project directory.
    Args:
        module_name: The name of the module being tested (e.g., 'utils').
        test_code: The full Python code for the test file.
    """
    # Security: Ensure we only write to the mock_project folder
    filename = f"test_{module_name}.py"
    target_path = os.path.join(os.getcwd(), "mock_project", filename)
    
    try:
        with open(target_path, "w") as f:
            f.write(test_code)
        return f"✅ Successfully created test file: {target_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


# ... [Make sure you have 'import sys' at the top of the file] ...
@mcp.tool()
def run_test_suite() -> str:
    """
    Runs all tests in the mock_project using pytest.
    """
    target_dir = os.path.join(os.getcwd(), "mock_project")
    
    try:
        # FIX 1: Use sys.executable to ensure we use the 'uv' python environment
        # FIX 2: Set cwd=target_dir so the tests can import local files (like 'utils')
        result = subprocess.run(
            [sys.executable, "-m", "pytest"], 
            cwd=target_dir,             # <--- THIS IS THE KEY FIX
            capture_output=True, 
            text=True
        )
        
        if result.returncode == 0:
            return f"🟢 ALL TESTS PASSED:\n{result.stdout}"
        else:
            return f"🔴 TESTS FAILED:\n{result.stdout}\n{result.stderr}"
    except Exception as e:
        return f"Error running pytest: {str(e)}"
if __name__ == "__main__":
    mcp.run()