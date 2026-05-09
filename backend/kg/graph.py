
import networkx as nx

graph = nx.Graph()

def update_graph(question, answer):

    words = question.split()[:3]

    for i in range(len(words)-1):
        graph.add_edge(
            words[i],
            words[i+1]
        )