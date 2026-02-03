import json
import os
from PIL import UnidentifiedImageError

def get_split_ids(splits_dir, split):
    import csv
    split_ids = []
    with open(splits_dir+f"/{split}.txt", 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            split_ids.append(row[0])
    return split_ids

def get_categories(categories_path):
    import csv
    mapillary_labels = []
    with open(categories_path, 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            mapillary_labels.append(row[0])
    categories = []
    categories_map = {}
    for i, label in enumerate(mapillary_labels):
        supercategory = label.split("--")[0]
        category = {
            "id": i,
            "name": label,
            "supercategory": supercategory,
        }
        categories.append(category)
        categories_map[label] = i
    return categories, categories_map

def get_images(images_dir, split_ids, output_dir, split):
    from PIL import Image
    import shutil
    print("Num ids", len(split_ids))
    images = []
    for id in split_ids:
        source_path = images_dir + f"/{id}.jpg"
        dest_path = output_dir + f"/images/{split}/{id}.jpg"
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        rel_dest_path = f"{split}/{id}.jpg"
        shutil.copy2(source_path, dest_path)
        try:
            img = Image.open(source_path)
            img.verify()  # verifies integrity without decoding full image
            img = Image.open(source_path)  # reopen after verify
        except (UnidentifiedImageError, OSError) as e:
            print(f"Skipping unreadable image: {source_path}")
            continue
        width, height = img.size
        image = {
            "id": id,
            "file_name": rel_dest_path,
            "width": width,
            "height": height,
        }
        images.append(image)
    return images
    
def get_annotations(annotations_dir, split_ids, categories_map):
    annotations = []
    for id in split_ids:
        annotation_path = annotations_dir+f"/{id}.json"
        try:
            with open(annotation_path) as f:
                d = json.load(f)
        except FileNotFoundError as e:
            print("Annotation not found:", id, ". Skipping.")
            continue
        objects = d['objects']
        for i, obj in enumerate(objects):
            obj_id = obj['key']
            bbox = obj['bbox']
            x = bbox['xmin']
            y = bbox['ymin']
            w  = bbox['xmax'] - bbox['xmin']
            h = bbox['ymax'] - bbox['ymin']
            category_id = categories_map[obj['label']]
            annotation = {
              "id": obj_id,
              "image_id": id,
              "category_id": category_id,
              "bbox": [x, y, w, h],
              "area": w*h,
              "iscrowd": 0,
            }
            annotations.append(annotation)
    return annotations

if __name__ == "__main__":
    split = "train"
    output_dir = r"G:\UNI\DCAITI\MapillaryCOCO"
    categories_path = 'mapillary_labels.txt'
    categories, categories_map = get_categories(categories_path=categories_path)

    splits_dir = r"G:\UNI\DCAITI\MapillaryFresh\mtsd_v2_fully_annotated\splits"
    split_ids = get_split_ids(splits_dir=splits_dir, split=split)

    images_dir = r"G:\UNI\DCAITI\MapillaryFresh\images"
    images = get_images(images_dir=images_dir, split_ids=split_ids, output_dir=output_dir, split=split)
    
    annotations_dir = r"G:\UNI\DCAITI\MapillaryFresh\mtsd_v2_fully_annotated\annotations"
    annotations = get_annotations(annotations_dir, split_ids, categories_map)

    split_coco_annotations = {
        'images': images,
        'annotations': annotations,
        'categories': categories,
    }
    with open(output_dir+f"/annotations/{split}.json", 'w') as f:
        json.dump(split_coco_annotations, f, indent=4)

