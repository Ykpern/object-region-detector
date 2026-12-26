from collections import deque

def regions(image, minimum=1):
    if not image:
        return []
    h, w = (len(image), len(image[0]))
    seen = set()
    out = []
    for y in range(h):
        for x in range(w):
            if not image[y][x] or (x, y) in seen:
                continue
            q = deque([(x, y)])
            seen.add((x, y))
            p = []
            while q:
                i, j = q.popleft()
                p.append((i, j))
                for a, b in [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]:
                    if 0 <= a < w and 0 <= b < h and image[b][a] and ((a, b) not in seen):
                        seen.add((a, b))
                        q.append((a, b))
            if len(p) >= minimum:
                out.append({'area': len(p), 'box': [min((i for i, j in p)), min((j for i, j in p)), max((i for i, j in p)), max((j for i, j in p))]})
    return out
if __name__ == '__main__':
    print(regions([[1, 1, 0, 1], [1, 0, 0, 1], [0, 0, 0, 0]]))
