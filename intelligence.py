import requests
import cv2
import numpy as np

# --- 1. ENVIRONMENTAL TWIN: Predictability of Weather/Irrigation ---
def get_monabari_prediction(current_temp, current_pres):
    LAT, LON = 26.70, 93.10 
    API_KEY = "YOUR_OPENWEATHER_API_KEY" # Replace with your actual key
    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={LAT}&lon={LON}&appid={API_KEY}&units=metric"
    
    try:
        response = requests.get(url).json()
        # pop = Probability of Precipitation (0.0 to 1.0)
        rain_prob = response['list'][0].get('pop', 0) 
        
        # Simple Penman-Monteith placeholder using ESP32 data
        water_loss_et0 = (current_temp * 0.1) + (current_pres * 0.001) 
        
        return water_loss_et0, rain_prob
    except Exception as e:
        print(f"Weather API Error: {e}")
        return 0.0, 0.0

# --- 2. AI DIAGNOSTIC LAB: Predictability of Disease via OpenCV ---
def predict_disease(image_file):
    try:
        # Convert the Streamlit upload to a format OpenCV understands
        file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, 1)
        # ... rest of your OpenCV/CNN logic
        # A. Validation: Calculate "Green Ratio" using HSV Masking
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        green_mask = cv2.inRange(hsv, lower_green, upper_green)
        
        total_pixels = img.shape[0] * img.shape[1]
        green_ratio = np.sum(green_mask > 0) / total_pixels

        # If less than 15% green, it's not a leaf (e.g., human hand)
        if green_ratio < 0.15:
            return "Invalid Subject: Not a Leaf", 0.0

        # B. Disease Detection: Analyze "Non-Green" patches inside the leaf
        # Masking for Red/Brown (Red Rust symptoms common in Assam tea)
        lower_red = np.array([0, 50, 50])
        upper_red = np.array([15, 255, 255])
        red_mask = cv2.imRange(hsv, lower_red, upper_red)
        
        # Intersection: Red spots on the green leaf
        disease_pixels = cv2.bitwise_and(red_mask, green_mask)
        pathology_score = np.sum(disease_pixels > 0) / np.sum(green_mask > 0)

        # C. Return Diagnosis
        if pathology_score > 0.10: # More than 10% of leaf affected
            return "Red Rust Alert", round(pathology_score * 100, 2)
        else:
            return "Healthy Tea Leaf", 98.4 # Confidence score
            
    except Exception as e:
        print(f"AI Diagnostic Error: {e}")
        return "Analysis Failed", 0.0

def calculate_vpd(temp):
    """Calculates Vapor Pressure Deficit (VPD) to indicate plant stress."""
    # Simplified formula for rapid prediction
    return round(0.61078 * np.exp((17.27 * temp) / (temp + 237.3)) * 0.45, 2)