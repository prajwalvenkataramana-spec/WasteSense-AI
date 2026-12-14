
from PIL import Image
from classifier import classify_waste

# Create a sample image for checking model loading
image = Image.new("RGB", (224, 224), "white")

result = classify_waste(image)

print("AI MODEL WORKING!")
print("Category:", result["category"])
print("Confidence:", round(result["confidence"], 2), "%")
