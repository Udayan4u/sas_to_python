import re
from pathlib import Path
import networkx as nx
from typing import Dict

class SASScanner:
    def __init__(self):
        self.graph = nx.DiGraph()

    def scan_folder(self, project_path: str) -> Dict:
        path = Path(project_path)
        if not path.exists():
            return {"error": f"Path not found: {project_path}"}

        sas_files = list(path.rglob("*.sas"))
        files_data = []
        macros = {}

        for sas_file in sas_files:
            try:
                content = sas_file.read_text(encoding="utf-8", errors="ignore")
                filename = sas_file.name

                # Extract macros
                macro_matches = re.findall(r'%macro\s+(\w+)', content, re.IGNORECASE)

                # Extract macro calls
                called_macros = re.findall(r'%(\w+)\(', content, re.IGNORECASE)

                file_info = {
                    "filename": filename,
                    "full_path": str(sas_file),
                    "macros_defined": macro_matches,
                    "macros_called": called_macros,
                    "size_kb": round(len(content) / 1024, 1)
                }

                files_data.append(file_info)

                # Build graph
                self.graph.add_node(filename, type="file", macros=macro_matches)

                for macro in macro_matches:
                    macros[macro.lower()] = filename

                # Add edges for macro calls
                for called in called_macros:
                    if called.lower() in macros:
                        self.graph.add_edge(filename, macros[called.lower()], type="calls")

            except Exception as e:
                files_data.append({"filename": sas_file.name, "error": str(e)})

        return {
            "total_files": len(sas_files),
            "total_macros": len(macros),
            "files": files_data,
            "graph_nodes": self.graph.number_of_nodes(),
            "graph_edges": self.graph.number_of_edges()
        }

    def get_graph_data(self):
        """Return data suitable for Pyvis visualization"""
        nodes = []
        for node, data in self.graph.nodes(data=True):
            label = node
            if data.get("macros"):
                label += f"\n({', '.join(data['macros'])})"
            nodes.append({
                "id": node,
                "label": label,
                "title": f"File: {node}\nMacros: {data.get('macros', [])}",
                "color": "#4CAF50" if data.get("type") == "file" else "#2196F3"
            })

        edges = []
        for u, v, data in self.graph.edges(data=True):
            edges.append({
                "from": u,
                "to": v,
                "label": data.get("type", "calls"),
                "arrows": "to"
            })

        return {"nodes": nodes, "edges": edges}

scanner = SASScanner()