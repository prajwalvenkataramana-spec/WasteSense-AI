
def get_sorting_info(category):

    waste_info = {
        "cardboard": {
            "bin": "Blue Bin",
            "type": "Recyclable Waste",
            "action": "Flatten cardboard boxes and keep them dry."
        },
        "paper": {
            "bin": "Blue Bin",
            "type": "Recyclable Waste",
            "action": "Keep paper clean and dry before recycling."
        },
        "plastic": {
            "bin": "Blue Bin",
            "type": "Recyclable Waste",
            "action": "Empty and rinse plastic containers before recycling."
        },
        "glass": {
            "bin": "Green Bin",
            "type": "Recyclable Waste",
            "action": "Separate glass carefully and avoid broken pieces."
        },
        "metal": {
            "bin": "Blue Bin",
            "type": "Recyclable Waste",
            "action": "Clean metal cans and containers before recycling."
        },
        "trash": {
            "bin": "Red Bin",
            "type": "Residual Waste",
            "action": "Dispose of non-recyclable waste according to local rules."
        }
    }

    return waste_info.get(category.lower(), {
        "bin": "Unknown",
        "type": "Unclassified Waste",
        "action": "Please check this item manually."
    })
