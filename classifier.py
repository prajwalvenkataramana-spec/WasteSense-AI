
import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification

MODEL_NAME = "prithivMLmods/Trash-Net"

# Load the pretrained model only once
_processor = None
_model = None


def load_model():
    global _processor, _model

    if _model is None:
        _processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
        _model = AutoModelForImageClassification.from_pretrained(
            MODEL_NAME
        )
        _model.eval()

    return _processor, _model


def classify_waste(image):
    """
    Classify an uploaded waste image.
    """

    processor, model = load_model()

    image = image.convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**inputs)
        probabilities = torch.softmax(
            outputs.logits, dim=1
        )[0]

    predicted_index = int(torch.argmax(probabilities))
    confidence = float(probabilities[predicted_index])

    labels = model.config.id2label

    category = labels[predicted_index].lower()

    return {
        "category": category,
        "confidence": confidence * 100,
    }
