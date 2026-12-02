from PIL import Image
from transformers import pipeline

print("Loading ViT classifier...")
classifier = pipeline("image-classification", model="dima806/fruit_vegetable_image_detection")

# Test on lime screenshot
img1 = Image.open(r"C:\Users\manas\.gemini\antigravity\brain\765df955-d72f-4e07-bb9d-5e5681e5e091\.user_uploaded\media_1793640407305.png").convert("RGB")
w, h = img1.size
crop1 = img1.crop((int(w * 0.48), int(h * 0.17), int(w * 0.70), int(h * 0.33)))
res1 = classifier(crop1)
print("\n--- RESULTS ON LIME/LEMON IMAGE ---")
for r in res1:
    print(f"  {r['label']}: {r['score']:.4f}")

# Test on apple screenshot
img2 = Image.open(r"C:\Users\manas\.gemini\antigravity\brain\765df955-d72f-4e07-bb9d-5e5681e5e091\.user_uploaded\media_1793640768122.png").convert("RGB")
w, h = img2.size
crop2 = img2.crop((int(w * 0.45), int(h * 0.16), int(w * 0.58), int(h * 0.31)))
res2 = classifier(crop2)
print("\n--- RESULTS ON APPLE IMAGE ---")
for r in res2:
    print(f"  {r['label']}: {r['score']:.4f}")
