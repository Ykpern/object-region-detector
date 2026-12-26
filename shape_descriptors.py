"""Connected component geometry including perimeter and bounding box."""

from collections import deque

def components(image):
    if not image or not image[0]: return []
    h,w=len(image),len(image[0])
    if any(len(row)!=w for row in image): raise ValueError("Ragged image")
    unseen={(y,x) for y,row in enumerate(image) for x,pixel in enumerate(row) if pixel}
    output=[]
    while unseen:
        queue=deque([min(unseen)])
        unseen.remove(queue[0])
        points=[]; perimeter=0
        while queue:
            y,x=queue.popleft(); points.append((y,x))
            for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
                n=(y+dy,x+dx)
                if n in unseen: unseen.remove(n); queue.append(n)
                elif not 0<=n[0]<h or not 0<=n[1]<w or not image[n[0]][n[1]]: perimeter+=1
        ys,xs=zip(*points)
        output.append({"area":len(points),"perimeter":perimeter,"bbox":[min(xs),min(ys),max(xs),max(ys)],
                       "centroid":[sum(xs)/len(xs),sum(ys)/len(ys)]})
    return output

def analyze(data):
    return {"images":[[r for r in components(image) if r["area"]>=data["minimum_area"]] for image in data["images"]]}
