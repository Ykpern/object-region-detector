"""Extract connected regions from synthetic masks, calculate bounding-box fill ratios and region centroids, and compare counts across frames."""
from connected_components import regions

def base_run(data):
    frames = []
    for i, image in enumerate(data['images']):
        if not image or any((len(row) != len(image[0]) for row in image)):
            raise ValueError('Rectangular image required')
        detections = []
        for r in regions(image, data.get('minimum_area', 1)):
            x1, y1, x2, y2 = r['box']
            area = (x2 - x1 + 1) * (y2 - y1 + 1)
            detections.append({**r, 'fill_ratio': round(r['area'] / area, 4), 'box_center': [(x1 + x2) / 2, (y1 + y2) / 2]})
        frames.append({'frame': i, 'detections': detections, 'count': len(detections)})
    return {'frames': frames, 'total_regions': sum((f['count'] for f in frames)), 'max_regions': max((f['count'] for f in frames), default=0)}


from shape_descriptors import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
