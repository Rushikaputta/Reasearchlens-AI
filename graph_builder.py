from pyvis.network import Network
import tempfile
import os

class GraphBuilder:
    def __init__(self):
        pass

    def build_graph(self, context_chunks, query_text):
        """
        Builds a simple pyvis network graph connecting the query to key concepts found in the context chunks.
        For demonstration, we implement a naive keyword extraction approach to build relationships.
        """
        net = Network(height="400px", width="100%", bgcolor="#222222", font_color="white", directed=True)
        
        # Add the main query as the central node
        net.add_node("Query", label="Query Query", color="red", title=query_text)
        
        # Extract simplistic "concepts" based on chunk words (just a mock for visual logic)
        for i, chunk in enumerate(context_chunks):
            chunk_node = f"Chunk_{i+1}"
            net.add_node(chunk_node, label=f"Context {i+1}", color="blue", title=chunk[:100] + "...")
            net.add_edge("Query", chunk_node, title="retrieved")
            
            # Simple keyword mock extraction (words longer than 8 chars)
            words = list(set([w for w in chunk.split() if w.isalpha() and len(w) > 8]))[:3]
            for ext_concept in words:
                ext_concept_label = ext_concept.capitalize()
                net.add_node(ext_concept_label, label=ext_concept_label, color="green")
                net.add_edge(chunk_node, ext_concept_label, title="contains")
                
        # Generate raw HTML string without saving it directly, or save to a temp file and read
        fd, path = tempfile.mkstemp(suffix=".html")
        os.close(fd)
        
        net.save_graph(path)
        with open(path, "r", encoding="utf-8") as f:
            html_string = f.read()
            
        os.remove(path)
        return html_string
