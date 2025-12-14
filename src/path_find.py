import heapq


def dijkstra(adj, start, end):
    dist = {node: float('inf') for node in adj}
    dist[start] = 0
    prev = {}
    heap = [(0.0, start)]

    try:
        while heap:
            # 弹出距离最小的
            current_dist, u = heapq.heappop(heap)
            if u == end:
                break
            for v, w in adj[u].items():
                if dist[v] > current_dist + w:
                    dist[v] = current_dist + w
                    prev[v] = u
                    heapq.heappush(heap, (dist[v], v))
    except Exception as e:
        return None, None

    # 还原路径
    path = []
    current = end
    while current in prev:
        path.append(current)
        current = prev[current]
    path.append(start)
    return dist[end], path[::-1]
